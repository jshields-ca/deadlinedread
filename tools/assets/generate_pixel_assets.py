#!/usr/bin/env python3
"""Generate cohesive 32x32 Neon Pixel Art sprite sheets, seamless biome tilesets, and icons.

All sprites strictly follow docs/ART_STYLE.md: dark #0b0e14 1px outlines, dark-IDE neon
palette, 2-frame animation strips for entities, and seamless 128x128 biome floor patterns.
Output files are saved under game/assets/ (All Rights Reserved — see LICENSE-ASSETS).
"""

from __future__ import annotations

import pathlib

import numpy as np
from PIL import Image, ImageDraw

from process_sprites import pack_horizontal_strip


def _rgba(hex_code: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = hex_code.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


OUTLINE = _rgba("#0b0e14")
WHITE = _rgba("#ffffff")
DARK_VISOR = _rgba("#12161c")


def render_pixel_grid(
    rows: list[str],
    palette: dict[str, tuple[int, int, int, int]],
    scale: int = 2,
    auto_outline: bool = True,
) -> Image.Image:
    """Render an ASCII pixel-art matrix with optional 1px dark outline and integer scale."""
    h = len(rows)
    w = len(rows[0])
    base = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = base.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != "." and ch in palette:
                px[x, y] = palette[ch]

    if auto_outline:
        outlined = base.copy()
        opx = outlined.load()
        for y in range(h):
            for x in range(w):
                if px[x, y][3] == 0:
                    has_neighbor = False
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 0:
                            has_neighbor = True
                            break
                    if has_neighbor:
                        opx[x, y] = OUTLINE
        base = outlined

    if scale > 1:
        base = base.resize((w * scale, h * scale), Image.Resampling.NEAREST)
    return base


def build_entity_sprites(sprites_dir: pathlib.Path) -> None:
    sprites_dir.mkdir(parents=True, exist_ok=True)

    # 1. Player: Mid-90s Web Wizard v2 ("3 AM Merlin" in starry cobalt-teal robe, sandals & Cursor Staff)
    # Native 48x48 x 4 horizontal strip with 4-step shading + 1px dark outline
    wiz_pal = {
        "n": _rgba("#0c3b5e"),   # Hat/robe shadow navy-teal
        "t": _rgba("#1b6ca8"),   # Hat/robe cobalt midtone
        "h": _rgba("#00a8b5"),   # Netscape teal highlight
        "c": _rgba("#48f5ff"),   # Arcane cyan specular rim
        "b": _rgba("#102542"),   # Cloak deep fold
        "r": _rgba("#1b4370"),   # Robe primary slate-blue
        "l": _rgba("#2e6eb5"),   # Robe lit fold
        "i": _rgba("#4338ca"),   # Indigo cuff / center seam trim
        "g": _rgba("#fbbf24"),   # Gold crescent moon / trim
        "y": _rgba("#ffe600"),   # Twinkling yellow star
        "f": _rgba("#f1c27d"),   # Warm skin tone
        "p": _rgba("#d49b57"),   # Nose / tired eye shadow
        "q": _rgba("#e2e8f0"),   # Silver-white beard midtone
        "s": _rgba("#94a3b8"),   # Beard cool shadow
        "u": _rgba("#78350f"),   # Staff wood / sandals
        "d": _rgba("#a16207"),   # Sandal strap / staff wrap
        "a": _rgba("#00e5ff"),   # Arcane cursor halo
        "k": OUTLINE,            # Pupils & crisp detail lines
        "w": WHITE,              # Specular whites / eyes / cursor arrow
    }

    def make_wizard_frame(frame_idx: int) -> Image.Image:
        grid = [["."] * 48 for _ in range(48)]

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 48 and 0 <= y < 48:
                grid[y][x] = ch

        def hline(x0: int, x1: int, y: int, ch: str) -> None:
            for x in range(x0, x1 + 1):
                plot(x, y, ch)

        hat_bob = 1 if frame_idx in (1, 3) else 0
        # Crooked pointed starry hat (y=2..14)
        hat_rows = [
            (24, 27, 2), (22, 27, 3), (20, 26, 4), (18, 25, 5),
            (17, 25, 6), (16, 25, 7), (15, 26, 8), (15, 26, 9),
            (14, 27, 10), (14, 27, 11), (13, 28, 12), (13, 28, 13),
        ]
        for x0, x1, yy in hat_rows:
            ry = yy + hat_bob
            hline(x0, x1, ry, "t")
            hline(x0, x0 + 1, ry, "h")
            plot(x0, ry, "c")
            hline(x1 - 1, x1, ry, "n")
        # Hat stars & crescent moon
        plot(21, 5 + hat_bob, "w" if frame_idx % 2 == 0 else "y")
        plot(18, 8 + hat_bob, "y")
        plot(23, 8 + hat_bob, "g")
        plot(23, 9 + hat_bob, "g")
        plot(16, 11 + hat_bob, "w")
        plot(20, 12 + hat_bob, "y")
        # Hatband & wide brim (y=14..16)
        hline(13, 28, 14 + hat_bob, "g")
        plot(17, 14 + hat_bob, "y")
        plot(24, 14 + hat_bob, "y")
        hline(9, 32, 15 + hat_bob, "h")
        hline(9, 14, 15 + hat_bob, "c")
        hline(28, 32, 15 + hat_bob, "n")
        hline(10, 31, 16 + hat_bob, "n")

        # Expressive "3 AM Merlin" face (y=17..22)
        face_y = 17 + hat_bob
        hline(15, 26, face_y, "p")
        for ry in range(face_y + 1, face_y + 5):
            hline(15, 26, ry, "f")
        # Big round eyes (left x=16..18, right x=22..24) + heavy tired brow
        hline(16, 18, face_y, "q")
        hline(22, 24, face_y, "q")
        for ey in (face_y + 1, face_y + 2):
            hline(16, 18, ey, "w")
            hline(22, 24, ey, "w")
        plot(17, face_y + 2, "k")
        plot(23, face_y + 2, "k")
        # Prominent Merlin nose
        plot(20, face_y + 2, "p")
        plot(20, face_y + 3, "p")
        plot(21, face_y + 3, "f")

        # Flowing Starry & Crescent-Moon Cobalt Robe (y=22..41)
        body_y = 22 + (1 if frame_idx == 2 else 0)
        cloak_widths = [
            6, 7, 8, 8, 9, 9, 10, 10, 10, 11,
            11, 11, 12, 12, 12, 12, 13, 13, 13,
        ]
        for off, wh in enumerate(cloak_widths):
            yy = body_y + off
            if yy > 40:
                break
            x0 = 20 - wh
            x1 = 20 + wh
            hline(x0, x1, yy, "r")
            hline(x0, x0 + 2, yy, "l")
            hline(x1 - 2, x1, yy, "b")
            # Sleeve cuffs glow indigo
            if 5 <= off <= 8:
                hline(x0, x0 + 2, yy, "i")
                hline(x1 - 2, x1, yy, "i")
        # Vertical robe center seam + gold hem
        for sy in range(body_y + 4, 40):
            plot(20, sy, "i")
        hline(7, 33, 40, "g")
        hline(8, 32, 41, "b")

        # Scattered stars & moons on robe skirt and sleeves
        robe_stars = [
            (11, 29, "y"), (29, 28, "y"), (13, 33, "g"), (26, 33, "y"),
            (10, 36, "y"), (15, 37, "g"), (24, 36, "w"), (29, 37, "y"),
            (12, 39, "w"), (27, 39, "g"),
        ]
        for sx_pt, sy_pt, sch in robe_stars:
            plot(sx_pt, sy_pt + (1 if frame_idx == 2 else 0), sch)
        # Tiny crescent moons on skirt
        for mx, my in ((16, 33), (25, 34)):
            my2 = my + (1 if frame_idx == 2 else 0)
            plot(mx, my2, "g")
            plot(mx, my2 + 1, "g")
            plot(mx + 1, my2 + 1, "g")

        # Sweeping thick white mustache & flowing silver beard (drawn over upper robe)
        my_base = face_y + 4
        bsway = -1 if frame_idx == 1 else (1 if frame_idx == 3 else 0)
        hline(12, 19, my_base, "w")
        hline(21, 28, my_base, "w")
        hline(11, 18, my_base + 1, "q")
        hline(22, 29, my_base + 1, "q")
        beard_spans = [
            (15, 25), (16, 24), (16, 24), (17, 24),
            (17, 23), (18, 23), (18, 22), (19, 22), (19, 21),
        ]
        for boff, (bx0, bx1) in enumerate(beard_spans):
            by = my_base + 2 + boff
            dx = bsway if boff >= 4 else 0
            hline(bx0 + dx, bx1 + dx, by, "w" if boff < 4 else "q")
            plot(bx1 + dx, by, "s")
        # Beard tip curl
        plot(21 + bsway, my_base + 11, "s")

        # Sandals peeking below robe hem (y=42..44)
        l_off = -1 if frame_idx == 1 else (0 if frame_idx in (0, 2) else 1)
        r_off = 1 if frame_idx == 3 else (0 if frame_idx in (0, 2) else -1)
        hline(13, 17, 42 + (1 if l_off > 0 else 0), "f")
        hline(12, 18, 43 + (1 if l_off > 0 else 0), "u")
        plot(15, 42 + (1 if l_off > 0 else 0), "d")
        hline(23, 27, 42 + (1 if r_off > 0 else 0), "f")
        hline(22, 28, 43 + (1 if r_off > 0 else 0), "u")
        plot(25, 42 + (1 if r_off > 0 else 0), "d")

        # Classic Mouse-Cursor Staff on right (x=37..44)
        sx = 37
        staff_shift = 1 if frame_idx in (1, 2) else 0
        for sy in range(16 + staff_shift, 42 + staff_shift):
            plot(sx, sy, "u")
            if sy % 6 == 0:
                plot(sx, sy, "d")
        hline(sx - 1, sx + 1, 24 + staff_shift, "g")
        # Pixel Mouse-Cursor Arrow Head with cyan glow halo
        cy = 6 + staff_shift
        for hdx, hdy in ((-1, 1), (-1, 5), (0, -1), (2, 1), (4, 4), (6, 7), (3, 10)):
            plot(sx + hdx, cy + hdy, "a")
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
                    plot(sx + ax - 1, cy + ay, "w")
                    if ax == 0 or ay == 0:
                        plot(sx + ax - 2, cy + ay, "a")

        rows = ["".join(row) for row in grid]
        return render_pixel_grid(rows, wiz_pal, scale=1, auto_outline=True)

    pack_horizontal_strip([make_wizard_frame(i) for i in range(4)]).save(sprites_dir / "player_sheet.png")

    # 2. Standard Bug (BUG): Hostile Neon-Crimson Glitch Beetle (32x32 x 2)
    bug_pal = {
        "r": _rgba("#ff4d4d"),
        "d": _rgba("#9e1824"),
        "h": _rgba("#ff9b9b"),
        "k": _rgba("#260d12"),
        "y": _rgba("#ffe600"),
        "w": WHITE,
    }
    bug_f1 = [
        "................",
        "...r........r...",
        "....r......r....",
        "...kkhhhhhhkk...",
        "..krrrrrrrrrrk..",
        "..kryyrrrrrryk..",
        ".d.krwkrrkwrk.d.",
        "d..drrrkkrrrd..d",
        "...drrkhhkrrd...",
        ".d.drrkrrkrrd.d.",
        "d..drrrkkrrrd..d",
        "...ddrrrrrrdd...",
        "..d..dddddd..d..",
        "................",
        "................",
        "................",
    ]
    bug_f2 = [
        "................",
        "..r..........r..",
        "...r........r...",
        "...kkhhhhhhkk...",
        "..krrrrrrrrrrk..",
        "..kryyrrrrrryk..",
        "..dkrwkrrkwrkd..",
        ".d.drrrkkrrrd.d.",
        "...drrkhhkrrd...",
        "..ddrrkrrkrrdd..",
        ".d.drrrkkrrrd.d.",
        "...ddrrrrrrdd...",
        "...d.dddddd.d...",
        "................",
        "................",
        "................",
    ]
    bug_f3 = [
        "................",
        "....r......r....",
        ".....r....r.....",
        "...kkhhhhhhkk...",
        "..krrrrrrrrrrk..",
        "..kryyrrrrrryk..",
        "d..krwkrrkwrk..d",
        ".d.drrrkkrrrd.d.",
        "...drrkhhkrrd...",
        "d..drrkrrkrrd..d",
        ".d.drrrkkrrrd.d.",
        "...ddrrrrrrdd...",
        "..d..dddddd..d..",
        "................",
        "................",
        "................",
    ]
    bug_f4 = [
        "................",
        "..r..........r..",
        "....r......r....",
        "...kkhhhhhhkk...",
        "..krrrrrrrrrrk..",
        "..krwwrrrrrwwk..",
        ".d.krwkrrkwrk.d.",
        "...drrrkkrrrd...",
        ".d.drrkhhkrrd.d.",
        "...drrkrrkrrd...",
        "..ddrrrkkrrrdd..",
        "...ddrrrrrrdd...",
        "...d.dddddd.d...",
        "................",
        "................",
        "................",
    ]
    pack_horizontal_strip([
        render_pixel_grid(f, bug_pal, scale=2) for f in (bug_f1, bug_f2, bug_f3, bug_f4)
    ]).save(sprites_dir / "enemy_standard_sheet.png")

    # 3. Mutated Bug (MUT): Spiky Corrupted Neon-Green Glitch Virus-Beetle (32x32 x 2)
    mut_pal = {
        "g": _rgba("#39ff14"),
        "d": _rgba("#147816"),
        "h": _rgba("#b8ff9e"),
        "m": _rgba("#ff33cc"),
        "k": _rgba("#0f2412"),
        "w": WHITE,
    }
    mut_f1 = [
        "..g..........g..",
        "...g..hhhh..g...",
        "...kghgggghgk...",
        "..gggggggggggg..",
        ".dggmmggggmmggd.",
        "d.ggmwkggkwmgg.d",
        "..dgggkmmkgggd..",
        ".d.dggkggkggd.d.",
        "d..dggkmmkggd..d",
        "..ddggkggkggdd..",
        ".d..dggggggd..d.",
        "....ddggggdd....",
        "...g..dddd..g...",
        "................",
        "................",
        "................",
    ]
    mut_f2 = [
        "...g........g...",
        "..g...hhhh...g..",
        "...kghgggghgk...",
        "..gggggggggggg..",
        ".dggmmggggmmggd.",
        ".dggmwkggkwmggd.",
        "d.dgggkmmkgggd.d",
        "..ddggkggkggdd..",
        ".d.dggkmmkggd.d.",
        "..ddggkggkggdd..",
        "..d.dggggggd.d..",
        "....ddggggdd....",
        "..g...dddd...g..",
        "................",
        "................",
        "................",
    ]
    pack_horizontal_strip([
        render_pixel_grid(mut_f1, mut_pal, scale=2),
        render_pixel_grid(mut_f2, mut_pal, scale=2),
    ]).save(sprites_dir / "enemy_mutated_sheet.png")

    # 4. Creep (CRP): Fast Amber Cyber-Tick Swarmer (24x24 -> 32x32 x 2)
    crp_pal = {
        "o": _rgba("#ffa500"),
        "d": _rgba("#a35500"),
        "h": _rgba("#ffd580"),
        "w": _rgba("#ffffff"),
    }
    crp_f1 = [
        "................",
        "................",
        "................",
        "....o......o....",
        "...o.hhhhhh.o...",
        "..o.hooooooh.o..",
        "....oowoowoo....",
        "..d.oooooooo.d..",
        ".d..dooooood..d.",
        "....ddoooodd....",
        "...d..dddd..d...",
        "..d..........d..",
        "................",
        "................",
        "................",
        "................",
    ]
    crp_f2 = [
        "................",
        "................",
        "................",
        "...o........o...",
        "....ohhhhhho....",
        "...ohooooooho...",
        "....oowoowoo....",
        ".d..oooooooo..d.",
        "..d.dooooood.d..",
        "....ddoooodd....",
        "..d...dddd...d..",
        "...d........d...",
        "................",
        "................",
        "................",
        "................",
    ]
    crp_f3 = [
        "................",
        "................",
        "....o......o....",
        "...o.hhhhhh.o...",
        "..o.hooooooh.o..",
        "....oowoowoo....",
        "..d.oooooooo.d..",
        ".d..dooooood..d.",
        "....ddoooodd....",
        "...d..dddd..d...",
        "..d..........d..",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    crp_f4 = [
        "................",
        "................",
        "................",
        "...o........o...",
        "....ohhhhhho....",
        "...ohooooooho...",
        "....ooywoyoo....",
        "..d.oooooooo.d..",
        ".d..dooooood..d.",
        "..d.ddoooodd.d..",
        "...d..dddd..d...",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    pack_horizontal_strip([
        render_pixel_grid(f, crp_pal, scale=2) for f in (crp_f1, crp_f2, crp_f3, crp_f4)
    ]).save(sprites_dir / "enemy_creep_sheet.png")

    # 5. Tech Debt Tank (TANK): 4-frame Heavy Violet Server-Mech with sweeping siren & stomping treads
    tank_pal = {
        "p": _rgba("#9b4dff"),
        "d": _rgba("#4e1e8f"),
        "h": _rgba("#d2adff"),
        "k": _rgba("#1a1728"),
        "t": _rgba("#383254"),
        "y": _rgba("#ffe600"),
        "r": _rgba("#ff3b3b"),
        "w": WHITE,
    }
    tank_f1 = [
        "......rrrr......",
        ".....rrwwrr.....",
        "..ttthhhhhhttt..",
        ".tkdppppppppdkt.",
        ".ktdppprrpppdkt.",
        ".tkdppppppppdkt.",
        ".ktdppyyyyppdkt.",
        ".tkdppppppppdkt.",
        ".ktddddddddddkt.",
        ".tkdppkppkppdkt.",
        ".ktdppppppppdkt.",
        ".tkddddddddddkt.",
        "..tttddddddttt..",
        "..k.k......k.k..",
        "................",
        "................",
    ]
    tank_f2 = [
        "................",
        "......yyyy......",
        ".....yywwyy.....",
        "..kkthhhhhhtkk..",
        ".ktdppppppppdtk.",
        ".tkdppyyyyppdtk.",
        ".ktdppppppppdtk.",
        ".tkdpprrrrppdtk.",
        ".ktdppppppppdtk.",
        ".tkddddddddddtk.",
        ".ktdppkppkppdtk.",
        ".tkdppppppppdtk.",
        ".ktddddddddddtk.",
        "..kkkddddddkkk..",
        "...t.t....t.t...",
        "................",
    ]
    tank_f3 = [
        "......wwww......",
        ".....wwrrww.....",
        "..ktthhhhhhttk..",
        ".tkdppppppppdkt.",
        ".ktdppwwwwppdkt.",
        ".tkdppppppppdkt.",
        ".ktdpprrrrppdkt.",
        ".tkdppppppppdkt.",
        ".ktddddddddddkt.",
        ".tkdppkppkppdkt.",
        ".ktdppppppppdkt.",
        ".tkddddddddddkt.",
        "..tttddddddttt..",
        ".k..k......k..k.",
        "................",
        "................",
    ]
    tank_f4 = [
        "................",
        "......rrrr......",
        ".....rryyrr.....",
        "..tkthhhhhhtkt..",
        ".ktdppppppppdtk.",
        ".tkdppyyyyppdtk.",
        ".ktdppppppppdtk.",
        ".tkdppyyyyppdtk.",
        ".ktdppppppppdtk.",
        ".tkddddddddddtk.",
        ".ktdppkppkppdtk.",
        ".tkdppppppppdtk.",
        ".ktddddddddddtk.",
        "..kkkddddddkkk..",
        "..t.t......t.t..",
        "................",
    ]
    pack_horizontal_strip([
        render_pixel_grid(f, tank_pal, scale=3) for f in (tank_f1, tank_f2, tank_f3, tank_f4)
    ]).save(sprites_dir / "enemy_tank_sheet.png")

    # 6. Scope Creepers: Unified Indigo -> Periwinkle -> Lavender fracturing glitch entities
    # Each tier is ONE unmistakable single entity that fractures into lighter, faster shards
    scp_l_pal = {
        "m": _rgba("#5b4be0"),
        "d": _rgba("#2f2387"),
        "h": _rgba("#9e93ff"),
        "c": _rgba("#00e5ff"),
        "r": _rgba("#ff3b3b"),
        "w": WHITE,
        "k": _rgba("#121029"),
    }
    scp_l_f1 = [
        "..c..........c..",
        "....hhhhhhhh....",
        "...hmmmmmmmmh...",
        "..hmmmcmmmmmmh..",
        ".hmmkmmckmmkmmh.",
        ".hmrrmmckmmrrmd.",
        ".dmmkmmcmmmkmmh.",
        ".dmmmmccmmmmmmh.",
        ".dmmmccmmmmcmmd.",
        "..dmmmcmmmccmd..",
        "..dmmkccmmkkmd..",
        "...dmmmccmmmd...",
        "...ddmmmmmmdd...",
        "..c..dddddd..c..",
        "................",
        "................",
    ]
    scp_l_f2 = [
        "....c......c....",
        "...hhhhhhhhhh...",
        "..hmmmmmmmmmmh..",
        ".hmmmcmmmmmcmmh.",
        ".hmrrmmckmmrrmd.",
        ".hmmkmmckmmkmmd.",
        ".dmmmmccmmmmmmh.",
        ".dmmmccmmmmcmmd.",
        ".dmmmcmmmmccmmh.",
        "..dmmkccmmkkmd..",
        "..dmmmmccmmmmd..",
        "...ddmmmmmmdd...",
        "..c..dddddd..c..",
        "................",
        "................",
        "................",
    ]
    scp_l_f3 = [
        ".w............w.",
        "....hhhhhhhh....",
        "...hmmmcmmmmh...",
        "..hmmkmmcmmkmm..",
        ".hmwrmmckmmrwmd.",
        ".hmmkmmckmmkmmh.",
        ".dmmmcmmccmmmmd.",
        ".dmmmmccmmccmmd.",
        ".dmmmccmmmmcmmd.",
        "..dmmkccmmkkmd..",
        "...dmmmccmmmd...",
        "...ddmmmmmmdd...",
        "....ddddddddd...",
        "...c........c...",
        "................",
        "................",
    ]
    scp_l_f4 = [
        "...c........c...",
        "...hhhhhhhhhh...",
        "..hmmmmmcmmmmh..",
        ".hmmkmmcmmmkmmh.",
        ".hmrrmmckmmrrmd.",
        ".dmmkmmcmmmkmmh.",
        ".dmmmmccmmmmcmd.",
        ".dmmmccmmmmcmmd.",
        "..dmmmcmmmccmd..",
        "..dmmkccmmkkmd..",
        "...dmmmccmmmd...",
        "...ddmmmmmmdd...",
        "..c..dddddd..c..",
        "................",
        "................",
        "................",
    ]
    pack_horizontal_strip([
        render_pixel_grid(f, scp_l_pal, scale=3) for f in (scp_l_f1, scp_l_f2, scp_l_f3, scp_l_f4)
    ]).save(sprites_dir / "enemy_scope_creep_large_sheet.png")

    scp_m_pal = {
        "m": _rgba("#7c6eff"),
        "d": _rgba("#4638b5"),
        "h": _rgba("#c4bdff"),
        "c": _rgba("#00e5ff"),
        "r": _rgba("#ff3b3b"),
        "k": _rgba("#19143d"),
    }
    scp_m_f1 = [
        "................",
        ".....c....c.....",
        "....hhhhhhhh....",
        "...hmmmmmmmmh...",
        "..hmmmcmmmmmmh..",
        "..hmrrmmckmrmd..",
        "..dmmkmmcmmkmd..",
        "..dmmmmccmmmmd..",
        "...dmmccmmmmd...",
        "...dmmmmccmmh...",
        "....dmmmmmdd....",
        "....dddddddd....",
        "...c........c...",
        "................",
        "................",
        "................",
    ]
    scp_m_f2 = [
        "................",
        "....c......c....",
        "...hhhhhhhhhh...",
        "..hmmmmmmmmmmh..",
        "..hmrrmmckmrmd..",
        "..hmmkmmcmmkmd..",
        "..dmmmmccmmmmd..",
        "...dmmccmmmmd...",
        "...dmmmccmmmh...",
        "....ddmmmmdd....",
        ".....dddddd.....",
        "....c......c....",
        "................",
        "................",
        "................",
        "................",
    ]
    pack_horizontal_strip([
        render_pixel_grid(scp_m_f1, scp_m_pal, scale=2),
        render_pixel_grid(scp_m_f2, scp_m_pal, scale=2),
    ]).save(sprites_dir / "enemy_scope_creep_medium_sheet.png")

    scp_s_pal = {
        "m": _rgba("#b5a8ff"),
        "d": _rgba("#6f5ee0"),
        "h": _rgba("#ebe7ff"),
        "c": _rgba("#00e5ff"),
        "r": _rgba("#ff3b3b"),
        "k": _rgba("#241b59"),
    }
    scp_s_f1 = [
        "............",
        "..c......c..",
        "...hhhhhh...",
        "..hmmmmmmh..",
        ".dmkkmmkkmd.",
        ".dmrrmmrrmd.",
        ".dmmmccmmmd.",
        "..dmmccmmh..",
        "...dddddd...",
        ".c........c.",
        "............",
        "............",
    ]
    scp_s_f2 = [
        "............",
        "....c..c....",
        "..hhhhhhhh..",
        ".hmmmmmmmmh.",
        ".dmrrmmrrmd.",
        ".dmkkmmkkmd.",
        "..dmmccmmh..",
        "..ddmmmmdd..",
        "....dddd....",
        "...c....c...",
        "............",
        "............",
    ]
    pack_horizontal_strip([
        render_pixel_grid(scp_s_f1, scp_s_pal, scale=2),
        render_pixel_grid(scp_s_f2, scp_s_pal, scale=2),
    ]).save(sprites_dir / "enemy_scope_creep_small_sheet.png")

    # 7. Buffer Overflow (BUF): Glitching Flame-Orange Memory Golem (48x48 x 2)
    buf_pal = {
        "f": _rgba("#ff4500"),
        "d": _rgba("#8c1d00"),
        "y": _rgba("#ffe600"),
        "w": WHITE,
        "k": _rgba("#1f0c08"),
    }
    buf_f1 = [
        "..y..........f..",
        "....ffffffff....",
        "...fyyyyyyyyf...",
        "..ffkffffffkff..",
        "..ffkwffffwkff..",
        ".fffkffffffkfff.",
        "y.ffffffffffff..",
        "..ffddddddddff.y",
        "..ffdyyffyygff..".replace("g", "f"),
        "..ffffffffffff..",
        ".f.ffddddddff.f.",
        "...fffkffkfff...",
        "..y..ffffff..f..",
        "......d..d......",
        "................",
        "................",
    ]
    buf_f2 = [
        "....f......y....",
        "...ffffffffff...",
        "..fyyyyyyyyyyf..",
        "..ffkffffffkff..",
        ".fffkwffffwkfff.",
        "..ffkffffffkff.y",
        "..ffffffffffff..",
        "y.ffddddddddff..",
        "..ffdyyffyyfff..",
        "..ffffffffffff.f",
        "..fffddddddfff..",
        ".f..ffkffkff..y.",
        ".....ffffff.....",
        ".....d....d.....",
        "................",
        "................",
    ]
    pack_horizontal_strip([
        render_pixel_grid(buf_f1, buf_pal, scale=3),
        render_pixel_grid(buf_f2, buf_pal, scale=3),
    ]).save(sprites_dir / "enemy_buffer_overflow_sheet.png")

    # 8. Buffer Overflow Fragment (FRG): Jagged Memory Shard (24x24 x 2)
    frg_pal = {
        "f": _rgba("#ff6347"),
        "y": _rgba("#ffe600"),
        "w": WHITE,
        "d": _rgba("#a3220f"),
    }
    frg_f1 = [
        "............",
        ".....ff.....",
        "....fyyf....",
        "...fywwyf...",
        "..ffyyyyff..",
        ".dffyyyyffd.",
        "..ddffffdd..",
        "...ddffdd...",
        "....d..d....",
        "............",
        "............",
        "............",
    ]
    frg_f2 = [
        "............",
        "....f..f....",
        "...ffyyff...",
        "..fyywwyyf..",
        "..ffyyyyff..",
        "..ddffffdd..",
        "...ddffdd...",
        "....dddd....",
        ".....dd.....",
        "............",
        "............",
        "............",
    ]
    pack_horizontal_strip([
        render_pixel_grid(frg_f1, frg_pal, scale=2),
        render_pixel_grid(frg_f2, frg_pal, scale=2),
    ]).save(sprites_dir / "enemy_buffer_overflow_fragment_sheet.png")

    # 8b. Feature Request (REQ): High-Priority Magenta/Gold Ticket-Drone (32x32 x 2)
    req_pal = {
        "m": _rgba("#ff2e97"),
        "d": _rgba("#911154"),
        "h": _rgba("#ff9ad0"),
        "y": _rgba("#ffe600"),
        "w": WHITE,
        "k": _rgba("#26081a"),
    }
    req_f1 = [
        "......yyyy......",
        ".....yywwyy.....",
        "....hhhhhhhh....",
        "...hmmmmmmmmh...",
        "..hmkmmwwmmkmh..",
        "..hmkmmwwmmkmh..",
        "..hmmmywwymmmh..",
        "..dmmmmmmmmmmd..",
        "..dmmmmyymmmmd..",
        ".y.dmmmyymmmd.y.",
        "...ddmmmmmmdd...",
        "..m..dddddd..m..",
        ".....m....m.....",
        "................",
        "................",
        "................",
    ]
    req_f2 = [
        ".....yyyyyy.....",
        "....yyywwyyy....",
        "...hhhhhhhhhh...",
        "..hmmmmmmmmmmh..",
        "..hmkmmwwmmkmh..",
        "..hmkmmwwmmkmh..",
        "..hmmmywwymmmh..",
        "..dmmmmmmmmmmd..",
        ".y.dmmmyymmmd.y.",
        "...dmmmyymmmd...",
        "....ddmmmmdd....",
        "...m..dddd..m...",
        "....m......m....",
        "................",
        "................",
        "................",
    ]
    req_f3 = [
        "....yyyyyyyy....",
        "...yywwyywwyy...",
        "....hhhhhhhh....",
        "..hmmmmmmmmmmh..",
        ".hmkmmwwmmkmh...",
        ".hmkmmwwmmkmh...",
        "..hmmmywwymmmh..",
        ".y.dmmmmmmmmd.y.",
        "..dmmmmyymmmmd..",
        "...dmmmyymmmd...",
        "...ddmmmmmmdd...",
        "..m..dddddd..m..",
        ".....m....m.....",
        "................",
        "................",
        "................",
    ]
    req_f4 = [
        ".....yyyyyy.....",
        "....yyywwyyy....",
        "...hhhhhhhhhh...",
        "..hmmmmmmmmmmh..",
        "..hmkmmwwmmkmh..",
        ".yhmkmmwwmmkmhy.",
        "..hmmmywwymmmh..",
        "..dmmmmmmmmmmd..",
        "..dmmmmyymmmmd..",
        "...dmmmyymmmd...",
        "....ddmmmmdd....",
        "..m...dddd...m..",
        "...m........m...",
        "................",
        "................",
        "................",
    ]
    pack_horizontal_strip([
        render_pixel_grid(f, req_pal, scale=2) for f in (req_f1, req_f2, req_f3, req_f4)
    ]).save(sprites_dir / "enemy_feature_request_sheet.png")

    # 8c. Biome Obstacles (48x48), Destructible Crate (32x32), and Arena Powerups (24x24)
    props_dir = sprites_dir.parent / "props"
    props_dir.mkdir(parents=True, exist_ok=True)

    bp_pillar = [
        "................",
        "..cccccccccccc..",
        ".cbbbbbbbbbbbbc.",
        ".cbhhhhhhhhhhbc.",
        ".cbhddddddddhbc.",
        ".cbhdccccccdhbc.",
        ".cbhdcddddcdhbc.",
        ".cbhdcddddcdhbc.",
        ".cbhdccccccdhbc.",
        ".cbhddddddddhbc.",
        ".cbhhhhhhhhhhbc.",
        ".cbbbbbbbbbbbbc.",
        ".cddddddddddddc.",
        "..dddddddddddd..",
        "................",
        "................",
    ]
    render_pixel_grid(
        bp_pillar,
        {"c": _rgba("#38bdf8"), "b": _rgba("#1e344a"), "h": _rgba("#60a5fa"), "d": _rgba("#12202e")},
        scale=3,
    ).save(props_dir / "prop_pillar_blueprint.png")

    code_rack = [
        "................",
        "..kkkkkkkkkkkk..",
        ".kddddddddddddk.",
        ".kdggdkkkkcccgk.",
        ".kddddddddddddk.",
        ".kdccdkkkkgggdk.",
        ".kddddddddddddk.",
        ".kdggdkkkkrrrdk.",
        ".kddddddddddddk.",
        ".kdbbdkkkkbbbdk.",
        ".kddddddddddddk.",
        ".kddddddddddddk.",
        ".kkkkkkkkkkkkkk.",
        "..kk........kk..",
        "................",
        "................",
    ]
    render_pixel_grid(
        code_rack,
        {
            "k": _rgba("#2b3644"),
            "d": _rgba("#161d26"),
            "g": _rgba("#39ff14"),
            "c": _rgba("#00e5ff"),
            "r": _rgba("#ff4d4d"),
            "b": _rgba("#3b82f6"),
        },
        scale=3,
    ).save(props_dir / "prop_rack_code.png")

    pcb_cap = [
        "................",
        "....gggggggg....",
        "..ggttttttttgg..",
        ".gttddddddddttg.",
        ".gtddccccccddtg.",
        ".gtdcggggggcdtg.",
        ".gtdcgwwwwgcdtg.",
        ".gtdcggggggcdtg.",
        ".gtddccccccddtg.",
        ".gttddddddddttg.",
        ".gttddddddddttg.",
        "..ggttttttttgg..",
        "...gddddddddg...",
        "....gggggggg....",
        "................",
        "................",
    ]
    render_pixel_grid(
        pcb_cap,
        {
            "g": _rgba("#4caf50"),
            "t": _rgba("#234a42"),
            "d": _rgba("#132624"),
            "c": _rgba("#00e5ff"),
            "w": WHITE,
        },
        scale=3,
    ).save(props_dir / "prop_capacitor_circuit.png")

    crate_pal = {
        "g": _rgba("#fde047"),   # Specular gold lid highlight
        "y": _rgba("#f59e0b"),   # Lit amber hull
        "b": _rgba("#b45309"),   # Midtone bronze
        "d": _rgba("#78350f"),   # Deep shadow slat
        "s": _rgba("#475569"),   # Steel corner bracket / rivet
        "l": _rgba("#94a3b8"),   # Rivet specular
        "c": _rgba("#00e5ff"),   # Cyan energy lock / fissure
        "k": _rgba("#0b0e14"),   # Fracture crack dark
        "w": WHITE,
    }

    def make_crate_frame(stage: int) -> Image.Image:
        grid = [["."] * 32 for _ in range(32)]

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 32 and 0 <= y < 32:
                grid[y][x] = ch

        def rect(x0: int, y0: int, x1: int, y1: int, ch: str) -> None:
            for yy in range(y0, y1 + 1):
                for xx in range(x0, x1 + 1):
                    plot(xx, yy, ch)

        # 3/4 Top Lid (y=4..10)
        rect(5, 4, 26, 10, "y")
        rect(5, 4, 26, 5, "g")
        rect(5, 4, 6, 10, "g")
        rect(7, 6, 24, 9, "b")
        rect(8, 7, 23, 8, "y")
        # Front Face (y=11..27)
        rect(5, 11, 26, 27, "b")
        rect(5, 11, 26, 11, "g")  # lid lip highlight
        rect(7, 13, 24, 25, "d")
        # Diagonal & vertical crate slats on front panel
        for sx in (10, 15, 16, 21):
            rect(sx, 13, sx, 25, "b")
        rect(6, 13, 25, 14, "y")
        rect(6, 25, 25, 26, "d")

        # Steel armored corner brackets & rivets
        for bx0, by0 in ((5, 4), (24, 4), (5, 11), (24, 11), (5, 25), (24, 25)):
            rect(bx0, by0, bx0 + 2, by0 + 2, "s")
            plot(bx0 + 1, by0 + 1, "l")

        # Glowing cyan core lock (x=13..18, y=16..22)
        rect(12, 15, 19, 23, "s")
        rect(13, 16, 18, 22, "c")
        rect(14, 17, 17, 21, "w" if stage == 2 else "c")
        plot(15, 18, "w")
        plot(16, 18, "w")

        if stage >= 1:
            # Cracked stage: diagonal dark fractures + leaking cyan energy + chipped top-right
            for step, (cx, cy) in enumerate(((19, 8), (20, 9), (21, 10), (22, 12), (21, 13), (20, 14), (19, 15))):
                plot(cx, cy, "c" if step % 2 == 0 else "k")
            for cx, cy in ((8, 22), (9, 21), (10, 20), (11, 19), (12, 19)):
                plot(cx, cy, "k")
                plot(cx, cy + 1, "c")
            # Chip top-right corner
            plot(26, 4, ".")
            plot(26, 5, ".")

        if stage >= 2:
            # Critical stage: wide glowing cyan/gold fissures bursting across lid & slats
            for fx, fy in ((8, 5), (9, 6), (10, 7), (11, 8), (12, 9), (13, 10), (14, 11), (14, 12)):
                plot(fx, fy, "c")
                plot(fx + 1, fy, "g")
            for fx, fy in ((19, 19), (20, 20), (21, 21), (22, 22), (23, 23), (24, 24)):
                plot(fx, fy, "w" if fx % 2 == 0 else "c")
                plot(fx, fy - 1, "k")
            # Additional side notch splintering
            plot(5, 17, ".")
            plot(26, 19, ".")
            rect(14, 10, 17, 11, "w")

        rows = ["".join(r) for r in grid]
        return render_pixel_grid(rows, crate_pal, scale=1, auto_outline=True)

    crate_frames = [make_crate_frame(s) for s in range(3)]
    crate_frames[0].save(props_dir / "prop_crate.png")
    pack_horizontal_strip(crate_frames).save(props_dir / "prop_crate_sheet.png")

    espresso_grid = [
        "............",
        "....w..w....",
        "...w..w.....",
        "..cccccccc..",
        "..cbbbbbbcc.",
        "..cbbbbbbc.c",
        "..cbbbbbbc.c",
        "..cbbbbbbcc.",
        "..cccccccc..",
        "...dddddd...",
        "............",
        "............",
    ]
    render_pixel_grid(
        espresso_grid,
        {"w": WHITE, "c": _rgba("#e2e8f0"), "b": _rgba("#92400e"), "d": _rgba("#64748b")},
        scale=2,
    ).save(sprites_dir / "pickup_espresso.png")

    magnet_grid = [
        "............",
        "..rr....rr..",
        "..ww....ww..",
        "..cc....cc..",
        "..cc....cc..",
        "..cc....cc..",
        "..cc....cc..",
        "..ccc..ccc..",
        "...cccccc...",
        "....cccc....",
        "............",
        "............",
    ]
    render_pixel_grid(
        magnet_grid,
        {"r": _rgba("#ff4d4d"), "w": WHITE, "c": _rgba("#00e5ff")},
        scale=2,
    ).save(sprites_dir / "pickup_magnet.png")

    purge_grid = [
        "............",
        "....gggg....",
        "..ggwwwwgg..",
        ".ggwggggwgg.",
        ".ggkggggkgg.",
        ".ggggwwgggg.",
        ".ggkggggkgg.",
        "..gggggggg..",
        "...g.gg.g...",
        "....gggg....",
        "............",
        "............",
    ]
    render_pixel_grid(
        purge_grid,
        {"g": _rgba("#39ff14"), "w": WHITE, "k": _rgba("#0f2412")},
        scale=2,
    ).save(sprites_dir / "pickup_purge.png")

    quick_save_grid = [
        "............",
        "..rrrrrrrr..",
        ".rrssssssrr.",
        ".rrsddddsrr.",
        ".rrrrrrrrrr.",
        ".rrwwwwwrrr.",
        ".rrwrrwrrwr.",
        ".rrwrrrrrwr.",
        ".rrwwrrrwwr.",
        ".rrwwwrwwwr.",
        "..rrrrrrrr..",
        "............",
    ]
    render_pixel_grid(
        quick_save_grid,
        {"r": _rgba("#ef4444"), "s": _rgba("#e2e8f0"), "d": _rgba("#334155"), "w": WHITE},
        scale=2,
    ).save(sprites_dir / "pickup_quick_save.png")

    green_tea_grid = [
        "............",
        "....w..w....",
        "...w..w.....",
        "..ssssssss..",
        ".ssggggggss.",
        ".ssgwwwwgss.",
        ".ssggggggssc",
        ".ssggggggssc",
        "..sggggggss.",
        "...dddddd...",
        "............",
        "............",
    ]
    render_pixel_grid(
        green_tea_grid,
        {
            "w": WHITE,
            "s": _rgba("#e2e8f0"),
            "c": _rgba("#cbd5e1"),
            "g": _rgba("#10b981"),
            "d": _rgba("#065f46"),
        },
        scale=2,
    ).save(sprites_dir / "pickup_green_tea.png")

    construction_grid = [
        "............",
        ".....yy.....",
        "....yyyy....",
        "....kkkk....",
        "...yyyyyy...",
        "...kkkkkk...",
        "..yyyyyyyy..",
        "..kkkkkkkk..",
        ".yyyyyyyyyy.",
        ".dddddddddd.",
        "............",
        "............",
    ]
    render_pixel_grid(
        construction_grid,
        {"y": _rgba("#facc15"), "k": _rgba("#18181b"), "d": _rgba("#a16207")},
        scale=2,
    ).save(sprites_dir / "pickup_construction.png")

    marquee_grid = [
        "............",
        "............",
        ".ccccccccccc",
        ".cbbbbbbbbbc",
        ".cbwyybyyybc",
        ".cbbyyybyybc",
        ".cbwyybyyybc",
        ".cbbbbbbbbbc",
        ".ccccccccccc",
        "............",
        "............",
        "............",
    ]
    render_pixel_grid(
        marquee_grid,
        {"c": _rgba("#00e5ff"), "b": _rgba("#0f172a"), "y": _rgba("#ffe600"), "w": WHITE},
        scale=2,
    ).save(sprites_dir / "pickup_marquee.png")

    # 8b. Multi-shape solid obstacles (wide Under Construction barricade, dual console, compact hub)
    barricade = Image.new("RGBA", (84, 40), (0, 0, 0, 0))
    db = ImageDraw.Draw(barricade)
    # Dark steel sawhorse legs
    for lx in (10, 68):
        db.rectangle([lx, 12, lx + 6, 37], fill=_rgba("#334155"), outline=OUTLINE)
        db.rectangle([lx - 2, 34, lx + 8, 38], fill=_rgba("#1e293b"), outline=OUTLINE)
    # Top hazard plank (y=12..25) with yellow-black diagonal stripes cleanly clipped inside x=5..78
    plank = Image.new("RGBA", (74, 12), _rgba("#facc15"))
    dp_bar = ImageDraw.Draw(plank)
    for sx in range(-12, 80, 12):
        dp_bar.polygon([(sx, 11), (sx + 6, 11), (sx + 13, 0), (sx + 7, 0)], fill=_rgba("#111827"))
    barricade.alpha_composite(plank, (5, 13))
    db.rectangle([4, 12, 79, 25], outline=OUTLINE)
    db.line([(5, 13), (78, 13)], fill=_rgba("#fef08a"))
    # Lower cross-bar
    db.rectangle([8, 28, 75, 33], fill=_rgba("#475569"), outline=OUTLINE)
    # Dual amber warning beacons on top corners
    for bx in (12, 66):
        db.rectangle([bx, 4, bx + 6, 12], fill=_rgba("#f59e0b"), outline=OUTLINE)
        db.rectangle([bx + 1, 5, bx + 4, 8], fill=_rgba("#fef08a"))
    barricade.save(props_dir / "prop_barricade_construction.png")

    console = Image.new("RGBA", (84, 40), (0, 0, 0, 0))
    dc = ImageDraw.Draw(console)
    dc.rectangle([4, 6, 79, 36], fill=_rgba("#1e293b"), outline=OUTLINE)
    dc.rectangle([6, 8, 77, 11], fill=_rgba("#334155"))
    # Two retro CRT monitors built into the dual server console
    for mx in (10, 44):
        dc.rectangle([mx, 12, mx + 28, 28], fill=_rgba("#0b1324"), outline=_rgba("#475569"))
        dc.line([(mx + 3, 20), (mx + 9, 16), (mx + 15, 22), (mx + 22, 15), (mx + 25, 19)], fill=_rgba("#38bdf8"), width=2)
        dc.point((mx + 24, 25), fill=_rgba("#39ff14"))
    for vx in range(10, 74, 6):
        dc.line([(vx, 31), (vx + 3, 31)], fill=_rgba("#0f172a"), width=2)
    console.save(props_dir / "prop_console_wide.png")

    hub = Image.new("RGBA", (36, 36), (0, 0, 0, 0))
    dh = ImageDraw.Draw(hub)
    dh.ellipse([3, 5, 32, 33], fill=_rgba("#1e293b"), outline=OUTLINE)
    dh.ellipse([6, 8, 29, 29], fill=_rgba("#334155"), outline=_rgba("#475569"))
    dh.ellipse([11, 13, 24, 24], fill=_rgba("#0f172a"), outline=_rgba("#38bdf8"))
    dh.ellipse([15, 16, 20, 21], fill=_rgba("#48f5ff"))
    for ax, ay in ((17, 7), (17, 29), (7, 18), (28, 18)):
        dh.rectangle([ax, ay, ax + 1, ay + 1], fill=_rgba("#39ff14"))
    hub.save(props_dir / "prop_hub_round.png")

    # 9. Projectiles, Orbs & XP Gems (16x16 crisp sprites)
    tracer_grid = [
        "........",
        "....yy..",
        "...yywy.",
        "..yyywwy",
        "..yyywwy",
        "...yywy.",
        "....yy..",
        "........",
    ]
    render_pixel_grid(
        tracer_grid, {"y": _rgba("#ffe600"), "w": WHITE}, scale=2
    ).save(sprites_dir / "proj_tracer.png")

    spray_grid = [
        "........",
        "...bb...",
        "..bwwb..",
        ".bwwwwb.",
        ".bwwwwb.",
        "..bwwb..",
        "...bb...",
        "........",
    ]
    render_pixel_grid(
        spray_grid, {"b": _rgba("#00bfff"), "w": WHITE}, scale=2
    ).save(sprites_dir / "proj_codespray.png")

    orb_grid = [
        "..........",
        "...cccc...",
        "..cwwwwc..",
        ".cwccccwc.",
        ".cwccccwc.",
        ".cwccccwc.",
        ".cwccccwc.",
        "..cwwwwc..",
        "...cccc...",
        "..........",
    ]
    render_pixel_grid(
        orb_grid, {"c": _rgba("#7fd8ff"), "w": WHITE}, scale=2
    ).resize((18, 18), Image.Resampling.NEAREST).save(sprites_dir / "orb_flexbox.png")

    gem_small = [
        "........",
        "...tt...",
        "..twtt..",
        ".twtttt.",
        ".ttttdt.",
        "..ttdt..",
        "...dd...",
        "........",
    ]
    render_pixel_grid(
        gem_small, {"t": _rgba("#76c7c0"), "d": _rgba("#367d77"), "w": WHITE}, scale=2
    ).save(sprites_dir / "xp_gem_small.png")

    gem_large = [
        "..........",
        "....gg....",
        "...gwgg...",
        "..gwgggg..",
        ".gwgggggd.",
        ".ggggggdd.",
        "..ggggdd..",
        "...ggdd...",
        "....dd....",
        "..........",
    ]
    render_pixel_grid(
        gem_large, {"g": _rgba("#39ff14"), "d": _rgba("#1a8f10"), "w": WHITE}, scale=2
    ).resize((16, 16), Image.Resampling.NEAREST).save(sprites_dir / "xp_gem_large.png")

    # 10. Phase 3B Weapon & Boss Sprites
    boomerang_grid = [
        "..........",
        "....cccc..",
        "..ccwwwwc.",
        ".ccwcccc..",
        ".cwcc.....",
        ".cwcc.....",
        ".ccwcccc..",
        "..ccwwwwc.",
        "....cccc..",
        "..........",
    ]
    render_pixel_grid(
        boomerang_grid, {"c": _rgba("#00f5d4"), "w": WHITE}, scale=2
    ).save(sprites_dir / "proj_git_revert.png")

    firewall_pal = {
        "w": WHITE,
        "y": _rgba("#ffe600"),
        "o": _rgba("#ff7a00"),
        "r": _rgba("#ff2e2e"),
        "d": _rgba("#7f1d1d"),
    }
    firewall_frames = [
        [
            "............",
            ".....yy.....",
            "....ywwy....",
            "...oywwyo...",
            "..ooyyyyoo..",
            ".rrooyyoorr.",
            ".rroooyoorr.",
            ".rrrooooorr.",
            "..rrrrrrrr..",
            "...dddddd...",
            "............",
            "............",
        ],
        [
            "......y.....",
            "....y..y....",
            "....owwo....",
            "..roywwyor..",
            "..ooyyyyoo..",
            ".rrooyyyoor.",
            ".rrooooyorr.",
            ".rrrooooorr.",
            "..rrrrrrrr..",
            "...dddddd...",
            "............",
            "............",
        ],
        [
            "....y.......",
            ".....yy...y.",
            "...o.wyo....",
            "..roywwyoo..",
            "..oooyyyoor.",
            ".rroooyoorr.",
            ".rrroooorrr.",
            ".rrrooooorr.",
            "..rrrrrrrr..",
            "...dddddd...",
            "............",
            "............",
        ],
        [
            "........y...",
            "...y..y.....",
            "....ywwyo...",
            "...oywwyoo..",
            ".r.ooyyyoor.",
            ".rroooyoorr.",
            ".rrooooyorr.",
            ".rrrooooorr.",
            "..rrrrrrrr..",
            "...dddddd...",
            "............",
            "............",
        ],
    ]
    fw_imgs = [render_pixel_grid(f, firewall_pal, scale=2) for f in firewall_frames]
    fw_imgs[0].save(sprites_dir / "fx_firewall_tile.png")
    pack_horizontal_strip(fw_imgs).save(sprites_dir / "fx_firewall_sheet.png")

    gc_pal = {"g": _rgba("#39ff14"), "c": _rgba("#00e5ff"), "w": WHITE, "d": _rgba("#166534"), "y": _rgba("#ffe600")}
    gc_drone_f0 = [
        "............",
        "..gg....gg..",
        "...g.cc.g...",
        "..ggccccgg..",
        ".ggcwwwwcgg.",
        ".ggcwggwcgg.",
        ".ggcwwwwcgg.",
        "..ggccccgg..",
        "...g.dd.g...",
        "..gg....gg..",
        "............",
        "............",
    ]
    gc_drone_f1 = [
        "..y......y..",
        "..gg....gg..",
        "...g.cc.g...",
        "..ggccccgg..",
        ".ggccccccgg.",
        ".ggccwwccgg.",
        ".ggccccccgg.",
        "..ggccccgg..",
        "...g.cc.g...",
        "..gg....gg..",
        "...y....y...",
        "............",
    ]
    gc_imgs = [render_pixel_grid(f, gc_pal, scale=2) for f in (gc_drone_f0, gc_drone_f1)]
    gc_imgs[0].save(sprites_dir / "drone_gc.png")
    pack_horizontal_strip(gc_imgs).save(sprites_dir / "drone_gc_sheet.png")

    chest_grid = [
        "..............",
        "..yyyyyyyyyy..",
        ".yddddddddddy.",
        ".ydyyyyyyyydy.",
        ".ydyccccccydy.",
        ".yyyywwwwyyyy.",
        ".ydddwwwwdddy.",
        ".yddddwwddddy.",
        ".ydyyyyyyyydy.",
        ".yddddddddddy.",
        ".yddddddddddy.",
        "..yyyyyyyyyy..",
        "..............",
        "..............",
    ]
    render_pixel_grid(
        chest_grid,
        {"y": _rgba("#fbbf24"), "d": _rgba("#78350f"), "c": _rgba("#00e5ff"), "w": WHITE},
        scale=2,
    ).save(sprites_dir / "pickup_chest.png")

    # Boss 1 (5:00): Y2K Millennium Bug (64x64 x 4 frames) — Retro beige/steel mainframe clock-golem
    y2k_pal = {
        "l": _rgba("#e2e8f0"),   # Retro mainframe highlight
        "m": _rgba("#94a3b8"),   # Steel midtone
        "s": _rgba("#475569"),   # Dark steel shadow
        "d": _rgba("#1e293b"),   # CRT dark recess
        "o": _rgba("#f97316"),   # Furnace orange glow
        "y": _rgba("#fde047"),   # Warning amber
        "r": _rgba("#ef4444"),   # Glitch crimson LED
        "w": WHITE,
    }

    def make_y2k_frame(frame_idx: int) -> Image.Image:
        grid = [["."] * 32 for _ in range(32)]

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 32 and 0 <= y < 32:
                grid[y][x] = ch

        def rect(x0: int, y0: int, x1: int, y1: int, ch: str) -> None:
            for yy in range(y0, y1 + 1):
                for xx in range(x0, x1 + 1):
                    plot(xx, yy, ch)

        bob = 1 if frame_idx in (1, 3) else 0
        # Sparking warning antennae
        for ax in (9, 22):
            for ay in range(2 + bob, 6 + bob):
                plot(ax, ay, "s")
            plot(ax, 1 + bob, "y" if frame_idx % 2 == 0 else "r")

        # Steel chassis
        rect(6, 5 + bob, 25, 23 + bob, "m")
        rect(6, 5 + bob, 25, 6 + bob, "l")
        rect(6, 5 + bob, 7, 23 + bob, "l")
        rect(24, 6 + bob, 25, 23 + bob, "s")
        rect(6, 22 + bob, 25, 23 + bob, "s")

        # Recessed dark CRT visor
        rect(8, 8 + bob, 23, 14 + bob, "d")
        # Digital digits: alternate glowing 99 and 00 across frames!
        show_zero = frame_idx in (2, 3)
        digit_col = "r" if show_zero else "y"
        digit_hi = "w" if frame_idx in (1, 3) else digit_col
        for dx_base in (10, 17):
            if show_zero:
                rect(dx_base, 9 + bob, dx_base + 3, 13 + bob, digit_col)
                rect(dx_base + 1, 10 + bob, dx_base + 2, 12 + bob, "d")
                plot(dx_base, 9 + bob, digit_hi)
            else:
                rect(dx_base, 9 + bob, dx_base + 3, 11 + bob, digit_col)
                plot(dx_base + 1, 10 + bob, "d")
                plot(dx_base + 2, 10 + bob, "d")
                rect(dx_base + 2, 12 + bob, dx_base + 3, 13 + bob, digit_col)
                rect(dx_base, 13 + bob, dx_base + 3, 13 + bob, digit_hi)

        # Overheating furnace grill core
        rect(9, 16 + bob, 22, 20 + bob, "o")
        rect(11, 17 + bob, 20, 19 + bob, "y")
        if frame_idx in (1, 3):
            rect(13, 17 + bob, 18, 19 + bob, "w")
        for gx in (12, 16, 19):
            rect(gx, 16 + bob, gx, 20 + bob, "s")

        # Stomping heavy spider legs
        leg_l = 0 if frame_idx in (0, 3) else 2
        leg_r = 2 if frame_idx in (0, 3) else 0
        rect(4, 15 + bob, 5, 25 + leg_l, "s")
        rect(3, 24 + leg_l, 6, 27 + leg_l, "d")
        rect(26, 15 + bob, 27, 25 + leg_r, "s")
        rect(25, 24 + leg_r, 28, 27 + leg_r, "d")
        rect(10, 24 + bob, 12, 28 - (leg_l // 2), "d")
        rect(19, 24 + bob, 21, 28 - (leg_r // 2), "d")

        rows = ["".join(r) for r in grid]
        return render_pixel_grid(rows, y2k_pal, scale=2, auto_outline=True)

    pack_horizontal_strip([make_y2k_frame(i) for i in range(4)]).save(sprites_dir / "boss_monolith_sheet.png")

    # Boss 2 (10:00): ILOVEYOU.VBS Overlord (64x64 x 4 frames) — Viral winged love-letter Overlord
    love_pal = {
        "r": _rgba("#ff1e42"),   # Viral crimson
        "h": _rgba("#ff7aa2"),   # Bright highlight
        "p": _rgba("#d946ef"),   # Neon magenta glitch
        "d": _rgba("#24081c"),   # Dark envelope interior
        "o": _rgba("#ff6b00"),   # Hot warning orange
        "y": _rgba("#ffe600"),   # Spark arc gold
        "w": WHITE,
    }

    def make_love_frame(frame_idx: int) -> Image.Image:
        grid = [["."] * 32 for _ in range(32)]

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 32 and 0 <= y < 32:
                grid[y][x] = ch

        def rect(x0: int, y0: int, x1: int, y1: int, ch: str) -> None:
            for yy in range(y0, y1 + 1):
                for xx in range(x0, x1 + 1):
                    plot(xx, yy, ch)

        flap = -2 if frame_idx == 1 else (2 if frame_idx == 3 else 0)
        # Flapping jagged glitch wings
        for wx in range(1, 7):
            wy = 9 + flap + (wx // 2)
            rect(wx, wy, wx + 1, wy + 4, "p")
            plot(wx, wy, "h")
            rect(31 - wx - 1, wy, 31 - wx, wy + 4, "p")
            plot(31 - wx, wy, "h")

        # Main corrupted envelope chassis
        rect(7, 7, 24, 24, "r")
        rect(8, 8, 23, 23, "d")
        rect(7, 7, 24, 8, "h")
        # Envelope X-crease + hostile angled eyes
        for k in range(7):
            plot(8 + k, 8 + k, "p")
            plot(23 - k, 8 + k, "p")
        rect(10, 11, 12, 13, "y")
        rect(19, 11, 21, 13, "y")
        plot(11, 12, "w")
        plot(20, 12, "w")

        # Pulsing viral heart core in center
        pulse = frame_idx in (1, 3)
        hc = "h" if pulse else "r"
        rect(13, 15, 14, 16, hc)
        rect(17, 15, 18, 16, hc)
        rect(12, 16, 19, 19, hc)
        rect(13, 20, 18, 21, hc)
        rect(14, 22, 17, 22, hc)
        rect(15, 23, 16, 23, hc)
        plot(14, 17, "w")
        plot(15, 17, "w" if pulse else "o")

        # Trailing worm tendrils below
        for tx in (10, 15, 21):
            shift = 1 if (frame_idx + tx) % 2 == 0 else -1
            for ty in range(25, 30):
                plot(tx + (shift if ty > 26 else 0), ty, "p" if ty < 28 else "y")

        rows = ["".join(r) for r in grid]
        return render_pixel_grid(rows, love_pal, scale=2, auto_outline=True)

    pack_horizontal_strip([make_love_frame(i) for i in range(4)]).save(sprites_dir / "boss_prod_deploy_sheet.png")


def build_radial_light(sprites_dir: pathlib.Path) -> None:
    """Create a silky 128x128 radial white light falloff texture for PointLight2D and additive glow."""
    size = 128
    coords = np.linspace(-1.0, 1.0, size, dtype=np.float32)
    xx, yy = np.meshgrid(coords, coords)
    dist = np.sqrt(xx * xx + yy * yy)
    falloff = np.clip(1.0 - dist, 0.0, 1.0) ** 2.3
    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, 0] = 255
    rgba[:, :, 1] = 255
    rgba[:, :, 2] = 255
    rgba[:, :, 3] = np.clip(falloff * 255.0, 0.0, 255.0).astype(np.uint8)
    Image.fromarray(rgba, mode="RGBA").save(sprites_dir / "light_radial.png")


def build_shadow_ellipse(sprites_dir: pathlib.Path) -> None:
    """Create a 64x32 soft feathered elliptical ground shadow texture (#060912)."""
    w, h = 64, 32
    xs = np.linspace(-1.0, 1.0, w, dtype=np.float32)
    ys = np.linspace(-1.0, 1.0, h, dtype=np.float32)
    xx, yy = np.meshgrid(xs, ys)
    dist = np.sqrt(xx * xx + yy * yy)
    falloff = np.clip(1.0 - dist, 0.0, 1.0) ** 1.75
    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[:, :, 0] = 6
    rgba[:, :, 1] = 9
    rgba[:, :, 2] = 18
    rgba[:, :, 3] = np.clip(falloff * 195.0, 0.0, 255.0).astype(np.uint8)
    Image.fromarray(rgba, mode="RGBA").save(sprites_dir / "shadow_ellipse.png")


def build_biome_tilesets(tiles_dir: pathlib.Path) -> None:
    """Create 3 crisp seamless 256x256 pixel-art arena floor tiles (4x larger repeat period)."""
    tiles_dir.mkdir(parents=True, exist_ok=True)

    # 1. Blueprint Grid Biome (256x256 seamless schematic floor with depth shadows & nodes)
    bp = Image.new("RGBA", (256, 256), _rgba("#131923"))
    d = ImageDraw.Draw(bp)
    for x in range(0, 256, 32):
        col = _rgba("#2b4562") if x % 128 == 0 else _rgba("#1a2738")
        d.line([(x, 0), (x, 255)], fill=col)
    for y in range(0, 256, 32):
        col = _rgba("#2b4562") if y % 128 == 0 else _rgba("#1a2738")
        d.line([(0, y), (255, y)], fill=col)
    for cx, cy in ((32, 32), (160, 64), (96, 192), (224, 160)):
        d.line([(cx - 5, cy), (cx + 5, cy)], fill=_rgba("#40729e"))
        d.line([(cx, cy - 5), (cx, cy + 5)], fill=_rgba("#40729e"))
        d.point((cx, cy), fill=_rgba("#58b6f0"))
    # Recessed callout blocks & depth drop shadows
    d.rectangle([54, 110, 110, 142], fill=_rgba("#10151d"))
    d.rectangle([52, 108, 108, 140], outline=_rgba("#2a4766"))
    d.rectangle([176, 176, 214, 214], fill=_rgba("#10151d"))
    d.rectangle([174, 174, 212, 212], outline=_rgba("#2a4766"))
    d.line([(108, 124), (144, 124), (160, 140)], fill=_rgba("#2f5578"))
    bp.save(tiles_dir / "tile_blueprint.png")

    # 2. Code Matrix Biome (256x256 dark IDE syntax blocks with varied indentation)
    code = Image.new("RGBA", (256, 256), _rgba("#12171d"))
    dc = ImageDraw.Draw(code)
    for y in range(0, 256, 16):
        dc.line([(0, y), (255, y)], fill=_rgba("#151c23"))
    dc.line([(128, 0), (128, 255)], fill=_rgba("#18212b"))
    blocks = [
        (10, 8, 36, "#1f3a2e"), (42, 8, 78, "#1d3140"), (84, 8, 114, "#242c38"),
        (18, 24, 54, "#1d3140"), (60, 24, 108, "#1f3a2e"),
        (26, 40, 48, "#2d2840"), (54, 40, 96, "#242c38"),
        (18, 56, 66, "#1f3a2e"), (72, 56, 118, "#1d3140"),
        (10, 88, 30, "#2d2840"), (36, 88, 86, "#242c38"),
        (22, 104, 62, "#1f3a2e"), (68, 104, 110, "#1d3140"),
        (140, 24, 168, "#1f3a2e"), (174, 24, 224, "#1d3140"),
        (152, 40, 198, "#242c38"), (204, 40, 244, "#1f3a2e"),
        (152, 56, 182, "#2d2840"), (188, 56, 234, "#1d3140"),
        (140, 120, 178, "#1f3a2e"), (184, 120, 238, "#242c38"),
        (14, 152, 46, "#1d3140"), (52, 152, 98, "#1f3a2e"),
        (24, 168, 76, "#2d2840"), (82, 168, 120, "#242c38"),
        (14, 200, 42, "#1f3a2e"), (48, 200, 106, "#1d3140"),
        (142, 168, 174, "#2d2840"), (180, 168, 236, "#1f3a2e"),
        (154, 184, 210, "#1d3140"), (216, 184, 246, "#242c38"),
        (142, 216, 190, "#1f3a2e"), (196, 216, 234, "#1d3140"),
        (154, 232, 206, "#242c38"),
    ]
    for x0, y0, x1, hex_col in blocks:
        dc.rectangle([x0, y0, x1, y0 + 3], fill=_rgba(hex_col))
    code.save(tiles_dir / "tile_code.png")

    # 3. PCB Circuit Board Biome (256x256 varied asymmetric traces & dual IC chips)
    pcb = Image.new("RGBA", (256, 256), _rgba("#11191a"))
    dp = ImageDraw.Draw(pcb)
    trace = _rgba("#1a3531")
    trace_hi = _rgba("#244b43")
    pad = _rgba("#2f6e5c")
    # Seamless edge-matched vertical & horizontal bus traces
    dp.line([(32, 0), (32, 96), (48, 112), (48, 208), (32, 224), (32, 255)], fill=trace, width=2)
    dp.line([(160, 0), (160, 64), (192, 96), (192, 176), (160, 208), (160, 255)], fill=trace_hi, width=2)
    dp.line([(0, 48), (80, 48), (96, 64), (208, 64), (224, 48), (255, 48)], fill=trace_hi, width=2)
    dp.line([(0, 176), (64, 176), (96, 208), (224, 208), (240, 176), (255, 176)], fill=trace, width=2)
    dp.line([(96, 64), (96, 144), (128, 176)], fill=trace, width=2)
    # Two distinct IC chip footprints
    dp.rectangle([86, 108, 122, 144], fill=_rgba("#152223"), outline=trace_hi)
    dp.rectangle([196, 116, 224, 152], fill=_rgba("#152223"), outline=trace)
    for pin_y in range(114, 142, 8):
        dp.line([(80, pin_y), (86, pin_y)], fill=pad, width=2)
        dp.line([(122, pin_y), (128, pin_y)], fill=pad, width=2)
    # Glowing micro-via solder pads
    vias = [(32, 48), (96, 64), (160, 64), (192, 96), (48, 176), (96, 208), (160, 208), (224, 48), (192, 176)]
    for px, py in vias:
        dp.rectangle([px - 3, py - 3, px + 3, py + 3], fill=pad, outline=_rgba("#0d1414"))
        dp.point((px, py), fill=_rgba("#4caf50"))
    pcb.save(tiles_dir / "tile_circuit.png")


def build_ui_icons(ui_dir: pathlib.Path) -> None:
    """Create crisp 32x32 90s OS & arcane pixel icons for Level-Up cards."""
    ui_dir.mkdir(parents=True, exist_ok=True)

    icons: dict[str, tuple[list[str], dict[str, tuple[int, int, int, int]]]] = {
        "icon_homing.png": (
            [
                "................",
                "..ww......yy....",
                "..www....y..y...",
                "..wwww........y.",
                "..wwwww.........",
                "..wwwwww...yy...",
                "..wwwwwww.yccy..",
                "..wwwww...yccy..",
                "..ww.ww....yy...",
                "..w...ww........",
                "......ww..y..y..",
                "...........yy...",
                ".yy.............",
                "..y.............",
                "................",
                "................",
            ],
            {"y": _rgba("#ffe600"), "c": _rgba("#48f5ff"), "w": WHITE},
        ),
        "icon_orbiting.png": (
            [
                "................",
                ".....bbbbbb.....",
                "...bbggbbggbb...",
                "..bggbbbbbbggb..",
                ".bgbbccccccbbgb.",
                ".bbbcggccggcbbb.",
                ".bbbcggggggcbbb.",
                ".bbbccccccccbbb.",
                ".bgbbcggggcbbgb.",
                "..bggbbbbbbggb..",
                "...bbggbbggbb...",
                ".....yyyyyy.....",
                "...yy......yy...",
                "................",
                "................",
                "................",
            ],
            {"b": _rgba("#1e40af"), "c": _rgba("#48f5ff"), "g": _rgba("#39ff14"), "y": _rgba("#ffe600")},
        ),
        "icon_pulse.png": (
            [
                "................",
                "..ssssssssssss..",
                ".sbbbbbbbbbbbbs.",
                ".sbddddddddddbs.",
                ".sbdmmmmmmmmbds.",
                ".sbdmwwmmwwmbds.",
                ".sbdmmmmmmmmbds.",
                ".sbddddddddddbs.",
                ".sbbbbbbbbbbbbs.",
                "..ssssssssssss..",
                ".....ssssss.....",
                "...ddssssssdd...",
                "..dddddddddddd..",
                "................",
                "................",
                "................",
            ],
            {
                "s": _rgba("#94a3b8"),
                "d": _rgba("#1e293b"),
                "b": _rgba("#475569"),
                "m": _rgba("#ff33cc"),
                "w": WHITE,
            },
        ),
        "icon_codespray.png": (
            [
                "................",
                "........cc...cc.",
                "......ccwwb.bww.",
                "....cc..........",
                "..ssssssssssss..",
                ".sbbbbbbbbbbbbs.",
                ".sbggyyrrbbbbbs.",
                "..ssssssssssss..",
                "....cc..........",
                "......ccwwb.bww.",
                "........cc...cc.",
                "................",
                "................",
                "................",
                "................",
                "................",
            ],
            {
                "s": _rgba("#64748b"),
                "b": _rgba("#1e293b"),
                "c": _rgba("#00bfff"),
                "g": _rgba("#39ff14"),
                "y": _rgba("#ffe600"),
                "r": _rgba("#ff4d4d"),
                "w": WHITE,
            },
        ),
        "icon_hp.png": (
            [
                "................",
                "................",
                "...rrr....rrr...",
                "..rrrrr..rrrrr..",
                ".rrwrrrrrrrrrrr.",
                ".rrwrrrrrrrrrrr.",
                ".rrrrrrrrrrrrrr.",
                "..rrrrrrrrrrrr..",
                "...rrrrrrrrrr...",
                "....rrrrrrrr....",
                ".....rrrrrr.....",
                "......rrrr......",
                ".......rr.......",
                "................",
                "................",
                "................",
            ],
            {"r": _rgba("#ff4d4d"), "w": WHITE},
        ),
        "icon_speed.png": (
            [
                "................",
                "........ggggg...",
                ".......ggggg....",
                "......ggggg.....",
                ".....ggggg......",
                "....gggggggggg..",
                "...gggggggggg...",
                "........gggg....",
                ".......gggg.....",
                "......gggg......",
                ".....gggg.......",
                "....gggg........",
                "...ggg..........",
                "................",
                "................",
                "................",
            ],
            {"g": _rgba("#39ff14")},
        ),
        "icon_damage.png": (
            [
                "................",
                "............ww..",
                "...........www..",
                "..........wrrw..",
                ".........wrrw...",
                "........wrrw....",
                ".......wrrw.....",
                "......wrrw......",
                "....yyrrw.......",
                ".....yyy........",
                "....yy.yy.......",
                "...yy........... ",
                "..yy............",
                "................",
                "................",
                "................",
            ],
            {"r": _rgba("#ff4d4d"), "w": WHITE, "y": _rgba("#ffe600")},
        ),
        "icon_xp.png": (
            [
                "................",
                "..gggggggggggg..",
                "...sswwwwwwss...",
                "....swttttws....",
                ".....swttws.....",
                "......swws......",
                ".......tt.......",
                "......swws......",
                ".....swttws.....",
                "....swttttws....",
                "...sswwwwwwss...",
                "..gggggggggggg..",
                "................",
                "................",
                "................",
                "................",
            ],
            {"g": _rgba("#fbbf24"), "s": _rgba("#94a3b8"), "t": _rgba("#48f5ff"), "w": WHITE},
        ),
        "icon_pickup.png": (
            [
                "................",
                "................",
                "...rrr....rrr...",
                "...www....www...",
                "...ccc....ccc...",
                "...ccc....ccc...",
                "...ccc....ccc...",
                "...ccc....ccc...",
                "...cccc..cccc...",
                "....cccccccc....",
                ".....cccccc.....",
                "................",
                "................",
                "................",
                "................",
                "................",
            ],
            {"r": _rgba("#ff4d4d"), "w": WHITE, "c": _rgba("#00e5ff")},
        ),
        "icon_git_revert.png": (
            [
                "................",
                "..ccccccccccc...",
                ".ccsssssssssscc.",
                ".ccswwwwwwwwscc.",
                ".ccswwddddwwscc.",
                ".ccsssssssssscc.",
                ".cccccccccccccc.",
                ".ccwwwwwwwwwwcc.",
                ".ccwyywwwwwwcc.",
                ".ccyyywwwwwwcc.",
                ".ccwyywwwwwwcc.",
                ".ccwwwwwwwwwwcc.",
                "..cccccccccccc..",
                "................",
                "................",
                "................",
            ],
            {"c": _rgba("#00b4d8"), "s": _rgba("#cbd5e1"), "d": _rgba("#334155"), "y": _rgba("#ffe600"), "w": WHITE},
        ),
        "icon_firewall.png": (
            [
                "................",
                "......yyyy......",
                ".....ywwwwy.....",
                "....ooyyyyoo....",
                "....rrrooorr....",
                "..rrrrdrrrrdrr..",
                "..dddddgdddddd..",
                "..rrrrgwggrrrr..",
                "..gggggwgwgggg..",
                "..dddddgdddddd..",
                "..rrrrrrrrrrrr..",
                "..dddddrrddddd..",
                "................",
                "................",
                "................",
                "................",
            ],
            {
                "w": WHITE,
                "y": _rgba("#ffe600"),
                "o": _rgba("#ff7a00"),
                "r": _rgba("#dc2626"),
                "d": _rgba("#450a0a"),
                "g": _rgba("#fbbf24"),
            },
        ),
        "icon_gc_drone.png": (
            [
                "................",
                ".....gggggg.....",
                "..gggggggggggg..",
                "...dddddddddd...",
                "...ddggggggdd...",
                "...dgwggggwgd...",
                "...dggwggwggd...",
                "...dgwggggwgd...",
                "...ddggggggdd...",
                "...ddccccccdd...",
                "....dddddddd....",
                ".....dddddd.....",
                "................",
                "................",
                "................",
                "................",
            ],
            {"g": _rgba("#39ff14"), "c": _rgba("#00e5ff"), "w": WHITE, "d": _rgba("#166534")},
        ),
        "icon_armor.png": (
            [
                "................",
                "....bbbbbbbb....",
                "..bbccccccccbb..",
                "..bcbbbbbbbbcb..",
                "..bcbbggggbbcb..",
                "..bcbbgwwgbbcb..",
                "..bcccggggcccb..",
                "..bcccggggcccb..",
                "...bcbbddbbcb...",
                "...bbccccccbb...",
                "....bbbbbbbb....",
                ".....bbbbbb.....",
                "......bbbb......",
                "................",
                "................",
                "................",
            ],
            {"b": _rgba("#1e40af"), "c": _rgba("#48f5ff"), "g": _rgba("#fbbf24"), "d": _rgba("#92400e"), "w": WHITE},
        ),
        "icon_evolution.png": (
            [
                "................",
                ".......yy.......",
                ".......yy.......",
                "......ywwy......",
                ".....pywwyp.....",
                "....ppywwypp....",
                ".yyyyywwwwyyyyy.",
                ".ywwwwwwwwwwwwy.",
                ".yyyyywwwwyyyyy.",
                "....ppywwypp....",
                ".....pywwyp.....",
                "......ywwy......",
                ".......yy.......",
                ".......yy.......",
                "................",
                "................",
            ],
            {"y": _rgba("#ffe600"), "p": _rgba("#ff2e97"), "w": WHITE},
        ),
    }

    for filename, (grid, pal) in icons.items():
        clean_grid = [row.strip().ljust(16, ".")[:16] for row in grid]
        render_pixel_grid(clean_grid, pal, scale=2).save(ui_dir / filename)


def build_title_emblem(ui_dir: pathlib.Path, sprites_dir: pathlib.Path) -> None:
    """Create retro 96x96 Win95 Internet Wizard emblem combining Wizard bust + pixel Earth + packets."""
    ui_dir.mkdir(parents=True, exist_ok=True)
    emblem = Image.new("RGBA", (96, 96), _rgba("#09323d"))
    draw = ImageDraw.Draw(emblem)

    # Subtle sunken Win98 bezel frame + gradient teal sidebar tone
    for y in range(2, 94):
        shade = 0 if y < 48 else 6
        draw.line([(2, y), (93, y)], fill=(11 + shade, 66 - shade // 2, 78, 255))
    draw.rectangle([0, 0, 95, 95], outline=_rgba("#06090f"), width=2)
    draw.line([(2, 93), (93, 93), (93, 2)], fill=_rgba("#48f5ff"), width=1)

    # Pixel Earth Globe at bottom-left
    cx, cy, radius = 31, 69, 21
    for py in range(cy - radius, cy + radius + 1):
        for px in range(cx - radius, cx + radius + 1):
            dx, dy = px - cx, py - cy
            d2 = dx * dx + dy * dy
            if d2 <= radius * radius:
                col = _rgba("#1e40af")
                if dx + dy < -6:
                    col = _rgba("#38bdf8")
                elif dx > 4 and dy > 4:
                    col = _rgba("#0f172a")
                # Simple pixel continents
                if (-10 <= dx <= 3 and -12 <= dy <= 0) or (4 <= dx <= 14 and -4 <= dy <= 9):
                    if ((px // 2) + (py // 3)) % 3 != 0:
                        col = _rgba("#22c55e")
                emblem.putpixel((px, py), col)
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], outline=OUTLINE)

    # Paste first frame of Web Wizard v2 at top-right (52x52 area)
    wiz_sheet_path = sprites_dir / "player_sheet.png"
    if wiz_sheet_path.exists():
        sheet = Image.open(wiz_sheet_path).convert("RGBA")
        frame0 = sheet.crop((0, 0, 48, 48)).resize((56, 56), Image.Resampling.NEAREST)
        emblem.alpha_composite(frame0, (37, 5))

    # Dotted glowing neon packet link between Earth & Wizard cursor staff
    dots = [(32, 42), (37, 37), (43, 32), (24, 43), (26, 37), (29, 31)]
    for idx, (dx_p, dy_p) in enumerate(dots):
        c = _rgba("#ffe600") if idx % 2 == 0 else _rgba("#48f5ff")
        draw.rectangle([dx_p - 1, dy_p - 1, dx_p + 1, dy_p + 1], fill=c)

    emblem.save(ui_dir / "title_emblem.png")


def build_win98_ui_frames(ui_dir: pathlib.Path) -> None:
    """Create crisp 16x16 Midnight/Neon Win98 9-slice bezel frames."""
    ui_dir.mkdir(parents=True, exist_ok=True)

    def make_bevel(
        name: str,
        fill_hex: str,
        tl1: str,
        tl2: str,
        br1: str,
        br2: str,
    ) -> None:
        img = Image.new("RGBA", (16, 16), _rgba(fill_hex))
        d = ImageDraw.Draw(img)
        # Inner bevel (1px inset)
        d.line([(1, 1), (14, 1)], fill=_rgba(tl2))
        d.line([(1, 1), (1, 14)], fill=_rgba(tl2))
        d.line([(1, 14), (14, 14)], fill=_rgba(br2))
        d.line([(14, 1), (14, 14)], fill=_rgba(br2))
        # Outer bevel (0px border)
        d.line([(0, 0), (15, 0)], fill=_rgba(tl1))
        d.line([(0, 0), (0, 15)], fill=_rgba(tl1))
        d.line([(0, 15), (15, 15)], fill=_rgba(br1))
        d.line([(15, 0), (15, 15)], fill=_rgba(br1))
        img.save(ui_dir / name)

    make_bevel("ui_win98_window.png", "#141b29", "#506b8f", "#2a3a52", "#070a10", "#0d1320")
    make_bevel("ui_win98_button.png", "#1e2a3f", "#5b78a0", "#2f415e", "#080c14", "#121a28")
    make_bevel("ui_win98_button_hover.png", "#223654", "#48f5ff", "#2e6d8a", "#005f6b", "#0d293a")
    make_bevel("ui_win98_button_pressed.png", "#101724", "#070a10", "#111926", "#48f5ff", "#1c4a61")
    make_bevel("ui_win98_sunken.png", "#0c121d", "#06090f", "#111a29", "#3c5273", "#1e2a3f")


def build_win98_chrome_extras(ui_dir: pathlib.Path, sprites_dir: pathlib.Path) -> None:
    """Generate authentic Midnight/Neon Win98 gradient titlebars, caption buttons, dotted focus & Wizard sidebar."""
    ui_dir.mkdir(parents=True, exist_ok=True)

    def make_grad_bar(name: str, c0_hex: str, c1_hex: str, c2_hex: str, rim_hex: str) -> None:
        img = Image.new("RGBA", (128, 20), (0, 0, 0, 255))
        c0, c1, c2 = _rgba(c0_hex), _rgba(c1_hex), _rgba(c2_hex)
        rim = _rgba(rim_hex)
        for x in range(128):
            t = x / 127.0
            if t < 0.55:
                u = t / 0.55
                col = tuple(int(c0[k] + (c1[k] - c0[k]) * u) for k in range(3)) + (255,)
            else:
                u = (t - 0.55) / 0.45
                col = tuple(int(c1[k] + (c2[k] - c1[k]) * u) for k in range(3)) + (255,)
            for y in range(19):
                img.putpixel((x, y), col)
            img.putpixel((x, 19), rim)
        img.save(ui_dir / name)

    make_grad_bar("ui_win98_titlebar_grad.png", "#081d58", "#0e4a80", "#00a8b5", "#48f5ff")
    make_grad_bar("ui_win98_titlebar_bsod.png", "#5c0d1b", "#991b1b", "#0a246a", "#ff6b6b")
    make_grad_bar("ui_win98_titlebar_ok.png", "#0a2e22", "#15803d", "#00a8b5", "#4ade80")

    def make_cap_btn(name: str, kind: str) -> None:
        img = Image.new("RGBA", (14, 14), _rgba("#223047"))
        d = ImageDraw.Draw(img)
        d.line([(0, 0), (13, 0)], fill=_rgba("#6b89b0"))
        d.line([(0, 0), (0, 13)], fill=_rgba("#6b89b0"))
        d.line([(1, 1), (12, 1)], fill=_rgba("#384d6b"))
        d.line([(1, 1), (1, 12)], fill=_rgba("#384d6b"))
        d.line([(1, 12), (12, 12)], fill=_rgba("#121a28"))
        d.line([(12, 1), (12, 12)], fill=_rgba("#121a28"))
        d.line([(0, 13), (13, 13)], fill=_rgba("#070a10"))
        d.line([(13, 0), (13, 13)], fill=_rgba("#070a10"))
        if kind == "min":
            d.rectangle([4, 9, 9, 10], fill=WHITE)
        elif kind == "max":
            d.rectangle([3, 3, 10, 10], outline=WHITE)
            d.line([(3, 4), (10, 4)], fill=_rgba("#48f5ff"))
        else:
            for k in range(6):
                d.point((4 + k, 4 + k), fill=WHITE)
                d.point((5 + k, 4 + k), fill=_rgba("#ff9b9b"))
                d.point((9 - k, 4 + k), fill=WHITE)
                d.point((8 - k, 4 + k), fill=_rgba("#ff9b9b"))
        img.save(ui_dir / name)

    make_cap_btn("ui_win98_cap_min.png", "min")
    make_cap_btn("ui_win98_cap_max.png", "max")
    make_cap_btn("ui_win98_cap_close.png", "close")

    # Raised neon button with iconic 1px inset dotted Win95/98 focus rectangle
    foc = Image.new("RGBA", (20, 20), _rgba("#223654"))
    df = ImageDraw.Draw(foc)
    df.line([(1, 1), (18, 1)], fill=_rgba("#2e6d8a"))
    df.line([(1, 1), (1, 18)], fill=_rgba("#2e6d8a"))
    df.line([(1, 18), (18, 18)], fill=_rgba("#0d293a"))
    df.line([(18, 1), (18, 18)], fill=_rgba("#0d293a"))
    df.line([(0, 0), (19, 0)], fill=_rgba("#48f5ff"))
    df.line([(0, 0), (0, 19)], fill=_rgba("#48f5ff"))
    df.line([(0, 19), (19, 19)], fill=_rgba("#005f6b"))
    df.line([(19, 0), (19, 19)], fill=_rgba("#005f6b"))
    dot_col = _rgba("#7ef7ff")
    for x in range(3, 17, 2):
        foc.putpixel((x, 3), dot_col)
        foc.putpixel((x, 16), dot_col)
    for y in range(3, 17, 2):
        foc.putpixel((3, y), dot_col)
        foc.putpixel((16, y), dot_col)
    foc.save(ui_dir / "ui_win98_button_focus.png")

    # Etched horizontal grooved separator
    div = Image.new("RGBA", (16, 4), (0, 0, 0, 0))
    dd = ImageDraw.Draw(div)
    dd.line([(0, 1), (15, 1)], fill=_rgba("#06090f"))
    dd.line([(0, 2), (15, 2)], fill=_rgba("#4b6587"))
    div.save(ui_dir / "ui_win98_divider.png")

    # Classic vertical Win95 "Internet Wizard" sidebar illustration (108x196)
    sb = Image.new("RGBA", (108, 196), _rgba("#083344"))
    ds = ImageDraw.Draw(sb)
    for y in range(2, 194):
        t = y / 194.0
        r_c = int(8 + 6 * (1.0 - t))
        g_c = int(56 + 24 * (1.0 - t))
        b_c = int(72 + 24 * (1.0 - t))
        ds.line([(2, y), (105, y)], fill=(r_c, g_c, b_c, 255))
    # Starlight flecks in upper sky
    for sx, sy, sc in (
        (14, 14, "#ffe600"), (88, 18, "#48f5ff"), (22, 42, "#ffffff"),
        (92, 52, "#ffe600"), (16, 86, "#48f5ff"), (94, 96, "#ffffff"),
    ):
        ds.rectangle([sx, sy, sx + 1, sy + 1], fill=_rgba(sc))
    # Pixel Earth Globe in lower half (centered x=50, y=156, r=32)
    cx, cy, radius = 50, 156, 32
    for py in range(cy - radius, min(194, cy + radius + 1)):
        for px in range(max(2, cx - radius), min(106, cx + radius + 1)):
            dx, dy = px - cx, py - cy
            if dx * dx + dy * dy <= radius * radius:
                col = _rgba("#1e40af")
                if dx + dy < -10:
                    col = _rgba("#38bdf8")
                elif dx > 8 and dy > 6:
                    col = _rgba("#0f172a")
                if (-18 <= dx <= 4 and -18 <= dy <= 2) or (6 <= dx <= 22 and -6 <= dy <= 14):
                    if ((px // 3) + (py // 4)) % 3 != 0:
                        col = _rgba("#22c55e")
                sb.putpixel((px, py), col)
    ds.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], outline=OUTLINE)
    # Web Wizard v2 floating proudly in upper half (76x76 nearest-neighbor)
    wiz_sheet_path = sprites_dir / "player_sheet.png"
    if wiz_sheet_path.exists():
        sheet = Image.open(wiz_sheet_path).convert("RGBA")
        frame0 = sheet.crop((0, 0, 48, 48)).resize((76, 76), Image.Resampling.NEAREST)
        sb.alpha_composite(frame0, (18, 14))
    # Dotted yellow/cyan data packet streams connecting Earth to Wizard
    for idx, (px_d, py_d) in enumerate(
        ((32, 118), (38, 108), (44, 98), (58, 116), (62, 106), (66, 96))
    ):
        c = _rgba("#ffe600") if idx % 2 == 0 else _rgba("#48f5ff")
        ds.rectangle([px_d - 1, py_d - 1, px_d + 1, py_d + 1], fill=c)
    # Crisp sunken Midnight Win98 border around sidebar
    ds.rectangle([0, 0, 107, 195], outline=_rgba("#06090f"), width=2)
    ds.line([(2, 193), (105, 193), (105, 2)], fill=_rgba("#48f5ff"), width=1)
    sb.save(ui_dir / "title_sidebar_wizard.png")


def main() -> int:
    repo_root = pathlib.Path(__file__).resolve().parent.parent.parent
    assets_root = repo_root / "game" / "assets"
    build_entity_sprites(assets_root / "sprites")
    build_radial_light(assets_root / "sprites")
    build_shadow_ellipse(assets_root / "sprites")
    build_biome_tilesets(assets_root / "tilesets")
    build_ui_icons(assets_root / "ui")
    build_title_emblem(assets_root / "ui", assets_root / "sprites")
    build_win98_ui_frames(assets_root / "ui")
    build_win98_chrome_extras(assets_root / "ui", assets_root / "sprites")
    print(f"Generated Hi-Bit Neon Pixel Art assets under {assets_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
