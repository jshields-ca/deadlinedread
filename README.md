# 🎮 Deadline Dread

[![Version](https://img.shields.io/badge/version-0.4.0--alpha-4CAF50.svg)](https://github.com/jshields-ca/deadlinedread/releases)
[![CI](https://github.com/jshields-ca/deadlinedread/actions/workflows/ci.yml/badge.svg)](https://github.com/jshields-ca/deadlinedread/actions/workflows/ci.yml)
[![Security](https://img.shields.io/badge/security-automated-blue.svg)](https://github.com/jshields-ca/deadlinedread/actions/workflows/security.yml)
[![Engine](https://img.shields.io/badge/engine-Godot%204-478CBF.svg)](https://godotengine.org/)
[![Code License](https://img.shields.io/badge/code-GPLv3-blue.svg)](LICENSE)
[![Asset License](https://img.shields.io/badge/assets-All%20Rights%20Reserved-orange.svg)](LICENSE-ASSETS)

> A cross-platform 2D survivors-like action roguelite set in a neon developer nightmare. Survive endless waves of Bugs, Scope Creep, Buffer Overflows, and Production Outages!

---

## 🎯 Project Status (v0.4.0 — Wave Director & Bosses)

**Deadline Dread** is actively being rebuilt in **Godot 4 (GDScript)** with a crisp **32×32 Neon Pixel Art** aesthetic, targeting native builds on:
- **Windows** (x86_64)
- **Linux** (x86_64)
- **Android** (Portrait & Landscape with adaptive touch controls)
- **Web** (HTML5 export for quick playtesting)

> 📦 **Looking for the original HTML5 Canvas prototype?**
> The archived v3.0.0 web prototype is preserved intact on the [`archive/v3-web-prototype`](https://github.com/jshields-ca/deadlinedread/tree/archive/v3-web-prototype) branch. Versioning on `main` has been reset to clean Semantic Versioning starting at `0.1.0`.

---

## ✨ Core Gameplay & Design

- **Auto-Attacking Survivors Combat** — Focus on dodging, positioning, and build crafting as hordes escalate.
- **Developer-Themed Arsenal** — *Stack Tracer*, *CSS Flexbox Shield*, *Automated Linter*, *Code Spray*, plus planned weapon evolutions, random arena powerups, and new tools.
- **Distinct Enemy Behaviors** — *Bugs*, *Mutated Bugs*, *Creeps*, *Tanks*, splitting *Scope Creep Blobs*, threshold-bursting *Buffer Overflows*, *Feature Requests*, and timed *Boss Encounters*.
- **Dual-Orientation Support** — Seamless Portrait and Landscape scaling with Keyboard, Gamepad, and floating Android touch joystick support.
- **32×32 Neon Pixel Art & Procedural Retro Audio** — High-contrast dark-IDE palette built for legibility on both monitors and phones.

For full game mechanics and art guidelines, see:
- [Game Design Document (`docs/GDD.md`)](docs/GDD.md)
- [32×32 Neon Pixel Art Style Bible (`docs/ART_STYLE.md`)](docs/ART_STYLE.md)

---

## 🗺️ Roadmap to Beta

| Version | Milestone | Focus |
| :--- | :--- | :--- |
| **`0.1.0`** | **Foundation** *(Done)* | Godot 4 project scaffold, fixed-timestep loop, Portrait/Landscape camera & virtual joystick, CI/security automation |
| **`0.2.0`** | **Core Vertical Slice** *(Done)* | Scrolling world, enemy separation, all 4 weapons & 6 enemy types rebuilt and fixed, XP & level-up cards |
| **`0.3.0`** | **Art, Audio & Juice** *(Current)* | Full 32×32 Neon Pixel Art sprite set, 3 seamless 256×256 biome tilemaps, synthesized retro SFX + music, hit-flash & damage numbers |
| **`0.4.0`** | **Director, Powerups & Bosses** | Scripted 10–12 min Wave Director, random arena powerups, Feature Request enemy, new weapons & evolutions, 2 Bosses |
| **`0.5.0`** | **Meta & Platform UX** | Starter dev classes, persistent meta-progression, run stats breakdown, Android/Desktop UX polish |
| **`0.9.0-beta.1`** | **Public Beta** | Performance profiling, automated Windows/Linux/Android release artifacts, public tester feedback |

---

## 🚀 Quick Start (Local Development)

### Prerequisites
- **[Godot Engine 4.x](https://godotengine.org/)** (Standard / GDScript edition; developed on Godot `4.7.2`)
- **Python 3.10+** (optional, for running pixel-art/audio asset generation scripts under `tools/`)

### Running Locally
1. **Clone the repository**
   ```bash
   git clone https://github.com/jshields-ca/deadlinedread.git
   cd deadlinedread
   ```
2. **Open in Godot 4**
   - Launch Godot 4 → click **Import** → select `game/project.godot`.
   - Press **F5** (or click **Play**) to run.
3. **Or run via CLI**
   ```bash
   godot --path game
   ```

### Controls
- **Move:** `W A S D` / Arrow Keys / Gamepad Left Stick / Touch Virtual Joystick (Android)
- **Pause:** `Esc` / Gamepad Start
- **Attack:** Automatic

---

## 📁 Repository Structure

```text
deadlinedread/
├── game/                   # Godot 4 project root (project.godot)
│   ├── assets/             # Sprites, tilesets, icons, SFX, music (All Rights Reserved)
│   ├── data/               # Data-driven JSON tables (weapons, enemies, upgrades)
│   ├── scenes/             # Godot .tscn scenes
│   └── scripts/            # GDScript game logic (GPLv3)
├── docs/                   # GDD, Art Style Bible, architecture notes
├── tools/                  # Python asset-processing & procedural audio scripts
├── .github/                # CI, security scans, Dependabot, release & issue templates
├── VERSION                 # Single source of truth for current SemVer
├── CHANGELOG.md            # Human-readable release notes & history
├── LICENSE                 # GNU GPLv3 (source code)
└── LICENSE-ASSETS          # All Rights Reserved (art, audio & brand)
```

---

## 🔒 Security, Quality & Releases

This repository uses automated checks on every Pull Request:
- **GDScript Lint & Format** (`gdlint` / `gdformat`)
- **Godot Headless Validation** (project import & script parse checks)
- **Secret Scanning & Push Protection** (GitHub Secret Scanning + Gitleaks)
- **Workflow & Dependency Auditing** (`actionlint`, Dependabot alerts & updates, Dependency Review)
- **Structured Releases** — Every version tag (`vX.Y.Z`) publishes formatted release notes drawn from [CHANGELOG.md](CHANGELOG.md) and categorized PR summaries.

---

## 🤝 Contributing & Community

Feedback, bug reports, balance ideas, and small well-scoped PRs are welcome!
- [Contributing Guidelines](CONTRIBUTING.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Security Policy](SECURITY.md)
- [Changelog & Release Notes](CHANGELOG.md)
- [Issue Templates](.github/ISSUE_TEMPLATE/)

---

## 📄 Licensing

- **Source Code** (`game/scripts/`, `game/scenes/`, `game/data/`, `tools/`, `.github/`): **[GNU General Public License v3.0 (GPL-3.0)](LICENSE)**
- **Art, Audio & Brand** (`game/assets/` & "Deadline Dread" name/logo): **[All Rights Reserved](LICENSE-ASSETS)** *(personal local builds/playtesting permitted; redistribution or commercial resale prohibited without permission)*

---

**Made with ❤️ from Winnipeg, MB, Canada** — *Survive the backlog, one bug at a time!*
