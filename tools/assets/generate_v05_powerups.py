#!/usr/bin/env python3
"""Generate v0.5.0 Powerups v2 animated 32x32 x 8 sprite sheets with diagonal glint sweeps.

Covers all remaining 6 arena powerups + Boss Patch Chest under dark+light contrast rules:
- pickup_green_tea_sheet.png: steaming jade-and-ceramic mug with rising mint steam wisps
- pickup_espresso_sheet.png: gleaming porcelain cup with golden crema & electric steam curls
- pickup_magnet_sheet.png: chrome-cyan & crimson horseshoe magnet with crackling pole arcs
- pickup_construction_sheet.png: reflective orange/yellow road cone with blinking amber top beacon
- pickup_marquee_sheet.png: glowing royal-blue <MARQUEE> ticker bar with scrolling yellow >>> chevrons
- pickup_purge_sheet.png: crimson/silver rm -rf Purge nuke canister (replaces green blob!)
- pickup_chest_sheet.png: ornate gold & arcane-cyan Boss Patch Chest with pulsing gem lock

Output files are saved under game/assets/sprites/ (All Rights Reserved — see LICENSE-ASSETS).
"""

from __future__ import annotations

import math
import pathlib
import sys

from PIL import Image

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from generate_pixel_assets import OUTLINE, WHITE, _rgba, pack_horizontal_strip, render_pixel_grid  # noqa: E402


def _add_glint(grid: list[list[str]], idx: int, glint_ch: str = "W") -> None:
    """Apply a crisp diagonal white glint sweep across non-empty pixels on frames 6–7."""
    if idx not in (6, 7):
        return
    diag = 25 if idx == 6 else 34
    for y in range(2, 30):
        for x in range(2, 30):
            if grid[y][x] != "." and abs((x + y) - diag) <= 1:
                grid[y][x] = glint_ch
    # Corner 4-point sparkle star
    sx, sy = (24, 7) if idx == 6 else (8, 10)
    for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
        if 1 <= sx + dx < 31 and 1 <= sy + dy < 31:
            grid[sy + dy][sx + dx] = glint_ch


def build_green_tea(sprites_dir: pathlib.Path) -> None:
    """32x32 x 8 steaming ceramic Green Tea mug with rising mint wisps."""
    pal = {
        "W": WHITE,
        "C": _rgba("#f1f5f9"),  # Crisp porcelain white highlight
        "S": _rgba("#cbd5e1"),  # Ceramic midtone
        "D": _rgba("#64748b"),  # Lifted ceramic shadow
        "G": _rgba("#10b981"),  # Emerald green tea stripe & brew
        "L": _rgba("#6ee7b7"),  # Bright mint highlight & steam
        "T": _rgba("#047857"),  # Tea leaf deep jade
        "k": OUTLINE,
    }

    def make_frame(idx: int) -> Image.Image:
        grid = [["."] * 32 for _ in range(32)]

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 32 and 0 <= y < 32:
                grid[y][x] = ch

        bob = 1 if idx in (2, 3, 6, 7) else 0
        # Mug body (x=7..22, y=12..27)
        for y in range(12 + bob, 27 + bob):
            for x in range(7, 23):
                if y == 12 + bob:
                    ch = "C" if x < 18 else "S"
                elif y == 13 + bob and 9 <= x <= 20:
                    ch = "L" if x < 15 else "G"  # Hot green tea surface
                elif 17 + bob <= y <= 23 + bob:
                    ch = "L" if x <= 9 else ("T" if x >= 20 else "G")
                elif x <= 9:
                    ch = "C"
                elif x >= 20 or y == 26 + bob:
                    ch = "D"
                else:
                    ch = "S"
                plot(x, y, ch)
        # Tea leaf icon on center green band
        for lx, ly in ((14, 19), (15, 19), (13, 20), (14, 20), (15, 20), (14, 21), (13, 22)):
            plot(lx, ly + bob, "W" if ly == 19 else "C")
        # Ceramic mug handle on right (x=23..26, y=15..23)
        for hy in range(15 + bob, 24 + bob):
            plot(25, hy, "S" if hy < 21 + bob else "D")
            if hy in (15 + bob, 23 + bob):
                plot(23, hy, "C")
                plot(24, hy, "C")
        # Animated rising steam wisps (3 curls scrolling upward)
        for s_i, sx in enumerate((11, 15, 19)):
            sy0 = 10 + bob - ((idx + s_i * 2) % 5)
            for dy in range(4):
                yy = sy0 - dy
                if 2 <= yy <= 10 + bob:
                    ox = sx + (1 if ((dy + idx + s_i) % 2 == 0) else 0)
                    plot(ox, yy, "W" if dy == 0 else "L")
        _add_glint(grid, idx)
        return render_pixel_grid(["".join(r) for r in grid], pal, scale=1, auto_outline=True)

    pack_horizontal_strip([make_frame(i) for i in range(8)]).save(sprites_dir / "pickup_green_tea_sheet.png")


