# Changelog

All notable changes to **Deadline Dread** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and starting with the Godot 4 rebuild (`0.1.0`), this project adheres strictly to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### 🎨 32×32 Neon Pixel Art, Biomes & Combat Juice (Phase 2)
- **Antigravity Asset Pipeline (`tools/assets/`):** Added reusable `process_sprites.py` (chroma-key, trim/center, sprite-strip packer, app-icon scaler) and `generate_pixel_assets.py`.
- **Animated 32×32/48×48 Neon Pixel Art Sprites:** Replaced all geometric placeholders with cohesive 2-frame animated pixel sprites for the cyber developer avatar, all 6 enemy archetypes (9 variants), projectiles, Flexbox Shield orbs, and faceted XP gems (CC BY-SA 4.0).
- **3 Seamless Dev Arena Biomes:** Added randomized *Blueprint*, *Code Matrix*, and *PCB Circuit* 128×128 seamless floor tilesets with neon arena borders.
- **UI Art & App Icon:** Added generated Neon Pixel Art app icon & Title Screen emblem plus crisp 32×32 weapon/passive icons on Level-Up upgrade cards.
- **Combat Juice:** Added batched floating neon damage numbers (`VfxManager`) and subtle `Camera2D` screen shake on player damage and Tank shockwave explosions.

### 🔊 Procedural Retro Audio & Settings
- **Python Audio Synthesizer (`tools/audio/generate_audio.py`):** Synthesized 14 zero-dependency retro SFX (weapons, hits, deaths, Scope Creep splits, Buffer Overflow bursts, Tank booms, XP chimes, Level-Up fanfare, Game Over) and a looping 124 BPM dark-synthwave soundtrack (`bgm_deadline.wav`).
- **Audio Manager (`AudioManager`):** Added 12-channel rate-limited SFX pooling, pitch-escalating XP combo chimes, automatic music ducking during Pause/Level-Up, and Pause-menu SFX/Music volume sliders + Mute toggle.

---

## [0.2.0] - 2026-12-03

### 🚀 Gameplay & Combat (Phase 1 — Core Vertical Slice)
- **Spatial Horde Core (`EnemyManager`):** Camera-aware off-screen spawning for both Portrait and Landscape viewports, O(N) spatial-hash enemy separation so hordes surround instead of stacking, and pause-safe combat timers.
- **All 4 Core Weapons Rebuilt & Fixed (`WeaponSystem`):**
  - **Stack Tracer** *(renamed from Homing Bolts, HUD tag `TRC`)* — true turn-rate steering and target re-acquisition (up to 8 bolts).
  - **CSS Flexbox Shield** (`FLX`) — per-enemy hit cooldowns and working orb count upgrades (`1 → 6` orbs).
  - **Automated Linter** (`LNT`) — expanding radial AoE ring with outward knockback.
  - **Code Spray** (`SPY`) — close-range shotgun cone with working damage scaling, spread/range upgrades, and one-time *Double Barrel*.
- **All 6 Core Enemy Archetypes:** *Bug*, *Mutated Bug*, *Creep*, *Tech Debt Tank* (with working 45s guarantee timer & death shockwave), *Scope Creep Blob* (pause-safe timed & on-death splitting), and *Buffer Overflow* (knockback-immune with 75%/50%/25% HP fragment bursts).
- **Progression & Run Lifecycle:** Batched magnetic XP gems (`XpManager`), unified particle/shockwave VFX across all weapons (`VfxManager`), weighted 3-card Level-Up modal (`1`/`2`/`3` hotkeys, gamepad, and touch), Title Screen, Pause Menu, touch Pause button, and Game Over run summary with clean full-state reset.

### ⚖️ Balance & Portrait/Landscape UX Polish (Review Gate 1)
- **Orientation-Mirrored UI Scaling:** Automatically mirrors base viewport scale between `800×450` (Landscape) and `450×800` (Portrait) so menus, HUD text, and sprites keep consistent physical proportions on both monitors and phones.
- **Enemy Threat Tuning:** Increased enemy contact damage by ~10% across all archetypes and tightened post-hit invulnerability frames (`0.65s → 0.45s`) to reward active dodging.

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
