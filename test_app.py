from __future__ import annotations

import os
import unittest
from unittest.mock import MagicMock, patch
from urllib.parse import parse_qs, urlparse

import requests

import app as token_app


class TokenGeneratorTests(unittest.TestCase):
    def setUp(self) -> None:
        token_app.app.config["TESTING"] = True
        self.client = token_app.app.test_client()
        os.environ.pop("REDIRECT_URI", None)

    def test_index_renders_glass_ui_and_dynamic_redirect_uri(self) -> None:
        resp = self.client.get("/", base_url="https://tokens.example.com")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)
        self.assertIn("Spotify Refresh Token Generator", html)
        self.assertIn("https://tokens.example.com/callback", html)
        self.assertEqual(resp.headers.get("X-Frame-Options"), "DENY")
        self.assertEqual(resp.headers.get("X-Content-Type-Options"), "nosniff")

    def test_health_endpoint(self) -> None:
        resp = self.client.get("/health")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIsInstance(data, dict)
        self.assertEqual(data["status"], "ok")

    def test_seo_endpoints_robots_and_sitemap(self) -> None:
        robots = self.client.get("/robots.txt", base_url="https://tokens.example.com")
        self.assertEqual(robots.status_code, 200)
        self.assertIn("Sitemap: https://tokens.example.com/sitemap.xml", robots.get_data(as_text=True))

        sitemap = self.client.get("/sitemap.xml", base_url="https://tokens.example.com")
        self.assertEqual(sitemap.status_code, 200)
        self.assertIn("<loc>https://tokens.example.com/</loc>", sitemap.get_data(as_text=True))

    def test_start_requires_client_id(self) -> None:
        resp = self.client.post("/start", json={"client_id": "   "})
        self.assertEqual(resp.status_code, 400)
        data = resp.get_json()
        self.assertIn("error", data)

    def test_start_generates_oauth_url_with_state_cookie_and_scopes(self) -> None:
        resp = self.client.post(
            "/start",
            json={
                "client_id": "my_client_id",
                "scopes": ["user-read-currently-playing", "user-top-read", "invalid scope!"],
            },
            base_url="https://tokens.example.com",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.headers.get("Cache-Control"), "no-store")
        data = resp.get_json()
        parsed = urlparse(data["auth_url"])
        params = parse_qs(parsed.query)

        self.assertEqual(parsed.netloc, "accounts.spotify.com")
        self.assertEqual(params["client_id"], ["my_client_id"])
        self.assertEqual(params["redirect_uri"], ["https://tokens.example.com/callback"])
        self.assertEqual(params["scope"], ["user-read-currently-playing user-top-read"])
        self.assertTrue(params["state"][0])

        cookie_header = resp.headers.get("Set-Cookie", "")
        self.assertIn("spotify_oauth_state=", cookie_header)

    def test_callback_handles_spotify_error_without_missing_template(self) -> None:
        resp = self.client.get("/callback?error=access_denied")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)
        self.assertIn("Authorization Failed", html)
        self.assertIn("access_denied", html)

    def test_callback_handles_missing_code(self) -> None:
        resp = self.client.get("/callback")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)
        self.assertIn("No authorization code was received", html)

    def test_callback_rejects_mismatched_state_cookie(self) -> None:
        self.client.set_cookie("spotify_oauth_state", "expected_state_token")
        resp = self.client.get("/callback?code=abc123&state=wrong_state")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)
        self.assertIn("Invalid or expired OAuth state", html)

    def test_callback_accepts_valid_code_and_matching_state(self) -> None:
        self.client.set_cookie("spotify_oauth_state", "valid_state_123")
        resp = self.client.get("/callback?code=auth_code_xyz&state=valid_state_123")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.headers.get("Cache-Control"), "no-store")
        html = resp.get_data(as_text=True)
        self.assertIn("auth_code_xyz", html)
        self.assertIn("Exchange for Refresh Token", html)

    def test_exchange_validates_missing_fields(self) -> None:
        resp = self.client.post("/exchange", json={"client_id": "abc"})
        self.assertEqual(resp.status_code, 400)
        data = resp.get_json()
        self.assertFalse(data["success"])

    def test_exchange_success_with_mocked_spotify(self) -> None:
        mock_response = MagicMock()
        mock_response.ok = True
        mock_response.json.return_value = {
            "access_token": "acc_123",
            "refresh_token": "ref_456",
            "expires_in": 3600,
            "scope": "user-read-currently-playing",
        }

        with patch.object(token_app._http_session, "post", return_value=mock_response) as mock_post:
            resp = self.client.post(
                "/exchange",
                json={
                    "client_id": "cid",
                    "client_secret": "csec",
                    "code": "code_123",
                },
                base_url="https://tokens.example.com",
            )

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.headers.get("Cache-Control"), "no-store")
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["refresh_token"], "ref_456")
        mock_post.assert_called_once()

    def test_exchange_handles_spotify_api_error(self) -> None:
        mock_response = MagicMock()
        mock_response.ok = False
        mock_response.status_code = 400
        mock_response.json.return_value = {
            "error": "invalid_grant",
            "error_description": "Authorization code expired",
        }

        with patch.object(token_app._http_session, "post", return_value=mock_response):
            resp = self.client.post(
                "/exchange",
                json={"client_id": "cid", "client_secret": "csec", "code": "expired"},
            )

        self.assertEqual(resp.status_code, 400)
        data = resp.get_json()
        self.assertFalse(data["success"])
        self.assertEqual(data["error"], "Authorization code expired")

    def test_exchange_handles_timeout(self) -> None:
        with patch.object(
            token_app._http_session,
            "post",
            side_effect=requests.exceptions.Timeout("timed out"),
        ):
            resp = self.client.post(
                "/exchange",
                json={"client_id": "cid", "client_secret": "csec", "code": "code_123"},
            )

        self.assertEqual(resp.status_code, 504)
        data = resp.get_json()
        self.assertFalse(data["success"])
        self.assertIn("timed out", data["error"])


if __name__ == "__main__":
    unittest.main()
