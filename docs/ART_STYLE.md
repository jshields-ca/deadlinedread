# Deadline Dread — Hi-Bit Neon Pixel Art & Atmosphere Style Bible

This document locks the visual, lighting, and thematic rules for all sprites, tilesets, shaders, and UI elements in **Deadline Dread** so assets generated and processed through Antigravity maintain a cohesive **"Hi-Bit / HD-2D" 90s Web Wizard vs. Historical Bugs** aesthetic at 60 FPS across Desktop, Android, and Web (`gl_compatibility`).

---

## Art Direction v2 — Hi-Bit Scene (v0.5.0)

Starting in **`v0.5.0 - Hi-Bit Art Overhaul`**, Deadline Dread moves from flat resized sprites to a true **Hi-Bit Scene** (crisp uniform pixel characters + smooth HD lighting, normal-mapped rim highlights, high-frame animations, and layered era environments):

1. **Native Texel Density & No Live Scaling:**
   - Every world sprite is drawn at its native integer art scale (`art_scale`: `1.0` for `24–48px` sprites, `2.0` for chunky 8-bit `16px` sprites), never resized to arbitrary collision radii.
   - Never apply live `stretch_x`/`stretch_y` squash scaling or free sprite rotation in `_draw()`. Bake locomotion bob, squash, lean, and secondary sway directly into animation frames, keeping only horizontal `±1` flips.
2. **Sharp-Pixel Shader (`pixel_sprite.gdshader`) + Linear Filtering:**
   - Every world `CanvasItem` using `pixel_sprite.gdshader` **must** set `texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR` so screen-space derivative (`fwidth`) sub-pixel sharpening produces crisp, uniform texels at any zoom or window stretch.
   - Assets without a normal map **must** use `SpriteCache.get_pixel_material(false)` (`use_normal_map = false`) so missing normal textures never darken sprites.
   - Tiled floors using `pixel_sprite.gdshader` must also enable `texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED`.
3. **Normal-Map Convention (`_n.png`):**
   - Every lit sprite sheet, prop, boss, or biome tile gets a sibling `<name>_n.png` with identical pixel dimensions and frame layout, loaded automatically into a `CanvasTexture` via `SpriteCache.get_lit_tex(path)`.
   - Normals follow **OpenGL orientation (green = up)**, encoded as `(n * 0.5 + 0.5) * 255` with matching sprite alpha, generated with beveled silhouette relief + subtle luminance detail and dark ambient-occlusion pixels under brims, beards, and cloth folds.
4. **Multi-Row Sprite Sheet Convention:**
   - Multi-state characters use a uniform **8-column grid** where each row is one animation state (`row 0`: idle, `row 1`: walk, `row 2`: cast/action, `row 3`: hit, `row 4`: death) and unused trailing cells remain transparent.
5. **Animation Frame Spec (~10–12 FPS drawn, 60 FPS engine motion & lighting on top):**

| Entity | Idle | Move | Action / Telegraph | Hit | Death |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Web Wizard v3** (`48×48`) | 6 (incl. blink) | 8 (sandal gait + sway) | 4 (staff cast) | 2 (recoil/squint) | 6 |
| **Regular Enemies** | — | 6–8 | 3 (attack telegraph) | 1 tint flash | 4–6 (era-specific) |
| **Bosses** (`64×64`) | 6 | 8 | 6 per attack | 2 | 10+ |
| **Powerups v2** (`32×32`) | 6–8 loop + glint sweep | — | 3 (spawn drop pop) | — | pickup burst |

