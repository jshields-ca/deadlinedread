#!/usr/bin/env python3
"""Generate v0.5.0 Multi-Layer 3D 64x64 x 8 Boss sprite sheets, 3D normals, material masks, and emissives.

Covers both bosses under Art Direction v2 multi-layer & dark+light contrast rules:
- Y2K Millennium Bug (boss_monolith_sheet + _n/_m/_e, 512x64): beveled 3D mainframe chassis,
  inset emerald-phosphor 99/00 LED display, metallic steel pistons & lifted treads, emissive
  digits/telemetry/furnace/beacons.
- ILOVEYOU.VBS Overlord (boss_prod_deploy_sheet + _n/_m/_e, 512x64): beveled 3D crimson-plum
  envelope with true angled V-flap facets, pitch-animated 3D viral wings, domed glossy ruby
  heart wax seal, emissive heart core/eyes/crackling .VBS tendrils.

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


def build_boss_y2k(sprites_dir: pathlib.Path) -> None:
    """Build 64x64 x 8 Y2K Millennium Bug multi-layer 3D mainframe clock-golem."""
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

    def make_frame(idx: int) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
        lc = LayerCanvas(64, 64)

        def rect(x0: int, y0: int, x1: int, y1: int, ch: str, emit: bool = False) -> None:
            for yy in range(y0, y1 + 1):
                for xx in range(x0, x1 + 1):
                    if emit:
                        lc.eplot(xx, yy, ch)
                    else:
                        lc.plot(xx, yy, ch)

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
            lc.fill_cylinder_x(ax, ax + 1, 6 + stomp, 11 + stomp, ny=0.1, strength=0.6, metal=0.85, ao=0.95)
            rect(ax - 1 + shift, 3 + stomp, ax + 2 + shift, 5 + stomp, "R" if is_zero else "Y", emit=True)
            lc.eplot(ax + shift, 4 + stomp, "w")
            lc.fill_sphere_3d(ax + 0.5 + shift, 4.0 + stomp, 2.0, 1.8, strength=0.80, metal=0.40, ao=1.0)

        # Main beige mainframe tower chassis (x=12..51, y=11..48)
        bevel(12, 11 + stomp, 51, 48 + stomp, "B", "W", "U")
        rect(44, 13 + stomp, 49, 46 + stomp, "M")
        lc.fill_box_3d(12, 11 + stomp, 51, 48 + stomp, bevel=3, metal=0.14, ao=1.0)
        # Subtle side panel groove AO
        for sy in range(14 + stomp, 46 + stomp):
            lc.set_m(44, sy, ao=0.82)

        # Recessed emerald-phosphor 99 / 00 clock display (x=17..46, y=15..29)
        bevel(17, 15 + stomp, 46, 29 + stomp, "E", "D", "S")
        for sy in range(17 + stomp, 28 + stomp):
            for sx in range(19, 45):
                lc.plot(sx, sy, "E" if (sy % 2 == 0) else "e")
        # Inset bezel normals (facing inward into screen recess)
        for sx in range(17, 47):
            for dy in range(2):
                lc.set_n(sx, 15 + stomp + dy, 0.0, -0.60)
                lc.set_m(sx, 15 + stomp + dy, metal=0.40, ao=0.72)
                lc.set_n(sx, 28 + stomp + dy, 0.0, 0.60)
                lc.set_m(sx, 28 + stomp + dy, metal=0.45, ao=0.92)
        for sy in range(17 + stomp, 28 + stomp):
            for dx in range(2):
                lc.set_n(17 + dx, sy, 0.60, 0.0)
                lc.set_m(17 + dx, sy, metal=0.40, ao=0.78)
                lc.set_n(45 + dx, sy, -0.60, 0.0)
                lc.set_m(45 + dx, sy, metal=0.40, ao=0.82)
            for sx in range(19, 45):
                lc.set_n(sx, sy, 0.0, 0.0, 1.0)
                lc.set_m(sx, sy, metal=0.30, ao=0.68)

        # Crisp self-lit glowing "99" (frames 0-3) -> "00" (frames 4-7) digits
        pat = digit_0 if is_zero else digit_9
        dcol = "R" if is_zero else "Y"
        for dx0 in (22, 34):
            for ry, row_s in enumerate(pat):
                for rx, bit in enumerate(row_s):
                    if bit == "1":
                        rect(dx0 + rx * 2, 18 + stomp + ry * 2, dx0 + rx * 2 + 1, 19 + stomp + ry * 2, dcol, emit=True)
                        if ry == 0:
                            lc.eplot(dx0 + rx * 2, 18 + stomp + ry * 2, "w")
        # Blinking status telemetry LEDs beside clock
        lc.eplot(19, 18 + stomp, "C" if furnace_hi else "Y")
        lc.eplot(44, 18 + stomp, "R" if is_zero else "C")

        # Blazing Y2K Furnace Core grate (x=18..45, y=33..45)
        bevel(18, 33 + stomp, 45, 45 + stomp, "D", "G", "S")
        lc.fill_box_3d(18, 33 + stomp, 45, 45 + stomp, bevel=2, metal=0.72, ao=0.76)
        for gy in range(35 + stomp, 44 + stomp):
            for gx in range(20, 44):
                if (gx - 20) % 4 == 0:
                    lc.plot(gx, gy, "S")
                    lc.set_n(gx, gy, -0.30, 0.10)
                    lc.set_m(gx, gy, metal=0.88, ao=0.95)
                else:
                    glow = "Y" if (gy in (38 + stomp, 39 + stomp) and furnace_hi) else "O"
                    if gy == 35 + stomp or gy == 43 + stomp:
                        glow = "R"
                    lc.eplot(gx, gy, glow)
                    lc.set_n(gx, gy, 0.0, 0.0, 1.0)
                    lc.set_m(gx, gy, metal=0.0, ao=0.65)

        # Heavy mechanical piston shoulder arms (x=5..11 and x=52..58)
        arm_l = stomp + (1 if idx in (4, 5, 6, 7) else 0)
        arm_r = stomp + (1 if idx in (0, 1, 2, 3) else 0)
        bevel(5, 18 + arm_l, 11, 41 + arm_l, "S", "W", "D")
        lc.fill_cylinder_x(5, 11, 18 + arm_l, 41 + arm_l, ny=0.05, strength=0.78, metal=0.85, ao=0.95)
        rect(7, 22 + arm_l, 9, 36 + arm_l, "O" if furnace_hi else "R", emit=True)
        bevel(52, 18 + arm_r, 58, 41 + arm_r, "G", "S", "D")
        lc.fill_cylinder_x(52, 58, 18 + arm_r, 41 + arm_r, ny=0.05, strength=0.78, metal=0.85, ao=0.95)
        rect(54, 22 + arm_r, 56, 36 + arm_r, "R" if furnace_hi else "O", emit=True)

        # Lifted steel caterpillar treads (x=11..28 and x=35..52, y=50..59)
        for tx0, tx1, tdy in ((11, 28, l_dy), (35, 52, r_dy)):
            ty0 = 50 + tdy
            ty1 = 59 + tdy
            bevel(tx0, ty0, tx1, ty1, "G", "S", "D")
            lc.fill_box_3d(tx0, ty0, tx1, ty1, bevel=2, metal=0.80, ao=0.90)
            for cx in range(tx0 + 2 + (idx % 3), tx1 - 1, 4):
                rect(cx, ty0 + 2, cx + 1, ty1 - 2, "W" if cx < tx0 + 9 else "S")
                for cy in range(ty0 + 2, ty1 - 1):
                    lc.set_n(cx, cy, -0.45, 0.25)
                    lc.set_n(cx + 1, cy, 0.45, 0.25)
                    lc.set_m(cx, cy, metal=0.92, ao=1.0)
                    lc.set_m(cx + 1, cy, metal=0.88, ao=0.95)

        return lc.to_images(pal, auto_outline=True)

    frames = [make_frame(i) for i in range(8)]
    save_multilayer_strip(frames, sprites_dir / "boss_monolith_sheet.png")


def build_boss_iloveyou(sprites_dir: pathlib.Path) -> None:
    """Build 64x64 x 8 ILOVEYOU.VBS Overlord multi-layer 3D viral envelope boss."""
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

    def make_frame(idx: int) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
        lc = LayerCanvas(64, 64)

        def rect(x0: int, y0: int, x1: int, y1: int, ch: str, emit: bool = False) -> None:
            for yy in range(y0, y1 + 1):
                for xx in range(x0, x1 + 1):
                    if emit:
                        lc.eplot(xx, yy, ch)
                    else:
                        lc.plot(xx, yy, ch)

        bob = int(round(math.sin(idx * math.tau / 8.0) * 1.6))
        wing_flap = [-4, -2, 0, 3, 5, 3, 0, -2][idx]
        heart_big = (idx % 4) in (0, 1)

        # Articulated neon-magenta viral wings with dynamic 3D flap-angle normals
        flap_pitch = -wing_flap * 0.07
        for side in (-1, 1):
            for step in range(16):
                wx = (17 - step) if side == -1 else (46 + step)
                wy_top = 15 + bob + int(round((step / 15.0) * wing_flap)) - (step // 4)
                wy_bot = wy_top + max(6, 15 - step // 2)
                w_h = max(1, wy_bot - wy_top)
                for wy in range(wy_top, wy_bot):
                    if wy <= wy_top + 1:
                        ch = "L"
                    elif wy >= wy_bot - 2:
                        ch = "D"
                    elif step > 10:
                        ch = "P"
                    else:
                        ch = "M"
                    lc.plot(wx, wy, ch)
                    v_frac = ((wy - wy_top) / w_h) * 2.0 - 1.0  # -1 top .. +1 bottom
                    nx_w = side * (0.25 + 0.35 * (step / 15.0))
                    ny_w = max(-0.78, min(0.78, -v_frac * 0.48 + flap_pitch))
                    lc.set_n(wx, wy, nx_w, ny_w)
                    lc.set_m(wx, wy, metal=0.42 if step > 8 else 0.28, ao=0.86 if step < 3 else 1.0)

        # Luminous crimson-plum beveled love-letter envelope torso (x=16..47, y=12..47)
        x0, x1 = 16, 47
        y0, y1 = 12 + bob, 47 + bob
        rect(x0, y0, x1, y1, "E")
        rect(x0, y0, x1, y0 + 2, "P")
        rect(x0, y0, x0 + 2, y1, "F")
        rect(x1 - 2, y0, x1, y1, "D")
        rect(x0, y1 - 2, x1, y1, "D")
        lc.fill_box_3d(x0, y0, x1, y1, bevel=3, metal=0.18, ao=1.0)

        # Angled 3D envelope V-flap facet normals (upper triangular flap tilts slightly up/forward)
        for yy in range(y0 + 3, y1 - 2):
            for xx in range(x0 + 3, x1 - 2):
                dx_edge = min(xx - (x0 + 2), (x1 - 2) - xx)
                dy_top = yy - (y0 + 3)
                if dy_top < dx_edge:
                    # Top folded V-flap
                    lc.set_n(xx, yy, (xx - 31.5) * 0.012, 0.30)
                    lc.set_m(xx, yy, metal=0.22, ao=1.0)
                elif yy > y1 - 14 and (y1 - 3 - yy) < dx_edge:
                    # Lower folded triangular flap
                    lc.set_n(xx, yy, (xx - 31.5) * 0.012, -0.24)
                    lc.set_m(xx, yy, metal=0.15, ao=0.92)
                else:
                    # Side folded wing panels of the envelope
                    lc.set_n(xx, yy, -0.22 if xx < 32 else 0.22, -0.05)
                    lc.set_m(xx, yy, metal=0.14, ao=0.94)

        # Classic envelope V-flap diagonal fold creases (bright pink highlight + recessed AO crease)
        for i in range(16):
            lc.plot(x0 + 2 + i, y0 + 3 + i, "P")
            lc.set_n(x0 + 2 + i, y0 + 3 + i, -0.35, 0.55)
            lc.plot(x0 + 2 + i, y0 + 4 + i, "D")
            lc.set_n(x0 + 2 + i, y0 + 4 + i, 0.30, -0.55)
            lc.set_m(x0 + 2 + i, y0 + 4 + i, ao=0.62)

            lc.plot(x1 - 2 - i, y0 + 3 + i, "F")
            lc.set_n(x1 - 2 - i, y0 + 3 + i, 0.35, 0.55)
            lc.plot(x1 - 2 - i, y0 + 4 + i, "D")
            lc.set_n(x1 - 2 - i, y0 + 4 + i, -0.30, -0.55)
            lc.set_m(x1 - 2 - i, y0 + 4 + i, ao=0.62)
            if i < 12:
                lc.plot(x0 + 2 + i, y1 - 3 - i, "F")
                lc.plot(x1 - 2 - i, y1 - 3 - i, "D")

        # Furious glowing golden viral eyes tucked under top envelope flap (y=19..24)
        ey = 19 + bob
        for side in (-1, 1):
            ex = 31 + side * 8
            rect(ex - 3, ey, ex + 3, ey + 4, "k")
            for sy in range(ey, ey + 5):
                for sx in range(ex - 3, ex + 4):
                    lc.set_m(sx, sy, metal=0.0, ao=0.52)
            rect(ex - 2, ey + 1, ex + 2, ey + 3, "Y", emit=True)
            lc.eplot(ex - side, ey + 1, "w")
            for bi in range(4):
                bx = ex - side * (2 - bi)
                by = ey - 1 + (bi // 2)
                lc.plot(bx, by, "P")
                lc.set_n(bx, by, side * 0.25, 0.65)
                lc.set_m(bx, by, metal=0.35, ao=1.0)

        # Blazing pulsing Ruby Heart Wax-Seal Core in center (x=22..41, y=26..44)
        hcy = 34 + bob
        h_scale = 1.12 if heart_big else 0.96
        for y in range(26 + bob, 45 + bob):
            for x in range(22, 42):
                nx = (x - 31.5) / (7.8 * h_scale)
                ny = (hcy - y) / (7.0 * h_scale)
                eq = (nx * nx + ny * ny - 1.0) ** 3 - (nx * nx) * (ny ** 3)
                if eq <= 0.0:
                    if nx < -0.15 and ny > 0.15:
                        ch = "w" if eq < -0.25 else "H"
                    elif eq > -0.18:
                        ch = "P"
                    else:
                        ch = "R"
                    if ch in ("w", "H", "R"):
                        lc.eplot(x, y, ch)
                    else:
                        lc.plot(x, y, ch)
                    # Sculpted 3D domed wax-seal normal + high glossy specular
                    lc.set_n(x, y, max(-0.82, min(0.82, nx * 0.72)), max(-0.82, min(0.82, ny * 0.72)))
                    lc.set_m(x, y, metal=0.72, ao=1.0)

        # Dangling crackling .VBS attachment script tendrils underneath (y=48..57)
        for t_idx, tx in enumerate((21, 28, 35, 42)):
            sway = int(round(math.sin(idx * math.tau / 8.0 + t_idx * 1.3) * 2.0))
            for ty in range(48 + bob, 57 + bob):
                ox = tx + (sway if ty > 52 + bob else 0)
                if ty < 52 + bob:
                    lc.plot(ox, ty, "P")
                    lc.plot(ox + 1, ty, "F")
                    lc.set_n(ox, ty, -0.45, -0.15)
                    lc.set_n(ox + 1, ty, 0.45, -0.15)
                    lc.set_m(ox, ty, metal=0.30, ao=0.90)
                    lc.set_m(ox + 1, ty, metal=0.30, ao=0.90)
                else:
                    lc.eplot(ox, ty, "Y" if (ty + idx) % 2 == 0 else "C")
                    lc.plot(ox + 1, ty, "M")
                    lc.set_n(ox, ty, -0.35, -0.25)
                    lc.set_n(ox + 1, ty, 0.35, -0.25)

        return lc.to_images(pal, auto_outline=True)

    frames = [make_frame(i) for i in range(8)]
    save_multilayer_strip(frames, sprites_dir / "boss_prod_deploy_sheet.png")


def main() -> int:
    repo_root = SCRIPT_DIR.parent.parent
    sprites_dir = repo_root / "game" / "assets" / "sprites"
    sprites_dir.mkdir(parents=True, exist_ok=True)

    build_boss_y2k(sprites_dir)
    build_boss_iloveyou(sprites_dir)
    print("Generated v0.5.0 Multi-Layer 3D 64x64 x 8 Boss sheets successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
