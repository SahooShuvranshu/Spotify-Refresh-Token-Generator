<div align="center">

<img src="static/logo.png" width="96" alt="Spotify Refresh Token Generator Logo" />

# 🎵 Spotify Refresh Token Generator

**Zero-storage Flask web app to generate Spotify OAuth 2.0 refresh tokens in seconds.**  
Official companion utility for **[Music Status Banner](https://github.com/SahooShuvranshu/Music-Status-Banner)** &amp; custom Spotify Web API integrations.

🌐 **Live Hosted App:** [spotify-refresh-token-generator.onrender.com](https://spotify-refresh-token-generator.onrender.com/)

<p>
  <a href="#️-spotify-premium--api-limits">API Limits</a> •
  <a href="#-features">Features</a> •
  <a href="#️-how-it-works">How It Works</a> •
  <a href="#-quick-start--deployment">Quick Start</a> •
  <a href="#-api-endpoints">Endpoints</a> •
  <a href="#-project-structure">Files</a> •
  <a href="#-security--privacy">Security</a>
</p>

<!-- Tech Stack & Platforms -->
[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0+-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![Spotify](https://img.shields.io/badge/Spotify-OAuth%202.0-1DB954?style=for-the-badge&logo=spotify&logoColor=white)](https://developer.spotify.com/documentation/web-api/)
[![Vercel](https://img.shields.io/badge/Vercel-Ready-000000?style=for-the-badge&logo=vercel&logoColor=white)](vercel.json)
[![Render](https://img.shields.io/badge/Render-Ready-46E3B7?style=for-the-badge&logo=render&logoColor=black)](render.yaml)
[![Railway](https://img.shields.io/badge/Railway-Ready-0B0D0E?style=for-the-badge&logo=railway&logoColor=white)](railway.json)

<!-- Project & Community Stats -->
[![Live App](https://img.shields.io/badge/Live%20App-Open%20Generator-1DB954?style=for-the-badge&logo=render&logoColor=white)](https://spotify-refresh-token-generator.onrender.com/)
[![Music Status Banner](https://img.shields.io/badge/Companion-Music%20Status%20Banner-1DB954?style=for-the-badge&logo=spotify&logoColor=white)](https://github.com/SahooShuvranshu/Music-Status-Banner)
[![CI](https://img.shields.io/github/actions/workflow/status/SahooShuvranshu/Spotify-Refresh-Token-Generator/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/SahooShuvranshu/Spotify-Refresh-Token-Generator/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-success?style=for-the-badge)](https://opensource.org/licenses/MIT)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-brightgreen?style=for-the-badge)](CONTRIBUTING.md)
[![Discord](https://img.shields.io/badge/Discord-Join%20Server-5865F2?style=for-the-badge&logo=discord&logoColor=white)](https://discord.gg/EdbUJHNv9J)

[![GitHub Stars](https://img.shields.io/github/stars/SahooShuvranshu/Spotify-Refresh-Token-Generator?style=for-the-badge&color=FFD700&logo=star)](https://github.com/SahooShuvranshu/Spotify-Refresh-Token-Generator/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/SahooShuvranshu/Spotify-Refresh-Token-Generator?style=for-the-badge&color=E91E63&logo=git)](https://github.com/SahooShuvranshu/Spotify-Refresh-Token-Generator/network/members)
[![GitHub Issues](https://img.shields.io/github/issues/SahooShuvranshu/Spotify-Refresh-Token-Generator?style=for-the-badge&logo=issue&color=red)](https://github.com/SahooShuvranshu/Spotify-Refresh-Token-Generator/issues)
[![Last Commit](https://img.shields.io/github/last-commit/SahooShuvranshu/Spotify-Refresh-Token-Generator?style=for-the-badge&color=orange&logo=git)](https://github.com/SahooShuvranshu/Spotify-Refresh-Token-Generator/commits/main)

<br />

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/SahooShuvranshu/Spotify-Refresh-Token-Generator)
[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/template)

</div>

---

<div align="center">
  <h3>Visitors 👀:</h3>
  <img src="https://count.getloli.com/@SpotifyRefreshTokenGenerator?theme=3d-num&darkmode=1" alt="Visitor Counter" />
</div>

---

## ⚠️ Spotify Premium &amp; API Limits

> [!WARNING]
> **Important Spotify Developer API &amp; Account Restrictions:**
> - **Spotify Developer API Restrictions**: Spotify restricts free developer API access for many accounts and new applications. Newly created apps start in **Development Mode** (limited to an explicit allowlist of up to **25 users**).
> - **Spotify Premium Requirements**: While `user-read-currently-playing` and `user-read-recently-played` work on eligible accounts, **Spotify Premium** is required for playback-control endpoints, active device targeting, and Web Playback SDK features.
> - **API Rate Limits**: Spotify enforces rolling 30-second rate limits (`HTTP 429` with `Retry-After`). Always cache access tokens (`expires_in: 3600s`) and track responses on the consumer side (as **[Music Status Banner](https://github.com/SahooShuvranshu/Music-Status-Banner)** does automatically).

> [!TIP]
> **Using Music Status Banner without Spotify API limits?**  
> **[Music Status Banner](https://github.com/SahooShuvranshu/Music-Status-Banner)** supports **[ListenBrainz](https://listenbrainz.org)** as a **100% free, open-source, keyless** provider — just connect Spotify inside ListenBrainz Settings and set `LISTENBRAINZ_USERNAME` with zero Spotify Developer app required!

---

## ✨ Features

- **Liquid Glass UI** — Monochrome &amp; Spotify-emerald Apple-style Glassmorphism interface with floating pill navbar, animated ambient orbs, and responsive mobile (`375px+`) layout.
- **Zero Server-Side Storage** — Credentials stay strictly in temporary browser `sessionStorage` and are cleared immediately after token exchange.
- **OAuth 2.0 CSRF Protection** — Generates and verifies cryptographically random `state` tokens via `HttpOnly`, `SameSite=Lax` cookies (`spotify_oauth_state`).
- **Auto-Detected Redirect URI** — Automatically derives `<origin>/callback` behind reverse proxies (`ProxyFix`), with an optional `REDIRECT_URI` environment override.
- **Customizable Scopes** — Pre-selected defaults for **Music Status Banner** (`user-read-currently-playing`, `user-read-recently-played`) with live scope preview and optional playback/library scopes.
- **Multi-Format Export** — Copy `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET`, and `SPOTIFY_REFRESH_TOKEN` individually, as a `.env` block, or as `JSON`.

---

## ⚙️ How It Works

<div align="center">

```mermaid
flowchart TD
    A["1. Enter Client ID, Secret & Scopes"] -->|"POST /start"| B["2. Generate OAuth URL + CSRF state cookie"]
    B -->|"Redirect"| C["3. Spotify Accounts Authorization"]
    C -->|"GET /callback?code=...&state=..."| D["4. Constant-time state verification"]
    D -->|"POST /exchange"| E["5. Exchange code at accounts.spotify.com/api/token"]
    E --> F["6. Export .env / JSON & clear sessionStorage"]
```

</div>

---

## 🧠 Architecture Mindmap

<div align="center">

```mermaid
mindmap
  root((Spotify Token Generator))
    OAuth 2.0 Engine
      ProxyFix Redirect URI
      CSRF state cookie
      Scope allowlist parser
      Pooled requests.Session
    Liquid Glass UI
      Floating Apple pill nav
      3-step progress stepper
      API & Premium notice
      .env & JSON exporters
    Music Status Banner
      SPOTIFY_CLIENT_ID
      SPOTIFY_CLIENT_SECRET
      SPOTIFY_REFRESH_TOKEN
      Free ListenBrainz fallback
    Quality & Deploy
      Ruff & Mypy strict
      12 Unittest cases
      Render / Railway / Vercel / Heroku
```

</div>

---

## 🚀 Quick Start &amp; Deployment

### 1. Local Development (`uv` recommended)

```bash
git clone https://github.com/SahooShuvranshu/Spotify-Refresh-Token-Generator.git
cd Spotify-Refresh-Token-Generator

uv venv .venv
source .venv/bin/activate
uv pip install -r requirements.txt

python app.py
```

Open `http://127.0.0.1:5000`, copy the auto-detected Redirect URI (`http://127.0.0.1:5000/callback`), and add it to your app's **Redirect URIs** in the [Spotify Developer Dashboard](https://developer.spotify.com/dashboard/).

### 2. Cloud Hosting Manifests

| Platform | Manifest | Start Command | Health Check |
| :--- | :--- | :--- | :--- |
| **Render** | [`render.yaml`](render.yaml) | `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 60` | `/health` |
| **Railway** | [`railway.json`](railway.json) | `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 60` | `/health` |
| **Heroku** | [`app.json`](app.json) / [`Procfile`](Procfile) | `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 60` | `/health` |
| **Vercel** | [`vercel.json`](vercel.json) | `@vercel/python` (`app.py`) | `/health` |

> [!IMPORTANT]
> After deploying, add `https://<your-deployed-domain>/callback` to your Spotify Developer Dashboard under **Settings → Redirect URIs**.

---

## 🔧 Environment Variables

See [`.env.example`](.env.example):

| Variable | Default | Description |
| :--- | :--- | :--- |
| `REDIRECT_URI` | Auto-detected | Optional explicit OAuth callback URL (`https://your-domain.com/callback`). |
| `PORT` | `5000` | Server listening port. |
| `FLASK_DEBUG` | `false` | Set to `true` only for local debugging. |

---

## 📡 API Endpoints

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Renders the Liquid Glass setup &amp; credential form ([`templates/index.html`](templates/index.html)). |
| `POST` | `/start` | Validates `client_id` &amp; `scopes`, sets `spotify_oauth_state` cookie, returns Spotify `auth_url`. |
| `GET` | `/callback` | Verifies CSRF `state`, handles Spotify errors cleanly, renders [`templates/callback.html`](templates/callback.html). |
| `POST` | `/exchange` | Exchanges `code` + credentials with Spotify's `/api/token` endpoint (`15s` timeout). |
| `GET` | `/health` | Returns `{"status": "ok", "service": "spotify-refresh-token-generator"}` (`200`). |

---

## 📁 Project Structure

```text
Spotify-Refresh-Token-Generator/
├── .github/workflows/ci.yml   # Ruff, Mypy (--strict), and unittest CI
├── static/
│   ├── logo.png               # Cropped 512x512 Liquid Glass app logo & favicon
│   └── og-card.png            # 1200x630 Open Graph & Twitter preview card
├── templates/
│   ├── index.html             # Liquid Glass setup, API limits notice & scope selector
│   └── callback.html          # Token exchange, error view & .env / JSON export
├── app.py                     # Flask application & OAuth 2.0 handlers
├── test_app.py                # Unit & route test suite (12 tests)
├── pyproject.toml             # Ruff & Mypy strict configuration
├── requirements.txt           # Production Python dependencies
├── runtime.txt                # Python runtime version (3.12.8)
├── Procfile                   # Gunicorn process definition
├── render.yaml                # Render deployment blueprint
├── railway.json               # Railway deployment config
├── app.json                   # Heroku app manifest
├── vercel.json                # Vercel serverless config
├── .env.example               # Sample environment configuration
├── CONTRIBUTING.md            # Contribution guidelines
├── SECURITY.md                # Security policy & vulnerability reporting
└── CODE_OF_CONDUCT.md         # Community code of conduct
```

---

## 🛡️ Security &amp; Privacy

- **Zero Persistence**: Credentials are never written to disk, databases, or server logs.
- **CSRF Protection**: `/start` issues a 24-byte `secrets.token_urlsafe` state token in an `HttpOnly`, `SameSite=Lax` cookie, verified with `secrets.compare_digest` in `/callback`.
- **Hardened Headers**: Every response enforces `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy: strict-origin-when-cross-origin`; `/start`, `/callback`, and `/exchange` enforce `Cache-Control: no-store`.
- For vulnerability reporting, see [`SECURITY.md`](SECURITY.md).

---

## 🌟 Star History

<div align="center">

<a href="https://www.star-history.com/?repos=SahooShuvranshu%2FSpotify-Refresh-Token-Generator&type=date&legend=top-left">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=SahooShuvranshu/Spotify-Refresh-Token-Generator&type=date&theme=dark&legend=top-left" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/chart?repos=SahooShuvranshu/Spotify-Refresh-Token-Generator&type=date&legend=top-left" />
   <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=SahooShuvranshu/Spotify-Refresh-Token-Generator&type=date&legend=top-left" />
 </picture>
</a>

</div>

---

## 🤝 Community &amp; Support

- **Live App**: [spotify-refresh-token-generator.onrender.com](https://spotify-refresh-token-generator.onrender.com/)
- **Companion Project**: [Music Status Banner](https://github.com/SahooShuvranshu/Music-Status-Banner)
- **Email**: [contact@sahooshuvranshu.is-a.dev](mailto:contact@sahooshuvranshu.is-a.dev)
- **Discord**: [Join Community Server](https://discord.gg/EdbUJHNv9J)
- **Issues**: [Report a Bug or Request a Feature](https://github.com/SahooShuvranshu/Spotify-Refresh-Token-Generator/issues)
- **Contribute**: Read [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md)

<div align="center">
  <p>&copy; 2026 SahooShuvranshu. Licensed under the MIT License.</p>
  <p><i>Independent Open Source Project. Not affiliated with Spotify AB.</i></p>
</div>
