#!/usr/bin/env python3
"""Generate the v0.5.0 Hi-Bit Art Direction v2 sample slice assets and OpenGL normal maps.

Produces:
- Web Wizard v3 multi-row 48x48 animated sheet (idle/walk/cast/hit) + normal map
- 1980s 8-bit ?SYNTAX ERROR enemy sheet (16x16 x 8) + normal map
- 1990s 16-bit Pop-Up Ad enemy sheet (24x24 x 8) + normal map
- Animated 32x32 x 8 Quick Save floppy pickup sheet with diagonal glint sweep
- GeoCities Starfield layered biome (seamless 256x256 tile + normal map, 256x32 decals, 32x8 twinkles)

Output files are saved under game/assets/ (All Rights Reserved — see LICENSE-ASSETS).
"""

from __future__ import annotations

import math
import pathlib
import sys

import numpy as np
from PIL import Image

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from generate_pixel_assets import OUTLINE, WHITE, _rgba, pack_horizontal_strip, render_pixel_grid  # noqa: E402
from multilayer_utils import LayerCanvas, save_multilayer_strip  # noqa: E402

BAYER_2X2 = ((0, 2), (3, 1))


def pack_grid(rows_of_frames: list[list[Image.Image]], cols: int, frame_px: int) -> Image.Image:
    """Pack rows of square frames into an RGBA sprite grid (cols * frame_px, rows * frame_px)."""
    canvas = Image.new("RGBA", (cols * frame_px, len(rows_of_frames) * frame_px), (0, 0, 0, 0))
    for r_idx, row in enumerate(rows_of_frames):
        for c_idx, frame in enumerate(row[:cols]):
            canvas.paste(frame, (c_idx * frame_px, r_idx * frame_px))
    return canvas


def _erode4(mask: np.ndarray, wrap: bool = False) -> np.ndarray:
    if wrap:
        up = np.roll(mask, 1, axis=0)
        dn = np.roll(mask, -1, axis=0)
        lf = np.roll(mask, 1, axis=1)
        rt = np.roll(mask, -1, axis=1)
    else:
        p = np.pad(mask, 1, mode="constant", constant_values=0.0)
        up = p[:-2, 1:-1]
        dn = p[2:, 1:-1]
        lf = p[1:-1, :-2]
        rt = p[1:-1, 2:]
    return mask * up * dn * lf * rt


def _box_blur3(field: np.ndarray, wrap: bool = False) -> np.ndarray:
    if wrap:
        acc = np.zeros_like(field)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                acc += np.roll(np.roll(field, dy, axis=0), dx, axis=1)
        return acc / 9.0
    p = np.pad(field, 1, mode="edge")
    acc = (
        p[:-2, :-2] + p[:-2, 1:-1] + p[:-2, 2:]
        + p[1:-1, :-2] + p[1:-1, 1:-1] + p[1:-1, 2:]
        + p[2:, :-2] + p[2:, 1:-1] + p[2:, 2:]
    )
    return acc / 9.0


def make_normal_map(
    img: Image.Image,
    strength: float = 2.0,
    bevel_steps: int = 3,
    detail: float = 0.25,
    wrap: bool = False,
) -> Image.Image:
    """Generate an OpenGL-style (green = up) 2D normal map from an RGBA pixel sprite or tile."""
    arr = np.asarray(img.convert("RGBA"), dtype=np.float32)
    alpha_mask = (arr[:, :, 3] > 0.0).astype(np.float32)

    cur = alpha_mask.copy()
    bevel_acc = cur.copy()
    for _ in range(bevel_steps):
        cur = _erode4(cur, wrap=wrap)
        bevel_acc += cur
    bevel_h = bevel_acc / float(bevel_steps + 1)

    lum = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]) / 255.0
    height = bevel_h + detail * lum * alpha_mask
    height = _box_blur3(height, wrap=wrap)

    if wrap:
        dx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * 0.5
        dy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * 0.5
    else:
        p = np.pad(height, 1, mode="edge")
        dx = (p[1:-1, 2:] - p[1:-1, :-2]) * 0.5
        dy = (p[2:, 1:-1] - p[:-2, 1:-1]) * 0.5

    nx = -dx * strength
    ny = dy * strength
    nz = np.ones_like(nx)
    length = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    nx /= length
    ny /= length
    nz /= length

    out = np.zeros((arr.shape[0], arr.shape[1], 4), dtype=np.uint8)
    out[:, :, 0] = np.clip((nx * 0.5 + 0.5) * 255.0, 0.0, 255.0).astype(np.uint8)
    out[:, :, 1] = np.clip((ny * 0.5 + 0.5) * 255.0, 0.0, 255.0).astype(np.uint8)
    out[:, :, 2] = np.clip((nz * 0.5 + 0.5) * 255.0, 0.0, 255.0).astype(np.uint8)
    out[:, :, 3] = (alpha_mask * 255.0).astype(np.uint8)
    return Image.fromarray(out, mode="RGBA")


