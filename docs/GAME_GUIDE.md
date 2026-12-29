# Deadline Dread — Player & Mechanics Guide

> Living player handbook for **Deadline Dread** (updated continuously toward `1.0`).

---

## 1. Objective & Controls

You play as a **Mid-90s Web Wizard** (`75` starting HP) defending the early internet against escalating waves of glitches, pop-up swarms, memory leaks, and historical computer viruses. Your spells **auto-cast** around you — focus on positioning, dodging telegraphed boss attacks, smashing Data Crates, and building an unbeatable loadout.

- **Survive 10:00** and defeat the **`ILOVEYOU.VBS` Virus** to save the network — then choose **Continue Endless Overtime** or start a **New Run**.
- **Move:** `WASD` / `Arrow Keys` / `Gamepad Left Stick` / `Touch Drag` (virtual joystick on mobile).
- **Pause / Control Panel:** `Esc` / `Start` / Top-right `||` button.
- **Quick-Pick Upgrades:** Press `1`, `2`, or `3` on the Level-Up *Setup Wizard* screen.

---

## 2. Sectors, Obstacles & Data Crates

Each run drops you into one of three neon arenas (**Blueprint**, **Code Matrix**, or **PCB Circuit**):
- **Solid Obstacles:** Varied towers, wide *Under Construction* / terminal barricades, and compact router hubs break up sightlines and give you cover to kite hordes.
- **Destructible Data Crates:** Cracked amber-and-cyan loot boxes take 3 visual damage stages before shattering into XP gems or arena powerups. Weapons always prioritize nearby enemies first, then target crates when no enemy is within immediate range.

---

## 3. Arena Powerups & Drops

Powerups drop rarely from defeated enemies, cracked Data Crates, and periodic arena spawns:

| Pickup | Effect |
| :--- | :--- |
| **Quick Save** | Instant **`+25 HP`** rescue heal. |
| **Green Tea** | Soothing **`+4 HP/s` for `8s`** (`+32 HP` total) with a soft emerald aura. |
| **Espresso Shot** | **`+35%` Move Speed** and **`+25%` Fire Rate** for `6.5s`. |
| **Data Pull Magnet** | Vacuums every XP gem across the entire arena straight to you. |
| **Under Construction** | Flashing yellow-black hazard barrier for **`6s`** — immune to contact damage and knocks back/damages touching bugs. |
| **`<MARQUEE>` Sweep** | Launches a blazing horizontal scrolling neon banner across the screen, slicing and knocking back enemies in its lane. |
| **System Purge** | Screen-wide shockwave that clears visible enemies and heavily damages active bosses. |

---

## 4. Weapons & Loadout (Max 5 Active)

You start every run with **Stack Tracer** and can hold up to **5 active weapons** simultaneously:

| Weapon | Tag | Role | Base Lv1 Highlights |
| :--- | :---: | :--- | :--- |
| **Stack Tracer** | `TRC` | Homing single-target / fanning salvo | `10` dmg, `0.5s` cd, `350px` range, up to `6` curving bolts |
| **CSS Flexbox Shield** | `FLX` | Close-range rotating knockback ring | `15` dmg, `0.5s` hit cd, `52px` orbit, up to `5` orbs |
| **Automated Linter** | `LNT` | Radial AoE knockback pulse | `32` dmg, `86px` radius, `2.2s` cooldown |
| **Code Spray** | `SPY` | Close-range directional shotgun burst | `6×8` dmg cone, `175px` range, up to `12` pellets (`+6` w/ Double Barrel) |
| **Git Revert** | `GRV` | Piercing returning boomerang | `18` dmg out & back, `1.45s` cd, up to `4` boomerangs |
| **Firewall Trail** | `FWL` | Burning kiting hazard tiles | `11` dmg / `0.38s` tick, `22px` radius, `3.4s` duration |
| **Garbage Collector** | `GCD` | Tethered on-screen swooper drone | `10` dmg, `215px` leash, swoop-and-return cycle, up to `3` drones |

---

## 5. Ultimate Evolution Recipes (`[EVO!]`)

To unlock a weapon's **`[EVO!]` Ultimate Evolution**, level that weapon to **Lv 4+** AND hold at least **1 stack of its paired Passive Module**. Once both conditions are met, the golden `[EVO!]` card enters your Level-Up pool:

