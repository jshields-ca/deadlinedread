#!/usr/bin/env python3
"""Generate cohesive 32x32 Neon Pixel Art sprite sheets, seamless biome tilesets, and icons.

All sprites strictly follow docs/ART_STYLE.md: dark #0b0e14 1px outlines, dark-IDE neon
palette, 2-frame animation strips for entities, and seamless 128x128 biome floor patterns.
Output files are saved under game/assets/ (CC BY-SA 4.0).
"""

from __future__ import annotations

import pathlib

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

    # 1. Player: Cyber Developer in Neon-Cyan Hoodie + Glowing Terminal-Green Visor (32x32 x 2 frames)
    p_pal = {
        "c": _rgba("#00e5ff"),
        "d": _rgba("#008fa8"),
        "h": _rgba("#7ef7ff"),
        "v": _rgba("#12161c"),
        "g": _rgba("#39ff14"),
        "b": _rgba("#1e293b"),
        "k": _rgba("#334155"),
    }
    p_f1 = [
        "................",
        ".....hhhhhh.....",
        "....hcccccch....",
        "...hccccccccd...",
        "...cvvvvvvvvc...",
        "...cvggvvggvc...",
        "...cvvvvvvvvc...",
        "....dccccccd....",
        "...bbccccccbb...",
        "..bkkcccccckkb..",
        "..bkbccddccbkb..",
        "...bbccccccbb...",
        "....bddccddb....",
        "....bbb..bbb....",
        "....kk....kk....",
        "................",
    ]
    p_f2 = [
        "................",
        "................",
        ".....hhhhhh.....",
        "....hcccccch....",
        "...hccccccccd...",
        "...cvvvvvvvvc...",
        "...cvggvvggvc...",
        "...cvvvvvvvvc...",
        "....dccccccd....",
        "...bbccccccbb...",
        "..bkkcccccckkb..",
        "..bkbccddccbkb..",
        "...bbccccccbb...",
        "...bbb....bbb...",
        "...kk......kk...",
        "................",
    ]
    pack_horizontal_strip([
        render_pixel_grid(p_f1, p_pal, scale=2),
        render_pixel_grid(p_f2, p_pal, scale=2),
    ]).save(sprites_dir / "player_sheet.png")

    # 2. Standard Bug (BUG): Neon-Crimson Cyber Beetle (32x32 x 2)
    bug_pal = {
        "r": _rgba("#ff4d4d"),
        "d": _rgba("#a81c28"),
        "h": _rgba("#ff9b9b"),
        "k": _rgba("#2b1116"),
        "y": _rgba("#ffe600"),
    }
    bug_f1 = [
        "................",
        "....r......r....",
        ".....r....r.....",
        "....khhhhhhk....",
        "...krrrrrrrrk...",
        "..krryrrrryrrk..",
        ".d.krrrrrrrrk.d.",
        "d..drrrkkrrrd..d",
        "...drrkrrkrrd...",
        ".d.drrrkkrrrd.d.",
        "d..drrrrrrrrd..d",
        "...ddrrrrrrdd...",
        "..d..dddddd..d..",
        "................",
        "................",
        "................",
    ]
    bug_f2 = [
        "................",
        "...r........r...",
        "....r......r....",
        "....khhhhhhk....",
        "...krrrrrrrrk...",
        "..krryrrrryrrk..",
        "..dkrrrrrrrrkd..",
        ".d.drrrkkrrrd.d.",
        "...drrkrrkrrd...",
        "..ddrrrkkrrrdd..",
        ".d.drrrrrrrrd.d.",
        "...ddrrrrrrdd...",
        "...d.dddddd.d...",
        "................",
        "................",
        "................",
    ]
    pack_horizontal_strip([
        render_pixel_grid(bug_f1, bug_pal, scale=2),
        render_pixel_grid(bug_f2, bug_pal, scale=2),
    ]).save(sprites_dir / "enemy_standard_sheet.png")

    # 3. Mutated Bug (MUT): Spiky Radioactive Neon-Green Beetle (32x32 x 2)
    mut_pal = {
        "g": _rgba("#39ff14"),
        "d": _rgba("#168018"),
        "h": _rgba("#b8ff9e"),
        "m": _rgba("#ff33cc"),
        "k": _rgba("#102914"),
    }
    mut_f1 = [
        "..g..........g..",
        "...g..hhhh..g...",
        "....ghgggghg....",
        "..gggggggggggg..",
        ".dggmggggggmggd.",
        "d.ggggkggkgggg.d",
        "..dgggkkkkgggd..",
        ".d.dggkmmkggd.d.",
        "d..dgggkkgggd..d",
        "..ddggggggggdd..",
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
        "....ghgggghg....",
        "..gggggggggggg..",
        ".dggmggggggmggd.",
        ".dggggkggkggggd.",
        "d.dgggkkkkgggd.d",
        "..ddggkmmkggdd..",
        ".d.dgggkkgggd.d.",
        "..ddggggggggdd..",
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
    pack_horizontal_strip([
        render_pixel_grid(crp_f1, crp_pal, scale=2),
        render_pixel_grid(crp_f2, crp_pal, scale=2),
    ]).save(sprites_dir / "enemy_creep_sheet.png")

    # 5. Tech Debt Tank (TANK): Heavy Violet Monolith Mech (48x48 x 2 -> 16x16 * 3)
    tank_pal = {
        "p": _rgba("#9b4dff"),
        "d": _rgba("#4e1e8f"),
        "h": _rgba("#d2adff"),
        "k": _rgba("#1e1b2e"),
        "y": _rgba("#ffe600"),
        "r": _rgba("#ff4d4d"),
    }
    tank_f1 = [
        "................",
        "..kkkhhhhhhkkk..",
        ".kkdppppppppdkk.",
        ".kdkppppppppkdk.",
        ".kkdppprrpppdKK.".lower(),
        ".kdkppprrpppkdk.",
        ".kkdppppppppdkk.",
        ".kdkppyyyyppkdk.",
        ".kkdppppppppdkk.",
        ".kdkddddddddkdk.",
        ".kkdppppppppdkk.",
        ".kdkppppppppkdk.",
        ".kkddddddddddkk.",
        "..kkkddddddkkk..",
        "................",
        "................",
    ]
    tank_f2 = [
        "................",
        "..dkkhhhhhhkkd..",
        ".kdkppppppppkdk.",
        ".kkdppppppppdkk.",
        ".kdkppprrpppkdk.",
        ".kkdppprrpppdkk.",
        ".kdkppppppppkdk.",
        ".kkdppyyyyppdkk.",
        ".kdkppppppppkdk.",
        ".kkdddddddddDkk.".lower(),
        ".kdkppppppppkdk.",
        ".kkdppppppppdkk.",
        ".kdkddddddddkdk.",
        "..dkkddddddkkd..",
        "................",
        "................",
    ]
    pack_horizontal_strip([
        render_pixel_grid(tank_f1, tank_pal, scale=3),
        render_pixel_grid(tank_f2, tank_pal, scale=3),
    ]).save(sprites_dir / "enemy_tank_sheet.png")

    # 6. Scope Creep Blobs (Large 48x48, Medium 32x32, Small 24x24)
    def make_blob(main_hex: str, dark_hex: str, hi_hex: str, scale: int, out_name: str) -> None:
        pal = {
            "m": _rgba(main_hex),
            "d": _rgba(dark_hex),
            "h": _rgba(hi_hex),
            "w": WHITE,
            "k": _rgba("#141414"),
        }
        f1 = [
            "................",
            "................",
            ".....hhhhhh.....",
            "...hhmmmmmmhh...",
            "..hmmwmmmmmmmh..",
            "..hmwmmmmmmmmm..",
            ".dmmmkmmmmkmmmd.",
            ".dmmmkmmmmkmmmd.",
            ".dmmmmmmmmmmmmd.",
            ".dmmmkmmmmkmmmd.",
            ".dmmmmkkkkmmmmd.",
            "..dmmmmmmmmmmd..",
            "..ddmmmmmmmmdd..",
            "...dddddddddd...",
            "................",
            "................",
        ]
        f2 = [
            "................",
            "................",
            "................",
            "....hhhhhhhh....",
            "..hhmmmmmmmmhh..",
            ".hmmwmmmmmmmmmh.",
            ".hmwmkmmmmkmmmm.",
            ".dmmmkmmmmkmmmd.",
            ".dmmmmmmmmmmmmd.",
            ".dmmmkmmmmkmmmd.",
            ".dmmmmkkkkmmmmd.",
            ".ddmmmmmmmmmmdd.",
            "..dddddddddddd..",
            "................",
            "................",
            "................",
        ]
        img1 = render_pixel_grid(f1, pal, scale=scale)
        img2 = render_pixel_grid(f2, pal, scale=scale)
        if out_name.endswith("small_sheet.png"):
            img1 = img1.resize((24, 24), Image.Resampling.NEAREST)
            img2 = img2.resize((24, 24), Image.Resampling.NEAREST)
        pack_horizontal_strip([img1, img2]).save(sprites_dir / out_name)

    make_blob("#6a5acd", "#3a2e82", "#a99dff", 3, "enemy_scope_creep_large_sheet.png")
    make_blob("#32cd32", "#1a781a", "#8dff8d", 2, "enemy_scope_creep_medium_sheet.png")
    make_blob("#ffd700", "#9e7d00", "#fff39c", 2, "enemy_scope_creep_small_sheet.png")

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


def build_biome_tilesets(tiles_dir: pathlib.Path) -> None:
    """Create 3 crisp seamless 128x128 pixel-art arena floor tiles."""
    tiles_dir.mkdir(parents=True, exist_ok=True)

    # 1. Blueprint Grid Biome
    bp = Image.new("RGBA", (128, 128), _rgba("#151b24"))
    d = ImageDraw.Draw(bp)
    for x in range(0, 128, 32):
        col = _rgba("#263b52") if x == 0 else _rgba("#1d2b3b")
        d.line([(x, 0), (x, 127)], fill=col)
    for y in range(0, 128, 32):
        col = _rgba("#263b52") if y == 0 else _rgba("#1d2b3b")
        d.line([(0, y), (127, y)], fill=col)
    # Technical drafting crosshairs
    for cx, cy in ((32, 32), (96, 96)):
        d.line([(cx - 4, cy), (cx + 4, cy)], fill=_rgba("#365d82"))
        d.line([(cx, cy - 4), (cx, cy + 4)], fill=_rgba("#365d82"))
    d.rectangle([62, 62, 66, 66], outline=_rgba("#2a4460"))
    bp.save(tiles_dir / "tile_blueprint.png")

    # 2. Code Matrix Biome (muted dark IDE syntax bars, low contrast so neon pops)
    code = Image.new("RGBA", (128, 128), _rgba("#12171d"))
    dc = ImageDraw.Draw(code)
    for y in range(0, 128, 16):
        dc.line([(0, y), (127, y)], fill=_rgba("#161d24"))
    syntax_bars = [
        (8, 10, 26, "#1f3a2e"), (30, 10, 56, "#1d3140"), (62, 10, 84, "#242c38"),
        (16, 26, 44, "#1d3140"), (50, 26, 92, "#1f3a2e"),
        (16, 42, 34, "#2d2840"), (40, 42, 74, "#242c38"), (80, 42, 110, "#1f3a2e"),
        (8, 58, 32, "#1f3a2e"), (38, 58, 66, "#1d3140"),
        (24, 74, 62, "#242c38"), (68, 74, 104, "#1f3a2e"),
        (16, 90, 48, "#1d3140"), (54, 90, 86, "#2d2840"),
        (8, 106, 28, "#1f3a2e"), (34, 106, 76, "#242c38"), (82, 106, 114, "#1d3140"),
    ]
    for x0, y0, x1, hex_col in syntax_bars:
        dc.rectangle([x0, y0, x1, y0 + 3], fill=_rgba(hex_col))
    code.save(tiles_dir / "tile_code.png")

    # 3. PCB Circuit Board Biome (seamless traces & glowing micro-via solder pads)
    pcb = Image.new("RGBA", (128, 128), _rgba("#11191a"))
    dp = ImageDraw.Draw(pcb)
    trace = _rgba("#1c3834")
    trace_hi = _rgba("#254d45")
    pad = _rgba("#2f6e5c")
    # Seamless vertical & horizontal bus traces
    dp.line([(16, 0), (16, 127)], fill=trace, width=2)
    dp.line([(80, 0), (80, 48), (96, 64), (96, 127)], fill=trace, width=2)
    dp.line([(0, 32), (48, 32), (64, 48), (127, 48)], fill=trace_hi, width=2)
    dp.line([(0, 96), (32, 96), (48, 112), (127, 112)], fill=trace, width=2)
    # IC chip pads & solder vias
    for px, py in ((16, 32), (64, 48), (80, 48), (96, 64), (48, 112), (16, 96)):
        dp.rectangle([px - 3, py - 3, px + 3, py + 3], fill=pad, outline=_rgba("#0d1414"))
        dp.point((px, py), fill=_rgba("#4caf50"))
    dp.rectangle([38, 60, 58, 80], fill=_rgba("#162324"), outline=trace_hi)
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
    }

    for filename, (grid, pal) in icons.items():
        clean_grid = [row.strip().ljust(16, ".")[:16] for row in grid]
        render_pixel_grid(clean_grid, pal, scale=2).save(ui_dir / filename)


def main() -> int:
    repo_root = pathlib.Path(__file__).resolve().parent.parent.parent
    assets_root = repo_root / "game" / "assets"
    build_entity_sprites(assets_root / "sprites")
    build_biome_tilesets(assets_root / "tilesets")
    build_ui_icons(assets_root / "ui")
    print(f"Generated 32x32 Neon Pixel Art assets under {assets_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
