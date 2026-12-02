# Changelog

All notable changes to **Deadline Dread** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and starting with the Godot 4 rebuild (`0.1.0`), this project adheres strictly to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

---

## [0.1.0] - 2026-12-02

### 🚀 Foundation — Godot 4 Cross-Platform Rebuild
- **Engine Transition:** Reset development onto **Godot 4 (GDScript)** inside `game/` to support native **Windows, Linux, Android (Portrait & Landscape), and Web** builds.
- **Clean Versioning:** Reset Semantic Versioning cleanly to `0.1.0` (with a root `VERSION` file synchronized to `game/project.godot`).
- **Legacy Preservation:** Archived the original HTML5 Canvas prototype (`v3.0.0`) on the read-only [`archive/v3-web-prototype`](https://github.com/jshields-ca/deadlinedread/tree/archive/v3-web-prototype) branch.
- **Playable Phase 0 Skeleton:**
  - Fixed-timestep 2D player movement with keyboard (`WASD`/Arrows) and gamepad support.
  - Orientation-aware camera and responsive HUD supporting both **Portrait and Landscape** aspect ratios.
  - Floating touch **Virtual Joystick** for Android devices.
  - Nearest-neighbor pixel rendering configured for **32×32 Neon Pixel Art**.
  - Data-driven JSON tables (`game/data/weapons.json`, `enemies.json`, `upgrades.json`) porting all v3 design stats with prior prototype stat bugs resolved.

### 📚 Documentation & Licensing
- **Dual Open-Source Licensing:** Switched source code to **GNU GPLv3** (`LICENSE`) and game art/audio assets to **CC BY-SA 4.0** (`LICENSE-ASSETS`).
- Added in-repo [Game Design Document](docs/GDD.md) and [32×32 Neon Pixel Art Style Bible](docs/ART_STYLE.md).
- Refreshed `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, and issue templates for desktop and Android testers.

### 🔒 CI, Security & Release Automation
- Added GitHub Actions CI (`ci.yml`) for GDScript linting (`gdlint`), Godot 4 headless validation, and Python tooling checks.
- Added automated security workflow (`security.yml`) with Gitleaks secret scanning, `actionlint` workflow auditing, and PR dependency review.
- Added `.github/dependabot.yml` and `.github/release.yml` + `release.yml` for automated, human-readable GitHub Release Notes.

---

## Legacy HTML5 Prototype Archive

> The entries below summarize the original browser-only prototype preserved on the `archive/v3-web-prototype` branch and tag `v3.0.0`.

### [3.0.0-legacy] - 2024-07-18
- Final archived snapshot of the vanilla JS + HTML5 Canvas + Vite web prototype.
- Included 4 weapons (*Homing*, *CSS Flexbox Shield*, *Automated Linter*, *Code Spray*), 6 enemy types (*Bug*, *Mutated*, *Creep*, *Tank*, *Scope Creep Blob*, *Buffer Overflow* + *Fragments*), 3 procedural backgrounds, and community documentation templates.

### [2.0.0-legacy] - 2024-07-18
- Modularized prototype JS into `player.js`, `enemy.js`, `weapons.js`, `upgrades.js`, and `config.js`.
- Added 4-weapon limit and randomized canvas backgrounds (`blueprint`, `code`, `circuit`).

### [1.7.0–1.8.0-legacy] - 2024-07-17
- Added *Code Spray* weapon, *Scope Creep Blob* splitting enemy, and *Buffer Overflow* fragment-spawning enemy.
