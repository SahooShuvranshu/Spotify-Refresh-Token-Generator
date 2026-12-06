from __future__ import annotations

import os
import re
import secrets
from base64 import b64encode
from typing import Any
from urllib.parse import urlencode

import requests
from flask import Flask, Response, jsonify, make_response, render_template, request
from werkzeug.middleware.proxy_fix import ProxyFix

app = Flask(__name__)
app.wsgi_app = ProxyFix(  # type: ignore[method-assign]
    app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1
)

# Spotify OAuth endpoints
SPOTIFY_AUTH_URL = "https://accounts.spotify.com/authorize"
SPOTIFY_TOKEN_URL = "https://accounts.spotify.com/api/token"
REQUEST_TIMEOUT_SECONDS = 15

DEFAULT_SCOPES: tuple[str, ...] = (
    "user-read-currently-playing",
    "user-read-recently-played",
)

AVAILABLE_SCOPES: tuple[dict[str, str], ...] = (
    {
        "id": "user-read-currently-playing",
        "label": "Currently Playing",
        "description": "Read your currently playing track",
    },
    {
        "id": "user-read-recently-played",
        "label": "Recently Played",
        "description": "Read your recently played tracks",
    },
    {
        "id": "user-read-playback-state",
        "label": "Playback State",
        "description": "Read player state and active device",
    },
    {
        "id": "user-top-read",
        "label": "Top Artists & Tracks",
        "description": "Read your top artists and tracks",
    },
    {
        "id": "playlist-read-private",
        "label": "Private Playlists",
        "description": "Read your private playlists",
    },
    {
        "id": "user-library-read",
        "label": "Saved Library",
        "description": "Read your saved tracks and albums",
    },
)

_SCOPE_PATTERN = re.compile(r"^[a-z0-9-]+$")
_OAUTH_STATE_COOKIE = "spotify_oauth_state"

# Shared HTTP session for connection pooling
_http_session = requests.Session()
_http_session.headers.update({"User-Agent": "Spotify-Refresh-Token-Generator/2.0"})


def get_redirect_uri() -> str:
    """Return configured REDIRECT_URI or derive it from the current request."""
    configured = os.environ.get("REDIRECT_URI", "").strip()
    if configured:
        return configured
    return f"{request.url_root.rstrip('/')}/callback"


def _parse_scopes(raw_scopes: Any) -> str:
    """Validate and normalize requested Spotify OAuth scopes."""
    if not isinstance(raw_scopes, list):
        return " ".join(DEFAULT_SCOPES)

    cleaned: list[str] = []
    for item in raw_scopes:
        if isinstance(item, str):
            token = item.strip().lower()
            if token and _SCOPE_PATTERN.match(token) and token not in cleaned:
                cleaned.append(token)

    return " ".join(cleaned) if cleaned else " ".join(DEFAULT_SCOPES)


