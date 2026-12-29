# Changelog

All notable changes to **Deadline Dread** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and starting with the Godot 4 rebuild (`0.1.0`), this project adheres strictly to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### 🎨 Hi-Bit Art Overhaul (`v0.5.0`)
- **Weapon & Drop Pickup SFX Overhaul (`generate_audio.py`, `AudioManager`, `PickupManager`, `WeaponVfx`, `WeaponSpecials`):** Replaced generic single-oscillator bleeps and the shared powerup chime with layered FM/bandpass/sub Hi-Bit SFX across all 7 weapons (including bespoke *Root Cause Laser*, *Garbage Collector* drone lock-on zap, and a dedicated Cmaj9 *Ultimate Evolution* fanfare), bespoke 90s-web SFX for all 7 arena powerups (*Quick Save* floppy latch, *Green Tea* porcelain clink/steam, *Espresso* hiss/turbo sweep, *Data Pull* hum/arpeggio, *Under Construction* metallic clang, `<MARQUEE>` cascade whoosh, and *System Purge* Enter-key nuke), and a tactile FM XP gem pluck.
- **Early-Game Tension & HP/Damage Rebalance (`Player`, `PickupManager`, `waves.json`, `GAME_GUIDE.md`):** Lowered Web Wizard starting HP (`100` → `75`), tightened hit i-frames (`0.45s` → `0.35s`), removed early Phase 1–3 enemy damage discounts (`0.85/0.95/1.05` → `1.00/1.08/1.12`), and tuned healing drops (*Quick Save* `+25 HP`, *Green Tea* `+4 HP/s`) so early waves feel dangerous while late-game stays fair.
- **Web Wizard v3 Cast Animation Hookup (`Player`, `WeaponSystem`):** Wired active spell casts (*Stack Tracer*, *Automated Linter*, *Code Spray*, *Git Revert*) to trigger the Web Wizard v3 `cast` animation row (`4` frames @ 12 FPS).
- **Multi-Layer 3D-Normal Powerups & Boss Chest (`generate_hibit_slice.py`, `generate_v05_powerups.py`, `SpriteCache`, `PickupManager`, `BossManager`, `ArtSampleShowcase`):** Upgraded all 7 arena powerups (`Quick Save`, `Green Tea`, `Espresso`, `Data Pull`, `Under Construction`, `<MARQUEE>`, `Purge`) and the Boss Patch Chest (`32×32 × 8`) to true part-aware 3D normals (`_n.png`), metallic/AO material masks (`_m.png`), and unshaded self-lit emissive glints/steam/arcs/beacons (`_e.png`).
- **Multi-Layer 3D-Normal Bosses (`generate_v05_bosses.py`, `BossManager`):** Upgraded **Y2K Millennium Bug** (beveled 3D mainframe chassis, inset clock bezel, metallic steel pistons & tread cleats, emissive `99`/`00` digits, furnace & beacons) and **`ILOVEYOU.VBS` Overlord** (3D faceted envelope V-flap, pitch-animated viral wings, domed glossy heart wax seal, emissive heart core, eyes & `.VBS` tendrils) to multi-layer `_n.png` + `_m.png` + `_e.png` sprites.
- **Multi-Layer 3D-Normal Era Enemies (`multilayer_utils.py`, `generate_hibit_slice.py`, `generate_v05_roster.py`, `Enemy`):** Upgraded all 10 Era Enemies (`?SYNTAX ERROR`, `Pop-Up Ad`, `Melissa Macro`, `Nested <TABLE> Golem`, `Morris Worm`, `Morris Segment`, `Scope Creepers L/M/S`, `Feature Request`) from silhouette-erosion bubble normals to part-aware 3D normal maps (`_n.png`), metallic/AO material masks (`_m.png`), and unshaded self-lit emissive layers (`_e.png`).
- **Multi-Layer 3D-Normal Web Wizard (`pixel_sprite.gdshader`, `generate_hibit_slice.py`, `Player`, `SpriteCache`):** Replaced silhouette-erosion "bubble" normals on Web Wizard v3 with true part-aware 3D anatomy normals (hat cone, upward-tilted brim, cylindrical beard, pleated cloak folds, wooden shaft), added 4-band Hi-Bit cel lighting + metallic gold specular & anatomical AO (`player_sheet_v3_m.png`), and separated magical glow onto a self-lit unshaded emissive layer (`player_sheet_v3_e.png`).
- **Powerups v2 Animated `32×32` Sheets (`generate_v05_powerups.py`, `SpriteCache`, `PickupManager`, `BossManager`):** Upgraded all 7 arena powerups + Boss Patch Chest to native `32×32` × 8-frame animated sheets with diagonal glint sweeps, drop-in spawn bounces, vertical gradient light pillars, and dark/light contrast fixes (including replacing the green Purge icon with a crimson/chrome `rm -rf` nuke canister and adding a royal-blue scrolling `<MARQUEE>` ticker).
- **Hi-Bit Boss Overhaul & Normal-Mapped Lighting (`generate_v05_bosses.py`, `BossManager`):** Upgraded **Y2K Millennium Bug** (`99`/`00` emerald-phosphor LED clock, lifted steel treads, pulsing furnace core) and **`ILOVEYOU.VBS` Overlord** (luminous crimson-plum beveled envelope replacing the hollow black torso, pulsing ruby heart core, fluttering viral wings) to native `64×64` × 8-frame sheets with OpenGL normal maps and sharp-pixel rendering.
- **Full Era Enemy Roster (`generate_v05_roster.py`, `SpriteCache`, `enemies.json`):** Upgraded all remaining 8 enemy archetypes to native integer `art_scale`, 8-frame animations, OpenGL normal maps, and verified dark/light floor contrast across 3 internet eras: **1980s 8-bit** (*Morris Worm '88* & *Morris Segment* at `2×`), **1990s 16-bit VGA** (*Melissa Macro '99* Word-doc critter & *Nested `<TABLE>` Golem*), and **2000s 32-bit Glossy Web 2.0** (*Scope Creepers L/M/S* & *Feature Request* starburst badge drone).
- **Art Direction v2 Vertical Slice (`pixel_sprite.gdshader`, `generate_hibit_slice.py`, `art_sample.tscn`):** Added sharp-pixel sampling with OpenGL normal-mapped dynamic sprite lighting, 6-light pooled `PointLight2D` support in `LightingLayer`, Web Wizard v3 multi-row `48×48` animation sheet (`idle`/`walk`/`cast`/`hit`), era-contrasted `?SYNTAX ERROR` (8-bit `16×16` at `2×`) & Pop-Up Ad (16-bit `24×24` at `1×`) enemies, animated `32×32` spinning *Quick Save* floppy with light pillar & drop-in bounce, the layered **GeoCities Starfield** map theme (`--biome=geocities`), and a side-by-side before/after showcase scene (`res://scenes/dev/art_sample.tscn`).