def build_wizard_v3(sprites_dir: pathlib.Path) -> None:
    """Build Web Wizard v3 384x192 (8 cols x 4 rows of 48x48) + normal map."""
    wiz_pal = {
        # 5-step hat cobalt-teal ramp + AO
        "0": _rgba("#071b30"),   # Deep AO under brim / folds
        "n": _rgba("#0d365c"),   # Hat shadow navy-teal
        "t": _rgba("#1c66a3"),   # Hat cobalt midtone
        "h": _rgba("#14a4b8"),   # Netscape teal lit highlight
        "c": _rgba("#6ef7ff"),   # Arcane cyan top-left specular
        # 5-step robe indigo-cobalt ramp (lifted shadow edge so right hem pops off dark floors)
        "z": _rgba("#162c54"),   # Robe deepest fold AO (readable on dark space)
        "b": _rgba("#1d4178"),   # Robe cool shadow
        "r": _rgba("#26599c"),   # Robe primary midtone
        "l": _rgba("#3d87d4"),   # Robe lit fold
        "e": _rgba("#76c0ff"),   # Robe top-left rim highlight
        "i": _rgba("#4f46e5"),   # Indigo cuff / center seam trim
        "v": _rgba("#7c74ff"),   # Indigo trim lit accent
        # Gold trim & star ramp
        "m": _rgba("#9a5b0c"),   # Gold deep shadow
        "g": _rgba("#eab308"),   # Gold midtone
        "y": _rgba("#fff066"),   # Bright twinkling star
        # Warm skin ramp
        "o": _rgba("#9e5e2e"),   # Eye crease / shadow under nose
        "p": _rgba("#c9864c"),   # Nose / cheek shadow
        "f": _rgba("#e8b276"),   # Skin midtone
        "j": _rgba("#f7d5a8"),   # Skin top-left highlight
        # Silver-white beard ramp
        "x": _rgba("#64748b"),   # Beard deep shadow
        "s": _rgba("#94a3b8"),   # Beard cool shadow
        "q": _rgba("#cbd5e1"),   # Beard midtone
        "d": _rgba("#e8eff7"),   # Beard lit silver
        "w": WHITE,              # Pure white specular / eyes / cursor
        # Wood staff & sandals
        "u": _rgba("#6b2f0e"),   # Staff dark wood / sandal sole
        "U": _rgba("#a1561c"),   # Staff lit wood / strap
        "a": _rgba("#38f3ff"),   # Arcane cursor cyan halo
        "A": _rgba("#b6fbff"),   # Arcane cast sparkle core
        "k": OUTLINE,            # Pupils & crisp detail lines
    }

    def make_wizard_v3(state: str, idx: int) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
        grid = [["."] * 48 for _ in range(48)]
        # Part-aware 3D normal buffer (nx, ny, nz) in OpenGL space (green = +Y = UP)
        nbuf = np.zeros((48, 48, 3), dtype=np.float32)
        nbuf[:, :, 2] = 1.0
        # Material mask buffer: R = metallic/specular, G = anatomical AO (1=open, <1=recessed), B = rim
        mbuf = np.zeros((48, 48, 3), dtype=np.float32)
        mbuf[:, :, 1] = 1.0
        mbuf[:, :, 2] = 1.0
        # Emissive-only pixel grid (self-lit magic: cursor arrow, halo, sparkles, stars)
        egrid = [["."] * 48 for _ in range(48)]

        def set_n(x: int, y: int, nx: float, ny: float, nz: float = 0.0) -> None:
            if 0 <= x < 48 and 0 <= y < 48:
                if nz <= 0.0:
                    nz = math.sqrt(max(0.18, 1.0 - min(0.82, nx * nx + ny * ny)))
                ln = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
                nbuf[y, x, 0] = nx / ln
                nbuf[y, x, 1] = ny / ln
                nbuf[y, x, 2] = nz / ln

        def set_m(x: int, y: int, metal: float = -1.0, ao: float = -1.0) -> None:
            if 0 <= x < 48 and 0 <= y < 48:
                if metal >= 0.0:
                    mbuf[y, x, 0] = metal
                if ao >= 0.0:
                    mbuf[y, x, 1] = ao

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 48 and 0 <= y < 48:
                grid[y][x] = ch

        def eplot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 48 and 0 <= y < 48:
                grid[y][x] = ch
                egrid[y][x] = ch

        def hline(x0: int, x1: int, y: int, ch: str) -> None:
            for x in range(x0, x1 + 1):
                plot(x, y, ch)

        # Per-state parametric animation curves
        recoil_x = 0
        body_bob = 0
        hat_lag_x = 0
        beard_phase = 0.0
        beard_amp = 1.0
        hem_wave = 0
        staff_dx = 0
        staff_dy = 0
        cast_glow = 0
        blink = False
        squint = False
        l_foot = (0, 0)
        r_foot = (0, 0)
        sparkle_phase = idx

        if state == "idle":
            body_bob = 1 if idx in (2, 3, 4) else 0
            hat_lag_x = 1 if idx in (3, 4, 5) else 0
            beard_phase = idx * (math.tau / 6.0)
            beard_amp = 0.9
            hem_wave = idx % 2
            staff_dy = 1 if idx in (2, 3) else 0
            blink = idx == 4
        elif state == "walk":
            body_bob = 1 if idx in (1, 2, 5, 6) else 0
            prev_bob = 1 if ((idx - 1) % 8) in (1, 2, 5, 6) else 0
            hat_lag_x = -1 if idx in (0, 1, 2, 3) else 1
            if prev_bob == 0 and body_bob == 1:
                hat_lag_x = 0
            beard_phase = idx * (math.tau / 8.0)
            beard_amp = 1.6
            hem_wave = idx
            staff_dx = -1 if idx in (1, 2, 3) else (1 if idx in (5, 6, 7) else 0)
            staff_dy = 1 if idx in (2, 6) else 0
            l_gait = [(-2, 0), (-1, -1), (0, -1), (1, 0), (2, 0), (1, 1), (0, 1), (-1, 1)]
            r_gait = [(2, 0), (1, 1), (0, 1), (-1, 1), (-2, 0), (-1, -1), (0, -1), (1, 0)]
            l_foot = l_gait[idx]
            r_foot = r_gait[idx]
        elif state == "cast":
            body_bob = -1 if idx in (1, 2) else 0
            hat_lag_x = -1 if idx in (1, 2) else 0
            beard_phase = idx * 1.4
            beard_amp = 1.9
            hem_wave = idx * 2
            staff_dx = 1 if idx in (1, 2) else 0
            staff_dy = [-2, -4, -4, -1][idx]
            cast_glow = [1, 2, 2, 1][idx]
        elif state == "hit":
            recoil_x = -1 if idx == 0 else -2
            body_bob = 1
            hat_lag_x = 1
            beard_phase = 1.8 if idx == 0 else 2.6
            beard_amp = 1.8
            hem_wave = idx + 1
            staff_dx = -1
            staff_dy = 1
            squint = True

        cx = 20 + recoil_x
        hat_bob = body_bob

        # 1. Crooked pointed starry hat (y=2..13) — True 3D CONE normals!
        hat_rows = [
            (4, 7, 2, 1.0), (2, 7, 3, 1.0), (0, 6, 4, 0.8), (-2, 5, 5, 0.7),
            (-3, 5, 6, 0.6), (-4, 5, 7, 0.5), (-5, 6, 8, 0.35), (-5, 6, 9, 0.2),
            (-6, 7, 10, 0.1), (-6, 7, 11, 0.0), (-7, 8, 12, 0.0), (-7, 8, 13, 0.0),
        ]
        for dx0, dx1, yy, sway_w in hat_rows:
            ry = yy + hat_bob
            sw = int(round(hat_lag_x * sway_w))
            x0 = cx + dx0 + sw
            x1 = cx + dx1 + sw
            hcx = (x0 + x1) * 0.5
            hhw = max(1.0, (x1 - x0) * 0.5)
            for x in range(x0, x1 + 1):
                u = (x - hcx) / hhw
                set_n(x, ry, u * 0.82, 0.42)
                set_m(x, ry, metal=0.05, ao=1.0)
            hline(x0, x1, ry, "t")
            if x1 - x0 >= 3:
                hline(x0, x0 + 2, ry, "h")
                plot(x0, ry, "c")
                hline(x1 - 2, x1, ry, "n")
                plot(x1, ry, "0")
            else:
                plot(x0, ry, "c")
                plot(x1, ry, "n")

        # Hat stars & crescent moon (emissive twinkling gold/white!)
        tip_sw = int(round(hat_lag_x * 0.7))
        eplot(cx + 1 + tip_sw, 5 + hat_bob, "w" if sparkle_phase % 2 == 0 else "y")
        eplot(cx - 2 + tip_sw, 8 + hat_bob, "y")
        eplot(cx + 3, 8 + hat_bob, "g")
        eplot(cx + 3, 9 + hat_bob, "g")
        eplot(cx - 4, 11 + hat_bob, "w" if sparkle_phase % 3 == 0 else "y")
        eplot(cx, 12 + hat_bob, "y")

        # Gold metallic hatband (y=14) & upward-tilted wide brim (y=15..16)
        for x in range(cx - 7, cx + 9):
            u = (x - (cx + 0.5)) / 7.5
            set_n(x, 14 + hat_bob, u * 0.72, 0.22)
            set_m(x, 14 + hat_bob, metal=0.95, ao=1.0)
        hline(cx - 7, cx + 8, 14 + hat_bob, "g")
        hline(cx + 5, cx + 8, 14 + hat_bob, "m")
        eplot(cx - 3, 14 + hat_bob, "y")
        eplot(cx + 4, 14 + hat_bob, "y")

        for x in range(cx - 11, cx + 13):
            u = (x - (cx + 0.5)) / 11.5
            set_n(x, 15 + hat_bob, u * 0.30, 0.82)  # Strongly upward-facing brim top!
            set_m(x, 15 + hat_bob, metal=0.10, ao=1.0)
        hline(cx - 11, cx + 12, 15 + hat_bob, "t")
        hline(cx - 11, cx - 5, 15 + hat_bob, "h")
        hline(cx - 11, cx - 8, 15 + hat_bob, "c")
        hline(cx + 7, cx + 12, 15 + hat_bob, "n")

        for x in range(cx - 10, cx + 12):
            u = (x - (cx + 0.5)) / 10.5
            set_n(x, 16 + hat_bob, u * 0.20, -0.76)  # Downward-facing brim underside!
            set_m(x, 16 + hat_bob, metal=0.0, ao=0.45)
        hline(cx - 10, cx + 11, 16 + hat_bob, "0")

        # 2. Expressive "3 AM Merlin" face (y=17..21) — rounded cheeks + under-brim AO!
        face_y = 17 + hat_bob
        for ry in range(face_y, face_y + 5):
            for x in range(cx - 5, cx + 7):
                u = (x - (cx + 0.5)) / 5.5
                set_n(x, ry, u * 0.48, 0.05 if ry > face_y else -0.25)
                set_m(x, ry, metal=0.0, ao=0.55 if ry == face_y else 0.92)
        hline(cx - 5, cx + 6, face_y, "o")
        for ry in range(face_y + 1, face_y + 5):
            hline(cx - 5, cx + 6, ry, "f")
            plot(cx - 5, ry, "j")
            plot(cx + 6, ry, "p")
        hline(cx - 4, cx - 2, face_y, "d")
        hline(cx + 2, cx + 4, face_y, "d")
        if squint:
            hline(cx - 4, cx - 2, face_y + 2, "k")
            hline(cx + 2, cx + 4, face_y + 2, "k")
            plot(cx - 3, face_y + 1, "p")
            plot(cx + 3, face_y + 1, "p")
        elif blink:
            hline(cx - 4, cx - 2, face_y + 2, "o")
            hline(cx + 2, cx + 4, face_y + 2, "o")
            hline(cx - 4, cx - 2, face_y + 1, "f")
            hline(cx + 2, cx + 4, face_y + 1, "f")
        else:
            for ey in (face_y + 1, face_y + 2):
                hline(cx - 4, cx - 2, ey, "w")
                hline(cx + 2, cx + 4, ey, "w")
            plot(cx - 3, face_y + 2, "k")
            plot(cx + 3, face_y + 2, "k")
            hline(cx - 4, cx - 2, face_y + 3, "p")
            hline(cx + 2, cx + 4, face_y + 3, "p")
        # Protruding Merlin nose normal
        plot(cx, face_y + 2, "j")
        set_n(cx, face_y + 2, -0.15, 0.25, 0.95)
        plot(cx, face_y + 3, "p")
        set_n(cx, face_y + 3, 0.0, -0.45, 0.89)
        plot(cx + 1, face_y + 3, "o")
        set_n(cx + 1, face_y + 3, 0.45, -0.35, 0.82)

        # 3. Flowing Pleated Starry Cobalt Robe (y=22..41) — True Cylindrical + Vertical Pleat Normals!
        body_y = 22 + body_bob
        cloak_widths = [
            6, 7, 8, 8, 9, 9, 10, 10, 10, 11,
            11, 11, 12, 12, 12, 12, 13, 13, 13,
        ]
        for off, wh in enumerate(cloak_widths):
            yy = body_y + off
            if yy > 40:
                break
            x0 = cx - wh
            x1 = cx + wh
            for x in range(x0, x1 + 1):
                u = (x - cx) / max(1.0, float(wh))
                # Cylindrical torso + 3 vertical cloth pleat folds that ripple under moving light!
                pleat_nx = math.sin(u * 3.0 * math.pi) * 0.36
                pleat_ao = 0.80 + 0.20 * math.cos(u * 3.0 * math.pi)
                set_n(x, yy, max(-0.88, min(0.88, u * 0.62 + pleat_nx)), 0.08)
                set_m(x, yy, metal=0.05, ao=pleat_ao)
            hline(x0, x1, yy, "r")
            hline(x0, x0 + 3, yy, "l")
            plot(x0, yy, "e")
            hline(x1 - 3, x1, yy, "b")
            plot(x1, yy, "z")
            if off >= 6:
                plot(cx - 5, yy, "b")
                plot(cx + 5, yy, "z")
                set_m(cx - 5, yy, ao=0.68)
                set_m(cx + 5, yy, ao=0.68)
            if 5 <= off <= 8:
                hline(x0, x0 + 2, yy, "i")
                plot(x0, yy, "v")
                hline(x1 - 2, x1, yy, "i")
                plot(x1, yy, "z")
                for sx_c in (x0, x0 + 1, x1 - 1, x1):
                    set_m(sx_c, yy, metal=0.30, ao=0.95)
        for sy in range(body_y + 4, 40):
            plot(cx, sy, "i")
            plot(cx - 1, sy, "v" if sy % 3 == 0 else "l")
            plot(cx + 1, sy, "z")
            set_n(cx - 1, sy, -0.35, 0.05)
            set_n(cx, sy, 0.0, 0.12, 0.99)
            set_n(cx + 1, sy, 0.35, 0.05)
            set_m(cx, sy, metal=0.25, ao=0.95)
        # Waving metallic gold robe hem (y=40..41)
        for hx in range(cx - 13, cx + 14):
            wave_dy = 1 if ((hx + hem_wave) % 4 == 0) else 0
            hem_ch = "g" if hx < cx + 7 else "m"
            u = (hx - cx) / 13.0
            plot(hx, 40 + wave_dy, hem_ch)
            set_n(hx, 40 + wave_dy, u * 0.65, 0.25)
            set_m(hx, 40 + wave_dy, metal=0.88, ao=1.0)
            plot(hx, 41 + wave_dy, "z")
            set_n(hx, 41 + wave_dy, u * 0.55, -0.55)
            set_m(hx, 41 + wave_dy, metal=0.0, ao=0.62)

        # Emissive twinkling stars & crescent moons on robe skirt
        robe_stars = [
            (-9, 29, "y"), (9, 28, "y"), (-7, 33, "g"), (6, 33, "y"),
            (-10, 36, "y"), (-5, 37, "g"), (4, 36, "w"), (9, 37, "y"),
            (-8, 39, "w"), (7, 39, "g"),
        ]
        for sdx, sy_pt, sch in robe_stars:
            eplot(cx + sdx, sy_pt + body_bob, sch)
        for mdx, my in ((-4, 33), (5, 34)):
            my2 = my + body_bob
            eplot(cx + mdx, my2, "g")
            eplot(cx + mdx, my2 + 1, "g")
            eplot(cx + mdx + 1, my2 + 1, "y")

        # 4. Sweeping thick mustache & flowing cylindrical silver beard (front layer over robe!)
        my_base = face_y + 4
        for mx in range(cx - 9, cx + 10):
            u = (mx - cx) / 9.0
            set_n(mx, my_base, u * 0.60, 0.28)
            set_m(mx, my_base, metal=0.0, ao=1.0)
            set_n(mx, my_base + 1, u * 0.65, -0.25)
            set_m(mx, my_base + 1, metal=0.0, ao=0.92)
        hline(cx - 8, cx - 1, my_base, "w")
        hline(cx + 1, cx + 8, my_base, "w")
        hline(cx - 9, cx - 2, my_base + 1, "d")
        hline(cx + 2, cx + 9, my_base + 1, "q")
        beard_spans = [
            (-5, 5), (-4, 4), (-4, 4), (-3, 4),
            (-3, 3), (-2, 3), (-2, 2), (-1, 2), (-1, 1),
        ]
        for boff, (bdx0, bdx1) in enumerate(beard_spans):
            by = my_base + 2 + boff
            lag_val = math.sin(beard_phase - boff * 0.45) * beard_amp * (boff / 8.0)
            dx = int(round(lag_val))
            bx0 = cx + bdx0 + dx
            bx1 = cx + bdx1 + dx
            bcx = (bx0 + bx1) * 0.5
            bhw = max(1.0, (bx1 - bx0) * 0.5)
            # True AO shadow cast by beard onto robe pixels underneath!
            plot(bx1 + 1, by + 1, "z")
            set_m(bx1 + 1, by + 1, ao=0.48)
            set_m(bx0 - 1, by + 1, ao=0.65)
            for bx in range(bx0, bx1 + 1):
                u = (bx - bcx) / bhw
                set_n(bx, by, u * 0.72, -0.16)
                set_m(bx, by, metal=0.0, ao=1.0)
            hline(bx0, bx1, by, "w" if boff < 3 else ("d" if boff < 6 else "q"))
            plot(bx0, by, "w" if boff < 5 else "d")
            plot(bx1, by, "s")
            if bx1 - bx0 >= 3:
                plot(bx1 - 1, by, "q" if boff < 4 else "s")
        tip_dx = int(round(math.sin(beard_phase - 4.0) * beard_amp))
        plot(cx + 1 + tip_dx, my_base + 11, "s")
        set_n(cx + 1 + tip_dx, my_base + 11, 0.25, -0.45)
        plot(cx + 1 + tip_dx, my_base + 12, "x")
        set_n(cx + 1 + tip_dx, my_base + 12, 0.30, -0.60)

        # 5. Sandals peeking below robe hem (y=42..45) — rounded top-facing toe cap normals
        for fx0, fy0 in ((cx - 7 + l_foot[0], 42 + l_foot[1]), (cx + 3 + r_foot[0], 42 + r_foot[1])):
            for fx in range(fx0, fx0 + 5):
                u = (fx - (fx0 + 2.0)) / 2.5
                set_n(fx, fy0, u * 0.40, 0.55)
                set_m(fx, fy0, metal=0.0, ao=0.82)
            for fx in range(fx0 - 1, fx0 + 6):
                u = (fx - (fx0 + 2.0)) / 3.5
                set_n(fx, fy0 + 1, u * 0.45, -0.35)
                set_m(fx, fy0 + 1, metal=0.0, ao=0.75)
            hline(fx0, fx0 + 4, fy0, "f")
            plot(fx0, fy0, "j")
            hline(fx0 - 1, fx0 + 5, fy0 + 1, "u")
            plot(fx0 + 2, fy0, "U")

        # 6. Classic Mouse-Cursor Staff on right (x=37..45) — cylinder shaft + metallic ring + EMISSIVE cursor!
        sx = 37 + recoil_x + staff_dx
        sy_top = 16 + staff_dy + body_bob
        for sy in range(sy_top, min(45, sy_top + 27)):
            plot(sx, sy, "u")
            set_n(sx, sy, 0.55, 0.0)
            set_m(sx, sy, metal=0.10, ao=0.95)
            plot(sx - 1, sy, "U" if sy % 4 == 0 else "u")
            set_n(sx - 1, sy, -0.55, 0.0)
            set_m(sx - 1, sy, metal=0.10, ao=1.0)
            if sy % 5 == 0:
                plot(sx, sy, "g")
                set_m(sx, sy, metal=0.90, ao=1.0)
        hline(sx - 1, sx + 1, sy_top + 8, "g")
        plot(sx - 1, sy_top + 8, "y")
        for rx in (sx - 1, sx, sx + 1):
            set_n(rx, sy_top + 8, (rx - sx) * 0.65, 0.25)
            set_m(rx, sy_top + 8, metal=0.95, ao=1.0)

        # Self-lit EMISSIVE Pixel Mouse-Cursor Arrow Head + cyan halo + orbiting cast sparkles
        cy = 6 + staff_dy + body_bob
        halo_pts = [(-1, 1), (-1, 5), (0, -1), (2, 1), (4, 4), (6, 7), (3, 10)]
        if cast_glow > 0:
            halo_pts.extend([(-2, 3), (1, -2), (4, 1), (7, 5), (5, 9), (0, 9)])
        for hdx, hdy in halo_pts:
            eplot(sx + hdx, cy + hdy, "A" if cast_glow == 2 else "a")
        cursor_rows = [
            "w.",
            "ww.",
            "www.",
            "wwww.",
            "wwwww.",
            "wwwwww.",
            "wwwwwww.",
            "wwwww.",
            "ww.ww.",
            "w...ww.",
            "....ww.",
        ]
        for ay, crow in enumerate(cursor_rows):
            for ax, ch in enumerate(crow):
                if ch == "w":
                    eplot(sx + ax - 1, cy + ay, "w")
                    if ax == 0 or ay == 0:
                        eplot(sx + ax - 2, cy + ay, "a")

        sp_offsets = [(-2, -1), (3, -2), (6, 2), (7, 8), (2, 11), (-3, 7), (-3, 2), (1, -2)]
        sp_dx, sp_dy = sp_offsets[sparkle_phase % len(sp_offsets)]
        eplot(sx + sp_dx, cy + sp_dy, "A" if cast_glow > 0 else "a")
        if cast_glow == 2:
            eplot(sx + sp_dx + 1, cy + sp_dy, "w")
            eplot(sx + sp_dx, cy + sp_dy - 1, "a")

        diffuse = render_pixel_grid(["".join(row) for row in grid], wiz_pal, scale=1, auto_outline=True)
        emissive = render_pixel_grid(["".join(row) for row in egrid], wiz_pal, scale=1, auto_outline=False)

        # Encode true part-aware 3D normal map (neutral flat normal on 1px outline — ZERO bubble edge!)
        d_arr = np.asarray(diffuse, dtype=np.uint8)
        alpha_mask = (d_arr[:, :, 3] > 0).astype(np.uint8) * 255
        n_out = np.zeros((48, 48, 4), dtype=np.uint8)
        n_out[:, :, 0] = np.clip((nbuf[:, :, 0] * 0.5 + 0.5) * 255.0, 0.0, 255.0).astype(np.uint8)
        n_out[:, :, 1] = np.clip((nbuf[:, :, 1] * 0.5 + 0.5) * 255.0, 0.0, 255.0).astype(np.uint8)
        n_out[:, :, 2] = np.clip((nbuf[:, :, 2] * 0.5 + 0.5) * 255.0, 0.0, 255.0).astype(np.uint8)
        n_out[:, :, 3] = alpha_mask

        m_out = np.zeros((48, 48, 4), dtype=np.uint8)
        m_out[:, :, 0] = np.clip(mbuf[:, :, 0] * 255.0, 0.0, 255.0).astype(np.uint8)
        m_out[:, :, 1] = np.clip(mbuf[:, :, 1] * 255.0, 0.0, 255.0).astype(np.uint8)
        m_out[:, :, 2] = np.clip(mbuf[:, :, 2] * 255.0, 0.0, 255.0).astype(np.uint8)
        m_out[:, :, 3] = alpha_mask

        return (
            diffuse,
            Image.fromarray(n_out, mode="RGBA"),
            Image.fromarray(m_out, mode="RGBA"),
            emissive,
        )

    rows_data = [
        [make_wizard_v3("idle", i) for i in range(6)],
        [make_wizard_v3("walk", i) for i in range(8)],
        [make_wizard_v3("cast", i) for i in range(4)],
        [make_wizard_v3("hit", i) for i in range(2)],
    ]
    sheet = pack_grid([[t[0] for t in r] for r in rows_data], cols=8, frame_px=48)
    normal_sheet = pack_grid([[t[1] for t in r] for r in rows_data], cols=8, frame_px=48)
    mask_sheet = pack_grid([[t[2] for t in r] for r in rows_data], cols=8, frame_px=48)
    emissive_sheet = pack_grid([[t[3] for t in r] for r in rows_data], cols=8, frame_px=48)

    sheet.save(sprites_dir / "player_sheet_v3.png")
    normal_sheet.save(sprites_dir / "player_sheet_v3_n.png")
    mask_sheet.save(sprites_dir / "player_sheet_v3_m.png")
    emissive_sheet.save(sprites_dir / "player_sheet_v3_e.png")
    # Preserve old silhouette-erosion normal map strictly for side-by-side comparison in art_sample.tscn
    make_normal_map(sheet, strength=2.0, bevel_steps=3, detail=0.25).save(
        sprites_dir / "player_sheet_v3_bubble_n.png"
    )


