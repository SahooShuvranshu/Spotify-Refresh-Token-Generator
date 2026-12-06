# Contributing to Spotify Refresh Token Generator

[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-brightgreen.svg?style=for-the-badge)](http://makeapullrequest.com)
[![Open Source Love](https://img.shields.io/badge/Open%20Source-%E2%9D%A4-red.svg?style=for-the-badge)](https://github.com/SahooShuvranshu/Spotify-Refresh-Token-Generator)
[![Help Wanted](https://img.shields.io/badge/Help-Wanted-blue.svg?style=for-the-badge)](https://github.com/SahooShuvranshu/Spotify-Refresh-Token-Generator/issues)

First off, thank you for considering contributing to **Spotify Refresh Token Generator**! It's contributors like you who keep this companion utility for **[Music Status Banner](https://github.com/SahooShuvranshu/Music-Status-Banner)** fast, secure, and accessible. 🌟

---

## 🚀 How Can I Contribute?

### Reporting Bugs 🐛
If you find a bug, please open an issue and include:
- A clear, descriptive title.
- Steps to reproduce the bug.
- What you expected to happen vs. what actually happened.
- Screenshots if applicable (desktop or mobile).

### Suggesting Enhancements ✨
Have an idea for better OAuth scope presets, export formats, or deployment manifests? Open an issue with the `enhancement` label.

### Pull Requests 🛠️
1. **Fork** the repository and create your branch from `main`.
2. **Install dependencies**: `uv pip install -r requirements.txt ruff mypy` (or `pip install -r requirements.txt ruff mypy`).
3. **Lint &amp; Type-Check**: Ensure `ruff check app.py test_app.py` and `mypy app.py test_app.py` (`strict = true`) pass with zero errors.
4. **Test**: Run `python -m unittest discover -s . -p "test_*.py" -v` and add tests for any new routes or validation logic.
5. **Commit &amp; Push**: Use clear, atomic commit messages and open a pull request.

---

## 💻 Technical Setup

```bash
git clone https://github.com/SahooShuvranshu/Spotify-Refresh-Token-Generator.git
cd Spotify-Refresh-Token-Generator
uv venv .venv
source .venv/bin/activate
uv pip install -r requirements.txt ruff mypy
python app.py
```

---

## 📜 Style Guidelines
- **Python**: Follow PEP 8 with full strict type annotations (`mypy --strict`).
- **Security**: Keep credential handling 100% stateless — never log or persist `client_id`, `client_secret`, `code`, or OAuth tokens.
- **UI**: Keep templates responsive across desktop (`1280px+`) and mobile (`375px`) with zero horizontal overflow.
