# Deadline Dread — Game Design Document (GDD)

**Version:** 0.2.0 (Godot 4 Core Vertical Slice)
**Genre:** 2D Top-Down Survivors-Like Action Roguelite
**Platforms:** Windows, Linux, Android (Portrait & Landscape), Web (HTML5)
**Visual Style:** 32×32 Neon Pixel Art (see [ART_STYLE.md](ART_STYLE.md))

---

## 1. High Concept

Play as an overworked software developer trapped inside a living codebase as a critical launch deadline looms. Auto-firing developer tools fend off escalating waves of **Bugs**, **Scope Creep Blobs**, **Buffer Overflows**, **Feature Requests**, and **Production Outages** across glowing technical arenas.

---

## 2. Core Gameplay Loop

1. **Move & Dodge** across a large scrolling arena (WASD/Arrows, Gamepad, or Android floating touch joystick).
2. **Auto-Attack** with up to 4 active weapons (expandable via future relics/classes), each with distinct targeting and geometry.
3. **Collect XP Gems** dropped by defeated enemies (pulled smoothly into the player within pickup magnet radius).
4. **Level Up & Draft** from 3 weighted upgrade cards (unlock new weapons, upgrade active weapons, or boost passive stats).
5. **Survive the Escalation** through timed wave events, elite squads, mini-bosses, and the final 10-minute climax boss.
6. **Spend Meta-Currency** (*Story Points* / *Coffee Beans*) between runs on permanent upgrades and developer class unlocks.

---

## 3. Weapons Roster

### Phase 1 Core Weapons (Ported & Fixed from v3)
| ID | Name | Role | Mechanics |
| :--- | :--- | :--- | :--- |
| `homing` | **Stack Tracer** (`TRC`) | Precision single-target | Fires auto-steering trace bolts toward nearest targets with true turn-rate homing and target re-acquisition. Max 8 bolts. |
| `orbiting` | **CSS Flexbox Shield** | Defensive melee ring | Glowing layout orbs orbit the player, damaging enemies on contact with per-enemy hit cooldowns. Max 6 orbs. |
| `pulse` | **Automated Linter** | Radial AoE burst | Periodically expands a neon magenta lint ring around the player, damaging and knocking back enemies caught inside. |
| `codespray` | **Code Spray** | Close-range shotgun | Fires a spread cone of high-velocity syntax pellets when an enemy enters range; supports *Double Barrel* upgrade. |

### Phase 3 Planned Additions & Evolutions
- **Git Revert** (Boomerang piercing projectile returning to player)
- **Firewall** (Damaging neon trail left behind player movement)
- **Garbage Collector** (Autonomous sweeping drone)
- **Weapon Evolutions:** Pairing a maxed weapon with its matching passive unlocks an evolved ultimate tier.
- **Random Arena Powerups:** Periodic on-map drops including *Espresso Shot* (heal + brief speed burst), *`git pull` Magnet* (vacuums all XP gems), and *`rm -rf` Purge* (screen-clear shockwave).

---

## 4. Enemy Roster

### Phase 1 Core Enemies (Ported & Fixed from v3)
| ID | Name | Code Tag | Behavior |
| :--- | :--- | :--- | :--- |
| `standard` | **Bug** | `BUG` | Baseline pursuer; spawns in larger squads as player level rises. |
| `mutated` | **Mutated Bug** | `MUT` | Neon-green elite Bug with boosted HP, speed, size, damage, and 2× XP. |
| `creep` | **Creep** | `CRP` | Fast, fragile swarmers with erratic jitter movement. |
| `tank` | **Tech Debt Tank** | `TANK` | Slow, high-HP bruiser (capped at 10 active, guaranteed periodic spawn) that triggers a shockwave burst on death. |
| `scope_creep_blob` | **Scope Creep Blob** | `SCP-L/M/S` | Splits into 2 smaller, faster blobs on death **or** if left alive past its pause-safe split timer (`large` → `medium` → `small`). |
| `buffer_overflow` | **Buffer Overflow** | `BUF` / `FRG` | Knockback-immune runner that bursts out fast `BufferOverflowFragment` swarms at 75%, 50%, and 25% HP thresholds. |

### Phase 3 Planned Additions
- **Feature Request (`REQ`)**: Carries a "High Priority" aura buffing nearby enemies' movement speed until destroyed.
- **Mini-Boss (5:00) — Legacy Monolith**: Telegraphed slam rings + Bug spawns; drops an upgrade chest.
- **Final Boss (10:00) — Friday 5PM Prod Deploy**: Multi-phase bullet/hazard patterns for a memorable run climax.

---

## 5. Arenas (Stages)

1. **Blueprint Grid** — Deep slate blueprint lines with subtle schematic landmarks.
2. **Code Matrix** — Dark IDE floor with drifting muted syntax highlights.
3. **PCB Circuit** — Printed circuit traces and glowing solder pads.

### Planned Arena & Player Expansion
- **Phase 3 (`v0.4.0` — Procedural Arena Obstacles & Destructible Crates, `#50`):** Sparse, minimum-spaced biome cover (Server Racks, Blueprint Pillars, Capacitor Towers) and destructible Data Crates dropping XP bursts or Random Arena Powerups, with a guaranteed clear spawn zone around the player.
- **Phase 4 (`v0.5.0` — Player Model & Avatar Customization, `#51`):** Selectable 32×32 cyber-developer avatars/palettes (hoodie + visor styles) integrated with Starter Dev Classes and milestone unlocks.

---

## 6. Cross-Platform UX Requirements

- **Fixed Timestep (`_physics_process`):** Identical game speed on 60 Hz, 120 Hz, and 144 Hz screens.
- **Pause-Safe Simulation:** All weapon cooldowns, wave timers, and `ScopeCreepBlob` split timers respect `SceneTree.paused`.
- **Both Portrait & Landscape (Android):** Viewport uses `canvas_items` + `expand` stretch mode; camera zoom dynamically normalizes visible playable world area regardless of aspect ratio, and HUD/virtual joystick anchors adapt cleanly to notches and orientation flips.