def build_syntax_error_enemy(sprites_dir: pathlib.Path) -> None:
    """Build 1980s 8-bit ?SYNTAX ERROR CRT terminal-bug (128x16 = 8 frames) + 3D normal/mask/emissive."""
    pal = {
        "s": _rgba("#165934"),  # Luminous dark-emerald CRT phosphor screen glow
        "d": _rgba("#228b4e"),  # Solid emerald chassis shadow bevel
        "g": _rgba("#39ff14"),  # Bright CRT phosphor neon green body
        "b": _rgba("#d8ffb8"),  # Bright lime-white rim highlight
        "w": _rgba("#f4ffe8"),  # Blazing white-lime "?" & cursor core
        "k": OUTLINE,           # Crisp 1px outer outline & glyph drop shadow
    }

    def make_frame(idx: int) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
        c = LayerCanvas(16, 16)
        bob = 1 if idx in (2, 3, 6, 7) else 0
        cursor_on = idx < 4
        ant_shift = 1 if idx in (1, 2, 5, 6) else 0

        # Twin bright emissive glitch antennae
        c.eplot(4 - ant_shift, 1 + bob, "w" if cursor_on else "b")
        c.plot(5, 2 + bob, "g")
        c.eplot(11 + ant_shift, 1 + bob, "w" if not cursor_on else "b")
        c.plot(10, 2 + bob, "g")

        # 3D beveled CRT monitor chassis (x=2..13, y=2..12)
        c.fill_box_3d(2, 2 + bob, 13, 12 + bob, bevel=2, metal=0.25, ao=1.0)
        for y in range(2 + bob, 13 + bob):
            for x in range(2, 14):
                if y == 2 + bob and x in (7, 8):
                    continue
                if y == 2 + bob:
                    c.plot(x, y, "b" if x < 9 else "g")
                elif x == 2:
                    c.plot(x, y, "b" if y < 7 + bob else "g")
                elif x == 13:
                    c.plot(x, y, "g" if y < 8 + bob else "d")
                elif y == 12 + bob:
                    c.plot(x, y, "d")
                elif y == 11 + bob:
                    c.plot(x, y, "g" if x < 11 else "d")
                else:
                    c.plot(x, y, "s" if (y % 2 == 0) else "d")

        # Recessed slightly-curved CRT glass screen (x=3..12, y=3..10)
        for x in range(3, 13):
            c.plot(x, 3 + bob, "g" if x in (7, 8) else "s")
            c.set_m(x, 3 + bob, metal=0.10, ao=0.72)
        for y in range(4 + bob, 11 + bob):
            for x in range(3, 13):
                c.plot(x, y, "s" if ((y - bob) % 2 == 0) else "k")
                c.set_n(x, y, (x - 7.5) * 0.05, -(y - (7.0 + bob)) * 0.05, 0.96)
                c.set_m(x, y, metal=0.35, ao=0.82)

        # Emissive "?" glyph + dark drop shadow
        q_pts = [(4, 4), (5, 4), (6, 4), (6, 5), (5, 6), (5, 7), (5, 9)]
        for qx, qy in q_pts:
            c.plot(qx + 1, qy + bob, "k")
            c.plot(qx, qy + 1 + bob, "k")
        for qx, qy in q_pts:
            c.eplot(qx, qy + bob, "w" if qy <= 6 or qy == 9 else "b")

        # Emissive blinking 80s block / underline cursor
        if cursor_on:
            for cy in range(5 + bob, 10 + bob):
                c.plot(11, cy, "k")
                c.eplot(9, cy, "w" if cy < 7 + bob else "b")
                c.eplot(10, cy, "g")
        else:
            c.eplot(9, 9 + bob, "w")
            c.eplot(10, 9 + bob, "b")

        # Articulated 6-leg tripod skitter gait with directional claw normals
        phase = idx % 4
        lift_a = 1 if phase in (0, 1) else 0
        lift_b = 1 - lift_a
        for lx, ly, ch, nx in (
            (1, 7 + bob + lift_a, "b", -0.7), (1, 10 + bob + lift_b, "g", -0.7),
            (14, 7 + bob + lift_b, "b", 0.7), (14, 10 + bob + lift_a, "g", 0.7),
        ):
            c.plot(lx, ly, ch)
            c.set_n(lx, ly, nx, 0.2)
            c.set_m(lx, ly, metal=0.2, ao=0.95)
        for bx, by, ch in (
            (4, 13 + bob, "b" if lift_a == 0 else "g"),
            (3 + lift_a, 14 + bob, "g"),
            (11, 13 + bob, "b" if lift_b == 0 else "g"),
            (12 - lift_b, 14 + bob, "g"),
            (7 + (1 if phase in (2, 3) else 0), 13 + bob, "b"),
        ):
            c.plot(bx, by, ch)
            c.set_n(bx, by, 0.0, -0.4)
            c.set_m(bx, by, metal=0.2, ao=0.9)

        return c.to_images(pal, auto_outline=True)

    save_multilayer_strip([make_frame(i) for i in range(8)], sprites_dir / "enemy_syntax_error_sheet.png")


