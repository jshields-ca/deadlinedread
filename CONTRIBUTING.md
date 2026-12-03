# Contributing to Deadline Dread

Thank you for your interest in contributing to **Deadline Dread**! 🎮

## 🎯 Project Philosophy

Deadline Dread is an open-source, learning-focused indie game project built with **Godot 4 (GDScript)** and **32×32 Neon Pixel Art** for Windows, Linux, Android, and Web.

- **Most Welcome:** Gameplay feedback, balance notes, bug reports (desktop & Android), documentation improvements, and well-scoped bug-fix PRs.
- **Please Discuss First:** Before investing time in large new mechanics, art overhauls, or architecture changes, please open an Issue to align with the [Game Design Document](docs/GDD.md) and active milestone.

---

## 📜 Licensing Notice

- **Source Code** (`game/scripts/`, `game/scenes/`, `game/data/`, `tools/`, `.github/`) is open source under **[GNU General Public License v3.0 (GPL-3.0)](LICENSE)**.
- **Game Assets & Brand** (`game/assets/` and the "Deadline Dread" name/logo) are **[All Rights Reserved](LICENSE-ASSETS)** (you may build and play locally for personal use, but may not redistribute or sell the assets or builds containing them).
- By submitting a Pull Request, you confirm you have the right to contribute your changes and grant the project maintainer a perpetual, worldwide, royalty-free license to distribute your contribution under GPLv3 as well as in official commercial builds of Deadline Dread.

---

## 🔧 Development Setup

1. Fork the repository and clone your fork:
   ```bash
   git clone https://github.com/<your-username>/deadlinedread.git
   cd deadlinedread
   ```
2. Install **[Godot Engine 4.x](https://godotengine.org/)** (Standard / GDScript edition).
3. Open `game/project.godot` in Godot 4.
4. Create a descriptive feature or fix branch from `main`:
   ```bash
   git checkout -b fix/homing-targeting
   ```

---

## ✅ Pull Request Checklist

The `main` branch is protected—all changes go through Pull Requests with automated checks:

- [ ] **GDScript Style:** Follows Godot 4 typed GDScript conventions (`gdlint` passes cleanly).
- [ ] **Headless Validation:** Project imports and parses cleanly in Godot 4 without script errors.
- [ ] **Cross-Platform Safe:** Tested with keyboard/gamepad and verified not to break Portrait/Landscape Android UI scaling.
- [ ] **No Secrets or Build Artifacts:** Never commit `.keystore`, `.jks`, `.env`, or exported binaries.
- [ ] **Clear PR Description:** Link related issues (e.g., `Closes #18`) and include brief test steps or screenshots for visual changes.

### Code Style Guidelines (GDScript)
- Use explicit static typing wherever practical (`var speed: float = 160.0`, `func take_damage(amount: float) -> void:`).
- Keep gameplay numbers data-driven inside `game/data/` JSON or Godot `.tres` resources rather than hardcoding magic constants.
- Use `snake_case` for functions, variables, signals, and filenames; `PascalCase` for `class_name` and node names; `UPPER_SNAKE_CASE` for constants.
- Keep physics and timers strictly `delta`-based (never frame-rate dependent) and respect `SceneTree.paused`.

---

## 🏷️ Commit & Release Conventions

We use clean, descriptive commit titles (Conventional Commits style):
- `feat:` — New gameplay feature, weapon, enemy, or UI
- `fix:` — Bug fix
- `art:` / `audio:` — Sprites, tilesets, shaders, SFX, or music
- `balance:` — Gameplay tuning and stat adjustments
- `docs:` — Documentation updates
- `ci:` / `chore:` — Build workflows, security scans, or maintenance

### Versioning & Release Rhythm (SemVer + Keep a Changelog)
1. **Active Milestone (`## [Unreleased]`):** Feature PRs merge into `main` and log changes under `## [Unreleased]` in `CHANGELOG.md` while `VERSION` stays on the last published release.
2. **Review Gate Polish:** Playtesting and pre-tag bug fixes merge into `main` before cutting the milestone's minor tag (`v0.X.0`).
3. **Post-Release Patches (`v0.X.1`):** Any bug fixes discovered *after* a tag is published ship as a new patch tag (never re-tagging an existing release).
4. **Public Beta Pre-Releases (`v0.9.0-beta.1`):** Tags containing `-alpha`, `-beta`, or `-rc` are published automatically as GitHub Pre-releases until `v1.0.0`.

---

## 🤝 Community Standards

All contributors and testers are expected to follow our [Code of Conduct](CODE_OF_CONDUCT.md). Thank you for helping make Deadline Dread better!
