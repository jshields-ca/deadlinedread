#!/usr/bin/env python3
"""Generate cohesive 32x32 Neon Pixel Art sprite sheets, seamless biome tilesets, and icons.

All sprites strictly follow docs/ART_STYLE.md: dark #0b0e14 1px outlines, dark-IDE neon
palette, 2-frame animation strips for entities, and seamless 128x128 biome floor patterns.
Output files are saved under game/assets/ (All Rights Reserved — see LICENSE-ASSETS).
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
    pack_horizontal_strip([
        render_pixel_grid(bug_f1, bug_pal, scale=2),
        render_pixel_grid(bug_f2, bug_pal, scale=2),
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
    pack_horizontal_strip([
        render_pixel_grid(crp_f1, crp_pal, scale=2),
        render_pixel_grid(crp_f2, crp_pal, scale=2),
    ]).save(sprites_dir / "enemy_creep_sheet.png")

    # 5. Tech Debt Tank (TANK): Animated Heavy Violet Server-Mech with blinking siren & stomping treads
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
    pack_horizontal_strip([
        render_pixel_grid(tank_f1, tank_pal, scale=3),
        render_pixel_grid(tank_f2, tank_pal, scale=3),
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
    pack_horizontal_strip([
        render_pixel_grid(scp_l_f1, scp_l_pal, scale=3),
        render_pixel_grid(scp_l_f2, scp_l_pal, scale=3),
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
    pack_horizontal_strip([
        render_pixel_grid(req_f1, req_pal, scale=2),
        render_pixel_grid(req_f2, req_pal, scale=2),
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

    crate_grid = [
        "................",
        "..yyyyyyyyyyyy..",
        ".yddddddddddddy.",
        ".ydyyddddddyydy.",
        ".yddyyddddyyddy.",
        ".ydddyyccyydddy.",
        ".yddddyccyddddy.",
        ".yddddyccyddddy.",
        ".ydddyyccyydddy.",
        ".yddyyddddyyddy.",
        ".ydyyddddddyydy.",
        ".yddddddddddddy.",
        "..yyyyyyyyyyyy..",
        "................",
        "................",
        "................",
    ]
    render_pixel_grid(
        crate_grid,
        {"y": _rgba("#f59e0b"), "d": _rgba("#45270b"), "c": _rgba("#00e5ff")},
        scale=2,
    ).save(props_dir / "prop_crate.png")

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

    firewall_grid = [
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
    ]
    render_pixel_grid(
        firewall_grid,
        {"w": WHITE, "y": _rgba("#ffe600"), "o": _rgba("#ff7a00"), "r": _rgba("#ff2e2e"), "d": _rgba("#7f1d1d")},
        scale=2,
    ).save(sprites_dir / "fx_firewall_tile.png")

    gc_drone_grid = [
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
    render_pixel_grid(
        gc_drone_grid,
        {"g": _rgba("#39ff14"), "c": _rgba("#00e5ff"), "w": WHITE, "d": _rgba("#166534")},
        scale=2,
    ).save(sprites_dir / "drone_gc.png")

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

    # Boss 1 (5:00): Legacy Monolith (64x64 x 2) — Ancient furnace server-golem
    monolith_pal = {
        "m": _rgba("#64748b"),
        "s": _rgba("#334155"),
        "d": _rgba("#1e293b"),
        "o": _rgba("#f97316"),
        "y": _rgba("#fde047"),
        "r": _rgba("#ef4444"),
        "w": WHITE,
    }
    monolith_f0 = [
        "................",
        "...mmmmmmmmmm...",
        "..mssssssssssm..",
        ".msddddddddddsm.",
        ".msdrrddddrrds..",
        ".msdwwddddwwdsm.",
        ".msddddddddddsm.",
        ".msddooooooodsm.",
        ".msdoyyyyyyodsm.",
        ".msdoywwwwyodsm.",
        ".msdoyyyyyyodsm.",
        ".msddooooooodsm.",
        ".msddddddddddsm.",
        "..mddm....mddm..",
        "..mddm....mddm..",
        "................",
    ]
    monolith_f1 = [
        "................",
        "...mmmmmmmmmm...",
        "..mssssssssssm..",
        ".msddddddddddsm.",
        ".msdwwddddwwdsm.",
        ".msdrrddddrrdsm.",
        ".msddooooooodsm.",
        ".msdoyyyyyyodsm.",
        ".msdoywwwwyodsm.",
        ".msdoywwwwyodsm.",
        ".msdoyyyyyyodsm.",
        ".msddooooooodsm.",
        ".msddddddddddsm.",
        "...mddm..mddm...",
        "...mddm..mddm...",
        "................",
    ]
    m0 = render_pixel_grid([r.ljust(16, ".")[:16] for r in monolith_f0], monolith_pal, scale=4)
    m1 = render_pixel_grid([r.ljust(16, ".")[:16] for r in monolith_f1], monolith_pal, scale=4)
    pack_horizontal_strip([m0, m1]).save(sprites_dir / "boss_monolith_sheet.png")

    # Boss 2 (10:00): Friday 5PM Prod Deploy (64x64 x 2) — Crimson Error-500 Overlord
    prod_pal = {
        "r": _rgba("#ff1e42"),
        "p": _rgba("#c026d3"),
        "d": _rgba("#2b0918"),
        "o": _rgba("#ff6b00"),
        "y": _rgba("#ffe600"),
        "w": WHITE,
    }
    prod_f0 = [
        "..r..........r..",
        ".rrr..rrrr..rrr.",
        "..rrppddddpprr..",
        "...pddddddddp...",
        "..pddrrddrrddp..",
        ".ppdrwwddwwrdpp.",
        ".pddrrrrrrrrddp.",
        ".pddroooooorddp.",
        ".pddroyyyyorddp.",
        ".pddrowwwworddp.",
        ".pddroooooorddp.",
        "..pddddddddddp..",
        "..rppddrrddppr..",
        ".rr..pp..pp..rr.",
        ".r...r....r...r.",
        "................",
    ]
    prod_f1 = [
        ".r............r.",
        "..rr..rrrr..rr..",
        ".rrrppddddpprrr.",
        "...pddddddddp...",
        "..pddwwddwwddp..",
        ".ppdrrrddrrrdpp.",
        ".pddroooooorddp.",
        ".pddroyyyyorddp.",
        ".pddrowwwworddp.",
        ".pddroyyyyorddp.",
        ".pddrrrrrrrrddp.",
        "..pddddddddddp..",
        "...ppddrrddpp...",
        "..rr.pp..pp.rr..",
        "..r..r....r..r..",
        "................",
    ]
    p0 = render_pixel_grid([r.ljust(16, ".")[:16] for r in prod_f0], prod_pal, scale=4)
    p1 = render_pixel_grid([r.ljust(16, ".")[:16] for r in prod_f1], prod_pal, scale=4)
    pack_horizontal_strip([p0, p1]).save(sprites_dir / "boss_prod_deploy_sheet.png")


def build_biome_tilesets(tiles_dir: pathlib.Path) -> None:
    """Create 3 crisp seamless 256x256 pixel-art arena floor tiles (4x larger repeat period)."""
    tiles_dir.mkdir(parents=True, exist_ok=True)

    # 1. Blueprint Grid Biome (256x256 seamless schematic floor)
    bp = Image.new("RGBA", (256, 256), _rgba("#151b24"))
    d = ImageDraw.Draw(bp)
    for x in range(0, 256, 32):
        col = _rgba("#273e57") if x % 128 == 0 else _rgba("#1b2838")
        d.line([(x, 0), (x, 255)], fill=col)
    for y in range(0, 256, 32):
        col = _rgba("#273e57") if y % 128 == 0 else _rgba("#1b2838")
        d.line([(0, y), (255, y)], fill=col)
    for cx, cy in ((32, 32), (160, 64), (96, 192), (224, 160)):
        d.line([(cx - 5, cy), (cx + 5, cy)], fill=_rgba("#365d82"))
        d.line([(cx, cy - 5), (cx, cy + 5)], fill=_rgba("#365d82"))
    # Subtle schematic callout rectangles & dashed guide marks
    d.rectangle([52, 108, 108, 140], outline=_rgba("#243b54"))
    d.rectangle([174, 174, 212, 212], outline=_rgba("#243b54"))
    d.line([(108, 124), (144, 124), (160, 140)], fill=_rgba("#26425e"))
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
    build_biome_tilesets(assets_root / "tilesets")
    build_ui_icons(assets_root / "ui")
    print(f"Generated 32x32 Neon Pixel Art assets under {assets_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