---

## [0.4.0] - 2026-12-09

### ✨ Hi-Bit Engine Lighting, Netscape Web Wizard & 90s/2000s Web-History Lore
- **Mid-90s Netscape Web Wizard Hero (`player_sheet.png`):** Replaced the placeholder developer avatar with a native `32×32` 4-frame starry Netscape Teal wizard wielding a luminous Classic Mouse-Cursor Staff, CRT-green spectacles, and golden comet trim (`4-step hue-shifted shading`, dynamic walk squash-and-stretch).
- **2D Engine Lighting, Glow & Atmosphere Stack (`gl_compatibility`-Safe):** Added cool `WorldTint` (`CanvasModulate` `#c2cfeb`), Hero `PointLight2D` cursor-staff lantern (shifting warm gold during *Espresso Shot*), batched additive `LightingLayer` neon blooms + drifting dial-up starlight motes, unshaded crisp `VfxManager` & `WeaponSystem` spells, and `atmosphere.gdshader` (screen-edge vignette, boss alert pulse, impact flashes, and Pause-menu **Retro CRT Glow** toggle).
- **Web Wizard Glow Clarity & CRT Bloom Balance (`main.tscn`, `player.gd`, `lighting_layer.gd`, `atmosphere.gdshader`):** Moved `LightingLayer` beneath arena entities so additive floor halos illuminate tiles instead of washing out sprites, set `Player` to `LIGHT_MODE_UNSHADED` with a softer Cursor-Staff-offset `WizardLight`, toned down the Wizard's floor halo alpha, and raised the CRT phosphor bloom luminance cutoff so pixel details stay razor-sharp.
- **Soft Elliptical & Cast Silhouette Shadows (`shadow_ellipse.png`):** Replaced flat circle shadows with soft feathered elliptical ground shadows + projected oblique silhouette shadows on the Netscape Web Wizard & Bosses, dynamic locomotion lean/bob scaling on enemies/pickups, and blinking neon LEDs on solid biome props.
- **Animated Firewall Firelight & 4-Frame Enemy Sprites (`fx_firewall_sheet.png`, `drone_gc_sheet.png`):** Upgraded *Firewall Trail* to a 4-frame licking flame sheet at 10 FPS with rising ember sparks and flickering double-layer additive firelight, animated the *Garbage Collector* drone (`2` frames), added velocity streaks/tethers on projectiles & orbs, and expanded `BUG`, `CRP`, `TANK`, `SCP-L`, and `REQ` sprites to 4-frame animations.
- **1995–2000s Web-History Timeline & 4-Frame Boss Upgrades (`waves.json`, `BossManager`):** Updated the 10-minute escalation from *1995: Dial-Up Kickoff* through **Y2K Millennium Bug (`5:00`, `64×64×4`)** and **`ILOVEYOU.VBS Overlord` (`10:00`, `64×64×4`)**.
- **Flow Music WAV Import Pipeline (`tools/audio/import_music.py`, `AudioManager`):** Added a flexible 16/24/32-bit/float WAV importer with silence trimming, equal-power seamless loop crossfading, peak normalization, optional Boss/Title track support, and `--overwrite-music` protection in `generate_audio.py`.
- **Custom 6-Track Pixel-EDM Soundtrack (`game/assets/audio/music/*.ogg`):** Imported all 6 Flow Music tracks as compact seamless Ogg Vorbis loops covering the **Title Screen** (`bgm_title.ogg`), all 3 arenas (`bgm_blueprint.ogg`, `bgm_code.ogg`, `bgm_circuit.ogg`), **5:00 Y2K Millennium Bug** (`bgm_boss_1.ogg`), and **10:00 `ILOVEYOU.VBS` Overlord** (`bgm_boss_2.ogg`).

