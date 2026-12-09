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

    # 1. Player: Mid-90s Netscape Web Wizard (Native 32x32 x 4 frames, Hi-Bit 4-step shading)
    wiz_pal = {
        "n": _rgba("#005f6b"),   # Hat shadow (Netscape deep teal)
        "t": _rgba("#00a8b5"),   # Hat midtone (Netscape Navigator teal)
        "c": _rgba("#48f5ff"),   # Hat specular rim cyan
        "b": _rgba("#101d30"),   # Robe shadow (midnight navy)
        "r": _rgba("#1d3557"),   # Robe midtone
        "l": _rgba("#335c8d"),   # Robe highlight
        "g": _rgba("#fbbf24"),   # Comet gold trim / hatband
        "y": _rgba("#ffe600"),   # Star sparkle gold
        "e": _rgba("#39ff14"),   # CRT-green glowing spectacles
        "f": _rgba("#f1c27d"),   # Face warm tone
        "q": _rgba("#e2e8f0"),   # Silver wizard beard
        "s": _rgba("#94a3b8"),   # Beard shadow
        "u": _rgba("#78350f"),   # Cursor staff shaft
        "a": _rgba("#00e5ff"),   # Arcane cursor halo
        "w": WHITE,              # Pure white mouse cursor tip / starlight
    }

    def make_wizard_frame(frame_idx: int) -> Image.Image:
        # 32x32 native pixel canvas
        grid = [["."] * 32 for _ in range(32)]

        def plot(x: int, y: int, ch: str) -> None:
            if 0 <= x < 32 and 0 <= y < 32:
                grid[y][x] = ch

        def hline(x0: int, x1: int, y: int, ch: str) -> None:
            for x in range(x0, x1 + 1):
                plot(x, y, ch)

        hat_bob = 1 if frame_idx in (1, 3) else 0
        # Curving pointed Netscape wizard hat
        hline(18, 20, 2 + hat_bob, "c")
        hline(15, 20, 3 + hat_bob, "t")
        plot(20, 3 + hat_bob, "n")
        hline(13, 18, 4 + hat_bob, "t")
        plot(13, 4 + hat_bob, "c")
        plot(18, 4 + hat_bob, "n")
        hline(11, 17, 5 + hat_bob, "t")
        plot(11, 5 + hat_bob, "c")
        plot(16, 5 + hat_bob, "n")
        plot(17, 5 + hat_bob, "n")
        hline(10, 17, 6 + hat_bob, "t")
        plot(10, 6 + hat_bob, "c")
        hline(16, 17, 6 + hat_bob, "n")
        hline(9, 18, 7 + hat_bob, "t")
        plot(9, 7 + hat_bob, "c")
        hline(16, 18, 7 + hat_bob, "n")
        hline(9, 19, 8 + hat_bob, "t")
        plot(9, 8 + hat_bob, "c")
        hline(17, 19, 8 + hat_bob, "n")
        # Comet gold band + starry specks
        hline(9, 19, 9 + hat_bob, "g")
        plot(12, 9 + hat_bob, "y")
        plot(16, 9 + hat_bob, "y")
        if frame_idx in (0, 2):
            plot(14, 5 + hat_bob, "w")
            plot(12, 7 + hat_bob, "y")
        else:
            plot(15, 4 + hat_bob, "y")
            plot(13, 7 + hat_bob, "w")

        # Wide Netscape wizard brim
        hline(6, 22, 10 + hat_bob, "t")
        hline(6, 10, 10 + hat_bob, "c")
        hline(19, 22, 10 + hat_bob, "n")
        hline(7, 21, 11 + hat_bob, "n")

        # Face + Glowing CRT green spectacles + silver beard
        hline(10, 18, 12 + hat_bob, "f")
        hline(11, 12, 12 + hat_bob, "e")
        hline(15, 16, 12 + hat_bob, "e")
        hline(10, 18, 13 + hat_bob, "f")
        plot(12, 13 + hat_bob, "e")
        plot(15, 13 + hat_bob, "e")
        hline(10, 18, 14 + hat_bob, "q")
        hline(11, 17, 15 + hat_bob, "q")
        plot(11, 15 + hat_bob, "s")
        plot(17, 15 + hat_bob, "s")
        hline(12, 16, 16 + hat_bob, "q")
        plot(14, 17 + hat_bob, "s")

        # Flowing midnight-navy wizard cloak + gold trim + arms
        body_y = 14 + (1 if frame_idx == 2 else 0)
        for row_off, w_half in enumerate((6, 7, 7, 8, 8, 9, 9, 10, 10)):
            yy = body_y + row_off
            if yy > 27:
                break
            x0 = 14 - w_half
            x1 = 14 + w_half
            hline(x0, x1, yy, "r")
            hline(x0, x0 + 2, yy, "l")
            hline(x1 - 2, x1, yy, "b")
        # Gold robe collar & center runes
        hline(11, 17, body_y, "g")
        for ry in range(body_y + 3, body_y + 8):
            plot(14, ry, "g" if ry % 2 == 0 else "a")
        # Cloak bottom hem & step wave
        hem_y = body_y + 9
        hline(5, 23, hem_y, "g")
        if frame_idx in (0, 2):
            hline(6, 22, hem_y + 1, "b")
        else:
            hline(5, 13, hem_y + 1, "b")
            hline(15, 23, hem_y + 1, "b")

        # Animated boots peeking below hem
        boot_y = hem_y + 2
        if frame_idx == 0:
            hline(9, 12, boot_y, "b")
            hline(16, 19, boot_y, "b")
        elif frame_idx == 1:
            hline(7, 11, boot_y, "b")
            hline(17, 20, boot_y - 1, "b")
        elif frame_idx == 2:
            hline(10, 13, boot_y, "b")
            hline(15, 18, boot_y, "b")
        else:
            hline(8, 11, boot_y - 1, "b")
            hline(17, 21, boot_y, "b")

        # Classic Mouse-Cursor Arcane Staff held on right
        sx = 25
        staff_shift = 1 if frame_idx in (1, 2) else 0
        for sy in range(11 + staff_shift, 27 + staff_shift):
            plot(sx, sy, "u")
        plot(sx - 1, 17 + staff_shift, "g")
        plot(sx, 17 + staff_shift, "g")
        # Pixel mouse cursor head (tilted arrow) + arcane glow halo
        cy = 6 + staff_shift
        for halo_dy, halo_dx in ((-1, 0), (0, -1), (0, 1), (1, 2), (2, 2), (3, -1), (4, 2)):
            plot(sx + halo_dx, cy + halo_dy, "a")
        arrow_pts = [
            (0, 0),
            (0, 1), (1, 1),
            (0, 2), (1, 2), (2, 2),
            (0, 3), (1, 3), (2, 3), (3, 3),
            (0, 4), (1, 4), (2, 4),
            (0, 5), (2, 5),
            (2, 6),
        ]
        for ax, ay in arrow_pts:
            plot(sx + ax, cy + ay, "w")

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
    """Create crisp 32x32 weapon and passive upgrade icons for Level-Up cards."""
    ui_dir.mkdir(parents=True, exist_ok=True)

    icons: dict[str, tuple[list[str], dict[str, tuple[int, int, int, int]]]] = {
        "icon_homing.png": (
            [
                "................",
                "......yyyy......",
                "....yy....yy....",
                "...y...yy...y...",
                "..y....yy....y..",
                "..y...ywwy...y..",
                ".y..yywwwwyy..y.",
                ".yyyywwwwwwyyyy.",
                ".y..yywwwwyy..y.",
                "..y...ywwy...y..",
                "..y....yy....y..",
                "...y...yy...y...",
                "....yy....yy....",
                "......yyyy......",
                "................",
                "................",
            ],
            {"y": _rgba("#ffe600"), "w": WHITE},
        ),
        "icon_orbiting.png": (
            [
                "................",
                ".....cccccc.....",
                "...cc......cc...",
                "..c...cccc...c..",
                ".c...cwwwwc...c.",
                ".c..cwccccwc..c.",
                ".c..cwccccwc..c.",
                ".c...cwwwwc...c.",
                ".c....cccc....c.",
                "..c..........c..",
                "...cc..cc..cc...",
                ".....cwwwwc.....",
                "......cccc......",
                "................",
                "................",
                "................",
            ],
            {"c": _rgba("#7fd8ff"), "w": WHITE},
        ),
        "icon_pulse.png": (
            [
                "................",
                "....mmmmmmmm....",
                "..mm........mm..",
                ".m...mmmmmm...m.",
                ".m..m......m..m.",
                "m..m..mwwm..m..m",
                "m..m.mwwwwm.m..m",
                "m..m.mwwwwm.m..m",
                "m..m..mwwm..m..m",
                ".m..m......m..m.",
                ".m...mmmmmm...m.",
                "..mm........mm..",
                "....mmmmmmmm....",
                "................",
                "................",
                "................",
            ],
            {"m": _rgba("#ff33cc"), "w": WHITE},
        ),
        "icon_codespray.png": (
            [
                "................",
                "...........bb...",
                ".........bbwwb..",
                ".......bb..bb...",
                ".....bb.........",
                "...bb......bb...",
                ".bbwwbbbbbbwwb..",
                ".bwwwwbbbbbwwb..",
                ".bbwwbbbbbbwwb..",
                "...bb......bb...",
                ".....bb.........",
                ".......bb..bb...",
                ".........bbwwb..",
                "...........bb...",
                "................",
                "................",
            ],
            {"b": _rgba("#00bfff"), "w": WHITE},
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
                ".......tt.......",
                "......twwt......",
                ".....twwwwt.....",
                "....twwtttt.....",
                "...twwtttttt....",
                "..twwtttttttt...",
                "..ttttttttttt...",
                "...ttttttttt....",
                "....ttttttt.....",
                ".....ttttt......",
                "......ttt.......",
                ".......t........",
                "................",
                "................",
                "................",
            ],
            {"t": _rgba("#76c7c0"), "w": WHITE},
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
                "......cccccc....",
                "....ccwwwwwwcc..",
                "...cwwccccccwwc.",
                "..cwwc......cwc.",
                "..cwc...........",
                ".cwwwc..........",
                "cwwwwwc.........",
                "..cwc...........",
                "..cwwc......cwc.",
                "...cwwccccccwwc.",
                "....ccwwwwwwcc..",
                "......cccccc....",
                "................",
                "................",
                "................",
            ],
            {"c": _rgba("#00f5d4"), "w": WHITE},
        ),
        "icon_firewall.png": (
            [
                "................",
                ".......yy.......",
                "......ywwy......",
                ".....oywwyo.....",
                "....ooyyyyoo....",
                "...rrooyyoorr...",
                "..rrrooyyoorrr..",
                "..rrooywwyoorr..",
                "..rrooyyyyoorr..",
                "..rrrooooooorr..",
                "...rrrrrrrrrr...",
                "....rrrrrrrr....",
                ".....dddddd.....",
                "................",
                "................",
                "................",
            ],
            {"w": WHITE, "y": _rgba("#ffe600"), "o": _rgba("#ff7a00"), "r": _rgba("#ff2e2e"), "d": _rgba("#7f1d1d")},
        ),
        "icon_gc_drone.png": (
            [
                "................",
                "................",
                "...gg......gg...",
                "....gg.cc.gg....",
                "...ggccccccgg...",
                "..ggccwwwwccgg..",
                "..ggcwggggwcgg..",
                "..ggcwggggwcgg..",
                "..ggccwwwwccgg..",
                "...ggccccccgg...",
                "....gg.dd.gg....",
                "...gg......gg...",
                "................",
                "................",
                "................",
                "................",
            ],
            {"g": _rgba("#39ff14"), "c": _rgba("#00e5ff"), "w": WHITE, "d": _rgba("#166534")},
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


def main() -> int:
    repo_root = pathlib.Path(__file__).resolve().parent.parent.parent
    assets_root = repo_root / "game" / "assets"
    build_entity_sprites(assets_root / "sprites")
    build_radial_light(assets_root / "sprites")
    build_shadow_ellipse(assets_root / "sprites")
    build_biome_tilesets(assets_root / "tilesets")
    build_ui_icons(assets_root / "ui")
    print(f"Generated Hi-Bit Neon Pixel Art assets under {assets_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