def build_popup_ad_enemy(sprites_dir: pathlib.Path) -> None:
    """Build 1990s 16-bit VGA Pop-Up Ad enemy (192x24 = 8 frames) + 3D normal/mask/emissive."""
    pal = {
        "N": _rgba("#1d4ed8"),  # Win95 royal blue titlebar
        "B": _rgba("#2563eb"),  # Win95 titlebar mid blue
        "T": _rgba("#06b6d4"),  # Win95 titlebar bright teal right
        "C": _rgba("#7df9ff"),  # Titlebar specular glint
        "W": _rgba("#f8fafc"),  # Crisp raised white-silver bevel
        "L": _rgba("#d8e1ec"),  # Window content bright silver-gray
        "M": _rgba("#9fb0c5"),  # Dithered gray midtone
        "S": _rgba("#64748b"),  # Recessed shadow gray
        "R": _rgba("#ef4444"),  # Close [x] red
        "r": _rgba("#b91c1c"),  # Close [x] shadow
        "Y": _rgba("#fde047"),  # WIN! starburst bright yellow
        "O": _rgba("#f97316"),  # WIN! starburst orange dither
        "k": OUTLINE,           # Angry eyes / borders
        "w": WHITE,             # Specular / [x] glyph / eye glints
    }

    def make_frame(idx: int) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
        c = LayerCanvas(24, 24)
        bob = 1 if idx in (1, 2, 5, 6) else 0
        flap_seq = [-2, -1, 0, 1, 2, 1, 0, -1]
        wing_dy = flap_seq[idx]
        star_on = (idx % 4) in (0, 1)

        # 3D beveled Win95 window chassis (x=4..19, y=6..19)
        top_y = 6 + bob
        bot_y = 19 + bob
        c.fill_box_3d(4, top_y, 19, bot_y, bevel=2, metal=0.35, ao=1.0)
        for y in range(top_y, bot_y + 1):
            for x in range(4, 20):
                if y == top_y or x == 4:
                    c.plot(x, y, "W")
                    c.set_m(x, y, metal=0.65, ao=1.0)
                elif y == bot_y or x == 19:
                    c.plot(x, y, "S")
                    c.set_m(x, y, metal=0.35, ao=0.78)
                else:
                    grad = ((x - 4) + (y - top_y)) / 28.0
                    thresh = (BAYER_2X2[y & 1][x & 1] + 0.5) / 4.0
                    c.plot(x, y, "M" if grad > thresh * 0.72 + 0.25 else "L")
                    c.set_m(x, y, metal=0.10, ao=0.95)

        # Raised glossy Win95 titlebar (x=5..18, y=top_y+1..top_y+3)
        for ty in range(top_y + 1, top_y + 4):
            for tx in range(5, 19):
                if tx < 9:
                    col = "N"
                elif tx < 14:
                    col = "B" if ((tx + ty) % 2 == 0) else "N"
                else:
                    col = "T" if tx > 15 else ("T" if (tx & 1) else "B")
                if ty == top_y + 1 and tx in (5, 6, 15):
                    col = "C"
                c.plot(tx, ty, col)
                c.set_n(tx, ty, (tx - 11.5) * 0.04, 0.35 if ty == top_y + 1 else 0.05)
                c.set_m(tx, ty, metal=0.55, ao=1.0)

        # Tilted flapping 3D titlebar wings on left (x=1..3) and right (x=20..22)
        w_ny = -wing_dy * 0.25
        for wy in range(top_y + 1 + wing_dy, top_y + 4 + wing_dy):
            for wx, ch, wnx in (
                (2, "B", -0.55), (3, "N", -0.35),
                (1, "C" if wy == top_y + 1 + wing_dy else "B", -0.75),
                (20, "T", 0.35), (21, "T", 0.55),
                (22, "C" if wy == top_y + 1 + wing_dy else "T", 0.75),
            ):
                wy2 = wy + (1 if (wing_dy > 0 and wx in (1, 22)) else 0)
                c.plot(wx, wy2, ch)
                c.set_n(wx, wy2, wnx, w_ny)
                c.set_m(wx, wy2, metal=0.45, ao=0.95)

        # Emissive red [x] close button
        for by in range(top_y + 1, top_y + 4):
            for bx in range(16, 19):
                c.plot(bx, by, "r" if (by == top_y + 3 or bx == 18) else "R")
                c.set_m(bx, by, metal=0.4, ao=1.0)
        c.eplot(17, top_y + 2, "w")

        # Emissive blinking "WIN!" starburst badge
        if star_on:
            for sy in range(top_y + 4, top_y + 8):
                for sx in range(5, 10):
                    if abs(sx - 7) + abs(sy - (top_y + 5)) <= 2:
                        c.eplot(sx, sy, "Y" if ((sx + sy) % 2 == 0) else "O")
            c.eplot(7, top_y + 5, "w")
        else:
            c.eplot(6, top_y + 5, "O")
            c.eplot(7, top_y + 5, "Y")
            c.eplot(8, top_y + 6, "O")

        # Angry glaring eyes with emissive red glint
        ey = top_y + 8
        c.plot(7, ey - 1, "k")
        c.plot(8, ey, "k")
        c.plot(9, ey, "k")
        c.plot(16, ey - 1, "k")
        c.plot(15, ey, "k")
        c.plot(14, ey, "k")
        for gx in (7, 8, 9, 14, 15, 16):
            c.plot(gx, ey + 1, "w")
            c.plot(gx, ey + 2, "L")
        c.plot(8, ey + 1, "k")
        c.plot(15, ey + 1, "k")
        c.eplot(8, ey + 2, "R")
        c.eplot(15, ey + 2, "R")

        for mx in range(8, 16):
            c.plot(mx, bot_y - 2, "S" if (mx + idx) % 2 == 0 else "k")
            c.set_m(mx, bot_y - 2, ao=0.65)

        return c.to_images(pal, auto_outline=True)

    save_multilayer_strip([make_frame(i) for i in range(8)], sprites_dir / "enemy_popup_ad_sheet.png")