### 📖 Voice, Theme & Player Guide Documentation
- **Canonical Voice Bible (`docs/VOICE_AND_THEME.md`) & Player Guide (`docs/GAME_GUIDE.md`):** Locked in the accessible *"Late-90s Web Wizard Defending the Early Internet"* tone/glossary (`Resume Session`, `Online`, `Sector`, `Wizard Level`, `Bugs Cleared`, `Loadout`), documented all weapons, Evolution recipes, powerups, and threats, and updated wave phase titles in `waves.json` to relatable internet-era milestones.

### 🎥 Camera Framing & Full Balance / Escalation Sweep
- **Authentic Midnight/Neon Win98 & Netscape UI Pass (`RetroUiTheme`, `title_sidebar_wizard.png`):** Upgraded all modals with horizontal Win98 gradient title bars, `16×16` window icons, real `14×14` raised beveled `[_][□][×]` caption buttons, 1px dotted Win95/98 button focus rectangles, etched horizontal dividers, multi-cell sunken status bars, and a classic two-column Win95 **Internet Wizard** Title screen (`File/Edit/View/Help` strip, Netscape `< > R` + `Location:` bar, vertical teal Web Wizard & Earth sidebar, and `< Back | Connect >`).
- **Web Wizard v2 (`48×48 × 4` `player_sheet.png`) & `title_emblem.png`:** Upgraded the hero into a detailed "3 AM Merlin" Web Wizard in crooked starry cobalt-teal robes, sweeping white beard, wide exhausted eyes, sandals, and a glowing Mouse-Cursor Staff, paired with a new `96×96` Win95 *Internet Wizard* + pixel Earth title badge.
- **Dark-Mode Midnight/Neon Win98 UI Chrome & 90s OS Icons (`RetroUiTheme`):** Restyled all modals, buttons, and progress trays with crisp `16×16` 9-slice Midnight Win98 bevel frames, Netscape `Location:` address bar & `001995` hit counter, **Setup Wizard** level-up cards featuring refreshed `32×32` 90s OS icons (Recycle Bin, Floppy Disk, CRT Monitor, Dial-Up Modem, Web Globe, Hourglass, Security Shield), **Midnight BSOD (`FATAL EXCEPTION 0E`)** Game Over screen, and subtle Win95 error-popup headers on boss slams.
- **Expanded Arena, Multi-Shape Obstacles & Slide-Around Steering (`ArenaProps`, `EnemyManager`):** Expanded the arena from `1920×1920` → **`3072×3072`** (`1536` half-size), added 3 distinct solid prop silhouettes per sector (vertical towers, wide *Under Construction* hazard barricades / dual-CRT consoles with dual-circle capsule collision, and compact circular router hubs), and added tangential obstacle avoidance so enemies smoothly stream around cover instead of sticking.
- **Rebalanced Powerups & 90s Web Drops (`PickupManager`, `Player`, `WeaponSystem`):** Reduced overall pickup frequency by ~30% and made *Data Pull Magnet* rarer (`14%`), while adding **Quick Save** (instant `+35 HP`), **Green Tea** (`+5 HP/s` for `8s`), **Under Construction** (`6s` flashing hazard-tape invulnerability & knockback barrier), and **`<MARQUEE>` Sweep** (readable `3.6s` scrolling blinking 90s slogan banner with animated neon caution dashes), and refined *Espresso Shot* into a `+35%` speed & `+25%` fire-rate tempo buff.
- **Upgraded Retro CRT Glow (`atmosphere.gdshader`, `LightingLayer`):** Toggling **Retro CRT Glow** now applies real `hint_screen_texture` barrel-distortion CRT glass curvature, corner-weighted RGB phosphor fringe, 4-tap neon phosphor bloom, curved scanlines, rounded tube bezel with cyan glass reflection lip, and a `+28%` additive bloom boost while keeping HUD & Win98 windows razor-sharp.
- **Wider Camera View (`main.gd`):** Pulled camera zoom out (`0.84` Landscape / `0.86` Portrait) to open ~42% more visible battle space while keeping HUD/modals sharp at native UI scale.
- **Wave HP, Damage & XP Scaling (`waves.json`, `WaveDirector`, `EnemyManager`):** Added progressive enemy HP (`1.0× → 3.8×`), contact damage (`0.85× → 1.4×`), and XP (`1.0× → 2.0×`) escalation across all 1995–2000s waves plus continuous Endless Overtime scaling.
- **7-Weapon, Boss & Upgrade Rebalance (`weapons.json`, `upgrades.json`, `UpgradeManager`, `BossManager`, `Player`):** Buffed early *Automated Linter* & *Code Spray* consistency, added a `350px` range cap & stack limits across repeatable/multiplying upgrades (`max_stacks`, max `6` Tracer bolts, max `5` Shield orbs + capped outer evo ring, `+6` Double Barrel), added **Try/Catch Armor** (`armor_regen`) defensive passive, tuned **Y2K Millennium Bug** (`2800 HP`) & **`ILOVEYOU.VBS`** (`7500 HP`), and smoothed mid/late XP leveling (`40 + 32·(Lv-1) + 4.5·(Lv-1)²`).
- **Stack Tracer Multi-Bolt Fan-Out Fix (`weapons.json`, `WeaponSystem`):** Widened multi-shot launch spread (`34°`, capped at `150°` arc), added an `8px` radial launch offset and brief `0.16s` homing arming delay so extra yellow Stack Tracer bolts arc visibly apart instead of snapping onto the exact same pixel on frame 1.

