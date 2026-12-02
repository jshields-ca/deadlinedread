# Security Policy

## 🛡️ Supported Versions

| Version | Status | Security Updates |
| :--- | :--- | :--- |
| **`0.x.x` (Godot 4 Rebuild on `main`)** | Active Development | ✅ Supported |
| `3.0.0` (`archive/v3-web-prototype`) | Archived Prototype | ❌ No longer maintained |
| `1.x–2.x` | Deprecated | ❌ No longer maintained |

---

## 🚨 Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

Report security issues privately using either:
1. **GitHub Private Vulnerability Reporting** (via the **Security** tab → *Report a vulnerability*), or
2. **Private Email:** `dev@scootr.ca` with subject `[SECURITY] Deadline Dread Vulnerability Report`

Please include:
- A clear description of the vulnerability and affected version/platform (Windows, Linux, Android, Web, or CI/tooling).
- Steps to reproduce or proof of concept.
- Potential impact and any suggested remediation.

### Response Timeline
- **Initial Acknowledgement:** Within 48 hours
- **Triage & Status Update:** Within 7 days
- **Fix & Coordinated Disclosure:** As soon as practical after verification

---

## 🔒 Security Posture & Automated Safeguards

Deadline Dread is an offline-first single-player game built with Godot 4 (no backend servers, no user accounts, no telemetry). Our primary security focus areas are:
- **Save-File & Data Integrity:** Safe parsing of local save/config files without unsafe deserialization or arbitrary code execution.
- **Supply-Chain & CI Security:** Least-privilege GitHub Actions permissions, `actionlint` validation, Dependabot vulnerability alerts & automated updates, and PR dependency review.
- **Secret Hygiene:** GitHub Secret Scanning, Push Protection, and Gitleaks CI scanning to prevent leaking signing keystores, tokens, or credentials.
- **Signed Release Artifacts:** Release builds (Windows, Linux, Android APK) are generated cleanly from tagged commits in CI; signing keystores are never committed to the repository.

---

## 🙏 Responsible Disclosure

We appreciate good-faith security researchers and will credit reporters in release notes (unless anonymity is requested).
