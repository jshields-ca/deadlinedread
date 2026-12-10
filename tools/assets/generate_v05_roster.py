#!/usr/bin/env python3
"""Generate v0.5.0 Multi-Layer 3D Era Enemy Roster sheets (8 frames each) + _n, _m, _e maps.

Uses true part-aware 3D geometry normals (LayerCanvas, ZERO outer bubble-bevel), metallic/AO
material masks (_m.png), and self-lit unshaded emissive layers (_e.png):
- 1980s 8-bit (integer 2x): Morris Worm ('88) (20x20 x 8) & Morris Segment (12x12 x 8)
- 1990s 16-bit VGA (1x): Melissa Macro ('99) (32x32 x 8) & Nested <TABLE> Golem (48x48 x 8)
- 2000s 32-bit Glossy Web 2.0 (1x): Scope Creepers L/M/S (48/32/24 x 8) & Feature Request (32x32 x 8)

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

from generate_hibit_slice import BAYER_2X2  # noqa: E402
from generate_pixel_assets import OUTLINE, WHITE, _rgba  # noqa: E402
from multilayer_utils import LayerCanvas, save_multilayer_strip  # noqa: E402


def build_melissa_macro(sprites_dir: pathlib.Path) -> None:
    """1990s 16-bit Melissa Macro ('99): curved Word-doc + angled wings + emissive ! badge (32x32 x 8)."""
    pal = {
        "W": _rgba("#f8fafc"),  # Crisp white paper highlight
        "P": _rgba("#dbeafe"),  # Ice-blue paper midtone
        "S": _rgba("#93c5fd"),  # Paper fold shadow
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

    def make_frame(idx: int) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
        c = LayerCanvas(32, 32)
        bob = 1 if idx in (1, 2, 5, 6) else 0
        flap = [-1, 0, 1, 2, 1, 0, -1, -1][idx]
        warn_bright = (idx % 4) in (0, 1)

        # Angled fluttering paper wings (true tilted plane normals!)
        w_ny = -flap * 0.22
        for wy in range(10 + bob + flap, 18 + bob + flap):
            for wx, ch, nx in (
                (3, "W" if wy < 14 + bob + flap else "P", -0.72),
                (4, "P", -0.52), (5, "S", -0.30),
                (28, "W" if wy < 14 + bob + flap else "P", 0.72),
                (27, "P", 0.52), (26, "S", 0.30),
            ):
                c.plot(wx, wy, ch)
                c.set_n(wx, wy, nx, w_ny)
                c.set_m(wx, wy, metal=0.05, ao=0.95)

        # Gently curved Word-doc sheet body (horizontal paper bow cylinder)
        c.fill_cylinder_x(6, 25, 4 + bob, 26 + bob, ny=0.08, strength=0.45, metal=0.05, ao=1.0)
        for y in range(4 + bob, 27 + bob):
            for x in range(6, 26):
                if x >= 21 and y <= 8 + bob and (x - 21) + (8 + bob - y) > 4:
                    continue
                if y <= 8 + bob and x < 21:
                    col = "C" if y == 4 + bob or x == 6 else "B"
                    c.set_m(x, y, metal=0.35, ao=1.0)
                elif x >= 21 and y <= 8 + bob:
                    col = "S"
                    c.set_n(x, y, 0.55, 0.55)  # Folded dog-ear normal!
                    c.set_m(x, y, metal=0.10, ao=0.82)
                elif x == 6 or y == 4 + bob:
                    col = "W"
                elif x == 25 or y >= 25 + bob:
                    col = "S"
                else:
                    grad = ((x - 6) + (y - 4 - bob)) / 42.0
                    thresh = (BAYER_2X2[y & 1][x & 1] + 0.5) / 4.0
                    col = "P" if grad > thresh * 0.7 + 0.2 else "W"
                c.plot(x, y, col)

        for wx, wy in ((8, 5), (8, 6), (9, 7), (10, 6), (11, 7), (12, 5), (12, 6)):
            c.eplot(wx, wy + bob, "w")
        for lx in range(15, 20):
            c.plot(lx, 6 + bob, "C")

        # Emissive glaring crimson eyes
        ey = 12 + bob
        for bx in (9, 10, 11, 20, 21, 22):
            c.plot(bx, ey - 1, "k")
        c.plot(12, ey, "k")
        c.plot(19, ey, "k")
        for ex in (9, 10, 11, 20, 21, 22):
            c.plot(ex, ey + 1, "w")
            c.eplot(ex, ey + 2, "R")
        c.eplot(10, ey + 1, "R")
        c.eplot(21, ey + 1, "R")
        c.plot(11, ey + 2, "k")
        c.plot(20, ey + 2, "k")

        # Recessed chattering paper-shredder jaw with AO
        jaw_open = 1 if idx in (2, 3, 6, 7) else 0
        for mx in range(9, 23):
            c.plot(mx, 18 + bob, "k")
            c.set_m(mx, 18 + bob, ao=0.55)
            c.plot(mx, 19 + bob, "W" if (mx + idx) % 2 == 0 else "r")
            c.set_m(mx, 19 + bob, ao=0.65)
            if jaw_open:
                c.plot(mx, 20 + bob, "k" if mx % 2 else "R")
                c.set_m(mx, 20 + bob, ao=0.55)

        for lx in range(9, 17):
            c.plot(lx, 23 + bob, "D")

        # Emissive flashing Macro Warning "!" triangle badge on lower right
        ty0 = 18 + bob
        for row in range(9):
            hw = row // 2 + 1
            for dx in range(-hw, hw + 1):
                tx = 23 + dx
                ty = ty0 + row
                if abs(dx) == hw or row == 8:
                    c.eplot(tx, ty, "O" if warn_bright else "r")
                else:
                    c.eplot(tx, ty, "Y" if warn_bright else "O")
        for iy in range(ty0 + 2, ty0 + 6):
            c.plot(23, iy, "k")
        c.plot(23, ty0 + 7, "k")

        return c.to_images(pal, auto_outline=True)

    save_multilayer_strip([make_frame(i) for i in range(8)], sprites_dir / "enemy_melissa_macro_sheet.png")


def build_table_golem(sprites_dir: pathlib.Path) -> None:
    """1990s 16-bit Nested <TABLE> Golem (48x48 x 8): 3D beveled table cells, metallic treads, emissive visor."""
    pal = {
        "W": _rgba("#f1f5f9"),  # Crisp raised Win95 table cell highlight
        "S": _rgba("#cbd5e1"),  # Silver-gray Win95 bevel midtone
        "G": _rgba("#64748b"),  # Lifted steel shadow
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

    def make_frame(idx: int) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
        c = LayerCanvas(48, 48)

        def rect(x0: int, y0: int, x1: int, y1: int, ch: str) -> None:
            for yy in range(y0, y1 + 1):
                for xx in range(x0, x1 + 1):
                    c.plot(xx, yy, ch)

        def cell(x0: int, y0: int, x1: int, y1: int, fill: str, metal: float = 0.55) -> None:
            c.fill_box_3d(x0, y0, x1, y1, bevel=2, metal=metal, ao=1.0)
            rect(x0, y0, x1, y1, fill)
            rect(x0, y0, x1, y0, "W")
            rect(x0, y0, x0, y1, "W")
            rect(x0, y1, x1, y1, "D")
            rect(x1, y0, x1, y1, "D")

        stomp = 1 if idx in (1, 2, 5, 6) else 0
        l_tread_dy = -1 if idx in (0, 1, 2, 3) else 1
        r_tread_dy = 1 if idx in (0, 1, 2, 3) else -1
        siren_on = (idx % 4) in (0, 1)
        spacer_glow = "C" if (idx % 2 == 0) else "c"

        # Top blinking emissive alert siren beacon
        c.fill_box_3d(19, 3 + stomp, 28, 7 + stomp, bevel=1, metal=0.65)
        rect(19, 4 + stomp, 28, 7 + stomp, "S")
        for sy in range(3 + stomp, 7 + stomp):
            for sx in range(20, 28):
                if siren_on:
                    c.eplot(sx, sy, "R")
                else:
                    c.plot(sx, sy, "v")
        if siren_on:
            for sy in range(4 + stomp, 6 + stomp):
                for sx in range(22, 26):
                    c.eplot(sx, sy, "Y")
            c.eplot(23, 4 + stomp, "w")

        # Main outer <TABLE border="3"> colossus frame + metallic silver trim
        cell(10, 8 + stomp, 37, 36 + stomp, "S", metal=0.75)
        cell(12, 10 + stomp, 35, 34 + stomp, "V", metal=0.35)

        # Recessed <TH> angry visor cell with AO + emissive scanning eyes
        cell(14, 12 + stomp, 33, 19 + stomp, "D", metal=0.45)
        rect(15, 13 + stomp, 32, 18 + stomp, "k")
        for vy in range(13 + stomp, 19 + stomp):
            for vx in range(15, 33):
                c.set_m(vx, vy, metal=0.1, ao=0.55)
        eye_shift = -1 if idx in (1, 2) else (1 if idx in (5, 6) else 0)
        for ex0 in (17 + eye_shift, 26 + eye_shift):
            for ey in range(14 + stomp, 18 + stomp):
                for ex in range(ex0, ex0 + 5):
                    c.eplot(ex, ey, "R")
            c.eplot(ex0 + 1, 15 + stomp, "Y")
            c.eplot(ex0 + 1, 14 + stomp, "w")

        # Nested <TD> chest armor plates with true individual 3D bevels & emissive spacer-GIF seams
        cell(14, 21 + stomp, 22, 32 + stomp, "V", metal=0.45)
        rect(15, 22 + stomp, 18, 25 + stomp, "L")
        cell(25, 21 + stomp, 33, 32 + stomp, "v", metal=0.45)
        rect(26, 22 + stomp, 29, 25 + stomp, "V")
        for sy in range(21 + stomp, 33 + stomp):
            c.eplot(23, sy, spacer_glow)
            c.eplot(24, sy, spacer_glow)
        cell(16, 25 + stomp, 20, 30 + stomp, "C" if siren_on else "c", metal=0.6)
        cell(27, 25 + stomp, 31, 30 + stomp, "c" if siren_on else "C", metal=0.6)
        if siren_on:
            for y in range(26 + stomp, 30 + stomp):
                for x in range(17, 20):
                    c.eplot(x, y, "C")
        else:
            for y in range(26 + stomp, 30 + stomp):
                for x in range(28, 31):
                    c.eplot(x, y, "C")

        # Heavy cylindrical/beveled side arm pauldrons
        arm_l = stomp + (1 if idx in (4, 5, 6, 7) else 0)
        arm_r = stomp + (1 if idx in (0, 1, 2, 3) else 0)
        cell(4, 14 + arm_l, 9, 32 + arm_l, "S", metal=0.70)
        rect(5, 16 + arm_l, 8, 29 + arm_l, "V")
        rect(5, 16 + arm_l, 6, 20 + arm_l, "L")
        c.eplot(9, 22 + arm_l, spacer_glow)

        cell(38, 14 + arm_r, 43, 32 + arm_r, "S", metal=0.70)
        rect(39, 16 + arm_r, 42, 29 + arm_r, "v")
        rect(39, 16 + arm_r, 40, 20 + arm_r, "V")
        c.eplot(38, 22 + arm_r, spacer_glow)

        # Metallic steel treads at bottom
        for tx0, tx1, tdy in ((10, 21, l_tread_dy), (26, 37, r_tread_dy)):
            ty0 = 37 + tdy
            ty1 = 43 + tdy
            c.fill_box_3d(tx0, ty0, tx1, ty1, bevel=1, metal=0.78, ao=0.95)
            rect(tx0, ty0, tx1, ty1, "G")
            rect(tx0, ty0, tx1, ty0, "S")
            rect(tx0, ty1, tx1, ty1, "D")
            for cleat_x in range(tx0 + 1 + (idx % 2), tx1, 3):
                rect(cleat_x, ty0 + 1, cleat_x + 1, ty1 - 1, "W" if cleat_x < tx0 + 6 else "S")

        return c.to_images(pal, auto_outline=True)

    save_multilayer_strip([make_frame(i) for i in range(8)], sprites_dir / "enemy_table_golem_sheet.png")


def build_morris_worm(sprites_dir: pathlib.Path) -> None:
    """1980s 8-bit Morris Worm ('88) (20x20 x 8 @ 2x) + Morris Segment (12x12 x 8 @ 2x) with 3D sphere links."""
    pal = {
        "d": _rgba("#b45309"),  # Deep amber phosphor bevel
        "o": _rgba("#ff7a00"),  # Vivid CRT amber-orange midtone
        "y": _rgba("#ffe066"),  # Bright amber-gold highlight
        "w": _rgba("#fff8d6"),  # Blazing phosphor white-gold core
        "k": OUTLINE,           # Crisp 1px outline & dark eyes
    }

    def make_worm_frame(idx: int) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
        c = LayerCanvas(20, 20)
        phase = idx * (math.tau / 8.0)
        pulse = (idx % 4) in (0, 1)

        segs = [
            (4, int(round(11 + math.sin(phase - 1.6) * 2.0)), 3),
            (9, int(round(10 + math.sin(phase - 0.8) * 2.0)), 4),
            (14, int(round(9 + math.sin(phase) * 1.5)), 4),
        ]
        for s_idx, (cx, cy, rad) in enumerate(segs):
            # True 3D spherical segment normal per link!
            c.fill_sphere_3d(cx, cy, rad + 0.5, rad + 0.5, strength=0.78, metal=0.25, ao=1.0)
            for yy in range(cy - rad, cy + rad + 1):
                for xx in range(cx - rad, cx + rad + 1):
                    if abs(xx - cx) + abs(yy - cy) <= rad + 1:
                        if yy <= cy - rad + 1 or xx <= cx - rad + 1:
                            ch = "w" if (s_idx == 2 and pulse) else "y"
                        elif yy >= cy + rad - 1 or xx >= cx + rad - 1:
                            ch = "d"
                        else:
                            ch = "o"
                        c.plot(xx, yy, ch)
            if s_idx < 2:
                c.eplot(cx, cy, "w" if pulse else "y")
                c.plot(cx, cy + rad + 1, "y" if ((idx + s_idx) % 2 == 0) else "o")

        hx, hy, _ = segs[2]
        c.plot(hx - 1, hy - 1, "k")
        c.plot(hx, hy - 1, "k")
        c.eplot(hx + 1, hy - 1, "w")
        c.plot(hx + 2, hy - 1, "k")
        c.plot(hx + 2, hy, "k")
        jaw = 1 if idx in (1, 2, 5, 6) else 0
        c.plot(hx + 4, hy - 2 - jaw, "y")
        c.eplot(hx + 5, hy - 1 - jaw, "w")
        c.plot(hx + 4, hy + 2 + jaw, "y")
        c.eplot(hx + 5, hy + 1 + jaw, "w")
        tx, ty, _ = segs[0]
        c.eplot(tx - 3, ty - 1, "y" if pulse else "o")

        return c.to_images(pal, auto_outline=True)

    save_multilayer_strip([make_worm_frame(i) for i in range(8)], sprites_dir / "enemy_morris_worm_sheet.png")

    def make_seg_frame(idx: int) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
        c = LayerCanvas(12, 12)
        bob = 1 if idx in (2, 3, 6, 7) else 0
        bright = (idx % 4) in (0, 1)
        cy = 5 + bob
        c.fill_sphere_3d(5.5, cy, 3.5, 3.5, strength=0.75, metal=0.25, ao=1.0)
        for yy in range(cy - 3, cy + 4):
            for xx in range(3, 9):
                if abs(xx - 5.5) + abs(yy - cy) <= 4.2:
                    if yy <= cy - 2 or xx == 3:
                        ch = "w" if bright else "y"
                    elif yy >= cy + 2 or xx == 8:
                        ch = "d"
                    else:
                        ch = "o"
                    c.plot(xx, yy, ch)
        c.eplot(5, cy, "w")
        c.plot(7, cy - 1, "k")
        leg_s = 1 if idx % 2 == 0 else 0
        c.plot(2, cy + leg_s, "y")
        c.plot(9, cy + (1 - leg_s), "y")
        c.plot(4, cy + 3, "o")
        c.plot(7, cy + 3, "o")
        return c.to_images(pal, auto_outline=True)

    save_multilayer_strip([make_seg_frame(i) for i in range(8)], sprites_dir / "enemy_morris_segment_sheet.png")


def build_scope_creepers_v2(sprites_dir: pathlib.Path) -> None:
    """2000s 32-bit Glossy Web 2.0 Scope Creepers L/M/S (48/32/24 x 8): true 3D glass spheres + emissive nodes."""
    configs = [
        (
            "enemy_scope_creep_large_v2_sheet.png",
            48,
            15.5,
            3,
            {
                "D": _rgba("#3730a3"),
                "M": _rgba("#5b4be0"),
                "L": _rgba("#818cf8"),
                "H": _rgba("#c7d2fe"),
                "C": _rgba("#38f3ff"),
                "G": _rgba("#fde047"),
                "W": WHITE,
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
                "M": _rgba("#7c6eff"),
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
                "M": _rgba("#b5a8ff"),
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
        ) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
            c = LayerCanvas(size, size)
            cx = size * 0.5 - 0.5
            cy = size * 0.5 - 0.5 + (0.6 if idx in (2, 3, 6, 7) else -0.3)
            ang_base = idx * (math.tau / 8.0)

            # High-specular glossy 3D Web 2.0 glass sphere normal!
            c.fill_sphere_3d(cx, cy, rad + 0.8, rad + 0.8, strength=0.88, metal=0.82, ao=1.0)
            for y in range(1, size - 1):
                for x in range(1, size - 1):
                    dx = x - cx
                    dy = y - cy
                    dist = math.hypot(dx, dy)
                    wobble = 0.65 * math.sin(math.atan2(dy, dx) * 3.0 + ang_base)
                    if dist <= rad + wobble:
                        norm_d = dist / max(1.0, rad)
                        if dy < -rad * 0.22 and norm_d < 0.78 and dx < rad * 0.45:
                            ch = "W" if (dy < -rad * 0.42 and dx < rad * 0.15) else "H"
                        elif norm_d > 0.84:
                            ch = "L" if (dx + dy < 0) else "D"
                        elif dx + dy < 0:
                            ch = "L"
                        else:
                            ch = "M"
                        c.plot(x, y, ch)

            # Emissive orbiting cyan "beta" spark nodes
            orbit_r = rad + (3.2 if size >= 32 else 2.4)
            for ni in range(nodes):
                na = ang_base + ni * (math.tau / float(nodes))
                nx = max(1, min(size - 2, int(round(cx + math.cos(na) * orbit_r))))
                ny = max(1, min(size - 2, int(round(cy + math.sin(na) * orbit_r))))
                c.eplot(nx, ny, "W")
                for ddx, ddy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if 1 <= nx + ddx < size - 1 and 1 <= ny + ddy < size - 1:
                        c.eplot(nx + ddx, ny + ddy, "C")

            # Emissive hostile eyes & glitch mouth
            icx = int(round(cx))
            icy = int(round(cy))
            eye_sep = 4 if size == 48 else (3 if size == 32 else 2)
            for side in (-1, 1):
                ex = icx + side * eye_sep
                c.plot(ex, icy - 1, "k")
                c.plot(ex - side, icy, "k")
                c.eplot(ex, icy, "G")
                c.eplot(ex + side, icy, "G")
                c.eplot(ex, icy + 1, "W" if size >= 32 else "G")
            for mx in range(icx - eye_sep + 1, icx + eye_sep):
                if (mx + idx) % 2 == 0:
                    c.eplot(mx, icy + (3 if size == 48 else 2), "C")
                else:
                    c.plot(mx, icy + (3 if size == 48 else 2), "k")

            return c.to_images(p, auto_outline=True)

        save_multilayer_strip([make_frame(i) for i in range(8)], sprites_dir / fname)


def build_feature_request_v2(sprites_dir: pathlib.Path) -> None:
    """2000s 32-bit Glossy Web 2.0 Feature Request Starburst Badge Drone (32x32 x 8): 3D dome + metallic gold."""
    pal = {
        "D": _rgba("#9d174d"),
        "M": _rgba("#ec4899"),
        "P": _rgba("#f472b6"),
        "G": _rgba("#fbbf24"),
        "Y": _rgba("#fef08a"),
        "C": _rgba("#38f3ff"),
        "W": WHITE,
        "k": OUTLINE,
    }

    def make_frame(idx: int) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
        c = LayerCanvas(32, 32)
        cx = 15.5
        cy = 15.0 + (0.8 if idx in (2, 3, 6, 7) else -0.4)
        rot = idx * (math.tau / 16.0)

        # 3D glossy dome center + metallic gold starburst rays
        c.fill_sphere_3d(cx, cy, 12.5, 12.5, strength=0.80, metal=0.55, ao=1.0)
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
                        c.set_m(x, y, metal=0.95, ao=1.0)
                    elif dy < -3.0 and dist < 8.5:
                        ch = "W" if (dy < -5.2 and dx < 2.0) else "P"
                        c.set_m(x, y, metal=0.75, ao=1.0)
                    elif dx + dy < 0:
                        ch = "P" if dist < 6.5 else "M"
                    else:
                        ch = "M" if dist < 8.5 else "D"
                    c.plot(x, y, ch)

        icx = int(round(cx))
        icy = int(round(cy))
        for side in (-1, 1):
            ex = icx + side * 3
            c.plot(ex - side, icy - 1, "k")
            c.plot(ex, icy - 1, "k")
            c.eplot(ex, icy, "W")
            c.eplot(ex + side, icy, "Y")
            c.plot(ex, icy + 1, "k")
        for dx in (-2, 0, 2):
            c.eplot(icx + dx, icy + 3, "C" if ((dx + idx) % 2 == 0) else "W")

        sp_y = 28 + (1 if idx % 2 == 0 else 0)
        c.eplot(13, sp_y, "Y")
        c.eplot(18, sp_y, "Y")
        c.eplot(15, sp_y + (1 if idx in (1, 2, 5, 6) else 0), "C")

        return c.to_images(pal, auto_outline=True)

    save_multilayer_strip([make_frame(i) for i in range(8)], sprites_dir / "enemy_feature_request_v2_sheet.png")


def main() -> int:
    repo_root = SCRIPT_DIR.parent.parent
    sprites_dir = repo_root / "game" / "assets" / "sprites"
    sprites_dir.mkdir(parents=True, exist_ok=True)

    build_melissa_macro(sprites_dir)
    build_table_golem(sprites_dir)
    build_morris_worm(sprites_dir)
    build_scope_creepers_v2(sprites_dir)
    build_feature_request_v2(sprites_dir)
    print("Generated v0.5.0 Multi-Layer 3D Era Enemy Roster sheets successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
