# Deadline Dread — Hi-Bit Neon Pixel Art & Atmosphere Style Bible

This document locks the visual, lighting, and thematic rules for all sprites, tilesets, shaders, and UI elements in **Deadline Dread** so assets generated and processed through Antigravity maintain a cohesive **"Hi-Bit / HD-2D" 90s Web Wizard vs. Historical Bugs** aesthetic at 60 FPS across Desktop, Android, and Web (`gl_compatibility`).

---

## 1. Resolution, Framing & Rendering Rules

- **Base Sprite Grid:**
  - **Hero & Standard Entities:** Native `32×32 px` pixels (`player_sheet.png` rendered in a 4-frame `128×32` horizontal strip).
  - **Large Enemies (`Tank`, `Scope Creep Large`, `Buffer Overflow`):** `32×32 px` to `48×48 px` scaled silhouettes.
  - **Bosses (`Y2K Millennium Bug`, `ILOVEYOU.VBS`):** Native `64×64 px` pixels in a **4-frame** (`256×64`) horizontal strip.
  - **Projectiles / XP Gems / Fragments:** `16×16 px` – `24×24 px` crisp sprites.
  - **Seamless Biome Floor Tiles:** `256×256 px` non-repetitive tiles with subtle recessed depth shadows and micro-traces.
  - **Upgrade / Weapon UI Icons:** `32×32 px`.
- **Filtering:** Strictly **Nearest-Neighbor** (`texture_filter = 1` on world `Node2D` root, **Linear** `texture_filter = 2` on MSDF UI overlays). Never blur pixel art textures.
- **Hi-Bit Shading & Outline Rule:**
  - Every sprite uses **1px `#0b0e14` dark silhouette outlines** for clear figure-ground separation.
  - Apply **4-step hue-shifted shading** on native `32×32` / `64×64` art: cool midnight shadow → saturated base midtone → warm/cyan lit highlight → 1px specular rim glint from top-left lighting.
  - Pair multi-frame sprite sheets with subtle engine-driven locomotion squash-and-stretch and white hit-pop flashes (`1.12×` scale bump).

---

## 2. 2D Lighting, Glow & Atmosphere Stack (`gl_compatibility`-Safe)

To achieve "modern HD old-school" visual depth without expensive 3D passes:
1. **`WorldTint` (`CanvasModulate`):** Subtle cool midnight ambient tint (`#d6e0f5`) dims unlit floor tiles slightly so emissive threats, runes, and spells pop.
2. **Wizard Staff `PointLight2D` (`WizardLight`):** Smooth `128×128` radial glow texture attached to the Web Wizard's Cursor-Staff, casting a cyan arcane lantern pool (shifting warm gold during *Espresso Shot*) across nearby floor tiles and sprites.
3. **Additive `LightingLayer` (`BLEND_MODE_ADD`, `LIGHT_MODE_UNSHADED`):** Batches soft radial light blooms behind projectiles, boomerangs, Firewall flame tiles, Garbage Collector drones, Feature Request (`REQ`) speed halos, powerups, and boss cores alongside ~42 gently drifting digital starlight / dial-up dust motes.
4. **Post-FX `atmosphere.gdshader` (`CanvasLayer` backdrop beneath HUD):** Adds a subtle dark radial screen vignette, toggleable ultra-light CRT micro-scanlines (*Retro CRT Glow* setting in Pause menu), pulsing crimson boss edge alerts, and crisp screen impact flashes while keeping all HUD & modal fonts 100% razor-sharp.

---

## 3. Hero Identity & 1995–2000s Web-History Theme

- **Canonical Protagonist — Mid-90s Netscape Web Wizard:**
  - Tall pointed starry **Netscape Teal** (`#006d77` → `#00a8b5` → `#48f5ff`) hat with golden comet band (`#fbbf24`) and twinkling pixel stars across the 4-frame walk cycle.
  - Midnight-navy flowing wizard cloak with gold trim, glowing CRT-green spectacles (`#39ff14`), and a **Classic Mouse-Cursor Staff** topped with a luminous pixel arrow.
  - *(Phase 4 Issue `#51` expands this hero with unlockable 90s Web Wizard skins: GeoCities Warlock, Dial-Up Sage, CRT Sysop.)*
- **Web-History Timeline & Bosses:**
  - `0:00–4:59`: `1995: DIAL-UP KICKOFF` → `1997: <BLINK> & POP-UP SWARM!` → `1998: TABLE-LAYOUT TECH DEBT` → `1999: DEC 31 - PRE-Y2K CRUNCH`.
  - `5:00` Mini-Boss: **Y2K Millennium Bug** (`64×64×4`) — Retro steel/beige mainframe clock-golem flashing `99` / `00` with telegraphed `YEAR-ZERO` slams.
  - `7:00`: `2001: IE6 QUIRKS & CODE RED`.
  - `10:00` Final Boss: **`ILOVEYOU.VBS` Overlord** (`64×64×4`) — Viral neon-crimson & magenta winged love-letter overlord firing radial attachment volleys and outage hazard zones.
  - *(Future Roadmap Stages/Bosses — Phase 4/5: IE6 Quirks Sovereign, Code Red, Slashdot Effect, Heartbleed, Friday 5PM Prod Deploy.)*

---

## 4. Dark-IDE Neon Palette

| Role | Hex | Usage |
| :--- | :--- | :--- |
| **Abyss Base** | `#12161c` | Arena background void |
| **IDE Slate** | `#181c20` | Floor tiles base |
| **Netscape Teal** | `#00a8b5` / `#48f5ff` | Web Wizard starry hat & arcane accents |
| **Comet Gold** | `#fbbf24` / `#ffe600` | Wizard trim, Tracer bolts, Patch Chest |
| **Terminal Green** | `#4caf50` / `#39ff14` | UI chrome, Mutated Bugs, GC Drone |
| **XP Teal** | `#76c7c0` | XP gems & XP progress bar |
| **Bug Crimson** | `#ff4d4d` / `#ff1e42` | Standard Bugs, danger flashes, `ILOVEYOU.VBS` |
| **Creep Amber** | `#ffa500` / `#f97316` | Creep swarmers, Y2K furnace slams |
| **Tank Violet** | `#9b4dff` | Tech Debt Tanks & shockwaves |
| **Scope Creepers (L/M/S)** | `#5b4be0` / `#7c6eff` / `#b5a8ff` | Unified Indigo → Periwinkle → Lavender glitch-shards |
| **REQ Magenta** | `#ff2e97` | Feature Request (`REQ`) speed-aura drones |
| **Linter Magenta** | `#ff33cc` | Automated Linter AoE rings |
| **Spray Sky / Revert Aqua** | `#00bfff` / `#00f5d4` | Code Spray pellets, Git Revert boomerangs |

---

## 5. Licensing

All final artwork, shaders, and audio committed under `game/assets/` are **All Rights Reserved** (see `LICENSE-ASSETS`).
