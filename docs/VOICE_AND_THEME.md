# Deadline Dread — Voice, Theme & Terminology Bible

This document defines the canonical tone, vocabulary, and naming conventions for **Deadline Dread** so UI copy, wave banners, pickups, tooltips, and player documentation speak in one unmistakable voice. Pair with [ART_STYLE.md](ART_STYLE.md) for visual rules.

---

## 1. Core Identity Pillar

> **"A Late-90s Web Wizard Defending the Early Internet."**

- **Primary Vibe:** Playful, nostalgic 1995–2000s computer & early-internet fantasy — dial-up modems, starry wizard robes, Midnight Win98 dialog windows, pop-up swarms, Y2K panic, and classic viruses.
- **Accessible First, Clever Second:** Headlines, buttons, and phase titles should make immediate sense to *anyone* who has ever used a computer or browser — even players who never lived through `<blink>` tags or HTML `<table>` layouts. Deeper dev-humor references belong in weapon names, upgrade flavor, and subtle UI Easter eggs rather than blocking clarity.
- **Avoid Corporate Office Jargon:** Prefer *"Session"*, *"Online"*, *"Sector"*, and *"Network"* over HR/on-call office phrasing like *"Shift"* or *"Repo"*.

---

## 2. Canonical UI & Gameplay Glossary

| Avoid / Legacy Term | Canonical Term | Usage |
| :--- | :--- | :--- |
| `Resume Shift` | **`Resume Session`** | Pause menu primary button |
| `DEADLINE PAUSED` | **`SESSION PAUSED`** | Pause modal heading |
| `Uptime 00:00` | **`Online 00:00`** | Top HUD timer & run summary (`Online Time`) |
| `Repo` | **`Sector`** | Arena biome label in summaries & menus |
| `Commit Level` | **`Wizard Level`** | Run summary level display |
| `Bugs Squashed` | **`Bugs Cleared`** | HUD kill counter & run summary |
| `Tech Stack` | **`Loadout`** | Active weapons list in summaries |
| `Start Surviving` | **`Connect >`** | Title screen launch button (Win95 Internet Wizard flow) |
| `DEPLOY SURVIVED!` | **`NETWORK SAVED!`** | Victory modal heading |
| `git pull` (pickup) | **`Data Pull Magnet`** | Full-arena XP vacuum pickup |
| `rm -rf` (pickup) | **`System Purge`** | Full-screen clearing shockwave pickup |
| Instant Heal | **`Quick Save`** | Instant `+35 HP` floppy-heart pickup |
| Heal over Time | **`Green Tea`** | `+5 HP/s` for `8s` (`+40 HP`) soothing aura pickup |
| Invuln Barrier | **`Under Construction`** | Flashing 90s hazard-tape barrier pickup (`6s`) |
| Screen Sweep | **`<MARQUEE>` Sweep** | Scrolling neon ticker ribbon wave pickup |

---

## 3. Phase & Boss Naming Rules

- **Escalation Phases:** Pair a clear phase number (`Phase 1`–`Phase 5`) with an instantly relatable internet/computer event rather than obscure syntax jargon:
  - `0:00` — `Phase 1: Dial-Up Dawn (1995)`
  - `1:00` — `Phase 2: Pop-Up Invasion!`
  - `2:30` — `Phase 3: Lag Spike & Memory Leak`
  - `4:15` — `Phase 4: Midnight Countdown (1999)`
  - `5:00` — `BOSS: Y2K Millennium Bug!`
  - `7:00` — `Phase 5: Browser Crash & Worm Outbreak`
  - `10:00` — `FINAL BOSS: ILOVEYOU.VBS Virus!`
- **Boss Naming:** Ground major bosses in iconic historical computer milestones & infamous internet disasters (*Y2K Millennium Bug*, *`ILOVEYOU.VBS` Virus*, future stages like *Code Red*, *IE6 Quirks*, *Heartbleed*).

---

## 4. UI Chrome & Dialog Voice

Each modal maps cleanly to a familiar Midnight/Neon Win98 or Netscape Navigator metaphor:
- **Title Screen:** *Internet Wizard* (two-column setup window with Netscape `Location:` bar and `< Back | Connect >`).
- **Level-Up Modal:** *Setup Wizard — Select Component* (installing new arcane modules or `[EVO!]` upgrades).
- **Pause Menu:** *Control Panel — System Properties* (audio sliders, screen shake, damage numbers, Retro CRT Glow).
- **Game Over:** *Midnight BSOD — `FATAL EXCEPTION 0E`* (`DEADLINE.EXE`, `Reboot / Retry`).
- **Victory:** *Setup Complete — `NETWORK SAVED!`* (option to enter Endless Overtime or start a New Run).

---

## 5. Future Balance Watchlist

- **Early-Game Evolution Power:** After `v0.4.0` playtesting, evaluate whether Ultimate Evolutions spike slightly too early (consider raising `required_level` from `4` → `5` or tuning base evolution damage multipliers slightly during `v0.4.1` / `v0.5.0`).
