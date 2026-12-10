#!/usr/bin/env python3
"""Generate v0.5.0 Hi-Bit 64x64 x 8 Boss sprite sheets and OpenGL normal maps.

Covers both bosses under Art Direction v2 dark+light contrast rules:
- Y2K Millennium Bug (boss_monolith_sheet.png + _n.png, 512x64): lifted steel treads,
  5-step retro beige mainframe chassis, emerald-phosphor 99/00 LED display, glowing amber furnace.
- ILOVEYOU.VBS Overlord (boss_prod_deploy_sheet.png + _n.png, 512x64): luminous crimson-plum
  beveled envelope body (no hollow black torso!), fluttering neon-magenta wings, pulsing ruby heart.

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

from generate_hibit_slice import make_normal_map  # noqa: E402
from generate_pixel_assets import OUTLINE, WHITE, _rgba, pack_horizontal_strip, render_pixel_grid  # noqa: E402


def build_boss_y2k(sprites_dir: pathlib.Path) -> None:
    """Build 64x64 x 8 Y2K Millennium Bug mainframe clock-golem + OpenGL normal map."""
    pal = {
        "W": _rgba("#f5f5f4"),  # Retro beige top-left highlight
        "B": _rgba("#d6d3d1"),  # Classic 1999 mainframe beige midtone
        "M": _rgba("#a8a29e"),  # Warm beige cool shadow
        "U": _rgba("#78716c"),  # Deep chassis bevel
        "S": _rgba("#94a3b8"),  # Lifted steel rim (readable on dark floors!)
        "G": _rgba("#64748b"),  # Steel tread midtone
        "D": _rgba("#334155"),  # Deep steel groove
        "E": _rgba("#164e35"),  # Luminous dark-emerald LED screen backdrop
        "e": _rgba("#0d3322"),  # LED scanline groove
        "Y": _rgba("#fde047"),  # Blazing 99 / 00 digit core
        "O": _rgba("#f97316"),  # Furnace orange flame
        "R": _rgba("#ef4444"),  # Critical Y2K crimson alert
        "C": _rgba("#38f3ff"),  # Mainframe telemetry cyan LED
        "w": WHITE,
        "k": OUTLINE,
    }

    digit_9 = ("1111", "1001", "1111", "0001", "1111")
    digit_0 = ("1111", "1001", "1001", "1001", "1111")

    def make_frame(idx: int) -> Image.Image:
        grid = [["."] * 64 for _ in range(64)]

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 64 and 0 <= y < 64:
                grid[y][x] = ch

        def rect(x0: int, y0: int, x1: int, y1: int, ch: str) -> None:
            for yy in range(y0, y1 + 1):
                for xx in range(x0, x1 + 1):
                    plot(xx, yy, ch)

        def bevel(x0: int, y0: int, x1: int, y1: int, fill: str, hi: str = "W", sh: str = "U") -> None:
            rect(x0, y0, x1, y1, fill)
            rect(x0, y0, x1, y0 + 1, hi)
            rect(x0, y0, x0 + 1, y1, hi)
            rect(x0, y1 - 1, x1, y1, sh)
            rect(x1 - 1, y0, x1, y1, sh)

        stomp = 1 if idx in (1, 2, 5, 6) else 0
        l_dy = -1 if idx in (0, 1, 2, 3) else 1
        r_dy = 1 if idx in (0, 1, 2, 3) else -1
        is_zero = idx >= 4
        furnace_hi = (idx % 2) == 0

        # Twin radio-clock antennae on top (y=3..11)
        ant_w = 1 if idx in (2, 3, 6, 7) else 0
        for ax, shift in ((18, -ant_w), (45, ant_w)):
            rect(ax, 6 + stomp, ax + 1, 11 + stomp, "S")
            rect(ax - 1 + shift, 3 + stomp, ax + 2 + shift, 5 + stomp, "R" if is_zero else "Y")
            plot(ax + shift, 4 + stomp, "w")

        # Main beige mainframe tower chassis (x=12..51, y=11..48)
        bevel(12, 11 + stomp, 51, 48 + stomp, "B", "W", "U")
        rect(44, 13 + stomp, 49, 46 + stomp, "M")

        # Recessed emerald-phosphor 99 / 00 clock display (x=17..46, y=15..29)
        bevel(17, 15 + stomp, 46, 29 + stomp, "E", "D", "S")
        for sy in range(17 + stomp, 28 + stomp):
            for sx in range(19, 45):
                plot(sx, sy, "E" if (sy % 2 == 0) else "e")

        # Crisp glowing "99" (frames 0-3) -> "00" (frames 4-7) digits
        pat = digit_0 if is_zero else digit_9
        dcol = "R" if is_zero else "Y"
        for dx0 in (22, 34):
            for ry, row_s in enumerate(pat):
                for rx, bit in enumerate(row_s):
                    if bit == "1":
                        rect(dx0 + rx * 2, 18 + stomp + ry * 2, dx0 + rx * 2 + 1, 19 + stomp + ry * 2, dcol)
                        if ry == 0:
                            plot(dx0 + rx * 2, 18 + stomp + ry * 2, "w")
        # Blinking status telemetry LEDs beside clock
        plot(19, 18 + stomp, "C" if furnace_hi else "Y")
        plot(44, 18 + stomp, "R" if is_zero else "C")

        # Blazing Y2K Furnace Core grate (x=18..45, y=33..45)
        bevel(18, 33 + stomp, 45, 45 + stomp, "D", "G", "S")
        for gy in range(35 + stomp, 44 + stomp):
            for gx in range(20, 44):
                if (gx - 20) % 4 == 0:
                    plot(gx, gy, "S")
                else:
                    glow = "Y" if (gy in (38 + stomp, 39 + stomp) and furnace_hi) else "O"
                    if gy == 35 + stomp or gy == 43 + stomp:
                        glow = "R"
                    plot(gx, gy, glow)

        # Heavy mechanical piston shoulder arms (x=5..11 and x=52..58)
        arm_l = stomp + (1 if idx in (4, 5, 6, 7) else 0)
        arm_r = stomp + (1 if idx in (0, 1, 2, 3) else 0)
        bevel(5, 18 + arm_l, 11, 41 + arm_l, "S", "W", "D")
        rect(7, 22 + arm_l, 9, 36 + arm_l, "O" if furnace_hi else "R")
        bevel(52, 18 + arm_r, 58, 41 + arm_r, "G", "S", "D")
        rect(54, 22 + arm_r, 56, 36 + arm_r, "R" if furnace_hi else "O")

        # Lifted steel caterpillar treads (x=11..28 and x=35..52, y=49..59) — pops on dark & light!
        for tx0, tx1, tdy in ((11, 28, l_dy), (35, 52, r_dy)):
            ty0 = 50 + tdy
            ty1 = 59 + tdy
            bevel(tx0, ty0, tx1, ty1, "G", "S", "D")
            for cx in range(tx0 + 2 + (idx % 3), tx1 - 1, 4):
                rect(cx, ty0 + 2, cx + 1, ty1 - 2, "W" if cx < tx0 + 9 else "S")

        return render_pixel_grid(["".join(r) for r in grid], pal, scale=1, auto_outline=True)

    frames = [make_frame(i) for i in range(8)]
    sheet = pack_horizontal_strip(frames)
    sheet.save(sprites_dir / "boss_monolith_sheet.png")
    make_normal_map(sheet, strength=2.2, bevel_steps=3, detail=0.25).save(
        sprites_dir / "boss_monolith_sheet_n.png"
    )


def build_boss_iloveyou(sprites_dir: pathlib.Path) -> None:
    """Build 64x64 x 8 ILOVEYOU.VBS Overlord (luminous crimson-plum envelope, zero hollow black!)."""
    pal = {
        "D": _rgba("#581236"),  # Rich crimson-plum envelope deep shade (never black!)
        "E": _rgba("#831843"),  # Luminous viral plum-crimson envelope body
        "F": _rgba("#be185d"),  # Envelope lit fold highlight
        "P": _rgba("#f472b6"),  # Neon pink envelope bevel rim
        "M": _rgba("#c026d3"),  # Viral magenta wing midtone
        "L": _rgba("#f0abfc"),  # Bright lavender-pink wing specular
        "R": _rgba("#ff1e42"),  # Blazing ruby heart core
        "H": _rgba("#ff8fab"),  # Heart specular highlight
        "Y": _rgba("#fde047"),  # Furious golden viral eyes & sparks
        "C": _rgba("#38f3ff"),  # Corrupt .VBS attachment cyan sparks
        "w": WHITE,
        "k": OUTLINE,
    }

    def make_frame(idx: int) -> Image.Image:
        grid = [["."] * 64 for _ in range(64)]

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 64 and 0 <= y < 64:
                grid[y][x] = ch

        def rect(x0: int, y0: int, x1: int, y1: int, ch: str) -> None:
            for yy in range(y0, y1 + 1):
                for xx in range(x0, x1 + 1):
                    plot(xx, yy, ch)

        bob = int(round(math.sin(idx * math.tau / 8.0) * 1.6))
        wing_flap = [-4, -2, 0, 3, 5, 3, 0, -2][idx]
        heart_big = (idx % 4) in (0, 1)

        # Articulated neon-magenta viral wings (left x=2..17, right x=46..61)
        for side in (-1, 1):
            for step in range(16):
                wx = (17 - step) if side == -1 else (46 + step)
                wy_top = 15 + bob + int(round((step / 15.0) * wing_flap)) - (step // 4)
                wy_bot = wy_top + max(6, 15 - step // 2)
                for wy in range(wy_top, wy_bot):
                    if wy <= wy_top + 1:
                        ch = "L"
                    elif wy >= wy_bot - 2:
                        ch = "D"
                    elif step > 10:
                        ch = "P"
                    else:
                        ch = "M"
                    plot(wx, wy, ch)

        # Luminous crimson-plum beveled love-letter envelope torso (x=16..47, y=12..47)
        x0, x1 = 16, 47
        y0, y1 = 12 + bob, 47 + bob
        rect(x0, y0, x1, y1, "E")
        rect(x0, y0, x1, y0 + 2, "P")
        rect(x0, y0, x0 + 2, y1, "F")
        rect(x1 - 2, y0, x1, y1, "D")
        rect(x0, y1 - 2, x1, y1, "D")

        # Classic envelope V-flap diagonal fold creases (bright pink highlight + deep plum crease)
        for i in range(16):
            plot(x0 + 2 + i, y0 + 3 + i, "P")
            plot(x0 + 2 + i, y0 + 4 + i, "D")
            plot(x1 - 2 - i, y0 + 3 + i, "F")
            plot(x1 - 2 - i, y0 + 4 + i, "D")
            # Lower envelope diagonal corner folds
            if i < 12:
                plot(x0 + 2 + i, y1 - 3 - i, "F")
                plot(x1 - 2 - i, y1 - 3 - i, "D")

        # Furious glowing golden viral eyes tucked under top envelope flap (y=19..24)
        ey = 19 + bob
        for side in (-1, 1):
            ex = 31 + side * 8
            rect(ex - 3, ey, ex + 3, ey + 4, "k")
            rect(ex - 2, ey + 1, ex + 2, ey + 3, "Y")
            plot(ex - side, ey + 1, "w")
            # Angry slanted brow
            for bi in range(4):
                plot(ex - side * (2 - bi), ey - 1 + (bi // 2), "P")

        # Blazing pulsing Ruby Heart Wax-Seal Core in center (x=24..39, y=28..42)
        hcy = 34 + bob
        h_scale = 1.12 if heart_big else 0.96
        for y in range(26 + bob, 45 + bob):
            for x in range(22, 42):
                nx = (x - 31.5) / (7.8 * h_scale)
                ny = (hcy - y) / (7.0 * h_scale)
                # Implicit heart equation (x^2 + y^2 - 1)^3 - x^2 y^3 <= 0
                eq = (nx * nx + ny * ny - 1.0) ** 3 - (nx * nx) * (ny ** 3)
                if eq <= 0.0:
                    if nx < -0.15 and ny > 0.15:
                        ch = "w" if eq < -0.25 else "H"
                    elif eq > -0.18:
                        ch = "P"
                    else:
                        ch = "R"
                    plot(x, y, ch)

        # Dangling crackling .VBS attachment script tendrils underneath (y=48..59)
        for t_idx, tx in enumerate((21, 28, 35, 42)):
            sway = int(round(math.sin(idx * math.tau / 8.0 + t_idx * 1.3) * 2.0))
            for ty in range(48 + bob, 57 + bob):
                ox = tx + (sway if ty > 52 + bob else 0)
                plot(ox, ty, "P" if ty < 52 + bob else ("Y" if (ty + idx) % 2 == 0 else "C"))
                plot(ox + 1, ty, "F" if ty < 52 + bob else "M")

        return render_pixel_grid(["".join(r) for r in grid], pal, scale=1, auto_outline=True)

    frames = [make_frame(i) for i in range(8)]
    sheet = pack_horizontal_strip(frames)
    sheet.save(sprites_dir / "boss_prod_deploy_sheet.png")
    make_normal_map(sheet, strength=2.2, bevel_steps=3, detail=0.26).save(
        sprites_dir / "boss_prod_deploy_sheet_n.png"
    )


def main() -> int:
    repo_root = SCRIPT_DIR.parent.parent
    sprites_dir = repo_root / "game" / "assets" / "sprites"
    sprites_dir.mkdir(parents=True, exist_ok=True)

    build_boss_y2k(sprites_dir)
    build_boss_iloveyou(sprites_dir)
    print("Generated v0.5.0 Hi-Bit 64x64 x 8 Boss sheets & normal maps successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