6. **Era Fidelity Contrast Rules (Resolution as Storytelling):**
   - **1980s — 8-Bit (`16×16` drawn at `2×`, 4-color phosphor/CGA palette):** e.g., `?SYNTAX ERROR`, Morris Worm ('88). Subtle normal relief (`strength ~1.2`).
   - **1990s — 16-Bit VGA (`24×24`–`32×32` drawn at `1×`, ordered Bayer dithering):** e.g., Pop-Up Ad, Nested `<TABLE>` Golem, Melissa Macro ('99).
   - **2000s — 32-Bit Glossy Web 2.0 (`32×32`–`48×48` drawn at `1×`, specular highlights):** e.g., Scope Creepers (L/M/S), Feature Request.
   - **Cohesion Lock:** All eras share **one `#0b0e14` 1px outer outline**, **one top-left key light direction**, and **one master Dark-IDE palette** so mixed eras read as deliberate time-period storytelling rather than mismatched art.
7. **Layered Biome Floor Recipe:**
   - Dark, low-contrast seamless `256×256` normal-mapped base tile (`tile_<biome>.png` + `_n.png`) so combat entities pop clearly.
   - Scattered non-repeating `32×32` floor decals (`decals_<biome>.png`, rendered on an un-normal-mapped child overlay).
   - Animated ambient accents (`fx_twinkle_sheet.png`, blinking LEDs, parallax starlight motes) and soft ambient occlusion beneath props.
8. **Powerups v2 Spec:**
   - Native `32×32` 6–8 frame idle animations (e.g., Y-axis spinning *Quick Save* floppy) with a diagonal white glint sweep on the final 2 frames, drop-in bounce on spawn (`0.35s`), vertical gradient light pillar (`10×46 px`, alpha `0.35 → 0.0`), and icon-matched pickup burst.

---

## 1. Resolution, Framing & Rendering Rules

- **Base Sprite Grid:**
  - **Web Wizard Hero v2 (`player_sheet.png`):** Native `48×48 px` horizontal 4-frame strip (`192×48`), rendered at `40×40 px` world scale on a pulled-back `0.84` Landscape / `0.86` Portrait camera (`+42%` visible battle space).
  - **Standard Enemies:** Native `32×32 px` multi-frame horizontal strips (`BUG`, `CRP`, `SCP-M`, `SCP-S`, `FRG`).
  - **Large Enemies (`Tank`, `Scope Creep Large`, `Buffer Overflow`):** `32×32 px` to `48×48 px` scaled silhouettes.
  - **Bosses (`Y2K Millennium Bug`, `ILOVEYOU.VBS`):** Native `64×64 px` pixels in a **4-frame** (`256×64`) horizontal strip.
  - **Projectiles / XP Gems / Fragments:** `16×16 px` – `24×24 px` crisp sprites.
  - **Seamless Biome Floor Tiles:** `256×256 px` non-repetitive tiles with subtle recessed depth shadows and micro-traces.
  - **Upgrade / 90s OS UI Icons:** `32×32 px` (`icon_*.png`), plus `96×96 px` `title_emblem.png` and `16×16 px` `ui_win98_*.png` 9-slice bezel frames.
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

- **Canonical Protagonist — Mid-90s Web Wizard v2 ("3 AM Merlin"):**
  - Crooked starry **Netscape Teal / Cobalt** (`#0c3b5e` → `#1b6ca8` → `#48f5ff`) pointed hat and long starry-and-crescent-moon robe trimmed in gold (`#fbbf24`), big exhausted wide eyes, sweeping white mustache and swaying silver beard, animated sandals peeking below the hem, and the glowing **Classic Mouse-Cursor Staff**.
  - *(Phase 5 / `v0.6.0` Issue `#51` expands this hero with unlockable 90s Web Wizard skins: GeoCities Warlock, Dial-Up Sage, CRT Sysop.)*
- **Dark-Mode Midnight/Neon Win98 & Netscape UI Chrome (`RetroUiTheme`):**
  - Menus and dialogs use authentic Midnight Win98 9-slice 3D bevels (`#141b29` / `#1e2a3f`), left-to-right horizontal gradient title bars (`#081d58 → #0e4a80 → #00a8b5`), `16×16` mini window icons, real `14×14` beveled square `[_]` `[□]` `[×]` caption buttons, etched grooved dividers, split recessed status bars, and iconic 1px inset dotted focus rectangles (`ui_win98_button_focus.png`).
  - The Title Screen uses a classic two-column Win95 **Internet Wizard** layout (`title_sidebar_wizard.png` vertical teal Web Wizard + Earth illustration panel, `File/Edit/View/Help` menu bar, Netscape `Location:` address bar, `< Back | Connect >`), **Setup Wizard** upgrade cards display refreshed `32×32` 90s OS icons, Game Over renders as a **Midnight BSOD (`FATAL EXCEPTION 0E`)**, and boss slam rings carry subtle Win95 error-popup headers.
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
