#!/usr/bin/env python3
"""Generate v0.5.0 Multi-Layer 3D Powerups v2 animated 32x32 x 8 sheets (_n/_m/_e).

Covers all remaining 6 arena powerups + Boss Patch Chest under Art Direction v2 multi-layer
& dark+light contrast rules:
- pickup_green_tea_sheet: 3D cylindrical glazed porcelain mug + emissive rising mint steam
- pickup_espresso_sheet: 3D tapered espresso cup & saucer + emissive lightning & golden steam
- pickup_magnet_sheet: 3D curved U-magnet with metallic chrome poles + emissive electric arc
- pickup_construction_sheet: true 3D cone normals + reflective stripes + emissive top beacon
- pickup_marquee_sheet: 3D beveled cyan ticker + emissive scrolling >>> chevrons & chase bulbs
- pickup_purge_sheet: 3D cylindrical crimson canister + chrome cap + emissive rm -rf X core
- pickup_chest_sheet: 3D barrel-domed lid + metallic gold trim + emissive arcane-cyan crystal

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

from generate_pixel_assets import OUTLINE, WHITE, _rgba  # noqa: E402
from multilayer_utils import LayerCanvas, save_multilayer_strip  # noqa: E402


def _add_glint_ml(lc: LayerCanvas, idx: int, glint_ch: str = "W") -> None:
    """Apply a crisp self-lit diagonal white glint sweep across non-empty pixels on frames 6–7."""
    if idx not in (6, 7):
        return
    diag = 25 if idx == 6 else 34
    for y in range(2, 30):
        for x in range(2, 30):
            if lc.grid[y][x] != "." and abs((x + y) - diag) <= 1:
                lc.eplot(x, y, glint_ch)
    sx, sy = (24, 7) if idx == 6 else (8, 10)
    for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
        if 1 <= sx + dx < 31 and 1 <= sy + dy < 31:
            lc.eplot(sx + dx, sy + dy, glint_ch)


def build_green_tea(sprites_dir: pathlib.Path) -> None:
    """32x32 x 8 multi-layer 3D steaming ceramic Green Tea mug."""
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

    def make_frame(idx: int) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
        lc = LayerCanvas(32, 32)
        bob = 1 if idx in (2, 3, 6, 7) else 0

        # 3D cylindrical glazed porcelain mug body (x=7..22, y=12..26)
        lc.fill_cylinder_x(7, 22, 12 + bob, 26 + bob, ny=0.0, strength=0.78, metal=0.46, ao=1.0)
        for y in range(12 + bob, 27 + bob):
            for x in range(7, 23):
                if y == 12 + bob:
                    ch = "C" if x < 18 else "S"
                    lc.set_n(x, y, (x - 14.5) * 0.05, 0.72)
                elif y == 13 + bob and 9 <= x <= 20:
                    ch = "L" if x < 15 else "G"
                    lc.set_n(x, y, 0.0, 0.75)
                    lc.set_m(x, y, metal=0.62, ao=0.92)
                elif 17 + bob <= y <= 23 + bob:
                    ch = "L" if x <= 9 else ("T" if x >= 20 else "G")
                elif x <= 9:
                    ch = "C"
                elif x >= 20 or y == 26 + bob:
                    ch = "D"
                    if y == 26 + bob:
                        lc.set_n(x, y, (x - 14.5) * 0.05, -0.55)
                        lc.set_m(x, y, ao=0.84)
                else:
                    ch = "S"
                lc.plot(x, y, ch)

        # Emissive tea leaf emblem on center green band
        for lx, ly in ((14, 19), (15, 19), (13, 20), (14, 20), (15, 20), (14, 21), (13, 22)):
            lc.eplot(lx, ly + bob, "W" if ly == 19 else "C")

        # 3D ceramic handle on right (x=23..25, y=15..23)
        for hy in range(15 + bob, 24 + bob):
            lc.plot(25, hy, "S" if hy < 21 + bob else "D")
            lc.set_n(25, hy, 0.72, 0.35 if hy < 18 + bob else (-0.35 if hy > 21 + bob else 0.0))
            lc.set_m(25, hy, metal=0.45, ao=0.95)
            if hy in (15 + bob, 23 + bob):
                ny_h = 0.60 if hy == 15 + bob else -0.60
                for hx in (23, 24):
                    lc.plot(hx, hy, "C")
                    lc.set_n(hx, hy, 0.35, ny_h)
                    lc.set_m(hx, hy, metal=0.45, ao=0.95)

        # Self-lit animated rising mint steam wisps
        for s_i, sx in enumerate((11, 15, 19)):
            sy0 = 10 + bob - ((idx + s_i * 2) % 5)
            for dy in range(4):
                yy = sy0 - dy
                if 2 <= yy <= 10 + bob:
                    ox = sx + (1 if ((dy + idx + s_i) % 2 == 0) else 0)
                    lc.eplot(ox, yy, "W" if dy == 0 else "L")

        _add_glint_ml(lc, idx)
        return lc.to_images(pal, auto_outline=True)

    save_multilayer_strip([make_frame(i) for i in range(8)], sprites_dir / "pickup_green_tea_sheet.png")


def build_espresso(sprites_dir: pathlib.Path) -> None:
    """32x32 x 8 multi-layer 3D Espresso Shot cup with golden crema & electric steam."""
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

    def make_frame(idx: int) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
        lc = LayerCanvas(32, 32)
        bob = 1 if idx in (2, 3, 6, 7) else 0

        # Curved porcelain saucer base (x=5..26, y=25..26)
        for x in range(5, 27):
            u = (x - 15.5) / 10.5
            lc.plot(x, 25 + bob, "C" if x < 18 else "S")
            lc.set_n(x, 25 + bob, u * 0.45, 0.58)
            lc.set_m(x, 25 + bob, metal=0.52, ao=0.92 if 9 <= x <= 21 else 1.0)
            lc.plot(x, 26 + bob, "S" if x < 20 else "D")
            lc.set_n(x, 26 + bob, u * 0.52, -0.55)
            lc.set_m(x, 26 + bob, metal=0.45, ao=0.82)

        # Tapered 3D cylindrical espresso cup (x=7..22, y=13..24)
        for y in range(13 + bob, 25 + bob):
            inset = max(0, (y - (18 + bob)) // 2)
            x0 = 7 + inset
            x1 = 22 - inset
            cx = (x0 + x1) * 0.5
            hw = max(1.0, (x1 - x0) * 0.5)
            for x in range(x0, x1 + 1):
                u = (x - cx) / hw
                if y == 13 + bob:
                    ch = "C"
                    lc.set_n(x, y, u * 0.45, 0.72)
                    lc.set_m(x, y, metal=0.55, ao=1.0)
                elif y == 14 + bob and 9 <= x <= 20:
                    ch = "Y" if x < 14 else "A"
                    lc.set_n(x, y, 0.0, 0.74)
                    lc.set_m(x, y, metal=0.60, ao=0.92)
                elif 16 + bob <= y <= 21 + bob and 9 + inset <= x <= 20 - inset:
                    ch = "A" if y == 16 + bob else "B"
                    lc.set_n(x, y, u * 0.76, -0.06)
                    lc.set_m(x, y, metal=0.48, ao=0.96)
                elif x <= 9 + inset:
                    ch = "C"
                    lc.set_n(x, y, u * 0.80, -0.05)
                    lc.set_m(x, y, metal=0.52, ao=1.0)
                elif x >= 20 - inset:
                    ch = "D"
                    lc.set_n(x, y, u * 0.80, -0.10)
                    lc.set_m(x, y, metal=0.48, ao=0.90)
                else:
                    ch = "S"
                    lc.set_n(x, y, u * 0.76, -0.08)
                    lc.set_m(x, y, metal=0.50, ao=0.96)
                lc.plot(x, y, ch)

        # Porcelain cup handle (x=23..25, y=15..22)
        for hy in range(15 + bob, 23 + bob):
            lc.plot(25, hy, "S")
            lc.set_n(25, hy, 0.74, 0.30 if hy < 18 + bob else -0.30)
            lc.set_m(25, hy, metal=0.50, ao=0.95)
            if hy in (15 + bob, 22 + bob):
                for hx in (23, 24):
                    lc.plot(hx, hy, "C")
                    lc.set_n(hx, hy, 0.35, 0.55 if hy == 15 + bob else -0.55)
                    lc.set_m(hx, hy, metal=0.50, ao=0.95)

        # Emissive lightning bolt badge on cup front
        for bx, by in ((15, 17), (14, 18), (15, 18), (16, 18), (15, 19), (14, 20)):
            lc.eplot(bx, by + bob, "Y" if (idx % 2 == 0) else "W")

        # Self-lit rising golden energy steam wisps
        for s_i, sx in enumerate((11, 15, 19)):
            sy0 = 11 + bob - ((idx + s_i * 3) % 5)
            for dy in range(4):
                yy = sy0 - dy
                if 2 <= yy <= 11 + bob:
                    ox = sx + (1 if ((dy + idx) % 2 == 0) else -1 if dy == 2 else 0)
                    lc.eplot(ox, yy, "W" if dy == 0 else ("Y" if dy == 1 else "A"))

        _add_glint_ml(lc, idx)
        return lc.to_images(pal, auto_outline=True)

    save_multilayer_strip([make_frame(i) for i in range(8)], sprites_dir / "pickup_espresso_sheet.png")


def build_magnet(sprites_dir: pathlib.Path) -> None:
    """32x32 x 8 multi-layer 3D Data Pull horseshoe magnet with metallic chrome poles & electric arc."""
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

    def make_frame(idx: int) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
        lc = LayerCanvas(32, 32)
        bob = 1 if idx in (2, 3, 6, 7) else 0

        for y in range(7 + bob, 27 + bob):
            for x in range(7, 25):
                dx = x - 15.5
                if y < 18 + bob:
                    in_left = 7 <= x <= 12
                    in_right = 19 <= x <= 24
                    if not (in_left or in_right):
                        continue
                    arm_cx = 9.5 if in_left else 21.5
                    u = (x - arm_cx) / 2.6
                    if y <= 11 + bob:
                        ch = "W" if x in (7, 19) else ("S" if (in_left and x < 11) or (in_right and x < 23) else "M")
                        ny_p = 0.65 if y == 7 + bob else 0.08
                        lc.set_n(x, y, u * 0.72, ny_p)
                        lc.set_m(x, y, metal=0.95, ao=1.0)
                    elif y == 12 + bob:
                        ch = "R"
                        lc.set_n(x, y, u * 0.70, 0.0)
                        lc.set_m(x, y, metal=0.55, ao=0.90)
                    else:
                        ch = "H" if x in (7, 19) else ("B" if x in (12, 24) else "C")
                        lc.set_n(x, y, u * 0.72, 0.0)
                        lc.set_m(x, y, metal=0.60, ao=0.98)
                    lc.plot(x, y, ch)
                else:
                    dy = y - (17.5 + bob)
                    d = math.hypot(dx, dy)
                    if 3.5 <= d <= 9.0:
                        if d <= 4.6 or dx < -5.5:
                            ch = "H"
                        elif d >= 7.8 and dx > 0:
                            ch = "B"
                        else:
                            ch = "C"
                        lc.plot(x, y, ch)
                        # Torus-tube normal around curved bottom arch (centerline radius ~ 6.25)
                        tube_off = (d - 6.25) / 2.8
                        rad_x = dx / max(0.5, d)
                        rad_y = dy / max(0.5, d)
                        lc.set_n(x, y, max(-0.85, min(0.85, rad_x * tube_off * 0.82)), max(-0.85, min(0.85, -rad_y * tube_off * 0.82)))
                        lc.set_m(x, y, metal=0.62, ao=0.96)

        # Self-lit crackling electric cyan/yellow arc jumping between the chrome poles
        arc_y = 7 + bob + (1 if idx % 2 == 0 else -1)
        for ax in range(13, 19):
            ay = arc_y + (1 if ((ax + idx) % 3 == 0) else (-1 if ((ax + idx) % 3 == 1) else 0))
            lc.eplot(ax, ay, "W" if ax in (15, 16) else ("Y" if (ax + idx) % 2 == 0 else "H"))

        # Self-lit outer magnetic field waves
        if (idx % 4) in (0, 1):
            lc.eplot(5, 9 + bob, "H")
            lc.eplot(4, 11 + bob, "C")
            lc.eplot(26, 9 + bob, "H")
            lc.eplot(27, 11 + bob, "C")

        _add_glint_ml(lc, idx)
        return lc.to_images(pal, auto_outline=True)

    save_multilayer_strip([make_frame(i) for i in range(8)], sprites_dir / "pickup_magnet_sheet.png")


def build_construction(sprites_dir: pathlib.Path) -> None:
    """32x32 x 8 multi-layer 3D Under Construction cone with reflective stripes & blinking beacon."""
    pal = {
        "W": WHITE,
        "Y": _rgba("#fde047"),  # Blazing hazard yellow & beacon
        "O": _rgba("#fb923c"),  # Bright safety orange midtone
        "D": _rgba("#ea580c"),  # Deep safety orange bevel
        "S": _rgba("#cbd5e1"),  # Reflective silver-white stripe
        "B": _rgba("#475569"),  # Lifted slate base pad
        "k": OUTLINE,
    }

    def make_frame(idx: int) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
        lc = LayerCanvas(32, 32)
        bob = 1 if idx in (2, 3, 6, 7) else 0
        flash_on = (idx % 4) in (0, 1)

        # Self-lit flashing amber warning beacon at apex (y=5..7)
        for by in range(5 + bob, 8 + bob):
            for bx in range(14, 18):
                ch = "W" if (flash_on and bx in (15, 16) and by == 6 + bob) else ("Y" if flash_on else "O")
                if flash_on:
                    lc.eplot(bx, by, ch)
                else:
                    lc.plot(bx, by, ch)
        lc.fill_sphere_3d(15.5, 6.0 + bob, 2.2, 1.8, strength=0.75, metal=0.55, ao=1.0)
        if flash_on:
            for rx, ry in ((11, 5), (20, 5), (15, 3), (16, 3)):
                lc.eplot(rx, ry + bob, "Y")

        # True 3D traffic cone geometry (nx sweeps across cone width, ny tilts upward +0.38)
        for row in range(16):
            yy = 8 + bob + row
            hw = 2 + (row * 8) // 15
            for dx in range(-hw, hw + 1):
                xx = 15 + dx
                is_stripe = row in (4, 5, 10, 11)
                if is_stripe:
                    ch = "W" if dx < 0 else "S"
                elif dx <= -hw + 2:
                    ch = "Y"
                elif dx >= hw - 2:
                    ch = "D"
                else:
                    ch = "O"
                lc.plot(xx, yy, ch)
                u = dx / max(1.0, float(hw))
                lc.set_n(xx, yy, max(-0.84, min(0.84, u * 0.80)), 0.38)
                lc.set_m(xx, yy, metal=0.78 if is_stripe else 0.18, ao=0.92 if row == 15 else 1.0)

        # Beveled 3D hazard-striped base plate (x=5..26, y=24..26)
        lc.fill_box_3d(5, 24 + bob, 26, 26 + bob, bevel=1, metal=0.28, ao=0.95)
        for x in range(5, 27):
            lc.plot(x, 24 + bob, "Y" if ((x // 3) % 2 == 0) else "B")
            lc.plot(x, 25 + bob, "O" if ((x // 3) % 2 == 0) else "S")
            lc.plot(x, 26 + bob, "D" if x > 18 else "O")

        _add_glint_ml(lc, idx)
        return lc.to_images(pal, auto_outline=True)

    save_multilayer_strip([make_frame(i) for i in range(8)], sprites_dir / "pickup_construction_sheet.png")


def build_marquee(sprites_dir: pathlib.Path) -> None:
    """32x32 x 8 multi-layer 3D glowing royal-blue <MARQUEE> ticker with emissive >>> chevrons."""
    pal = {
        "W": WHITE,
        "C": _rgba("#38f3ff"),  # Electric cyan outer bezel
        "T": _rgba("#06b6d4"),  # Cyan mid bezel
        "B": _rgba("#1d4ed8"),  # Glowing royal-blue ticker screen
        "N": _rgba("#1e3a8a"),  # Ticker screen scanline row
        "Y": _rgba("#fde047"),  # Scrolling yellow >>> chevrons
        "M": _rgba("#f472b6"),  # Blinking magenta corner bulbs
        "k": OUTLINE,
    }

    def make_frame(idx: int) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
        lc = LayerCanvas(32, 32)
        bob = 1 if idx in (2, 3, 6, 7) else 0
        bulb_hi = (idx % 2) == 0

        # 3D beveled neon cyan ticker housing (x=3..28, y=8..23)
        lc.fill_box_3d(3, 8 + bob, 28, 23 + bob, bevel=2, metal=0.52, ao=1.0)
        for y in range(8 + bob, 24 + bob):
            for x in range(3, 29):
                if y in (8 + bob, 9 + bob) or x in (3, 4):
                    ch = "C"
                elif y in (22 + bob, 23 + bob) or x in (27, 28):
                    ch = "T"
                else:
                    ch = "B" if (y % 2 == 0) else "N"
                    lc.set_n(x, y, 0.0, 0.0, 1.0)
                    lc.set_m(x, y, metal=0.26, ao=0.74)
                lc.plot(x, y, ch)

        # Self-lit blinking 90s marquee border chase bulbs
        for bx in range(5, 27, 4):
            col = "Y" if (((bx // 4) + idx) % 2 == 0) else "M"
            lc.eplot(bx, 9 + bob, col if bulb_hi else "W")
            lc.eplot(bx + 1, 22 + bob, col if not bulb_hi else "W")

        # Self-lit scrolling yellow/white ">>>" chevrons
        shift = (idx * 2) % 8
        for base_x in range(4 + shift, 27, 7):
            for dy in range(-3, 4):
                cx = base_x - abs(dy)
                cy = 15 + bob + dy
                if 6 <= cx <= 25:
                    lc.eplot(cx, cy, "W" if dy == 0 else "Y")
                if 6 <= cx + 1 <= 25:
                    lc.eplot(cx + 1, cy, "Y")

        _add_glint_ml(lc, idx)
        return lc.to_images(pal, auto_outline=True)

    save_multilayer_strip([make_frame(i) for i in range(8)], sprites_dir / "pickup_marquee_sheet.png")


def build_purge(sprites_dir: pathlib.Path) -> None:
    """32x32 x 8 multi-layer 3D crimson/chrome rm -rf Purge nuke canister."""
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

    def make_frame(idx: int) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
        lc = LayerCanvas(32, 32)
        bob = 1 if idx in (2, 3, 6, 7) else 0
        pulse = (idx % 4) in (0, 1)
        lid_lift = -1 if idx in (1, 2, 5, 6) else 0

        # High-metallic cylindrical chrome cap & top handle (x=8..23, y=5..8)
        lc.fill_cylinder_x(12, 19, 5 + bob + lid_lift, 5 + bob + lid_lift, ny=0.65, strength=0.60, metal=0.95, ao=1.0)
        for x in range(12, 20):
            lc.plot(x, 5 + bob + lid_lift, "W" if x < 16 else "S")
        lc.fill_cylinder_x(8, 23, 6 + bob + lid_lift, 8 + bob + lid_lift, ny=0.25, strength=0.78, metal=0.92, ao=1.0)
        for y in range(6 + bob + lid_lift, 9 + bob + lid_lift):
            for x in range(8, 24):
                lc.plot(x, y, "W" if x < 12 else ("D" if x > 20 else "S"))

        # 3D cylindrical blazing crimson rm -rf canister body (x=7..24, y=10..26)
        lc.fill_cylinder_x(7, 24, 10 + bob, 26 + bob, ny=0.0, strength=0.80, metal=0.45, ao=1.0)
        for y in range(10 + bob, 27 + bob):
            for x in range(7, 25):
                if y in (10 + bob, 25 + bob, 26 + bob):
                    ch = "S" if x < 18 else "M"
                    lc.set_m(x, y, metal=0.90, ao=0.92 if y == 26 + bob else 1.0)
                    lc.set_n(x, y, ((x - 15.5) / 8.5) * 0.72, 0.55 if y == 10 + bob else -0.45)
                elif x <= 9:
                    ch = "P"
                elif x >= 22:
                    ch = "r"
                else:
                    ch = "R"
                lc.plot(x, y, ch)

        # Self-lit pulsing yellow/white X-nuke "rm -rf" hazard core (x=11..20, y=13..22)
        for y in range(13 + bob, 23 + bob):
            for x in range(11, 21):
                if abs(x - 15.5) + abs(y - (17.5 + bob)) <= 5.0:
                    if pulse:
                        lc.eplot(x, y, "Y")
                    else:
                        lc.plot(x, y, "r")
                        lc.set_m(x, y, ao=0.75)
        for i in range(-3, 4):
            lc.eplot(15 + i, 17 + bob + i, "W" if pulse else "Y")
            lc.eplot(16 - i, 17 + bob + i, "W" if pulse else "Y")

        # Self-lit orbiting danger spark
        sp_ang = idx * (math.tau / 8.0)
        sx = int(round(15.5 + math.cos(sp_ang) * 11.0))
        sy = int(round(17.0 + bob + math.sin(sp_ang) * 9.0))
        if 1 <= sx < 31 and 1 <= sy < 31:
            lc.eplot(sx, sy, "Y")

        _add_glint_ml(lc, idx)
        return lc.to_images(pal, auto_outline=True)

    save_multilayer_strip([make_frame(i) for i in range(8)], sprites_dir / "pickup_purge_sheet.png")


def build_boss_chest(sprites_dir: pathlib.Path) -> None:
    """32x32 x 8 multi-layer 3D Gold & Arcane-Cyan Boss Patch Chest with pulsing lock gem."""
    pal = {
        "W": WHITE,
        "Y": _rgba("#fef08a"),  # Bright gold top specular
        "G": _rgba("#fbbf24"),  # Rich gold trim
        "O": _rgba("#d97706"),  # Warm bronze-amber wood/gold midtone
        "B": _rgba("#92400e"),  # Deep chest panel wood
        "C": _rgba("#38f3ff"),  # Arcane cyan keyhole crystal
        "T": _rgba("#0891b2"),  # Teal crystal facet
        "k": OUTLINE,
    }

    def make_frame(idx: int) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
        lc = LayerCanvas(32, 32)
        bob = 1 if idx in (2, 3, 6, 7) else 0
        gem_hi = (idx % 4) in (0, 1)

        # 3D barrel-domed chest lid (x=5..26, y=7..15)
        for y in range(7 + bob, 16 + bob):
            inset = 2 if y == 7 + bob else (1 if y == 8 + bob else 0)
            v = (y - (7 + bob)) / 8.0  # 0 at top ridge -> 1 at lid seam
            ny_lid = max(-0.20, 0.78 - v * 0.85)
            for x in range(5 + inset, 27 - inset):
                is_trim = (
                    y in (7 + bob, 8 + bob, 15 + bob)
                    or x in (5 + inset, 6 + inset, 25 - inset, 26 - inset)
                    or x in (11, 12, 19, 20)
                )
                if y in (7 + bob, 8 + bob, 15 + bob) or x in (5 + inset, 6 + inset, 25 - inset, 26 - inset):
                    ch = "Y" if (x < 16 or y == 7 + bob) else "G"
                elif x in (11, 12, 19, 20):
                    ch = "Y" if y < 11 + bob else "G"
                else:
                    ch = "O" if y < 12 + bob else "B"
                lc.plot(x, y, ch)
                u = (x - 15.5) / max(1.0, 10.5 - inset)
                lc.set_n(x, y, max(-0.80, min(0.80, u * 0.55)), ny_lid)
                lc.set_m(x, y, metal=0.95 if is_trim else 0.16, ao=0.72 if y == 15 + bob else 1.0)

        # 3D beveled lower chest box (x=5..26, y=16..26)
        lc.fill_box_3d(5, 16 + bob, 26, 26 + bob, bevel=2, metal=0.18, ao=0.96)
        for y in range(16 + bob, 27 + bob):
            for x in range(5, 27):
                is_trim = y in (25 + bob, 26 + bob) or x in (5, 6, 25, 26, 11, 12, 19, 20)
                if is_trim:
                    ch = "Y" if x < 10 else ("O" if x > 22 else "G")
                    lc.set_m(x, y, metal=0.95, ao=0.92 if y == 26 + bob else 1.0)
                else:
                    ch = "O" if x < 14 else "B"
                    lc.set_m(x, y, metal=0.16, ao=0.76 if y == 16 + bob else 0.96)
                lc.plot(x, y, ch)

        # Ornate central arcane-cyan lock clasp (x=13..18, y=13..20)
        lc.fill_box_3d(13, 13 + bob, 18, 20 + bob, bevel=1, metal=0.95, ao=1.0)
        for y in range(13 + bob, 21 + bob):
            for x in range(13, 19):
                if y in (13 + bob, 20 + bob) or x in (13, 18):
                    lc.plot(x, y, "Y")
                else:
                    ch = "W" if (gem_hi and x in (15, 16) and y in (15 + bob, 16 + bob)) else ("C" if gem_hi else "T")
                    lc.eplot(x, y, ch)
                    lc.set_n(x, y, (x - 15.5) * 0.35, (16.5 + bob - y) * 0.35)
                    lc.set_m(x, y, metal=0.80, ao=1.0)

        # Self-lit floating gold sparkle above lid
        sp_x = 8 + ((idx * 3) % 16)
        lc.eplot(sp_x, 4 + bob, "W" if gem_hi else "Y")

        _add_glint_ml(lc, idx)
        return lc.to_images(pal, auto_outline=True)

    save_multilayer_strip([make_frame(i) for i in range(8)], sprites_dir / "pickup_chest_sheet.png")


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
    print("Generated v0.5.0 Multi-Layer 3D Powerups v2 animated 32x32 x 8 sheets successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