### 🌊 Wave Director, Arena Obstacles, Powerups & Feature Request (`REQ`)
- **Scripted 10-Minute Wave Director (`game/data/waves.json`, `WaveDirector`):** Drives escalating waves from *Sprint Kickoff* (`0:00`) through *Friday 5PM Prod Deploy* (`10:00`) with centered HUD Wave Banners, alert SFX, and scripted burst formations (*Creep Ring*, *REQ Squad*, *Scope Encirclement*, *Overflow Rush*).
- **Procedural Arena Obstacles & Destructible Data Crates (`ArenaProps`, `prop_crate_sheet.png`):** Generates sparse biome-specific solid props (*Blueprint Pillars*, *Code Server Racks*, *PCB Capacitors*) with smooth circle slide collision plus native `32×32` 3-stage cracked *Data Crates* featuring hit shake/squash, enemy-first weapon fallback targeting when no bugs are nearby, bouncing debris shards on shatter, and pulsing loot glow.
- **Random Arena Powerups (`PickupManager`):** Added bobbing neon *Espresso Shot* (+18 HP & +35% speed for 6.5s), *`git pull` Magnet* (vacuums all arena XP gems), and *`rm -rf` Purge* (screen-wide shockwave clearing visible bugs).
- **New Enemy — Feature Request (`REQ`):** High-priority neon magenta/gold drone that projects a pulsing speed aura (`+38%` movement speed) onto nearby bugs.

