# Deadline Dread — 32×32 Neon Pixel Art Style Bible

This document locks the visual rules for all sprites, tilesets, icons, and UI elements in **Deadline Dread** so assets generated and processed through Antigravity look cohesive across desktop monitors and mobile screens.

---

## 1. Resolution & Rendering Rules

- **Base Sprite Grid:** `32×32 px` for standard player & enemy sprites.
  - Small projectiles / XP gems / fragments: `16×16 px`
  - Large enemies (Tanks, Large Scope Creep, Buffer Overflow): `48×48 px`
  - Bosses: `64×64 px` or `96×96 px`
  - Seamless Floor Tiles: `32×32 px` (grouped into `128×128 px` autotile/pattern sheets)
  - Upgrade / Weapon UI Icons: `32×32 px`
- **Filtering:** Strictly **Nearest-Neighbor** (`default_texture_filter = 0` in `project.godot`). Never blur pixel sprites.
- **Perspective:** Top-down 3/4 arcade view (consistent light source from top-left, crisp 1px dark silhouette outlines `#0b0e14` on all entities for readability).

---

## 2. Color Palette (Dark-IDE Neon)

Maintain strong value separation: **low-contrast dark backgrounds**, **saturated mid-tone bodies**, and **bright neon highlights** for threats and projectiles.

| Role | Hex | Usage |
| :--- | :--- | :--- |
| **Abyss Base** | `#12161c` | Arena background void |
| **IDE Slate** | `#181c20` | Floor tiles base |
| **Grid Accent** | `#24303c` | Subtle blueprint / circuit traces |
| **Terminal Green** | `#4caf50` / `#39ff14` | UI chrome, Mutated Bug glow |
| **Player Cyan** | `#00e5ff` | Player avatar, primary HUD accents |
| **XP Teal** | `#76c7c0` | XP gems & XP progress bar |
| **Bug Crimson** | `#ff4d4d` | Standard Bugs, danger flashes |
| **Creep Amber** | `#ffa500` | Creep swarmers, warning telegraphs |
| **Tank Violet** | `#9b4dff` | Tech Debt Tanks & shockwaves |
| **Scope Creepers (L/M/S)** | `#5b4be0` / `#7c6eff` / `#b5a8ff` | Unified Indigo → Periwinkle → Lavender fracturing glitch-shard family |
| **Overflow Flame** | `#ff4500` | Buffer Overflow & Fragments |
| **Linter Magenta** | `#ff33cc` | Automated Linter AoE rings |
| **Tracer Gold** | `#ffe600` | Stack Tracer bolts |
| **Spray Sky** | `#00bfff` | Code Spray pellets |

---

## 3. Antigravity Asset Production Pipeline

1. **Generate** raw concept/sprite candidates on a solid flat background (magenta `#ff00ff` or pure black `#000000`) using Antigravity's image generator with this Style Bible referenced.
2. **Process** via `tools/assets/` Python scripts (`Pillow` + `numpy`):
   - Chroma-key background removal + edge halo cleanup.
   - Auto-trim, center-align, and quantize/downscale cleanly to target pixel grid (`16×16`, `32×32`, `48×48`, `64×64`).
   - Pack animation frames into horizontal sprite sheets (`idle`, `walk`, `hit`).
3. **VFX In-Engine:** Keep hit-flash, glow, floating damage numbers, shockwave rings, and particle bursts procedural inside Godot 4 shaders/particles so they scale cleanly at any screen DPI.
4. **Licensing:** All final assets committed to `game/assets/` are **All Rights Reserved** (see `LICENSE-ASSETS`).
