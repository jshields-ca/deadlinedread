#!/usr/bin/env python3
"""Generate v0.5.0 Era Enemy Roster sheets (8 frames each) and OpenGL normal maps.

Covers all remaining enemy archetypes under Art Direction v2 dark+light contrast rules:
- 1980s 8-bit (integer 2x): Morris Worm ('88) (20x20 x 8) & Morris Segment (12x12 x 8)
- 1990s 16-bit VGA (1x): Melissa Macro ('99) (32x32 x 8) & Nested <TABLE> Golem (48x48 x 8)
- 2000s 32-bit Glossy Web 2.0 (1x): Scope Creepers L/M/S (48/32/24 x 8) & Feature Request Badge Drone (32x32 x 8)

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

from generate_hibit_slice import BAYER_2X2, make_normal_map  # noqa: E402
from generate_pixel_assets import OUTLINE, WHITE, _rgba, pack_horizontal_strip, render_pixel_grid  # noqa: E402


def build_melissa_macro(sprites_dir: pathlib.Path) -> None:
    """1990s 16-bit Melissa Macro ('99): corrupted Word-doc creature + flashing ! badge (32x32 x 8)."""
    pal = {
        "W": _rgba("#f8fafc"),  # Crisp white paper highlight
        "P": _rgba("#dbeafe"),  # Ice-blue paper midtone
        "S": _rgba("#93c5fd"),  # Paper fold shadow (reads cleanly on dark & light!)
        "D": _rgba("#475569"),  # Text rule / deep page edge
        "B": _rgba("#1d4ed8"),  # Classic royal-blue Word header
        "C": _rgba("#60a5fa"),  # Word header highlight
        "R": _rgba("#ef4444"),  # Angry glaring crimson eyes
        "r": _rgba("#991b1b"),  # Eye / jaw shadow
        "Y": _rgba("#fde047"),  # Flashing macro warning yellow
        "O": _rgba("#f97316"),  # Macro warning amber rim
        "w": WHITE,
        "k": OUTLINE,
    }

    def make_frame(idx: int) -> Image.Image:
        grid = [["."] * 32 for _ in range(32)]

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 32 and 0 <= y < 32:
                grid[y][x] = ch

        bob = 1 if idx in (1, 2, 5, 6) else 0
        flap = [-1, 0, 1, 2, 1, 0, -1, -1][idx]
        warn_bright = (idx % 4) in (0, 1)

        # Fluttering paper wings on sides (x=2..5 and x=26..29)
        for wy in range(10 + bob + flap, 18 + bob + flap):
            plot(3, wy, "W" if wy < 14 + bob + flap else "P")
            plot(4, wy, "P")
            plot(5, wy, "S")
            plot(28, wy, "W" if wy < 14 + bob + flap else "P")
            plot(27, wy, "P")
            plot(26, wy, "S")

        # Main Word-doc sheet torso (x=6..25, y=4..27) with dog-eared top-right corner
        for y in range(4 + bob, 27 + bob):
            for x in range(6, 26):
                if x >= 21 and y <= 8 + bob and (x - 21) + (8 + bob - y) > 4:
                    continue
                if y <= 8 + bob and x < 21:
                    # Royal-blue Word header bar
                    col = "C" if y == 4 + bob or x == 6 else "B"
                elif x >= 21 and y <= 8 + bob:
                    col = "S"
                elif x == 6 or y == 4 + bob:
                    col = "W"
                elif x == 25 or y >= 25 + bob:
                    col = "S"
                else:
                    grad = ((x - 6) + (y - 4 - bob)) / 42.0
                    thresh = (BAYER_2X2[y & 1][x & 1] + 0.5) / 4.0
                    col = "P" if grad > thresh * 0.7 + 0.2 else "W"
                plot(x, y, col)

        # Tiny white "W" emblem in top-left Word header (x=8..12, y=5..7)
        for wx, wy in ((8, 5), (8, 6), (9, 7), (10, 6), (11, 7), (12, 5), (12, 6)):
            plot(wx, wy + bob, "w")
        # Faux corrupted doc lines in header
        for lx in range(15, 20):
            plot(lx, 6 + bob, "C")

        # Angry eyes & slanted brows on document body (y=11..15)
        ey = 12 + bob
        for bx in (9, 10, 11):
            plot(bx, ey - 1, "k")
        plot(12, ey, "k")
        for bx in (20, 21, 22):
            plot(bx, ey - 1, "k")
        plot(19, ey, "k")
        for ex in (9, 10, 11, 20, 21, 22):
            plot(ex, ey + 1, "w")
            plot(ex, ey + 2, "R")
        plot(10, ey + 1, "R")
        plot(21, ey + 1, "R")
        plot(11, ey + 2, "k")
        plot(20, ey + 2, "k")

        # Chattering jagged paper-shredder jaw at bottom (y=18..22)
        jaw_open = 1 if idx in (2, 3, 6, 7) else 0
        for mx in range(9, 23):
            plot(mx, 18 + bob, "k")
            if (mx + idx) % 2 == 0:
                plot(mx, 19 + bob, "W")
            else:
                plot(mx, 19 + bob, "r")
            if jaw_open:
                plot(mx, 20 + bob, "k" if mx % 2 else "R")

        # Corrupted text lines below mouth
        for lx in range(9, 17):
            plot(lx, 23 + bob, "D")

        # Flashing yellow/amber Macro Warning "!" triangle badge on lower right (x=18..28, y=18..27)
        ty0 = 18 + bob
        for row in range(9):
            hw = row // 2 + 1
            for dx in range(-hw, hw + 1):
                tx = 23 + dx
                ty = ty0 + row
                if abs(dx) == hw or row == 8:
                    plot(tx, ty, "O" if warn_bright else "r")
                else:
                    plot(tx, ty, "Y" if warn_bright else "O")
        for iy in range(ty0 + 2, ty0 + 6):
            plot(23, iy, "k")
        plot(23, ty0 + 7, "k")

        return render_pixel_grid(["".join(r) for r in grid], pal, scale=1, auto_outline=True)

    frames = [make_frame(i) for i in range(8)]
    sheet = pack_horizontal_strip(frames)
    sheet.save(sprites_dir / "enemy_melissa_macro_sheet.png")
    make_normal_map(sheet, strength=1.8, bevel_steps=3, detail=0.24).save(
        sprites_dir / "enemy_melissa_macro_sheet_n.png"
    )


def build_table_golem(sprites_dir: pathlib.Path) -> None:
    """1990s 16-bit Nested <TABLE> Golem (replaces tank, 48x48 x 8, art_scale 1.0)."""
    pal = {
        "W": _rgba("#f1f5f9"),  # Crisp raised Win95 table cell highlight
        "S": _rgba("#cbd5e1"),  # Silver-gray Win95 bevel midtone
        "G": _rgba("#64748b"),  # Lifted steel shadow (never vanishes on dark floors!)
        "D": _rgba("#334155"),  # Deep recessed table groove
        "V": _rgba("#9b4dff"),  # Vibrant tech-debt violet armor
        "v": _rgba("#6d28d9"),  # Violet shaded fold
        "L": _rgba("#c4b5fd"),  # Lavender top-left highlight
        "C": _rgba("#48f5ff"),  # Glowing cyan spacer-GIF joint
        "c": _rgba("#0891b2"),  # Teal recessed joint
        "R": _rgba("#ff3b3b"),  # Angry crimson visor / alert beacon
        "Y": _rgba("#fde047"),  # Flashing alert core
        "w": WHITE,
        "k": OUTLINE,
    }

    def make_frame(idx: int) -> Image.Image:
        grid = [["."] * 48 for _ in range(48)]

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 48 and 0 <= y < 48:
                grid[y][x] = ch

        def rect(x0: int, y0: int, x1: int, y1: int, ch: str) -> None:
            for yy in range(y0, y1 + 1):
                for xx in range(x0, x1 + 1):
                    plot(xx, yy, ch)

        def cell(x0: int, y0: int, x1: int, y1: int, fill: str) -> None:
            rect(x0, y0, x1, y1, fill)
            rect(x0, y0, x1, y0, "W")
            rect(x0, y0, x0, y1, "W")
            rect(x0, y1, x1, y1, "D")
            rect(x1, y0, x1, y1, "D")

        # Heavy stomping gait: alternating left/right tread drop + 1px torso stomp
        stomp = 1 if idx in (1, 2, 5, 6) else 0
        l_tread_dy = -1 if idx in (0, 1, 2, 3) else 1
        r_tread_dy = 1 if idx in (0, 1, 2, 3) else -1
        siren_on = (idx % 4) in (0, 1)
        spacer_glow = "C" if (idx % 2 == 0) else "c"

        # Top blinking alert siren beacon (x=19..28, y=3..7)
        rect(19, 4 + stomp, 28, 7 + stomp, "S")
        rect(20, 3 + stomp, 27, 6 + stomp, "R" if siren_on else "v")
        if siren_on:
            rect(22, 4 + stomp, 25, 5 + stomp, "Y")
            plot(23, 4 + stomp, "w")

        # Main outer <TABLE border="3"> colossus frame (x=10..37, y=8..36)
        cell(10, 8 + stomp, 37, 36 + stomp, "S")
        cell(12, 10 + stomp, 35, 34 + stomp, "V")

        # Top <TH> angry visor cell (x=14..33, y=12..19)
        cell(14, 12 + stomp, 33, 19 + stomp, "D")
        rect(15, 13 + stomp, 32, 18 + stomp, "k")
        # Glowing crimson visor eyes scanning left/right
        eye_shift = -1 if idx in (1, 2) else (1 if idx in (5, 6) else 0)
        rect(17 + eye_shift, 14 + stomp, 21 + eye_shift, 17 + stomp, "R")
        rect(26 + eye_shift, 14 + stomp, 30 + eye_shift, 17 + stomp, "R")
        plot(18 + eye_shift, 15 + stomp, "Y")
        plot(27 + eye_shift, 15 + stomp, "Y")
        plot(18 + eye_shift, 14 + stomp, "w")
        plot(27 + eye_shift, 14 + stomp, "w")

        # Nested <TD> chest armor grid (3 nested table cells with cyan spacer-GIF seams!)
        cell(14, 21 + stomp, 22, 32 + stomp, "V")
        rect(15, 22 + stomp, 18, 25 + stomp, "L")
        cell(25, 21 + stomp, 33, 32 + stomp, "v")
        rect(26, 22 + stomp, 29, 25 + stomp, "V")
        # Central glowing spacer-GIF vertical seam
        rect(23, 21 + stomp, 24, 32 + stomp, spacer_glow)
        # Inner mini nested cell highlight
        cell(16, 25 + stomp, 20, 30 + stomp, "C" if siren_on else "c")
        cell(27, 25 + stomp, 31, 30 + stomp, "c" if siren_on else "C")

        # Heavy side arm-column <TD> pauldrons (x=4..9 and x=38..43)
        arm_l = stomp + (1 if idx in (4, 5, 6, 7) else 0)
        arm_r = stomp + (1 if idx in (0, 1, 2, 3) else 0)
        cell(4, 14 + arm_l, 9, 32 + arm_l, "S")
        rect(5, 16 + arm_l, 8, 29 + arm_l, "V")
        rect(5, 16 + arm_l, 6, 20 + arm_l, "L")
        plot(9, 22 + arm_l, spacer_glow)

        cell(38, 14 + arm_r, 43, 32 + arm_r, "S")
        rect(39, 16 + arm_r, 42, 29 + arm_r, "v")
        rect(39, 16 + arm_r, 40, 20 + arm_r, "V")
        plot(38, 22 + arm_r, spacer_glow)

        # Lifted steel treads at bottom (x=10..21 and x=26..37, y=37..43) — clearly visible on dark floors!
        for tx0, tx1, tdy in ((10, 21, l_tread_dy), (26, 37, r_tread_dy)):
            ty0 = 37 + tdy
            ty1 = 43 + tdy
            rect(tx0, ty0, tx1, ty1, "G")
            rect(tx0, ty0, tx1, ty0, "S")
            rect(tx0, ty1, tx1, ty1, "D")
            for cleat_x in range(tx0 + 1 + (idx % 2), tx1, 3):
                rect(cleat_x, ty0 + 1, cleat_x + 1, ty1 - 1, "W" if cleat_x < tx0 + 6 else "S")

        return render_pixel_grid(["".join(r) for r in grid], pal, scale=1, auto_outline=True)

    frames = [make_frame(i) for i in range(8)]
    sheet = pack_horizontal_strip(frames)
    sheet.save(sprites_dir / "enemy_table_golem_sheet.png")
    make_normal_map(sheet, strength=2.0, bevel_steps=3, detail=0.25).save(
        sprites_dir / "enemy_table_golem_sheet_n.png"
    )


def build_morris_worm(sprites_dir: pathlib.Path) -> None:
    """1980s 8-bit Morris Worm ('88) (20x20 x 8 @ 2x) + Morris Segment (12x12 x 8 @ 2x)."""
    pal = {
        "d": _rgba("#b45309"),  # Deep amber phosphor bevel
        "o": _rgba("#ff7a00"),  # Vivid CRT amber-orange midtone
        "y": _rgba("#ffe066"),  # Bright amber-gold highlight
        "w": _rgba("#fff8d6"),  # Blazing phosphor white-gold core
        "k": OUTLINE,           # Crisp 1px outline & dark eyes
    }

    def make_worm_frame(idx: int) -> Image.Image:
        grid = [["."] * 20 for _ in range(20)]

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 20 and 0 <= y < 20:
                grid[y][x] = ch

        phase = idx * (math.tau / 8.0)
        pulse = (idx % 4) in (0, 1)

        # 3 chunky undulating 8-bit worm segments (tail -> mid -> head)
        segs = [
            (4, int(round(11 + math.sin(phase - 1.6) * 2.0)), 3),
            (9, int(round(10 + math.sin(phase - 0.8) * 2.0)), 4),
            (14, int(round(9 + math.sin(phase) * 1.5)), 4),
        ]
        for s_idx, (cx, cy, rad) in enumerate(segs):
            for yy in range(cy - rad, cy + rad + 1):
                for xx in range(cx - rad, cx + rad + 1):
                    if abs(xx - cx) + abs(yy - cy) <= rad + 1:
                        if yy <= cy - rad + 1 or xx <= cx - rad + 1:
                            ch = "w" if (s_idx == 2 and pulse) else "y"
                        elif yy >= cy + rad - 1 or xx >= cx + rad - 1:
                            ch = "d"
                        else:
                            ch = "o"
                        plot(xx, yy, ch)
            # Glowing core fracture node on mid/tail showing it bursts fragments
            if s_idx < 2:
                plot(cx, cy, "w" if pulse else "y")
                plot(cx, cy + rad + 1, "y" if ((idx + s_idx) % 2 == 0) else "o")

        # Fierce 8-bit CRT visor eyes + snapping pincers on head (seg 2)
        hx, hy, _ = segs[2]
        plot(hx - 1, hy - 1, "k")
        plot(hx, hy - 1, "k")
        plot(hx + 1, hy - 1, "w")
        plot(hx + 2, hy - 1, "k")
        plot(hx + 2, hy, "k")
        # Mandibles chomping in front
        jaw = 1 if idx in (1, 2, 5, 6) else 0
        plot(hx + 4, hy - 2 - jaw, "y")
        plot(hx + 5, hy - 1 - jaw, "w")
        plot(hx + 4, hy + 2 + jaw, "y")
        plot(hx + 5, hy + 1 + jaw, "w")
        # Tail antenna spark
        tx, ty, _ = segs[0]
        plot(tx - 3, ty - 1, "y" if pulse else "o")

        return render_pixel_grid(["".join(r) for r in grid], pal, scale=1, auto_outline=True)

    worm_frames = [make_worm_frame(i) for i in range(8)]
    worm_sheet = pack_horizontal_strip(worm_frames)
    worm_sheet.save(sprites_dir / "enemy_morris_worm_sheet.png")
    make_normal_map(worm_sheet, strength=1.4, bevel_steps=2, detail=0.22).save(
        sprites_dir / "enemy_morris_worm_sheet_n.png"
    )

    def make_seg_frame(idx: int) -> Image.Image:
        grid = [["."] * 12 for _ in range(12)]

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 12 and 0 <= y < 12:
                grid[y][x] = ch

        bob = 1 if idx in (2, 3, 6, 7) else 0
        bright = (idx % 4) in (0, 1)
        cy = 5 + bob
        for yy in range(cy - 3, cy + 4):
            for xx in range(3, 9):
                if abs(xx - 5.5) + abs(yy - cy) <= 4.2:
                    if yy <= cy - 2 or xx == 3:
                        ch = "w" if bright else "y"
                    elif yy >= cy + 2 or xx == 8:
                        ch = "d"
                    else:
                        ch = "o"
                    plot(xx, yy, ch)
        # Glowing core + dark angry pixel eye
        plot(5, cy, "w")
        plot(7, cy - 1, "k")
        # Wriggling legs
        leg_s = 1 if idx % 2 == 0 else 0
        plot(2, cy + leg_s, "y")
        plot(9, cy + (1 - leg_s), "y")
        plot(4, cy + 3, "o")
        plot(7, cy + 3, "o")
        return render_pixel_grid(["".join(r) for r in grid], pal, scale=1, auto_outline=True)

    seg_frames = [make_seg_frame(i) for i in range(8)]
    seg_sheet = pack_horizontal_strip(seg_frames)
    seg_sheet.save(sprites_dir / "enemy_morris_segment_sheet.png")
    make_normal_map(seg_sheet, strength=1.3, bevel_steps=2, detail=0.22).save(
        sprites_dir / "enemy_morris_segment_sheet_n.png"
    )


def build_scope_creepers_v2(sprites_dir: pathlib.Path) -> None:
    """2000s 32-bit Glossy Web 2.0 Scope Creepers L/M/S (48/32/24 x 8) in unified indigo->lavender."""
    configs = [
        (
            "enemy_scope_creep_large_v2_sheet.png",
            48,
            15.5,
            3,
            {
                "D": _rgba("#3730a3"),  # Deep indigo glass shadow (visible on dark floors)
                "M": _rgba("#5b4be0"),  # Electric indigo base
                "L": _rgba("#818cf8"),  # Lit periwinkle gel
                "H": _rgba("#c7d2fe"),  # Glossy top highlight
                "C": _rgba("#38f3ff"),  # Orbiting Web 2.0 cyan node
                "G": _rgba("#fde047"),  # Hostile glowing gold eyes
                "W": WHITE,             # Crisp Web 2.0 specular reflection arc
                "k": OUTLINE,
            },
        ),
        (
            "enemy_scope_creep_medium_v2_sheet.png",
            32,
            10.2,
            2,
            {
                "D": _rgba("#4338ca"),
                "M": _rgba("#7c6eff"),  # Vivid periwinkle midtone
                "L": _rgba("#a5b4fc"),
                "H": _rgba("#e0e7ff"),
                "C": _rgba("#38f3ff"),
                "G": _rgba("#fde047"),
                "W": WHITE,
                "k": OUTLINE,
            },
        ),
        (
            "enemy_scope_creep_small_v2_sheet.png",
            24,
            7.2,
            1,
            {
                "D": _rgba("#6366f1"),
                "M": _rgba("#b5a8ff"),  # Bright neon lavender midtone
                "L": _rgba("#ddd6fe"),
                "H": _rgba("#f5f3ff"),
                "C": _rgba("#6ef7ff"),
                "G": _rgba("#ff4d4d"),
                "W": WHITE,
                "k": OUTLINE,
            },
        ),
    ]

    for fname, sz, base_r, node_count, pal in configs:
        def make_frame(
            idx: int,
            size: int = sz,
            rad: float = base_r,
            nodes: int = node_count,
            p: dict[str, tuple[int, int, int, int]] = pal,
        ) -> Image.Image:
            grid = [["."] * size for _ in range(size)]

            def plot(x: int, y: int, ch: str) -> None:
                if 0 <= x < size and 0 <= y < size:
                    grid[y][x] = ch

            cx = size * 0.5 - 0.5
            cy = size * 0.5 - 0.5 + (0.6 if idx in (2, 3, 6, 7) else -0.3)
            ang_base = idx * (math.tau / 8.0)

            # Glossy Web 2.0 gel sphere with crisp top-left specular crescent & rim reflection
            for y in range(1, size - 1):
                for x in range(1, size - 1):
                    dx = x - cx
                    dy = y - cy
                    dist = math.hypot(dx, dy)
                    wobble = 0.65 * math.sin(math.atan2(dy, dx) * 3.0 + ang_base)
                    if dist <= rad + wobble:
                        norm_d = dist / max(1.0, rad)
                        # Glossy top-left aqua-gel highlight band
                        if dy < -rad * 0.22 and norm_d < 0.78 and dx < rad * 0.45:
                            ch = "W" if (dy < -rad * 0.42 and dx < rad * 0.15) else "H"
                        elif norm_d > 0.84:
                            ch = "L" if (dx + dy < 0) else "D"
                        elif dx + dy < 0:
                            ch = "L"
                        else:
                            ch = "M"
                        plot(x, y, ch)

            # Orbiting glowing "beta" spark nodes around the glossy core
            orbit_r = rad + (3.2 if size >= 32 else 2.4)
            for ni in range(nodes):
                na = ang_base + ni * (math.tau / float(nodes))
                nx = int(round(cx + math.cos(na) * orbit_r))
                ny = int(round(cy + math.sin(na) * orbit_r))
                nx = max(1, min(size - 2, nx))
                ny = max(1, min(size - 2, ny))
                plot(nx, ny, "W")
                for ddx, ddy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if 1 <= nx + ddx < size - 1 and 1 <= ny + ddy < size - 1:
                        plot(nx + ddx, ny + ddy, "C")

            # Sharp hostile eyes centered on the glossy face
            icx = int(round(cx))
            icy = int(round(cy))
            eye_sep = 4 if size == 48 else (3 if size == 32 else 2)
            for side in (-1, 1):
                ex = icx + side * eye_sep
                plot(ex, icy - 1, "k")
                plot(ex - side, icy, "k")
                plot(ex, icy, "G")
                plot(ex + side, icy, "G")
                plot(ex, icy + 1, "W" if size >= 32 else "G")
            # Glowing glitch core mouth line
            for mx in range(icx - eye_sep + 1, icx + eye_sep):
                plot(mx, icy + (3 if size == 48 else 2), "C" if (mx + idx) % 2 == 0 else "k")

            return render_pixel_grid(["".join(r) for r in grid], p, scale=1, auto_outline=True)

        frames = [make_frame(i) for i in range(8)]
        sheet = pack_horizontal_strip(frames)
        sheet.save(sprites_dir / fname)
        make_normal_map(sheet, strength=2.0, bevel_steps=3, detail=0.28).save(
            sprites_dir / fname.replace(".png", "_n.png")
        )


def build_feature_request_v2(sprites_dir: pathlib.Path) -> None:
    """2000s 32-bit Glossy Web 2.0 Feature Request 'NEW! BETA!' Starburst Badge Drone (32x32 x 8)."""
    pal = {
        "D": _rgba("#9d174d"),  # Deep magenta badge shadow
        "M": _rgba("#ec4899"),  # Vivid hot-magenta Web 2.0 body
        "P": _rgba("#f472b6"),  # Bright glossy pink highlight
        "G": _rgba("#fbbf24"),  # Gold starburst outer ring
        "Y": _rgba("#fef08a"),  # Blazing yellow specular tip
        "C": _rgba("#38f3ff"),  # Cyan aura visor glint
        "W": WHITE,             # Crisp Web 2.0 gloss reflection
        "k": OUTLINE,
    }

    def make_frame(idx: int) -> Image.Image:
        grid = [["."] * 32 for _ in range(32)]

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 32 and 0 <= y < 32:
                grid[y][x] = ch

        cx = 15.5
        cy = 15.0 + (0.8 if idx in (2, 3, 6, 7) else -0.4)
        rot = idx * (math.tau / 16.0)

        # Rotating 10-point glossy Web 2.0 starburst badge silhouette
        for y in range(2, 29):
            for x in range(2, 30):
                dx = x - cx
                dy = y - cy
                dist = math.hypot(dx, dy)
                ang = math.atan2(dy, dx) + rot
                outer_r = 10.6 + 2.4 * math.sin(ang * 10.0)
                if dist <= outer_r:
                    if dist >= outer_r - 1.8:
                        ch = "Y" if (dy < 0) else "G"
                    elif dy < -3.0 and dist < 8.5:
                        ch = "W" if (dy < -5.2 and dx < 2.0) else "P"
                    elif dx + dy < 0:
                        ch = "P" if dist < 6.5 else "M"
                    else:
                        ch = "M" if dist < 8.5 else "D"
                    plot(x, y, ch)

        # Angry glaring eyes + speed-crown chevron inside the glossy badge
        icx = int(round(cx))
        icy = int(round(cy))
        for side in (-1, 1):
            ex = icx + side * 3
            plot(ex - side, icy - 1, "k")
            plot(ex, icy - 1, "k")
            plot(ex, icy, "W")
            plot(ex + side, icy, "Y")
            plot(ex, icy + 1, "k")
        # Speed boost ">>" chevron glint beneath eyes
        for dx in (-2, 0, 2):
            plot(icx + dx, icy + 3, "C" if ((dx + idx) % 2 == 0) else "W")

        # Hovering booster sparks beneath badge
        sp_y = 28 + (1 if idx % 2 == 0 else 0)
        plot(13, sp_y, "Y")
        plot(18, sp_y, "Y")
        plot(15, sp_y + (1 if idx in (1, 2, 5, 6) else 0), "C")

        return render_pixel_grid(["".join(r) for r in grid], pal, scale=1, auto_outline=True)

    frames = [make_frame(i) for i in range(8)]
    sheet = pack_horizontal_strip(frames)
    sheet.save(sprites_dir / "enemy_feature_request_v2_sheet.png")
    make_normal_map(sheet, strength=2.0, bevel_steps=3, detail=0.28).save(
        sprites_dir / "enemy_feature_request_v2_sheet_n.png"
    )


def main() -> int:
    repo_root = SCRIPT_DIR.parent.parent
    sprites_dir = repo_root / "game" / "assets" / "sprites"
    sprites_dir.mkdir(parents=True, exist_ok=True)

    build_melissa_macro(sprites_dir)
    build_table_golem(sprites_dir)
    build_morris_worm(sprites_dir)
    build_scope_creepers_v2(sprites_dir)
    build_feature_request_v2(sprites_dir)
    print("Generated v0.5.0 Era Enemy Roster sheets & normal maps successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