### ⚔️ 3 New Weapons, 7 Ultimate Evolutions & Boss Encounters
- **3 New Weapons (`WeaponSystem` + `WeaponSpecials`, max active weapons increased to 5):**
  - **Git Revert (`GRV`):** Piercing returning cyan boomerang slicing through enemies both ways.
  - **Firewall Trail (`FWL`):** Drops burning neon hazard tiles along your movement path.
  - **Garbage Collector (`GCD`):** Tethered emerald swooper drone orbiting the Web Wizard, darting out to strike nearby on-screen bugs with a brief return loop rather than chasing off-screen enemies.
- **7 Ultimate Evolutions (`[EVO!]`, `WeaponVfx`):** Reaching Level 4+ on any weapon while holding its paired passive triggers a dramatic golden screen flash, triple concentric shockwave burst, radial knockback wave, layered fanfare SFX, and `* EVOLVED *` banner — transforming each weapon visually and mechanically: *Root Cause Laser* (curved blazing golden plasma rail-spears with 4-pierce impact rings), *CSS Grid Fortress* (dual cyan/gold hard-light orbital rail rings + diamond barrier crystals), *Strict Mode CI* (triple-ring supernova pulse with 12 spinning radial scan beams), *Prod Hotfix Cannon* (piercing magenta-cyan plasma chevrons with comet ribbons), *Force Push --hard* (colossal solar saw-discs with fiery ribbons & ember trails), *Zero-Trust Mesh* (blazing interconnected crimson-gold laser tripwire links between fire tiles), and *Auto-Scaler Swarm* (overclocked emerald-gold interceptors with afterburner ribbons & rotating lock-on rings).
- **2 Boss Encounters (`BossManager`) & Victory Flow:**
  - **5:00 Mini-Boss — *Legacy Monolith*:** Telegraphed AoE slam circles + bug summons; drops a glowing **Boss Upgrade Chest** (+35 HP & free bonus Level-Up).
  - **10:00 Final Boss — *Friday 5PM Prod Deploy*:** Two-phase Overlord firing radial Error-500 bullet volleys, Outage hazard zones, and panic dashes; defeating it opens the **DEPLOY SURVIVED!** Victory modal with **Continue Endless Overtime** or **New Run**.

---

## [0.3.2] - 2026-12-03

### 🔊 True Zero-Hitch Seamless Music Looping
- **Fixed Godot WAV Import Compression Hitch:** Switched biome music `.wav.import` configs from QOA (`compress/mode=2`) to native sample-accurate uncompressed looping (`edit/loop_mode=1`, `edit/loop_end=-1`, `compress/mode=0`) and removed manual runtime `loop_end` overrides in `AudioManager`.
- **Fluid 16-Bar Groove Continuity:** Smoothed A/B-section melody and drum phrasing across all 3 biome tracks so bar 16 flows organically into bar 1 without an audible restart dip.

### 🎨 Unified Scope Creepers & Custom Developer Fonts
- **Scope Creepers Color-Family Cohesion:** Unified all 3 tiers (`SCP-L` → `SCP-M` → `SCP-S`) into one distinct **Electric Indigo → Periwinkle → Neon Lavender** (`#5b4be0` → `#7c6eff` → `#b5a8ff`) glitch-shard family, redesigning each tier as an unmistakable single fracturing entity.
- **Custom Terminal & Pixel Typography (SIL OFL 1.1):** Bundled **Pixelify Sans Bold** (arcade pixel headers) + **JetBrains Mono Bold/Regular** (crisp tabular-numeral IDE HUD, buttons, descriptions, and floating damage numbers) under `game/assets/fonts/`.