| Base Weapon (`Lv 4+`) | + Paired Passive | = Evolved Weapon (`[EVO!]`) | Signature Upgrade |
| :--- | :--- | :--- | :--- |
| **Stack Tracer** | **Refactor Ray** *(Global DMG)* | **Root Cause Laser** | Blazing golden plasma rail-spears, `4`-pierce, curved laser ribbons, impact rings |
| **CSS Flexbox Shield** | **Agile Sprint** *(Move SPD)* | **CSS Grid Fortress** | Dual cyan/gold hard-light orbital rail rings + diamond barrier crystals |
| **Automated Linter** | **Global Scope** *(Pickup Radius)* | **Strict Mode CI** | Massive triple-ring supernova pulse with 12 spinning radial scan beams |
| **Code Spray** | **Memory Allocation** *(Max HP)* | **Prod Hotfix Cannon** | Superheated magenta-cyan `3`-pierce plasma chevrons with comet ribbons |
| **Git Revert** | **Read The Docs** *(XP Gain)* | **Force Push --hard** | Colossal `40px` twin-blade solar saw-discs with fiery ribbons & ember trails |
| **Firewall Trail** | **Agile Sprint** *(Move SPD)* | **Zero-Trust Mesh** | Interconnected crimson-gold laser tripwire mesh linking nearby fire tiles |
| **Garbage Collector** | **Global Scope** *(Pickup Radius)* | **Auto-Scaler Swarm** | Overclocked `+1` emerald-gold interceptors with afterburner ribbons & lock-on rings |

---

## 6. Passive Modules

- **Memory Allocation:** `+20` Max HP & heal `20` (Max 8 stacks).
- **Try/Catch Armor:** `-12%` Damage Taken (capped at `55%`) & `+0.6 HP/s` passive regen (Max 5 stacks).
- **Agile Sprint:** `+10%` Move Speed (Max 5 stacks, cap `1.65×`).
- **Refactor Ray:** `+15%` Global Damage across all weapons (Max 5 stacks).
- **Read The Docs:** `+10%` XP Gain (Max 5 stacks).
- **Global Scope:** `+20%` XP Pickup Radius (Max 5 stacks).

---

## 7. Threats & Boss Encounters

### Enemy Archetypes
- **BUG (`standard`) & MUT (`mutated`):** Baseline and faster armored glitch beetles.
- **CRP (`creep`):** Fast, jittery orange swarmers arriving in packs and rings.
- **TANK (`tank`):** Heavy violet bruisers that detonate in a shockwave on defeat.
- **Scope Creepers (`SCP-L` → `SCP-M` → `SCP-S`):** Indigo glitch shards that fracture into 2 faster smaller tiers on kill or timeout.
- **Buffer Overflow (`BUF` → `FRG`):** Knockback-immune crimson cores that burst out tiny fast fragments at `75%`, `50%`, and `25%` HP.
- **Feature Request (`REQ`):** High-priority magenta drones projecting a `+38%` speed aura onto nearby enemies — snipe them early!

### Bosses
- **`5:00` Mini-Boss — `Y2K Millennium Bug` (`2800 HP`):** Telegraphed AoE slam circles (watch the Win95 error-popup warning rims!) and bug summons. Drops a golden **Boss Chest** (`+35 HP` + bonus Level-Up).
- **`10:00` Final Boss — `ILOVEYOU.VBS` Virus (`7500 HP`):** Two-phase overlord firing spiral bullet volleys, multi-zone outage slams, and panic dashes (speeds up below `50%` HP).

---

## 8. Quick Survival Tips

1. **Plan 1–2 Evolutions early:** Grabbing **Refactor Ray** + pushing **Stack Tracer** to Lv4 unlocks *Root Cause Laser* cleanly before the `5:00` Y2K boss.
2. **Don't ignore `REQ` drones:** Their pink speed aura turns regular swarms dangerous fast.
3. **Smash crates on calm beats:** Crates are a steady source of **Quick Save** / **Green Tea** sustain when health dips.
4. **Keep moving in wide loops:** Enemy hordes scale in HP and speed across phases — kite around wide barricades and hubs rather than backing into arena corners.