def build_quick_save_pickup(sprites_dir: pathlib.Path) -> None:
    """Build animated 32x32 x 8 Y-axis spinning Quick Save floppy disk with 3D normals, mask, and emissive."""
    pal = {
        "D": _rgba("#1d4ed8"),  # Classic 3.5" floppy deep cobalt shadow (pops on dark floors!)
        "B": _rgba("#2563eb"),  # Classic 3.5" cobalt-blue floppy shell
        "H": _rgba("#60a5fa"),  # Crisp sky-blue top-left bevel highlight
        "S": _rgba("#e2e8f0"),  # Metal shutter bright silver
        "M": _rgba("#94a3b8"),  # Metal shutter shaded
        "R": _rgba("#ef4444"),  # SAVE red header
        "r": _rgba("#b91c1c"),  # SAVE red shadow
        "P": _rgba("#f8fafc"),  # White paper label
        "L": _rgba("#cbd5e1"),  # Paper ruled line
        "G": _rgba("#fbbf24"),  # Gold hub accent
        "W": WHITE,             # Glint sweep white
        "k": OUTLINE,
    }

    def make_frame(idx: int) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
        lc = LayerCanvas(32, 32)

        theta = idx * (math.tau / 8.0)
        cos_t = math.cos(theta)
        sin_t = math.sin(theta)
        width = max(4, int(round(26.0 * abs(cos_t))))
        x0 = (32 - width) // 2
        x1 = x0 + width - 1
        y0 = 4
        y1 = 27
        is_front = cos_t >= -0.05
        is_edge = width <= 5
        face_nx = max(-0.62, min(0.62, sin_t * (0.60 if is_front else -0.60)))

        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if not is_edge:
                    if is_front and x >= x1 - 1 and y <= y0 + 1:
                        continue
                    if not is_front and x <= x0 + 1 and y <= y0 + 1:
                        continue
                if x == x0 or y == y0:
                    ch = "H"
                elif x == x1 or y == y1:
                    ch = "D"
                else:
                    ch = "B"
                lc.plot(x, y, ch)
                nx_b = -0.58 if x == x0 else (0.58 if x == x1 else face_nx)
                ny_b = 0.58 if y == y0 else (-0.58 if y == y1 else 0.0)
                lc.set_n(x, y, nx_b, ny_b)
                lc.set_m(x, y, metal=0.22, ao=1.0)

        if is_edge:
            lc.fill_cylinder_x(x0, x1, y0, y1, ny=0.0, strength=0.82, metal=0.45, ao=0.95)
            for y in range(y0 + 2, y1 - 1):
                lc.plot(x0 + 1, y, "S" if idx == 6 else "H")
                lc.plot(x0 + 2, y, "D")
                lc.set_m(x0 + 1, y, metal=0.85, ao=1.0)
        elif is_front:
            # Top high-metallic silver sliding shutter
            sh_w = max(4, int(round(width * 0.56)))
            sh_x0 = x0 + max(2, int(round(width * 0.16)))
            sh_x1 = min(x1 - 2, sh_x0 + sh_w - 1)
            for y in range(y0 + 1, y0 + 9):
                for x in range(sh_x0, sh_x1 + 1):
                    lc.plot(x, y, "S" if x < sh_x1 - 1 else "M")
                    nx_s = max(-0.80, min(0.80, face_nx + (-0.30 if x == sh_x0 else (0.30 if x == sh_x1 else 0.0))))
                    ny_s = 0.35 if y == y0 + 1 else (-0.35 if y == y0 + 8 else 0.05)
                    lc.set_n(x, y, nx_s, ny_s)
                    lc.set_m(x, y, metal=0.94, ao=1.0)
            slot_x = sh_x1 - max(1, sh_w // 4)
            for y in range(y0 + 2, y0 + 8):
                lc.plot(slot_x, y, "D")
                lc.set_m(slot_x, y, metal=0.10, ao=0.58)

            # Lower red + white "SAVE" paper label (matte paper with crisp red header)
            lb_x0 = x0 + max(2, width // 8)
            lb_x1 = x1 - max(2, width // 8)
            for y in range(y0 + 12, y1 - 1):
                for x in range(lb_x0, lb_x1 + 1):
                    if y <= y0 + 15:
                        lc.plot(x, y, "R" if x < lb_x1 else "r")
                        lc.set_m(x, y, metal=0.12, ao=1.0)
                    elif y in (y0 + 18, y0 + 21):
                        lc.plot(x, y, "L")
                        lc.set_m(x, y, metal=0.05, ao=0.94)
                    else:
                        lc.plot(x, y, "P")
                        lc.set_m(x, y, metal=0.06, ao=1.0)
            if lb_x1 - lb_x0 >= 6:
                mid_y = y0 + 13
                for dx in range(lb_x0 + 1, lb_x1, 2):
                    lc.eplot(dx, mid_y, "W")
        else:
            # Back face: metallic shutter + 3D domed circular metal spindle hub
            sh_w = max(4, int(round(width * 0.56)))
            sh_x0 = x1 - max(2, int(round(width * 0.16))) - sh_w + 1
            sh_x1 = min(x1 - 2, sh_x0 + sh_w - 1)
            sh_x0 = max(x0 + 2, sh_x0)
            for y in range(y0 + 1, y0 + 9):
                for x in range(sh_x0, sh_x1 + 1):
                    lc.plot(x, y, "S" if x > sh_x0 + 1 else "M")
                    lc.set_m(x, y, metal=0.92, ao=1.0)
            hub_rx = max(2, width // 5)
            hub_ry = 4
            cy = 18
            for y in range(cy - hub_ry, cy + hub_ry + 1):
                for x in range(16 - hub_rx, 16 + hub_rx + 1):
                    nx = (x - 16) / max(1.0, float(hub_rx))
                    ny = (y - cy) / float(hub_ry)
                    if nx * nx + ny * ny <= 1.0:
                        lc.plot(x, y, "S" if ny < 0.2 else "M")
                        lc.set_n(x, y, max(-0.82, min(0.82, face_nx + nx * 0.50)), -ny * 0.60)
                        lc.set_m(x, y, metal=0.95, ao=1.0)
            lc.plot(16, cy, "D")
            lc.set_m(16, cy, metal=0.20, ao=0.60)
            lc.eplot(16, cy - 1, "G")

        # Frames 6–7 self-lit diagonal white glint sweep + 4-point corner sparkle star
        if idx in (6, 7):
            diag_center = 24 if idx == 6 else 31
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if lc.grid[y][x] != "." and abs((x + y) - diag_center) <= 1:
                        lc.eplot(x, y, "W")
            sp_x = min(30, x1 + 1) if idx == 6 else max(1, x0)
            sp_y = 6 if idx == 6 else 10
            for sdx, sdy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
                lc.eplot(sp_x + sdx, sp_y + sdy, "W")

        return lc.to_images(pal, auto_outline=True)

    save_multilayer_strip([make_frame(i) for i in range(8)], sprites_dir / "pickup_quick_save_sheet.png")


def build_geocities_theme(tiles_dir: pathlib.Path) -> None:
    """Build GeoCities Starfield dark seamless 256x256 tile + normal map, 256x32 decals, 32x8 twinkles."""
    tiles_dir.mkdir(parents=True, exist_ok=True)
    size = 256
    arr = np.zeros((size, size, 4), dtype=np.uint8)

    # Dark low-contrast base (#0a0f2c -> #120a2e) + periodic nebula dither + faint 64px wallpaper diamonds
    ys, xs = np.mgrid[0:size, 0:size].astype(np.float32)
    tau_x = xs * (math.tau / float(size))
    tau_y = ys * (math.tau / float(size))

    # Seamless periodic nebula fields (very dark & low contrast for crisp gameplay readability)
    neb_mag = 0.5 + 0.5 * np.sin(tau_x + 0.6) * np.cos(tau_y - 0.9)
    neb_teal = 0.5 + 0.5 * np.cos(tau_x - 1.2) * np.sin(tau_y + 1.4)
    neb_mag = np.clip((neb_mag - 0.62) / 0.38, 0.0, 1.0)
    neb_teal = np.clip((neb_teal - 0.64) / 0.36, 0.0, 1.0)

    bayer = np.array([[0.125, 0.625], [0.875, 0.375]], dtype=np.float32)
    bayer_grid = np.tile(bayer, (size // 2, size // 2))

    mag_mask = neb_mag > bayer_grid
    teal_mask = neb_teal > bayer_grid

    # Base deep space indigo/navy
    r = np.full((size, size), 11, dtype=np.int16)
    g = np.full((size, size), 14, dtype=np.int16)
    b = np.full((size, size), 40, dtype=np.int16)

    # Subtle periodic vertical/horizontal midnight tint shift
    indigo_shift = (0.5 + 0.5 * np.sin(tau_x + tau_y)) > bayer_grid
    r += indigo_shift.astype(np.int16) * 5
    g -= indigo_shift.astype(np.int16) * 2
    b += indigo_shift.astype(np.int16) * 4

    # Low-contrast magenta & teal nebula dither patches
    r += mag_mask.astype(np.int16) * 24
    g += mag_mask.astype(np.int16) * 5
    b += mag_mask.astype(np.int16) * 20

    r += teal_mask.astype(np.int16) * 4
    g += teal_mask.astype(np.int16) * 22
    b += teal_mask.astype(np.int16) * 24

    # Faint 64px dithered-diamond "90s web wallpaper" lattice
    lx = (xs.astype(np.int32) % 64) - 32
    ly = (ys.astype(np.int32) % 64) - 32
    diamond = (np.abs(lx) + np.abs(ly) == 28) & (((xs.astype(np.int32) + ys.astype(np.int32)) & 1) == 0)
    inner_dot = (np.abs(lx) <= 1) & (np.abs(ly) <= 1) & ((np.abs(lx) + np.abs(ly)) <= 1)
    r += diamond.astype(np.int16) * 12 + inner_dot.astype(np.int16) * 10
    g += diamond.astype(np.int16) * 16 + inner_dot.astype(np.int16) * 14
    b += diamond.astype(np.int16) * 28 + inner_dot.astype(np.int16) * 24

    arr[:, :, 0] = np.clip(r, 0, 255).astype(np.uint8)
    arr[:, :, 1] = np.clip(g, 0, 255).astype(np.uint8)
    arr[:, :, 2] = np.clip(b, 0, 255).astype(np.uint8)
    arr[:, :, 3] = 255

    # Recessed 128x128 HTML <TABLE border="2"> frameset cell bevels centered at 64/192 (0-seam wrap!)
    for border_pos in (64, 192):
        arr[border_pos, :, :3] = (28, 56, 92)
        arr[border_pos + 1, :, :3] = (8, 12, 26)
        arr[:, border_pos, :3] = (28, 56, 92)
        arr[:, border_pos + 1, :3] = (8, 12, 26)
    for cy in (64, 192):
        for cx in (64, 192):
            arr[cy + 3:cy + 6, cx + 3:cx + 6, :3] = (34, 82, 118)
            arr[cy + 4, cx + 4, :3] = (64, 152, 184)

    # Muted glowing 90s rainbow <HR> horizontal divider inlaid at y=126..129
    for x in range(size):
        phase = (x / float(size)) * math.tau
        hr_r = int(42 + 28 * (0.5 + 0.5 * math.sin(phase)))
        hr_g = int(44 + 28 * (0.5 + 0.5 * math.sin(phase + 2.09)))
        hr_b = int(68 + 38 * (0.5 + 0.5 * math.sin(phase + 4.18)))
        arr[126, x, :3] = (7, 10, 22)
        arr[127, x, :3] = (hr_r, hr_g, hr_b)
        arr[128, x, :3] = (hr_r // 2, hr_g // 2, hr_b // 2)
        arr[129, x, :3] = (7, 10, 22)

    # Sparse 1px dim stars & crisp 3px cross stars (seeded deterministically, wrapped safely)
    rng = np.random.default_rng(1996)
    dim_star_cols = [
        (68, 88, 140),
        (84, 106, 168),
        (110, 84, 152),
        (66, 124, 148),
    ]
    for _ in range(110):
        sx = int(rng.integers(4, size - 4))
        sy = int(rng.integers(4, size - 4))
        if abs(sy - 127) <= 3:
            continue
        col = dim_star_cols[int(rng.integers(0, len(dim_star_cols)))]
        arr[sy, sx, :3] = col

    for _ in range(16):
        sx = int(rng.integers(6, size - 6))
        sy = int(rng.integers(6, size - 6))
        if abs(sy - 127) <= 4:
            continue
        arm_col = (84, 112, 170) if rng.random() < 0.7 else (130, 88, 168)
        core_col = (150, 184, 232)
        arr[sy, sx, :3] = core_col
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            arr[(sy + dy) % size, (sx + dx) % size, :3] = arm_col

    tile_img = Image.fromarray(arr, mode="RGBA")

    # Verify seamless 2x2 wrap continuity (edge diff vs interior diff)
    tiled = Image.new("RGBA", (size * 2, size * 2))
    for ty in (0, size):
        for tx in (0, size):
            tiled.paste(tile_img, (tx, ty))
    t_arr = np.asarray(tiled, dtype=np.float32)[:, :, :3]
    seam_v = float(np.mean(np.abs(t_arr[:, size - 1] - t_arr[:, size])))
    seam_h = float(np.mean(np.abs(t_arr[size - 1, :] - t_arr[size, :])))
    assert seam_v < 26.0 and seam_h < 26.0, f"Tile seam jump too large: v={seam_v:.2f}, h={seam_h:.2f}"

    tile_img.save(tiles_dir / "tile_geocities.png")
    make_normal_map(tile_img, strength=2.4, bevel_steps=0, detail=0.70, wrap=True).save(
        tiles_dir / "tile_geocities_n.png"
    )

    # 4 oversized 128x64 recessed 90s GeoCities floor landmarks (512x64 atlas)
    _build_geocities_landmarks(tiles_dir)

    # 8 non-trademark 32x32 retro web floor decals (muted contrast so they sit nicely on the floor)
    dpal = {
        "k": _rgba("#0b0e14", 210),
        "s": _rgba("#1e293b", 205),
        "m": _rgba("#475569", 210),
        "l": _rgba("#94a3b8", 215),
        "w": _rgba("#cbd5e1", 220),
        "y": _rgba("#ca8a04", 215),
        "Y": _rgba("#eab308", 220),
        "c": _rgba("#0891b2", 215),
        "C": _rgba("#22d3ee", 220),
        "g": _rgba("#16a34a", 215),
        "G": _rgba("#4ade80", 220),
        "r": _rgba("#dc2626", 215),
        "p": _rgba("#a855f7", 215),
        "b": _rgba("#2563eb", 215),
        "o": _rgba("#d97706", 215),
    }

    def empty_d() -> list[list[str]]:
        return [["."] * 32 for _ in range(32)]

    def put_d(g: list[list[str]], x: int, y: int, ch: str) -> None:
        if 0 <= x < 32 and 0 <= y < 32:
            g[y][x] = ch

    def rect_d(g: list[list[str]], x0: int, y0: int, x1: int, y1: int, ch: str) -> None:
        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                put_d(g, xx, yy, ch)

    def to_decal(g: list[list[str]]) -> Image.Image:
        return render_pixel_grid(["".join(r) for r in g], dpal, scale=1, auto_outline=True)

    decals: list[Image.Image] = []

    # 0: Mini UNDER CONSTRUCTION hazard sign
    g = empty_d()
    for row in range(16):
        half = row // 2 + 1
        for dx in range(-half, half + 1):
            ch = "Y" if (abs(dx) < half - 1 and row > 2 and row < 14) else "k"
            if row >= 14:
                ch = "k" if (dx % 2 == 0) else "Y"
            put_d(g, 16 + dx, 6 + row, ch)
    for yy in range(11, 17):
        put_d(g, 16, yy, "k")
    put_d(g, 16, 18, "k")
    rect_d(g, 15, 22, 17, 26, "m")
    decals.append(to_decal(g))

    # 1: Classic broken-image page icon
    g = empty_d()
    rect_d(g, 7, 5, 24, 26, "w")
    rect_d(g, 8, 6, 23, 25, "l")
    # Torn diagonal crack
    for i in range(6):
        put_d(g, 19 + i, 5 + i, "m")
        for xx in range(20 + i, 25):
            put_d(g, xx, 5 + i, ".")
    rect_d(g, 10, 11, 14, 15, "r")
    rect_d(g, 16, 13, 20, 17, "g")
    rect_d(g, 12, 18, 17, 22, "b")
    for i in range(10):
        put_d(g, 10 + i, 21 - i // 2, "k")
    decals.append(to_decal(g))

    # 2: Hit counter "000420" LED box
    g = empty_d()
    rect_d(g, 3, 10, 28, 21, "m")
    rect_d(g, 4, 11, 27, 20, "k")
    # 6 tiny digit cells
    for d_idx in range(6):
        dx = 6 + d_idx * 3 + (d_idx // 2)
        rect_d(g, dx, 13, dx + 1, 18, "G" if d_idx >= 3 else "g")
        if d_idx < 3:
            put_d(g, dx, 15, "k")
            put_d(g, dx + 1, 16, "k")
    decals.append(to_decal(g))

    # 3: Webring "< >" navigation bar
    g = empty_d()
    rect_d(g, 3, 10, 28, 21, "s")
    rect_d(g, 4, 11, 27, 20, "c")
    rect_d(g, 5, 12, 26, 19, "s")
    # Left arrow <
    for i in range(4):
        put_d(g, 10 - i, 15 - i, "C")
        put_d(g, 10 - i, 16 + i, "C")
    # Right arrow >
    for i in range(4):
        put_d(g, 21 + i, 15 - i, "C")
        put_d(g, 21 + i, 16 + i, "C")
    rect_d(g, 14, 14, 17, 17, "p")
    decals.append(to_decal(g))

    # 4: Tilted "NEW!" starburst pixel badge
    g = empty_d()
    for y in range(7, 25):
        for x in range(5, 27):
            dist = math.hypot((x - 16) * 0.85, (y - 16) * 1.15)
            ang = math.atan2(y - 16, x - 16)
            rad = 8.2 + 2.2 * math.sin(ang * 8.0)
            if dist <= rad:
                put_d(g, x, y, "Y" if dist < rad - 1.8 else "o")
    # Minimal "NEW" strokes
    for yy in range(14, 19):
        put_d(g, 11, yy, "r")
        put_d(g, 14, yy, "r")
        put_d(g, 17, yy, "r")
        put_d(g, 21, yy, "r")
    put_d(g, 12, 15, "r")
    put_d(g, 13, 16, "r")
    put_d(g, 18, 14, "r")
    put_d(g, 18, 16, "r")
    put_d(g, 18, 18, "r")
    decals.append(to_decal(g))

    # 5: Guestbook scroll + quill
    g = empty_d()
    rect_d(g, 8, 6, 22, 24, "l")
    rect_d(g, 7, 6, 23, 8, "o")
    rect_d(g, 7, 23, 23, 25, "o")
    for ly in (11, 14, 17, 20):
        rect_d(g, 10, ly, 19, ly, "s")
    # Quill feather diagonal
    for i in range(9):
        put_d(g, 18 + i, 21 - i, "C" if i > 3 else "w")
    decals.append(to_decal(g))

    # 6: "@" email icon
    g = empty_d()
    for y in range(7, 25):
        for x in range(7, 25):
            d = math.hypot(x - 16, y - 16)
            if 6.2 <= d <= 8.5 and not (x > 17 and y > 19):
                put_d(g, x, y, "C")
            elif 2.4 <= d <= 4.3:
                put_d(g, x, y, "w")
    rect_d(g, 19, 13, 20, 19, "w")
    decals.append(to_decal(g))

    # 7: "800x600" mini CRT resolution badge
    g = empty_d()
    rect_d(g, 4, 8, 27, 23, "m")
    rect_d(g, 5, 9, 26, 22, "s")
    rect_d(g, 7, 11, 24, 19, "c")
    rect_d(g, 8, 12, 23, 18, "k")
    # Mini resolution bars inside CRT
    rect_d(g, 10, 14, 13, 16, "G")
    put_d(g, 15, 15, "Y")
    rect_d(g, 17, 14, 21, 16, "C")
    decals.append(to_decal(g))

    pack_horizontal_strip(decals).save(tiles_dir / "decals_geocities.png")

    # 4-frame 8x8 twinkling star sprite strip (32x8)
    tpal = {
        "d": _rgba("#60a5fa", 140),
        "b": _rgba("#bae6fd", 210),
        "w": _rgba("#ffffff", 245),
        "p": _rgba("#f0abfc", 190),
    }
    tw_patterns = [
        [
            "........",
            "........",
            "........",
            "...d....",
            "........",
            "........",
            "........",
            "........",
        ],
        [
            "........",
            "........",
            "...d....",
            "..dbd...",
            "...d....",
            "........",
            "........",
            "........",
        ],
        [
            "........",
            "...d....",
            "...b....",
            ".dbwbd..",
            "...b....",
            "...d....",
            "........",
            "........",
        ],
        [
            "........",
            "........",
            "...p....",
            "..pbp...",
            "...p....",
            "........",
            "........",
            "........",
        ],
    ]
    tw_frames = [render_pixel_grid(p, tpal, scale=1, auto_outline=False) for p in tw_patterns]
    pack_horizontal_strip(tw_frames).save(tiles_dir / "fx_twinkle_sheet.png")


def _build_geocities_landmarks(tiles_dir: pathlib.Path) -> None:
    """Build 4 oversized 128x64 recessed late-90s GeoCities floor landmarks (512x64 atlas)."""
    lpal = {
        "k": _rgba("#090d1a", 220),
        "s": _rgba("#131d36", 210),
        "b": _rgba("#1e3254", 215),
        "h": _rgba("#385f8c", 220),
        "c": _rgba("#0ea5b7", 215),
        "C": _rgba("#38e8ff", 220),
        "y": _rgba("#b47d09", 215),
        "Y": _rgba("#e5b81a", 220),
        "o": _rgba("#c2590a", 215),
        "g": _rgba("#15803d", 215),
        "G": _rgba("#4ade80", 220),
        "m": _rgba("#a21caf", 215),
        "M": _rgba("#e879f9", 220),
        "w": _rgba("#cbd5e1", 210),
        "r": _rgba("#b91c1c", 215),
    }

    def empty_lm() -> list[list[str]]:
        return [["."] * 128 for _ in range(64)]

    def put_l(g: list[list[str]], x: int, y: int, ch: str) -> None:
        if 0 <= x < 128 and 0 <= y < 64:
            g[y][x] = ch

    def rect_l(g: list[list[str]], x0: int, y0: int, x1: int, y1: int, ch: str) -> None:
        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                put_l(g, xx, yy, ch)

    def frame_box(g: list[list[str]], x0: int, y0: int, x1: int, y1: int) -> None:
        rect_l(g, x0, y0, x1, y1, "s")
        rect_l(g, x0, y0, x1, y0 + 1, "h")
        rect_l(g, x0, y0, x0 + 1, y1, "h")
        rect_l(g, x0, y1 - 1, x1, y1, "k")
        rect_l(g, x1 - 1, y0, x1, y1, "k")

    landmarks: list[Image.Image] = []

    # 0: Wide UNDER CONSTRUCTION caution rug with diagonal hazard stripes & twin pixel cones
    g = empty_lm()
    frame_box(g, 6, 12, 121, 51)
    for y in range(15, 22):
        for x in range(10, 118):
            put_l(g, x, y, "Y" if ((x + y) // 6) % 2 == 0 else "k")
    for y in range(42, 49):
        for x in range(10, 118):
            put_l(g, x, y, "Y" if ((x + y) // 6) % 2 == 0 else "k")
    rect_l(g, 10, 23, 117, 41, "k")
    # Center recessed hazard emblem + pixel lettering bars
    for cone_cx in (24, 104):
        for row in range(12):
            hw = row // 2 + 1
            for dx in range(-hw, hw + 1):
                put_l(g, cone_cx + dx, 26 + row, "w" if row in (5, 6) else "o")
        rect_l(g, cone_cx - 7, 38, cone_cx + 7, 39, "y")
    # Bold center "CONSTRUCTION" dotted neon text strip
    for bx in range(38, 90, 5):
        rect_l(g, bx, 28, bx + 3, 35, "Y")
        rect_l(g, bx + 1, 30, bx + 2, 33, "k")
    landmarks.append(render_pixel_grid(["".join(r) for r in g], lpal, scale=1, auto_outline=False))

    # 1: Giant 7-segment VISITOR COUNTER "001997" floor pad
    g = empty_lm()
    frame_box(g, 10, 10, 117, 53)
    rect_l(g, 14, 14, 113, 21, "b")
    for hx in range(26, 102, 4):
        rect_l(g, hx, 16, hx + 2, 19, "C")
    rect_l(g, 16, 25, 111, 47, "k")
    # 6 large 7-segment LED digits ("0 0 1 9 9 7")
    digits = [
        ("111", "101", "101", "101", "111"),
        ("111", "101", "101", "101", "111"),
        ("010", "110", "010", "010", "111"),
        ("111", "101", "111", "001", "111"),
        ("111", "101", "111", "001", "111"),
        ("111", "001", "010", "010", "010"),
    ]
    for di, dpat in enumerate(digits):
        dx0 = 22 + di * 14
        rect_l(g, dx0 - 2, 27, dx0 + 10, 45, "s")
        rect_l(g, dx0 - 1, 28, dx0 + 9, 44, "k")
        col = "G" if di >= 2 else "g"
        for ry, row_s in enumerate(dpat):
            for rx, bit in enumerate(row_s):
                if bit == "1":
                    rect_l(g, dx0 + rx * 3, 29 + ry * 3, dx0 + rx * 3 + 2, 29 + ry * 3 + 2, col)
    landmarks.append(render_pixel_grid(["".join(r) for r in g], lpal, scale=1, auto_outline=False))

    # 2: WEBRING PORTAL pad ("<< PREV | RING | NEXT >>")
    g = empty_lm()
    frame_box(g, 6, 12, 121, 51)
    rect_l(g, 10, 16, 117, 47, "b")
    rect_l(g, 12, 18, 115, 45, "s")
    # Twin << chevrons on left, >> on right
    for base_x in (20, 30):
        for i in range(8):
            rect_l(g, base_x + i, 31 - i, base_x + i + 1, 32 - i, "C")
            rect_l(g, base_x + i, 31 + i, base_x + i + 1, 32 + i, "C")
    for base_x in (98, 108):
        for i in range(8):
            rect_l(g, base_x - i - 1, 31 - i, base_x - i, 32 - i, "C")
            rect_l(g, base_x - i - 1, 31 + i, base_x - i, 32 + i, "C")
    # Central cyber-ringed planet emblem
    for y in range(20, 44):
        for x in range(52, 76):
            d = math.hypot(x - 64, y - 32)
            if d <= 9.5:
                put_l(g, x, y, "c" if ((x + y) % 3 != 0) else "C")
    for x in range(44, 85):
        ry = int(round(32 + math.sin((x - 64) * 0.14) * 5.0))
        put_l(g, x, ry, "M")
        put_l(g, x, ry + 1, "m")
    landmarks.append(render_pixel_grid(["".join(r) for r in g], lpal, scale=1, auto_outline=False))

    # 3: GUESTBOOK & 800x600 BADGE CLUSTER floor tile
    g = empty_lm()
    frame_box(g, 8, 8, 119, 55)
    # Left guestbook scroll
    rect_l(g, 16, 15, 52, 48, "w")
    rect_l(g, 14, 14, 54, 18, "o")
    rect_l(g, 14, 46, 54, 50, "o")
    for ly in (23, 28, 33, 38, 42):
        rect_l(g, 20, ly, 46, ly + 1, "b")
    # Right "800x600" mini CRT + "NEW!" badge
    rect_l(g, 64, 16, 108, 44, "h")
    rect_l(g, 67, 19, 105, 41, "k")
    rect_l(g, 71, 24, 82, 34, "G")
    rect_l(g, 84, 28, 88, 32, "Y")
    rect_l(g, 90, 24, 101, 34, "C")
    rect_l(g, 78, 45, 94, 49, "b")
    landmarks.append(render_pixel_grid(["".join(r) for r in g], lpal, scale=1, auto_outline=False))

    pack_horizontal_strip(landmarks).save(tiles_dir / "landmarks_geocities.png")


def build_geocities_prop(props_dir: pathlib.Path) -> None:
    """Build dedicated 48x48 GeoCities CRT Web-Shrine & Spinning Globe tower prop + normal map."""
    props_dir.mkdir(parents=True, exist_ok=True)
    pal = {
        "k": OUTLINE,
        "d": _rgba("#334155"),   # Pedestal shadow slate (lifted for dark floors)
        "s": _rgba("#475569"),   # Pedestal mid slate
        "h": _rgba("#94a3b8"),   # Pedestal crisp top bevel
        "b": _rgba("#8a8370"),   # Retro beige CRT shadow
        "B": _rgba("#b5ae9a"),   # Retro beige CRT midtone
        "L": _rgba("#ded8c8"),   # Retro beige CRT lit highlight
        "t": _rgba("#0e4f6e"),   # CRT glass dark teal
        "c": _rgba("#00b8cc"),   # CRT / Web globe cyan
        "C": _rgba("#6ef7ff"),   # Bright globe specular
        "g": _rgba("#22c55e"),   # Globe continent green
        "y": _rgba("#facc15"),   # Caution stripe yellow
        "m": _rgba("#e879f9"),   # Dial-up magenta accent
        "w": WHITE,
    }
    grid = [["."] * 48 for _ in range(48)]

    def plot(x: int, y: int, ch: str) -> None:
        if 0 <= x < 48 and 0 <= y < 48:
            grid[y][x] = ch

    def rect(x0: int, y0: int, x1: int, y1: int, ch: str) -> None:
        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                plot(xx, yy, ch)

    # Pedestal base with yellow/black caution trim (y=36..44)
    rect(8, 36, 39, 44, "s")
    rect(8, 36, 39, 37, "h")
    rect(8, 43, 39, 44, "d")
    for x in range(10, 38):
        plot(x, 40, "y" if ((x // 3) % 2 == 0) else "k")
        plot(x, 41, "y" if (((x + 1) // 3) % 2 == 0) else "k")

    # Retro beige CRT tower monitor (y=17..35)
    rect(11, 17, 36, 35, "B")
    rect(11, 17, 36, 18, "L")
    rect(11, 17, 12, 35, "L")
    rect(35, 17, 36, 35, "b")
    rect(11, 34, 36, 35, "b")
    # Recessed CRT glass screen with glowing 90s webpage wireframe
    rect(14, 20, 33, 31, "t")
    rect(14, 20, 33, 21, "d")
    rect(16, 22, 31, 23, "m")  # Title banner
    rect(16, 25, 22, 29, "c")  # Left frameset sidebar
    rect(24, 25, 31, 26, "C")  # Content line 1
    rect(24, 28, 29, 29, "w")  # Content line 2
    plot(15, 21, "C")

    # Top glowing pixel Web Globe finial (y=4..16)
    rect(21, 15, 26, 16, "h")
    for y in range(4, 15):
        for x in range(18, 30):
            d = math.hypot(x - 23.5, y - 9.0)
            if d <= 5.4:
                ch = "C" if (x < 22 and y < 8) else ("g" if ((x + y * 2) % 5 == 0) else "c")
                if d > 4.4 and x > 24:
                    ch = "t"
                plot(x, y, ch)
    plot(21, 6, "w")

    img = render_pixel_grid(["".join(r) for r in grid], pal, scale=1, auto_outline=True)
    img.save(props_dir / "prop_shrine_geocities.png")
    make_normal_map(img, strength=2.0, bevel_steps=3, detail=0.25).save(
        props_dir / "prop_shrine_geocities_n.png"
    )


def main() -> int:
    repo_root = SCRIPT_DIR.parent.parent
    sprites_dir = repo_root / "game" / "assets" / "sprites"
    tiles_dir = repo_root / "game" / "assets" / "tilesets"
    props_dir = repo_root / "game" / "assets" / "props"
    sprites_dir.mkdir(parents=True, exist_ok=True)
    tiles_dir.mkdir(parents=True, exist_ok=True)

    build_wizard_v3(sprites_dir)
    build_syntax_error_enemy(sprites_dir)
    build_popup_ad_enemy(sprites_dir)
    build_quick_save_pickup(sprites_dir)
    build_geocities_theme(tiles_dir)
    build_geocities_prop(props_dir)
    print("Generated v0.5.0 Hi-Bit sample slice assets & normal maps successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