def build_espresso(sprites_dir: pathlib.Path) -> None:
    """32x32 x 8 Espresso Shot cup with golden crema & electric amber steam."""
    pal = {
        "W": WHITE,
        "C": _rgba("#f8fafc"),  # Porcelain white
        "S": _rgba("#cbd5e1"),  # Porcelain midtone
        "D": _rgba("#64748b"),  # Cup shadow
        "B": _rgba("#78350f"),  # Rich dark espresso
        "A": _rgba("#f59e0b"),  # Golden crema / energy spark
        "Y": _rgba("#fde047"),  # Blazing lightning yellow
        "k": OUTLINE,
    }

    def make_frame(idx: int) -> Image.Image:
        grid = [["."] * 32 for _ in range(32)]

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 32 and 0 <= y < 32:
                grid[y][x] = ch

        bob = 1 if idx in (2, 3, 6, 7) else 0
        # Saucer base (x=5..26, y=25..27)
        for x in range(5, 27):
            plot(x, 25 + bob, "C" if x < 18 else "S")
            plot(x, 26 + bob, "S" if x < 20 else "D")
        # Tapered espresso cup (x=7..22, y=13..24)
        for y in range(13 + bob, 25 + bob):
            inset = max(0, (y - (18 + bob)) // 2)
            for x in range(7 + inset, 23 - inset):
                if y == 13 + bob:
                    ch = "C"
                elif y == 14 + bob and 9 <= x <= 20:
                    ch = "Y" if x < 14 else "A"
                elif 16 + bob <= y <= 21 + bob and 9 + inset <= x <= 20 - inset:
                    ch = "A" if y == 16 + bob else "B"
                elif x <= 9 + inset:
                    ch = "C"
                elif x >= 20 - inset:
                    ch = "D"
                else:
                    ch = "S"
                plot(x, y, ch)
        # Cup handle (x=23..26, y=15..22)
        for hy in range(15 + bob, 23 + bob):
            plot(25, hy, "S")
            if hy in (15 + bob, 22 + bob):
                plot(23, hy, "C")
                plot(24, hy, "C")
        # Tiny lightning bolt badge on cup front
        for bx, by in ((15, 17), (14, 18), (15, 18), (16, 18), (15, 19), (14, 20)):
            plot(bx, by + bob, "Y" if (idx % 2 == 0) else "W")
        # Rising golden energy steam wisps
        for s_i, sx in enumerate((11, 15, 19)):
            sy0 = 11 + bob - ((idx + s_i * 3) % 5)
            for dy in range(4):
                yy = sy0 - dy
                if 2 <= yy <= 11 + bob:
                    ox = sx + (1 if ((dy + idx) % 2 == 0) else -1 if dy == 2 else 0)
                    plot(ox, yy, "W" if dy == 0 else ("Y" if dy == 1 else "A"))
        _add_glint(grid, idx)
        return render_pixel_grid(["".join(r) for r in grid], pal, scale=1, auto_outline=True)

    pack_horizontal_strip([make_frame(i) for i in range(8)]).save(sprites_dir / "pickup_espresso_sheet.png")


def build_magnet(sprites_dir: pathlib.Path) -> None:
    """32x32 x 8 Data Pull horseshoe magnet with crackling cyan pole arcs."""
    pal = {
        "W": WHITE,
        "S": _rgba("#e2e8f0"),  # Chrome pole tip bright
        "M": _rgba("#94a3b8"),  # Chrome pole tip midtone
        "C": _rgba("#06b6d4"),  # Electric cyan magnet body
        "H": _rgba("#67e8f9"),  # Bright cyan highlight
        "B": _rgba("#0e7490"),  # Deep teal bevel shadow
        "R": _rgba("#f43f5e"),  # Classic red accent band
        "Y": _rgba("#fde047"),  # Electric arc core
        "k": OUTLINE,
    }

    def make_frame(idx: int) -> Image.Image:
        grid = [["."] * 32 for _ in range(32)]

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 32 and 0 <= y < 32:
                grid[y][x] = ch

        bob = 1 if idx in (2, 3, 6, 7) else 0
        # Classic U-shaped horseshoe magnet (x=7..24, y=7..27)
        for y in range(7 + bob, 27 + bob):
            for x in range(7, 25):
                dx = x - 15.5
                if y < 18 + bob:
                    # Two vertical arms (left x=7..12, right x=19..24)
                    in_arm = (7 <= x <= 12) or (19 <= x <= 24)
                    if not in_arm:
                        continue
                    if y <= 11 + bob:
                        ch = "W" if x in (7, 19) else ("S" if x < 11 or x < 23 else "M")
                    elif y == 12 + bob:
                        ch = "R"
                    else:
                        ch = "H" if x in (7, 19) else ("B" if x in (12, 24) else "C")
                    plot(x, y, ch)
                else:
                    # Curved U bottom arch
                    dy = y - (17.5 + bob)
                    d = math.hypot(dx, dy)
                    if 3.5 <= d <= 9.0:
                        if d <= 4.6 or dx < -5.5:
                            ch = "H"
                        elif d >= 7.8 and dx > 0:
                            ch = "B"
                        else:
                            ch = "C"
                        plot(x, y, ch)
        # Crackling electric cyan/yellow arc jumping between the two silver poles (x=13..18, y=5..10)
        arc_y = 7 + bob + (1 if idx % 2 == 0 else -1)
        for ax in range(13, 19):
            ay = arc_y + (1 if ((ax + idx) % 3 == 0) else (-1 if ((ax + idx) % 3 == 1) else 0))
            plot(ax, ay, "W" if ax in (15, 16) else ("Y" if (ax + idx) % 2 == 0 else "H"))
        # Outer magnetic field wave arcs pulsing outward
        if (idx % 4) in (0, 1):
            plot(5, 9 + bob, "H")
            plot(4, 11 + bob, "C")
            plot(26, 9 + bob, "H")
            plot(27, 11 + bob, "C")
        _add_glint(grid, idx)
        return render_pixel_grid(["".join(r) for r in grid], pal, scale=1, auto_outline=True)

    pack_horizontal_strip([make_frame(i) for i in range(8)]).save(sprites_dir / "pickup_magnet_sheet.png")


def build_construction(sprites_dir: pathlib.Path) -> None:
    """32x32 x 8 bright Under Construction hazard cone with flashing amber top beacon."""
    pal = {
        "W": WHITE,
        "Y": _rgba("#fde047"),  # Blazing hazard yellow & beacon
        "O": _rgba("#fb923c"),  # Bright safety orange midtone
        "D": _rgba("#ea580c"),  # Deep safety orange bevel (still bright on dark floors!)
        "S": _rgba("#cbd5e1"),  # Reflective silver-white stripe
        "B": _rgba("#475569"),  # Lifted slate base pad
        "k": OUTLINE,
    }

    def make_frame(idx: int) -> Image.Image:
        grid = [["."] * 32 for _ in range(32)]

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 32 and 0 <= y < 32:
                grid[y][x] = ch

        bob = 1 if idx in (2, 3, 6, 7) else 0
        flash_on = (idx % 4) in (0, 1)

        # Flashing amber warning beacon mounted at apex (y=4..7)
        for by in range(5 + bob, 8 + bob):
            for bx in range(14, 18):
                plot(bx, by, "W" if (flash_on and bx in (15, 16) and by == 6 + bob) else ("Y" if flash_on else "O"))
        if flash_on:
            for rx, ry in ((11, 5), (20, 5), (15, 3), (16, 3)):
                plot(rx, ry + bob, "Y")

        # Reflective striped traffic cone body (y=8..23)
        for row in range(16):
            yy = 8 + bob + row
            hw = 2 + (row * 8) // 15
            for dx in range(-hw, hw + 1):
                xx = 15 + dx
                if row in (4, 5, 10, 11):
                    ch = "W" if dx < 0 else "S"
                elif dx <= -hw + 2:
                    ch = "Y"
                elif dx >= hw - 2:
                    ch = "D"
                else:
                    ch = "O"
                plot(xx, yy, ch)

        # Wide hazard-striped base plate (x=5..26, y=24..27) — pops cleanly on dark & light!
        for x in range(5, 27):
            plot(x, 24 + bob, "Y" if ((x // 3) % 2 == 0) else "B")
            plot(x, 25 + bob, "O" if ((x // 3) % 2 == 0) else "S")
            plot(x, 26 + bob, "D" if x > 18 else "O")

        _add_glint(grid, idx)
        return render_pixel_grid(["".join(r) for r in grid], pal, scale=1, auto_outline=True)

    pack_horizontal_strip([make_frame(i) for i in range(8)]).save(sprites_dir / "pickup_construction_sheet.png")


def build_marquee(sprites_dir: pathlib.Path) -> None:
    """32x32 x 8 glowing royal-blue <MARQUEE> neon ticker box with scrolling yellow >>> chevrons."""
    pal = {
        "W": WHITE,
        "C": _rgba("#38f3ff"),  # Electric cyan outer bezel
        "T": _rgba("#06b6d4"),  # Cyan mid bezel
        "B": _rgba("#1d4ed8"),  # Glowing royal-blue ticker screen (zero black hole!)
        "N": _rgba("#1e3a8a"),  # Ticker screen scanline row
        "Y": _rgba("#fde047"),  # Scrolling yellow >>> chevrons
        "M": _rgba("#f472b6"),  # Blinking magenta corner bulbs
        "k": OUTLINE,
    }

    def make_frame(idx: int) -> Image.Image:
        grid = [["."] * 32 for _ in range(32)]

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 32 and 0 <= y < 32:
                grid[y][x] = ch

        bob = 1 if idx in (2, 3, 6, 7) else 0
        bulb_hi = (idx % 2) == 0

        # Outer glowing neon cyan ticker frame (x=3..28, y=8..23)
        for y in range(8 + bob, 24 + bob):
            for x in range(3, 29):
                if y in (8 + bob, 9 + bob) or x in (3, 4):
                    ch = "C"
                elif y in (22 + bob, 23 + bob) or x in (27, 28):
                    ch = "T"
                else:
                    ch = "B" if (y % 2 == 0) else "N"
                plot(x, y, ch)

        # Blinking 90s marquee border chase bulbs along top & bottom bezel
        for bx in range(5, 27, 4):
            col = "Y" if (((bx // 4) + idx) % 2 == 0) else "M"
            plot(bx, 9 + bob, col if bulb_hi else "W")
            plot(bx + 1, 22 + bob, col if not bulb_hi else "W")

        # Scrolling bright yellow/white ">>>" chevrons moving smoothly left -> right
        shift = (idx * 2) % 8
        for base_x in range(4 + shift, 27, 7):
            for dy in range(-3, 4):
                cx = base_x - abs(dy)
                cy = 15 + bob + dy
                if 6 <= cx <= 25:
                    plot(cx, cy, "W" if dy == 0 else "Y")
                if 6 <= cx + 1 <= 25:
                    plot(cx + 1, cy, "Y")

        _add_glint(grid, idx)
        return render_pixel_grid(["".join(r) for r in grid], pal, scale=1, auto_outline=True)

    pack_horizontal_strip([make_frame(i) for i in range(8)]).save(sprites_dir / "pickup_marquee_sheet.png")


def build_purge(sprites_dir: pathlib.Path) -> None:
    """32x32 x 8 crimson/silver rm -rf Purge nuke canister (replaces green blob!)."""
    pal = {
        "W": WHITE,
        "S": _rgba("#e2e8f0"),  # Chrome lid & trim highlight
        "M": _rgba("#94a3b8"),  # Steel midtone
        "D": _rgba("#475569"),  # Steel shadow
        "R": _rgba("#ff3b3b"),  # Blazing alert crimson canister
        "r": _rgba("#b91c1c"),  # Crimson deep shade
        "P": _rgba("#fda4af"),  # Top-left glossy crimson rim
        "Y": _rgba("#fde047"),  # Pulsing radioactive/nuke hazard core
        "k": OUTLINE,
    }

    def make_frame(idx: int) -> Image.Image:
        grid = [["."] * 32 for _ in range(32)]

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 32 and 0 <= y < 32:
                grid[y][x] = ch

        bob = 1 if idx in (2, 3, 6, 7) else 0
        pulse = (idx % 4) in (0, 1)
        lid_lift = -1 if idx in (1, 2, 5, 6) else 0

        # Chrome top cap & handle (x=8..23, y=5..9)
        for x in range(12, 20):
            plot(x, 5 + bob + lid_lift, "W" if x < 16 else "S")
        for y in range(6 + bob + lid_lift, 9 + bob + lid_lift):
            for x in range(8, 24):
                plot(x, y, "W" if x < 12 else ("D" if x > 20 else "S"))

        # Blazing crimson cylindrical rm -rf canister body (x=7..24, y=10..26)
        for y in range(10 + bob, 27 + bob):
            for x in range(7, 25):
                if y in (10 + bob, 25 + bob, 26 + bob):
                    ch = "S" if x < 18 else "M"
                elif x <= 9:
                    ch = "P"
                elif x >= 22:
                    ch = "r"
                else:
                    ch = "R"
                plot(x, y, ch)

        # Pulsing yellow/white X-nuke "rm -rf" hazard core in center (x=11..20, y=13..22)
        for y in range(13 + bob, 23 + bob):
            for x in range(11, 21):
                if abs(x - 15.5) + abs(y - (17.5 + bob)) <= 5.0:
                    plot(x, y, "Y" if pulse else "r")
        # Bold white/dark X cross inside core
        for i in range(-3, 4):
            plot(15 + i, 17 + bob + i, "W" if pulse else "Y")
            plot(16 - i, 17 + bob + i, "W" if pulse else "Y")

        # Orbiting red/yellow danger sparks around canister
        sp_ang = idx * (math.tau / 8.0)
        sx = int(round(15.5 + math.cos(sp_ang) * 11.0))
        sy = int(round(17.0 + bob + math.sin(sp_ang) * 9.0))
        if 1 <= sx < 31 and 1 <= sy < 31:
            plot(sx, sy, "Y")

        _add_glint(grid, idx)
        return render_pixel_grid(["".join(r) for r in grid], pal, scale=1, auto_outline=True)

    pack_horizontal_strip([make_frame(i) for i in range(8)]).save(sprites_dir / "pickup_purge_sheet.png")


def build_boss_chest(sprites_dir: pathlib.Path) -> None:
    """32x32 x 8 gleaming Gold & Arcane-Cyan Boss Patch Chest with pulsing lock gem."""
    pal = {
        "W": WHITE,
        "Y": _rgba("#fef08a"),  # Bright gold top specular
        "G": _rgba("#fbbf24"),  # Rich gold trim
        "O": _rgba("#d97706"),  # Warm bronze-amber wood/gold midtone
        "B": _rgba("#92400e"),  # Deep chest panel wood (warm & visible on dark floors!)
        "C": _rgba("#38f3ff"),  # Arcane cyan keyhole crystal
        "T": _rgba("#0891b2"),  # Teal crystal facet
        "k": OUTLINE,
    }

    def make_frame(idx: int) -> Image.Image:
        grid = [["."] * 32 for _ in range(32)]

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 32 and 0 <= y < 32:
                grid[y][x] = ch

        bob = 1 if idx in (2, 3, 6, 7) else 0
        gem_hi = (idx % 4) in (0, 1)

        # Domed chest lid (x=5..26, y=7..15)
        for y in range(7 + bob, 16 + bob):
            inset = 2 if y == 7 + bob else (1 if y == 8 + bob else 0)
            for x in range(5 + inset, 27 - inset):
                if y in (7 + bob, 8 + bob, 15 + bob) or x in (5 + inset, 6 + inset, 25 - inset, 26 - inset):
                    ch = "Y" if (x < 16 or y == 7 + bob) else "G"
                elif x in (11, 12, 19, 20):
                    ch = "Y" if y < 11 + bob else "G"
                else:
                    ch = "O" if y < 12 + bob else "B"
                plot(x, y, ch)

        # Lower chest box (x=5..26, y=16..26)
        for y in range(16 + bob, 27 + bob):
            for x in range(5, 27):
                if y in (25 + bob, 26 + bob) or x in (5, 6, 25, 26) or x in (11, 12, 19, 20):
                    ch = "Y" if x < 10 else ("O" if x > 22 else "G")
                else:
                    ch = "O" if x < 14 else "B"
                plot(x, y, ch)

        # Ornate central arcane-cyan lock clasp (x=13..18, y=13..20)
        for y in range(13 + bob, 21 + bob):
            for x in range(13, 19):
                if y in (13 + bob, 20 + bob) or x in (13, 18):
                    plot(x, y, "Y")
                else:
                    plot(x, y, "W" if (gem_hi and x in (15, 16) and y in (15 + bob, 16 + bob)) else ("C" if gem_hi else "T"))

        # Floating gold sparkle above lid
        sp_x = 8 + ((idx * 3) % 16)
        plot(sp_x, 4 + bob, "W" if gem_hi else "Y")

        _add_glint(grid, idx)
        return render_pixel_grid(["".join(r) for r in grid], pal, scale=1, auto_outline=True)

    pack_horizontal_strip([make_frame(i) for i in range(8)]).save(sprites_dir / "pickup_chest_sheet.png")


def main() -> int:
    repo_root = SCRIPT_DIR.parent.parent
    sprites_dir = repo_root / "game" / "assets" / "sprites"
    sprites_dir.mkdir(parents=True, exist_ok=True)

    build_green_tea(sprites_dir)
    build_espresso(sprites_dir)
    build_magnet(sprites_dir)
    build_construction(sprites_dir)
    build_marquee(sprites_dir)
    build_purge(sprites_dir)
    build_boss_chest(sprites_dir)
    print("Generated v0.5.0 Powerups v2 animated 32x32 x 8 sheets successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
