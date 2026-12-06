# Security Policy

[![Security Policy](https://img.shields.io/badge/Security%20Policy-Active-brightgreen.svg?style=for-the-badge)](SECURITY.md)
[![Vulnerabilities Checked](https://img.shields.io/badge/Vulnerabilities-None%20Found-success?style=for-the-badge)](https://github.com/SahooShuvranshu/Spotify-Refresh-Token-Generator)

## 🛡️ Supported Versions

| Version | Supported |
| :--- | :---: |
| 2.0.x | ✅ Yes |
| < 2.0 | ❌ No |

---

## 🔒 Reporting a Vulnerability

If you discover a potential security vulnerability (such as OAuth `state` bypass, XSS, header misconfiguration, or credential leakage), please do **NOT** open a public issue.

### How to Report
1. **Email**: Send a detailed report to **contact@sahooshuvranshu.is-a.dev**.
2. **Discord**: Reach out privately via **Discord (Invite: EdbUJHNv9J)**.

### What to Include
- A clear description of the vulnerability.
- Steps to reproduce the issue.
- Potential impact and suggested remediation.

---

## 🕒 Response Time

We aim to acknowledge receipt of your report within **48 hours** and provide a timeline for remediation as soon as possible.

## 🤝 Security Architecture

- Zero server-side persistence or logging of `client_id`, `client_secret`, authorization codes, or tokens.
- OAuth 2.0 `state` CSRF verification via `HttpOnly`, `SameSite=Lax` cookies.
- `Cache-Control: no-store` enforced on `/start`, `/callback`, and `/exchange`.
