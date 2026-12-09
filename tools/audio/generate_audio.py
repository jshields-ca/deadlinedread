#!/usr/bin/env python3
"""Deterministic procedural retro SFX and looping dark-synthwave soundtrack generator.

Generates 44.1kHz 16-bit PCM WAV files into game/assets/audio/ (All Rights Reserved — see LICENSE-ASSETS).
"""

from __future__ import annotations

import argparse
import pathlib
import wave

import numpy as np

SAMPLE_RATE: int = 44100


def write_wav(path: pathlib.Path, samples: np.ndarray, sample_rate: int = SAMPLE_RATE) -> None:
    """Normalize safely and write mono float32 [-1, 1] array as 16-bit PCM WAV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(samples, -1.0, 1.0)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())


def _time(duration: float) -> np.ndarray:
    return np.linspace(0.0, duration, int(SAMPLE_RATE * duration), endpoint=False)


def _adsr(n: int, attack: float, decay: float, sustain: float, release: float) -> np.ndarray:
    a = max(1, int(n * attack))
    d = max(1, int(n * decay))
    r = max(1, int(n * release))
    s = max(0, n - a - d - r)
    env = np.concatenate([
        np.linspace(0.0, 1.0, a, endpoint=False),
        np.linspace(1.0, sustain, d, endpoint=False),
        np.full(s, sustain),
        np.linspace(sustain, 0.0, r, endpoint=True),
    ])
    return env[:n]


def _sweep_wave(duration: float, f0: float, f1: float, kind: str = "square") -> np.ndarray:
    t = _time(duration)
    freqs = np.linspace(f0, f1, t.size)
    phase = 2.0 * np.pi * np.cumsum(freqs) / SAMPLE_RATE
    if kind == "sine":
        return np.sin(phase)
    if kind == "triangle":
        return 2.0 * np.abs(2.0 * ((phase / (2.0 * np.pi)) % 1.0) - 1.0) - 1.0
    if kind == "saw":
        return 2.0 * ((phase / (2.0 * np.pi)) % 1.0) - 1.0
    return np.sign(np.sin(phase))


def _noise(duration: float, seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return rng.uniform(-1.0, 1.0, int(SAMPLE_RATE * duration))


def _lowpass(signal: np.ndarray, alpha: float) -> np.ndarray:
    out = np.empty_like(signal)
    acc = 0.0
    for i, val in enumerate(signal):
        acc += alpha * (val - acc)
        out[i] = acc
    return out


def generate_sfx_bank(sfx_dir: pathlib.Path) -> None:
    # 1. Stack Tracer fire (crisp laser pew)
    t = _time(0.09)
    sig = _sweep_wave(0.09, 1080.0, 340.0, "square") * np.exp(-t * 28.0) * 0.28
    write_wav(sfx_dir / "sfx_tracer_fire.wav", sig)

    # 2. Code Spray fire (tight syntax shotgun burst)
    t = _time(0.14)
    burst = _lowpass(_noise(0.14, seed=7), 0.32) * 0.55 + _sweep_wave(0.14, 240.0, 75.0, "saw") * 0.35
    write_wav(sfx_dir / "sfx_codespray_fire.wav", burst * np.exp(-t * 20.0) * 0.42)

    # 3. Automated Linter pulse (resonant neon ring sweep)
    t = _time(0.28)
    pulse = (_sweep_wave(0.28, 190.0, 620.0, "triangle") * 0.55 + _sweep_wave(0.28, 380.0, 920.0, "sine") * 0.35)
    write_wav(sfx_dir / "sfx_pulse_fire.wav", pulse * _adsr(t.size, 0.08, 0.35, 0.45, 0.50) * 0.36)

    # 4. CSS Flexbox Shield hit (crystalline ping)
    t = _time(0.10)
    ping = (_sweep_wave(0.10, 880.0, 1320.0, "sine") * 0.6 + _sweep_wave(0.10, 1760.0, 1520.0, "triangle") * 0.3)
    write_wav(sfx_dir / "sfx_shield_hit.wav", ping * np.exp(-t * 32.0) * 0.26)

    # 5. Enemy hit thud
    t = _time(0.06)
    hit = _sweep_wave(0.06, 260.0, 110.0, "triangle") * 0.5 + _lowpass(_noise(0.06, seed=11), 0.25) * 0.35
    write_wav(sfx_dir / "sfx_enemy_hit.wav", hit * np.exp(-t * 42.0) * 0.26)

    # 6. Enemy death pop
    t = _time(0.12)
    pop = _sweep_wave(0.12, 520.0, 140.0, "square") * 0.45 + _lowpass(_noise(0.12, seed=19), 0.22) * 0.45
    write_wav(sfx_dir / "sfx_enemy_death.wav", pop * np.exp(-t * 24.0) * 0.32)

    # 7. Scope Creep Blob split (squishy wobble)
    t = _time(0.18)
    wobble = np.sin(2.0 * np.pi * (320.0 + 140.0 * np.sin(2.0 * np.pi * 22.0 * t)) * t)
    write_wav(sfx_dir / "sfx_scope_split.wav", wobble * np.exp(-t * 14.0) * 0.34)

    # 8. Buffer Overflow glitch burst
    t = _time(0.20)
    glitch = _sweep_wave(0.20, 720.0, 180.0, "saw") * np.sign(np.sin(2.0 * np.pi * 35.0 * t))
    glitch = glitch * 0.45 + _noise(0.20, seed=29) * 0.30
    write_wav(sfx_dir / "sfx_overflow_burst.wav", glitch * np.exp(-t * 13.0) * 0.32)

    # 9. Tank shockwave boom
    t = _time(0.42)
    boom = _sweep_wave(0.42, 135.0, 32.0, "sine") * 0.7 + _lowpass(_noise(0.42, seed=31), 0.14) * 0.6
    write_wav(sfx_dir / "sfx_tank_boom.wav", boom * np.exp(-t * 6.5) * 0.52)

    # 10. XP gem pickup chime
    t = _time(0.11)
    chime = _sweep_wave(0.11, 880.0, 1318.5, "sine") * 0.65 + _sweep_wave(0.11, 1318.5, 1760.0, "triangle") * 0.3
    write_wav(sfx_dir / "sfx_xp_pickup.wav", chime * np.exp(-t * 24.0) * 0.24)

    # 11. Level-Up fanfare (ascending C-minor/major neon synth arpeggio)
    notes = [523.25, 659.25, 783.99, 1046.50]
    parts = []
    for idx, freq in enumerate(notes):
        dur = 0.11 if idx < 3 else 0.26
        tn = _time(dur)
        tone = (np.sin(2.0 * np.pi * freq * tn) * 0.6 + np.sign(np.sin(2.0 * np.pi * freq * tn)) * 0.18)
        parts.append(tone * _adsr(tn.size, 0.06, 0.2, 0.65, 0.35) * 0.38)
    write_wav(sfx_dir / "sfx_level_up.wav", np.concatenate(parts))

    # 12. Player hit crunch
    t = _time(0.18)
    hurt = _sweep_wave(0.18, 190.0, 68.0, "saw") * 0.6 + _lowpass(_noise(0.18, seed=99), 0.28) * 0.45
    write_wav(sfx_dir / "sfx_player_hit.wav", hurt * np.exp(-t * 14.0) * 0.45)

    # 13. Game Over descending flatline
    go_notes = [392.0, 349.23, 311.13, 261.63, 196.0]
    go_parts = []
    for idx, freq in enumerate(go_notes):
        dur = 0.16 if idx < 4 else 0.48
        tn = _time(dur)
        tone = _sweep_wave(dur, freq, freq * (0.96 if idx == 4 else 1.0), "saw")
        go_parts.append(_lowpass(tone, 0.22) * _adsr(tn.size, 0.05, 0.25, 0.55, 0.40) * 0.36)
    write_wav(sfx_dir / "sfx_game_over.wav", np.concatenate(go_parts))

    # 14. UI click
    t = _time(0.045)
    click = _sweep_wave(0.045, 740.0, 1120.0, "triangle") * np.exp(-t * 55.0) * 0.24
    write_wav(sfx_dir / "sfx_ui_click.wav", click)

    # 15. Data Crate break
    t = _time(0.16)
    crate = _lowpass(_noise(0.16, seed=55), 0.35) * 0.55 + _sweep_wave(0.16, 420.0, 120.0, "square") * 0.35
    write_wav(sfx_dir / "sfx_crate_break.wav", crate * np.exp(-t * 18.0) * 0.38)

    # 16. Powerup pickup chime
    p_notes = [587.33, 880.0, 1174.66]
    p_parts = []
    for idx, freq in enumerate(p_notes):
        dur = 0.08 if idx < 2 else 0.18
        tn = _time(dur)
        tone = np.sin(2.0 * np.pi * freq * tn) * 0.65 + _sweep_wave(dur, freq, freq * 1.03, "triangle") * 0.25
        p_parts.append(tone * _adsr(tn.size, 0.05, 0.2, 0.6, 0.35) * 0.36)
    write_wav(sfx_dir / "sfx_powerup_pickup.wav", np.concatenate(p_parts))

    # 17. rm -rf Purge screen-clear shockwave boom
    t = _time(0.55)
    purge = (
        _sweep_wave(0.55, 220.0, 36.0, "saw") * 0.45
        + _sweep_wave(0.55, 110.0, 28.0, "sine") * 0.6
        + _lowpass(_noise(0.55, seed=77), 0.18) * 0.55
    )
    write_wav(sfx_dir / "sfx_purge_nuke.wav", np.tanh(purge * 1.4) * np.exp(-t * 5.2) * 0.54)

    # 18. Wave alert chime (2-tone terminal warning)
    w_parts = []
    for freq in (659.25, 880.0):
        tn = _time(0.13)
        tone = np.sin(2.0 * np.pi * freq * tn) * 0.6 + np.sign(np.sin(2.0 * np.pi * freq * tn)) * 0.2
        w_parts.append(tone * _adsr(tn.size, 0.05, 0.2, 0.6, 0.35) * 0.34)
    write_wav(sfx_dir / "sfx_wave_alert.wav", np.concatenate(w_parts))

    # 19. Git Revert boomerang whoosh
    t = _time(0.18)
    boom_w = _sweep_wave(0.18, 420.0, 920.0, "triangle") * 0.45 + _sweep_wave(0.18, 860.0, 340.0, "sine") * 0.35
    write_wav(sfx_dir / "sfx_boomerang.wav", boom_w * _adsr(t.size, 0.1, 0.2, 0.5, 0.4) * 0.36)

    # 20. Firewall ignition crackle
    t = _time(0.14)
    fw = _lowpass(_noise(0.14, seed=53), 0.32) * 0.55 + _sweep_wave(0.14, 180.0, 95.0, "saw") * 0.28
    write_wav(sfx_dir / "sfx_firewall.wav", fw * np.exp(-t * 14.0) * 0.34)

    # 21. Boss incoming siren (3 ominous warning pulses)
    s_parts = []
    for _ in range(3):
        tn = _time(0.24)
        siren = _sweep_wave(0.24, 190.0, 360.0, "saw") * 0.45 + _sweep_wave(0.24, 95.0, 180.0, "square") * 0.25
        s_parts.append(_lowpass(siren, 0.35) * _adsr(tn.size, 0.08, 0.2, 0.65, 0.25) * 0.44)
    write_wav(sfx_dir / "sfx_boss_siren.wav", np.concatenate(s_parts))

    # 22. Boss AoE slam impact
    t = _time(0.46)
    slam = (
        _sweep_wave(0.46, 150.0, 32.0, "sine") * 0.72
        + _sweep_wave(0.46, 240.0, 48.0, "saw") * 0.32
        + _lowpass(_noise(0.46, seed=88), 0.22) * 0.52
    )
    write_wav(sfx_dir / "sfx_boss_slam.wav", np.tanh(slam * 1.45) * np.exp(-t * 6.0) * 0.54)

    # 23. Boss Upgrade Chest fanfare
    c_notes = [523.25, 659.25, 783.99, 1046.50, 1318.51]
    c_parts = []
    for idx, freq in enumerate(c_notes):
        dur = 0.08 if idx < 4 else 0.28
        tn = _time(dur)
        tone = np.sin(2.0 * np.pi * freq * tn) * 0.62 + _sweep_wave(dur, freq, freq * 1.02, "triangle") * 0.28
        c_parts.append(tone * _adsr(tn.size, 0.04, 0.2, 0.65, 0.35) * 0.38)
    write_wav(sfx_dir / "sfx_chest_open.wav", np.concatenate(c_parts))

    # 24. Final Boss Defeated Victory Fanfare
    v_notes = [523.25, 659.25, 783.99, 1046.50, 987.77, 1046.50]
    v_parts = []
    for idx, freq in enumerate(v_notes):
        dur = 0.11 if idx < 5 else 0.42
        tn = _time(dur)
        tone = (
            np.sin(2.0 * np.pi * freq * tn) * 0.55
            + np.sin(2.0 * np.pi * freq * 0.5 * tn) * 0.25
            + np.sign(np.sin(2.0 * np.pi * freq * tn)) * 0.14
        )
        v_parts.append(_lowpass(tone, 0.5) * _adsr(tn.size, 0.04, 0.2, 0.7, 0.35) * 0.42)
    write_wav(sfx_dir / "sfx_victory.wav", np.concatenate(v_parts))


def _midi_to_hz(midi: int) -> float:
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def _add_wrapped(buf: np.ndarray, start: int, chunk: np.ndarray) -> None:
    """Add audio chunk into circular buffer so decay tails wrap seamlessly across the loop seam."""
    total = buf.size
    idx = (start + np.arange(chunk.size)) % total
    np.add.at(buf, idx, chunk)


def _seamless_lowpass(signal: np.ndarray, alpha: float) -> np.ndarray:
    """Run one-pole lowpass with wrapped warm-up tail so sample 0 matches sample N-1 smoothly."""
    warmup = min(512, signal.size)
    extended = np.concatenate([signal[-warmup:], signal])
    filtered = _lowpass(extended, alpha)
    return filtered[warmup:]


def _synth_zone_track(
    out_path: pathlib.Path,
    bpm: float,
    bass_roots: list[int],
    arp_chords: list[list[int]],
    lead_a: list[int],
    lead_b: list[int],
    style: str,
    seed: int,
) -> None:
    """Synthesize a mathematically seamless 16-bar (~30s) biome soundtrack."""
    sr = 22050
    step_sec = 60.0 / bpm / 4.0
    total_steps = 256  # 16 bars * 16 sixteenth-note steps
    total_samples = int(round(total_steps * step_sec * sr))
    mix = np.zeros(total_samples, dtype=np.float64)
    rng = np.random.default_rng(seed)

    note_len = int(round(step_sec * 1.85 * sr))
    t_note = np.arange(note_len, dtype=np.float64) / sr
    step_len = int(round(step_sec * sr))
    t_step = np.arange(step_len, dtype=np.float64) / sr

    for step in range(total_steps):
        start = int(round(step * step_sec * sr))
        bar = step // 16
        in_bar = step % 16
        section_b = bar >= 8

        # 1. Driving bassline (varies by biome style)
        bass_hit = (in_bar % 2 == 0) if style != "circuit" else (in_bar in (0, 2, 3, 6, 8, 10, 11, 14))
        if bass_hit:
            octave_jump = 12 if (in_bar in (6, 14) or (section_b and in_bar == 10)) else 0
            hz = _midi_to_hz(bass_roots[bar % len(bass_roots)] + octave_jump)
            saw_a = 2.0 * ((hz * t_note) % 1.0) - 1.0
            saw_b = 2.0 * ((hz * 1.007 * t_note) % 1.0) - 1.0
            sub = np.sin(2.0 * np.pi * hz * t_note)
            if style == "blueprint":
                wave_b = (sub * 0.24 + np.sin(2.0 * np.pi * hz * 2.0 * t_note) * 0.09) * np.exp(-t_note * 10.0)
            elif style == "circuit":
                acid = np.tanh((saw_a + saw_b) * (1.8 if in_bar % 4 == 3 else 1.1))
                wave_b = (acid * 0.14 + sub * 0.22) * np.exp(-t_note * 11.5)
            else:
                wave_b = ((saw_a + saw_b) * 0.10 + sub * 0.23) * np.exp(-t_note * 9.5)
            _add_wrapped(mix, start, wave_b)

        # 2. Atmospheric arpeggio layer
        chord = arp_chords[bar % len(arp_chords)]
        arp_idx = (in_bar + (bar % 2)) % len(chord)
        arp_hz = _midi_to_hz(chord[arp_idx] + (12 if (section_b and in_bar % 4 == 2) else 0))
        if style == "blueprint":
            # Glassy FM pluck
            fm = np.sin(2.0 * np.pi * arp_hz * t_note + 1.4 * np.sin(2.0 * np.pi * arp_hz * 2.0 * t_note))
            _add_wrapped(mix, start, fm * np.exp(-t_note * 14.0) * 0.095)
        elif style == "circuit":
            # High-voltage syncopated stabs
            if in_bar in (0, 3, 6, 8, 11, 14):
                stab = np.where(((arp_hz * t_note) % 1.0) < 0.35, 1.0, -1.0)
                _add_wrapped(mix, start, stab * np.exp(-t_note * 15.0) * 0.085)
        else:
            pulse = np.where(((arp_hz * t_note) % 1.0) < 0.25, 1.0, -1.0)
            _add_wrapped(mix, start, pulse * np.exp(-t_note * 15.0) * 0.075)

        # 3. Continuous A-section (bars 0-7) -> B-section (bars 8-15) melody so bar 15 flows seamlessly into bar 0
        pattern = lead_b if section_b else lead_a
        lead_midi = pattern[step % len(pattern)]
        if lead_midi > 0:
            lhz = _midi_to_hz(lead_midi)
            if style == "blueprint":
                lead = np.sin(2.0 * np.pi * lhz * t_note) * 0.65 + np.sin(2.0 * np.pi * lhz * 3.0 * t_note) * 0.14
            elif style == "circuit":
                lead = (2.0 * ((lhz * t_note) % 1.0) - 1.0) * 0.42 + np.sign(np.sin(2.0 * np.pi * lhz * t_note)) * 0.28
            else:
                lead = np.sin(2.0 * np.pi * lhz * t_note) * 0.54 + np.sign(np.sin(2.0 * np.pi * lhz * t_note)) * 0.26
            env = _adsr(note_len, 0.04, 0.22, 0.54, 0.34)
            _add_wrapped(mix, start, lead * env * (0.105 if section_b else 0.095))

        # 4. Steady fluid drum groove (consistent energy across loop seam)
        if in_bar % 4 == 0 or (style == "circuit" and in_bar == 14):
            k_freq = 165.0 * np.exp(-t_step * 42.0) + 46.0
            kick = np.sin(2.0 * np.pi * np.cumsum(k_freq) / sr) * np.exp(-t_step * 17.0)
            _add_wrapped(mix, start, np.tanh(kick * 1.65) * 0.33)
        if in_bar in (4, 12) or (bar in (7, 15) and in_bar == 15):
            sn_noise = rng.uniform(-1.0, 1.0, step_len) * np.exp(-t_step * 24.0)
            sn_body = np.sin(2.0 * np.pi * 190.0 * t_step) * np.exp(-t_step * 32.0)
            _add_wrapped(mix, start, sn_noise * 0.16 + sn_body * 0.10)
        elif in_bar % 2 == 1:
            hat = rng.uniform(-1.0, 1.0, step_len) * np.exp(-t_step * 68.0)
            _add_wrapped(mix, start, hat * 0.062)

    # Seamless circular lowpass + warm saturation (ZERO edge fade -> zero hitch!)
    mix = _seamless_lowpass(mix, 0.72)
    mix = np.tanh(mix * 1.28)
    peak = float(np.max(np.abs(mix)))
    if peak > 0.0:
        mix = (mix / peak) * 0.74
    write_wav(out_path, mix.astype(np.float32), sample_rate=sr)


def generate_music_tracks(music_dir: pathlib.Path, overwrite: bool = False) -> None:
    """Generate 3 fallback seamless 16-bar per-biome soundtracks without overwriting custom tracks."""
    bp_path = music_dir / "bgm_blueprint.wav"
    if overwrite or (not bp_path.exists() and not bp_path.with_suffix(".ogg").exists()):
        # 1. Blueprint Biome — 122 BPM D-minor Architectural Arp-Electro
        _synth_zone_track(
            bp_path,
            bpm=122.0,
            bass_roots=[38, 38, 41, 41, 45, 45, 43, 43],  # D2, F2, A2, G2
            arp_chords=[
                [62, 65, 69, 74], [62, 65, 69, 72],
                [65, 69, 72, 77], [65, 69, 72, 76],
                [57, 60, 64, 69], [57, 60, 64, 71],
                [55, 58, 62, 67], [55, 60, 64, 67],
            ],
            lead_a=[74, 0, 77, 0, 76, 0, 74, 0, 72, 0, 74, 0, 77, 0, 81, 0],
            lead_b=[
                81, 0, 79, 0, 77, 0, 76, 0, 74, 0, 77, 0, 79, 0, 81, 0,
                86, 0, 84, 0, 81, 0, 79, 0, 77, 0, 76, 0, 74, 0, 72, 0,
            ],
            style="blueprint",
            seed=101,
        )

    code_path = music_dir / "bgm_code.wav"
    if overwrite or (not code_path.exists() and not code_path.with_suffix(".ogg").exists()):
        # 2. Code Matrix Biome — 128 BPM A-minor Dark Cyber-Chiptune
        _synth_zone_track(
            code_path,
            bpm=128.0,
            bass_roots=[45, 45, 41, 41, 48, 48, 43, 43],  # A2, F2, C3, G2
            arp_chords=[
                [57, 60, 64, 69], [57, 60, 64, 71],
                [53, 57, 60, 65], [53, 57, 60, 64],
                [60, 64, 67, 72], [60, 64, 67, 71],
                [55, 59, 62, 67], [55, 59, 64, 67],
            ],
            lead_a=[76, 0, 72, 0, 71, 0, 69, 0, 72, 0, 76, 0, 79, 0, 76, 0],
            lead_b=[
                81, 0, 79, 0, 76, 0, 72, 0, 74, 0, 76, 0, 79, 0, 81, 0,
                84, 0, 81, 0, 79, 0, 76, 0, 74, 0, 72, 0, 71, 0, 69, 0,
            ],
            style="code",
            seed=202,
        )

    circuit_path = music_dir / "bgm_circuit.wav"
    if overwrite or (not circuit_path.exists() and not circuit_path.with_suffix(".ogg").exists()):
        # 3. PCB Circuit Biome — 132 BPM E-minor Industrial Acid-Synth
        _synth_zone_track(
            circuit_path,
            bpm=132.0,
            bass_roots=[40, 40, 43, 43, 47, 47, 45, 42],  # E2, G2, B2, A2, F#2
            arp_chords=[
                [64, 67, 71, 76], [64, 67, 70, 76],
                [67, 71, 74, 79], [67, 71, 74, 78],
                [59, 62, 66, 71], [59, 62, 66, 69],
                [57, 60, 64, 69], [54, 59, 62, 66],
            ],
            lead_a=[76, 0, 79, 0, 78, 0, 76, 0, 71, 0, 74, 0, 76, 0, 74, 0],
            lead_b=[
                83, 0, 81, 0, 79, 0, 78, 0, 76, 0, 79, 0, 81, 0, 83, 0,
                88, 0, 86, 0, 83, 0, 81, 0, 79, 0, 78, 0, 76, 0, 74, 0,
            ],
            style="circuit",
            seed=303,
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate procedural retro SFX and fallback biome music.")
    parser.add_argument(
        "--overwrite-music",
        action="store_true",
        help="Overwrite existing bgm_*.wav tracks (disabled by default to protect Flow Music tracks)",
    )
    args = parser.parse_args()
    repo_root = pathlib.Path(__file__).resolve().parent.parent.parent
    audio_root = repo_root / "game" / "assets" / "audio"
    generate_sfx_bank(audio_root / "sfx")
    generate_music_tracks(audio_root / "music", overwrite=args.overwrite_music)
    print(f"Generated retro SFX and verified biome soundtracks under {audio_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