### 📋 Roadmap Updates
- Scoped **Procedural Arena Obstacles & Destructible Data Crates** into Phase 3 (`v0.4.0`, `#50`) and **Player Model & Avatar Customization** into Phase 4 (`v0.5.0`, `#51`).

---

## [0.3.1] - 2026-12-03

### 🔊 Seamless Per-Biome Soundtracks
- **Zero-Hitch Looping Audio:** Replaced edge-faded 8-bar looping with mathematically seamless 16-bar (~30s) circular wrap-around mixing and wrapped filter warm-up so playback loops cleanly with zero audible hitch.
- **3 Zone-Specific Music Tracks (`AudioManager` + `ArenaGrid`):**
  - **Blueprint (`bgm_blueprint.wav`):** 122 BPM D-minor architectural arp-electro.
  - **Code Matrix (`bgm_code.wav`):** 128 BPM A-minor dark cyber-chiptune.
  - **PCB Circuit (`bgm_circuit.wav`):** 132 BPM E-minor industrial acid-synth.

### 🎨 Hostile Glitch-Code Sprite Redesign
- **Scope Creep → Corrupted Code-Cluster Hydra:** Replaced the smiling slime blobs with jagged glowing glitch-code clusters tethered by neon static (`3-node Large → 2-node Medium → erratic lone spark-packet Small`) with hostile angular eyes.
- **Sharper Cyber Bugs:** Refined *Standard Bug* and *Mutated Bug* sprites to remove cute mouth-like spots in favor of corrupted glowing cores and fierce angled eyes.

---

## [0.3.0] - 2026-12-03

### 🎨 32×32 Neon Pixel Art, Biomes & Combat Juice (Phase 2)
- **Antigravity Asset Pipeline (`tools/assets/`):** Added reusable `process_sprites.py` (chroma-key, trim/center, sprite-strip packer, app-icon scaler) and `generate_pixel_assets.py`.
- **Animated 32×32/48×48 Neon Pixel Art Sprites:** Replaced all geometric placeholders with cohesive 2-frame animated pixel sprites for the cyber developer avatar, all 6 enemy archetypes (including blinking-siren stomping Tech Debt Tank), projectiles, Flexbox Shield orbs, and faceted XP gems (CC BY-SA 4.0).
- **3 Seamless 256×256 Dev Arena Biomes:** Added randomized *Blueprint*, *Code Matrix*, and *PCB Circuit* floor tilesets with larger non-repetitive patterns and neon arena borders.
- **UI Art, Crisp Typography & Dev Theming:** Added Neon Pixel Art app icon & Title Screen emblem, crisp 32×32 upgrade icons, MSDF linear UI font rendering (keeping nearest-neighbor strictly on game pixel art), numeric XP display inside the XP bar, and stronger software-dev terminology (*Memory Allocation*, *Read The Docs*, *Global Scope*, *Prod Uptime*, *Tech Stack*).
- **Combat Juice & Accessibility Toggles:** Added floating neon damage numbers, subtle `Camera2D` screen shake, and Pause-menu toggles for both (enabled by default).

### 🔊 Procedural Retro Audio & Settings
- **Python Audio Synthesizer (`tools/audio/generate_audio.py`):** Synthesized 14 retro SFX and a punchy looping 124 BPM dark-synthwave soundtrack (`bgm_deadline.wav`).
- **Audio Manager (`AudioManager`):** Added 12-channel rate-limited SFX pooling, pitch-escalating XP combo chimes, Pause/Level-Up music ducking, and Pause-menu SFX/Music volume sliders + Mute toggle.

### 🐛 Bug Fixes & Balance (Review Gate 2)
- **Fixed Left-Facing Sprite/Shadow Desync:** Replaced negative-width `Rect2` flips in `Player` and `Enemy` with centered `draw_set_transform(Vector2.ZERO, 0.0, Vector2(-1, 1))` so sprites, ground shadows, and weapon targeting stay perfectly aligned in all directions.
- **Rebalanced XP Leveling Curve:** Switched to a smooth quadratic + linear XP progression curve (`40 + 35*(L-1) + 8*(L-1)²` with 10 base XP/bug) for fast early upgrades and comfortable uninterrupted mid-game combat pacing.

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