@app.after_request
def add_security_headers(response: Response) -> Response:
    """Attach baseline security headers to every HTTP response."""
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    if request.path in ("/callback", "/exchange", "/start"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.route("/")
def index() -> str:
    """Render the home page with setup instructions and credential form."""
    return render_template(
        "index.html",
        redirect_uri=get_redirect_uri(),
        available_scopes=AVAILABLE_SCOPES,
        default_scopes=DEFAULT_SCOPES,
    )


@app.route("/start", methods=["POST"])
def start_auth() -> Response | tuple[Response, int]:
    """Build the Spotify OAuth authorization URL with CSRF state protection."""
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON payload"}), 400

    raw_client_id = data.get("client_id")
    client_id = raw_client_id.strip() if isinstance(raw_client_id, str) else ""
    if not client_id:
        return jsonify({"error": "Client ID is required"}), 400

    scopes = _parse_scopes(data.get("scopes"))
    redirect_uri = get_redirect_uri()
    state = secrets.token_urlsafe(24)

    query = urlencode(
        {
            "client_id": client_id,
            "response_type": "code",
            "redirect_uri": redirect_uri,
            "scope": scopes,
            "state": state,
        }
    )
    auth_url = f"{SPOTIFY_AUTH_URL}?{query}"

    resp = make_response(
        jsonify({"auth_url": auth_url, "redirect_uri": redirect_uri, "scopes": scopes})
    )
    resp.set_cookie(
        _OAUTH_STATE_COOKIE,
        state,
        max_age=600,
        httponly=True,
        samesite="Lax",
        secure=request.is_secure,
    )
    return resp


@app.route("/callback")
def callback() -> Response:
    """Handle Spotify's OAuth redirect and render the token exchange view."""
    code = request.args.get("code", "").strip()
    error = request.args.get("error", "").strip()
    returned_state = request.args.get("state", "").strip()
    expected_state = request.cookies.get(_OAUTH_STATE_COOKIE, "").strip()

    error_message: str | None = None
    if error:
        error_message = f"Spotify authorization failed: {error}"
    elif expected_state and not secrets.compare_digest(expected_state, returned_state):
        error_message = "Invalid or expired OAuth state. Please restart authorization."
    elif not code:
        error_message = "No authorization code was received from Spotify."

    resp = make_response(
        render_template(
            "callback.html",
            code=code if not error_message else "",
            redirect_uri=get_redirect_uri(),
            error=error_message,
        )
    )
    if expected_state:
        resp.delete_cookie(_OAUTH_STATE_COOKIE)
    return resp


@app.route("/exchange", methods=["POST"])
def exchange_token() -> Response | tuple[Response, int]:
    """Exchange a Spotify authorization code for a refresh token."""
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict):
        return jsonify({"success": False, "error": "Invalid JSON payload"}), 400

    raw_client_id = data.get("client_id")
    raw_client_secret = data.get("client_secret")
    raw_code = data.get("code")

    client_id = raw_client_id.strip() if isinstance(raw_client_id, str) else ""
    client_secret = (
        raw_client_secret.strip() if isinstance(raw_client_secret, str) else ""
    )
    code = raw_code.strip() if isinstance(raw_code, str) else ""

    if not (client_id and client_secret and code):
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Client ID, Client Secret, and Authorization Code are required.",
                }
            ),
            400,
        )

    credentials = f"{client_id}:{client_secret}"
    credentials_b64 = b64encode(credentials.encode("utf-8")).decode("ascii")

    headers = {
        "Authorization": f"Basic {credentials_b64}",
        "Content-Type": "application/x-www-form-urlencoded",
    }
    payload = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": get_redirect_uri(),
    }

    try:
        response = _http_session.post(
            SPOTIFY_TOKEN_URL,
            headers=headers,
            data=payload,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
    except requests.exceptions.Timeout:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Spotify token request timed out. Please try again.",
                }
            ),
            504,
        )
    except requests.exceptions.RequestException as exc:
        return (
            jsonify(
                {
                    "success": False,
                    "error": f"Network error contacting Spotify: {exc}",
                }
            ),
            502,
        )

    try:
        token_data = response.json()
    except ValueError:
        token_data = {}

    if not response.ok:
        detail = (
            token_data.get("error_description")
            or token_data.get("error")
            or f"Spotify API returned HTTP {response.status_code}"
        )
        return jsonify({"success": False, "error": detail}), 400

    refresh_token = token_data.get("refresh_token")
    if not refresh_token:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Spotify did not return a refresh token. Ensure you used an authorization code flow.",
                }
            ),
            400,
        )

    return jsonify(
        {
            "success": True,
            "refresh_token": refresh_token,
            "access_token": token_data.get("access_token"),
            "expires_in": token_data.get("expires_in"),
            "scope": token_data.get("scope"),
        }
    )


@app.route("/health")
def health() -> tuple[Response, int]:
    """Health check endpoint for hosting platforms."""
    return jsonify({"status": "ok", "service": "spotify-refresh-token-generator"}), 200


@app.route("/robots.txt")
def robots_txt() -> Response:
    """Serve robots.txt allowing indexation of the landing page only."""
    base_url = request.url_root.rstrip("/")
    content = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /callback\n"
        "Disallow: /start\n"
        "Disallow: /exchange\n"
        f"Sitemap: {base_url}/sitemap.xml\n"
    )
    return Response(content, mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap_xml() -> Response:
    """Serve sitemap.xml for search and generative engines."""
    base_url = request.url_root.rstrip("/")
    content = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        "  <url>\n"
        f"    <loc>{base_url}/</loc>\n"
        "    <changefreq>weekly</changefreq>\n"
        "    <priority>1.0</priority>\n"
        "  </url>\n"
        "</urlset>\n"
    )
    return Response(content, mimetype="application/xml")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(debug=debug_mode, host="0.0.0.0", port=port)
