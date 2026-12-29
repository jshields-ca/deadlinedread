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


def _bandpass(signal: np.ndarray, low_alpha: float, high_alpha: float) -> np.ndarray:
    """Simple 1-pole high-pass followed by 1-pole low-pass for crisp steam, clicks, and whooshes."""
    hp = signal - _lowpass(signal, low_alpha)
    return _lowpass(hp, high_alpha)


def _fm_tone(
    duration: float,
    carrier_f0: float,
    carrier_f1: float,
    mod_ratio: float = 2.0,
    mod_index: float = 2.2,
    mod_decay: float = 14.0,
) -> np.ndarray:
    """2-operator FM synthesizer for crystalline bells, arcade magic snaps, and 90s synth chimes."""
    t = _time(duration)
    c_freqs = np.linspace(carrier_f0, carrier_f1, t.size)
    c_phase = 2.0 * np.pi * np.cumsum(c_freqs) / SAMPLE_RATE
    m_phase = 2.0 * np.pi * np.cumsum(c_freqs * mod_ratio) / SAMPLE_RATE
    idx_env = mod_index * np.exp(-t * mod_decay)
    return np.sin(c_phase + idx_env * np.sin(m_phase))


def _soft_clip(signal: np.ndarray, drive: float = 1.4) -> np.ndarray:
    return np.tanh(signal * drive) / np.tanh(drive)


def _normalize_peak(signal: np.ndarray, target_peak: float = 0.80) -> np.ndarray:
    """Normalize peak safely and apply a 2ms edge fade-in/out to guarantee zero click artifacts."""
    sig = np.nan_to_num(signal.astype(np.float64), nan=0.0, posinf=0.0, neginf=0.0)
    peak = float(np.max(np.abs(sig))) if sig.size > 0 else 0.0
    if peak > 1e-6:
        sig = sig * (target_peak / peak)
    fade_n = min(sig.size // 4, max(1, int(SAMPLE_RATE * 0.002)))
    if fade_n > 1:
        sig[:fade_n] *= np.linspace(0.0, 1.0, fade_n)
        sig[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)
    return sig


def _mix_at(buf: np.ndarray, start_sec: float, chunk: np.ndarray, gain: float = 1.0) -> None:
    idx = int(round(start_sec * SAMPLE_RATE))
    if idx >= buf.size:
        return
    end = min(buf.size, idx + chunk.size)
    buf[idx:end] += chunk[: end - idx] * gain


def generate_sfx_bank(sfx_dir: pathlib.Path) -> None:
    # 1. Stack Tracer fire (layered FM crystal snap + resonant magic zap + sub click)
    t = _time(0.11)
    tr_fm = _fm_tone(0.11, 1480.0, 680.0, mod_ratio=2.5, mod_index=2.6, mod_decay=32.0) * np.exp(-t * 32.0)
    tr_body = _sweep_wave(0.11, 820.0, 290.0, "triangle") * np.exp(-t * 24.0)
    tr_sub = _sweep_wave(0.11, 160.0, 75.0, "sine") * np.exp(-t * 42.0)
    write_wav(sfx_dir / "sfx_tracer_fire.wav", _normalize_peak(tr_fm * 0.55 + tr_body * 0.42 + tr_sub * 0.25, 0.62))

    # 1b. Root Cause Laser (evolved Stack Tracer rail-spear FM laser + sub pulse + shimmer)
    t = _time(0.16)
    ev_fm = _fm_tone(0.16, 1900.0, 420.0, mod_ratio=2.0, mod_index=3.4, mod_decay=20.0) * np.exp(-t * 17.0)
    ev_sub = _lowpass(_sweep_wave(0.16, 440.0, 110.0, "saw"), 0.35) * np.exp(-t * 15.0)
    ev_shim = _fm_tone(0.16, 2640.0, 1760.0, mod_ratio=3.0, mod_index=1.4, mod_decay=24.0) * np.exp(-t * 20.0)
    write_wav(
        sfx_dir / "sfx_tracer_evo_fire.wav",
        _normalize_peak(_soft_clip(ev_fm * 0.52 + ev_sub * 0.48 + ev_shim * 0.26, 1.35), 0.74),
    )

    # 2. Code Spray fire (3-tap staggered mechanical scatter bursts + punchy low-mid thump)
    dur = 0.15
    t = _time(dur)
    cs_buf = np.zeros_like(t)
    for tap_i, offset_s in enumerate((0.0, 0.018, 0.034)):
        tap_t = _time(0.055)
        tap_n = _bandpass(_noise(0.055, seed=7 + tap_i * 11), 0.08, 0.42) * np.exp(-tap_t * 58.0)
        tap_clk = _sweep_wave(0.055, 1180.0 - tap_i * 160.0, 320.0, "square") * np.exp(-tap_t * 72.0)
        _mix_at(cs_buf, offset_s, tap_n * 0.72 + tap_clk * 0.32, gain=1.0 - tap_i * 0.14)
    cs_thump = (
        _sweep_wave(dur, 210.0, 62.0, "sine") * 0.65 + _lowpass(_sweep_wave(dur, 240.0, 70.0, "saw"), 0.26) * 0.35
    ) * np.exp(-t * 22.0)
    write_wav(sfx_dir / "sfx_codespray_fire.wav", _normalize_peak(_soft_clip(cs_buf * 0.85 + cs_thump * 0.65, 1.45), 0.76))

    # 3. Automated Linter pulse (sub-bass drop + resonant FM synthwave sonar bloom)
    t = _time(0.30)
    p_sub = _sweep_wave(0.30, 135.0, 48.0, "sine") * np.exp(-t * 10.0)
    p_fm = _fm_tone(0.30, 260.0, 780.0, mod_ratio=2.0, mod_index=2.4, mod_decay=8.5)
    p_ring = _fm_tone(0.30, 520.0, 1040.0, mod_ratio=1.5, mod_index=1.2, mod_decay=12.0)
    p_env = _adsr(t.size, 0.04, 0.28, 0.42, 0.50)
    write_wav(
        sfx_dir / "sfx_pulse_fire.wav",
        _normalize_peak(_soft_clip(p_sub * 0.58 + (p_fm * 0.48 + p_ring * 0.28) * p_env, 1.3), 0.76),
    )

    # 4. CSS Flexbox Shield hit (glassy crystalline FM bell shimmer)
    t = _time(0.12)
    sh_a = _fm_tone(0.12, 1046.5, 1068.0, mod_ratio=3.0, mod_index=1.8, mod_decay=28.0)
    sh_b = _fm_tone(0.12, 1568.0, 1590.0, mod_ratio=2.0, mod_index=1.1, mod_decay=34.0)
    write_wav(sfx_dir / "sfx_shield_hit.wav", _normalize_peak((sh_a * 0.62 + sh_b * 0.38) * np.exp(-t * 28.0), 0.56))

    # 5. Enemy hit thud
    t = _time(0.06)
    hit = _sweep_wave(0.06, 260.0, 110.0, "triangle") * 0.5 + _lowpass(_noise(0.06, seed=11), 0.25) * 0.35
    write_wav(sfx_dir / "sfx_enemy_hit.wav", _normalize_peak(hit * np.exp(-t * 42.0), 0.52))

    # 6. Enemy death pop
    t = _time(0.12)
    pop = _sweep_wave(0.12, 520.0, 140.0, "square") * 0.45 + _lowpass(_noise(0.12, seed=19), 0.22) * 0.45
    write_wav(sfx_dir / "sfx_enemy_death.wav", _normalize_peak(pop * np.exp(-t * 24.0), 0.58))

    # 7. Scope Creep Blob split (squishy wobble)
    t = _time(0.18)
    wobble = np.sin(2.0 * np.pi * (320.0 + 140.0 * np.sin(2.0 * np.pi * 22.0 * t)) * t)
    write_wav(sfx_dir / "sfx_scope_split.wav", _normalize_peak(wobble * np.exp(-t * 14.0), 0.58))

    # 8. Buffer Overflow glitch burst
    t = _time(0.20)
    glitch = _sweep_wave(0.20, 720.0, 180.0, "saw") * np.sign(np.sin(2.0 * np.pi * 35.0 * t))
    glitch = glitch * 0.45 + _noise(0.20, seed=29) * 0.30
    write_wav(sfx_dir / "sfx_overflow_burst.wav", _normalize_peak(glitch * np.exp(-t * 13.0), 0.58))

    # 9. Tank shockwave boom
    t = _time(0.42)
    boom = _sweep_wave(0.42, 135.0, 32.0, "sine") * 0.7 + _lowpass(_noise(0.42, seed=31), 0.14) * 0.6
    write_wav(sfx_dir / "sfx_tank_boom.wav", _normalize_peak(boom * np.exp(-t * 6.5), 0.78))

    # 10. XP gem pickup chime (tactile warm crystalline FM bell-marimba pluck)
    t = _time(0.10)
    xp_fm = _fm_tone(0.10, 784.0, 1175.0, mod_ratio=2.0, mod_index=1.6, mod_decay=36.0)
    xp_over = np.sin(2.0 * np.pi * 1568.0 * t) * np.exp(-t * 48.0)
    xp_env = _adsr(t.size, 0.04, 0.25, 0.32, 0.55)
    write_wav(sfx_dir / "sfx_xp_pickup.wav", _normalize_peak((xp_fm * 0.72 + xp_over * 0.28) * xp_env, 0.55))

    # 11. Level-Up fanfare (ascending C-minor/major neon synth arpeggio)
    notes = [523.25, 659.25, 783.99, 1046.50]
    parts = []
    for idx, freq in enumerate(notes):
        dur_n = 0.11 if idx < 3 else 0.26
        tn = _time(dur_n)
        tone = np.sin(2.0 * np.pi * freq * tn) * 0.6 + np.sign(np.sin(2.0 * np.pi * freq * tn)) * 0.18
        parts.append(tone * _adsr(tn.size, 0.06, 0.2, 0.65, 0.35))
    write_wav(sfx_dir / "sfx_level_up.wav", _normalize_peak(np.concatenate(parts), 0.72))

    # 12. Player hit crunch
    t = _time(0.18)
    hurt = _sweep_wave(0.18, 190.0, 68.0, "saw") * 0.6 + _lowpass(_noise(0.18, seed=99), 0.28) * 0.45
    write_wav(sfx_dir / "sfx_player_hit.wav", _normalize_peak(hurt * np.exp(-t * 14.0), 0.72))

    # 13. Game Over descending flatline
    go_notes = [392.0, 349.23, 311.13, 261.63, 196.0]
    go_parts = []
    for idx, freq in enumerate(go_notes):
        dur_n = 0.16 if idx < 4 else 0.48
        tn = _time(dur_n)
        tone = _sweep_wave(dur_n, freq, freq * (0.96 if idx == 4 else 1.0), "saw")
        go_parts.append(_lowpass(tone, 0.22) * _adsr(tn.size, 0.05, 0.25, 0.55, 0.40))
    write_wav(sfx_dir / "sfx_game_over.wav", _normalize_peak(np.concatenate(go_parts), 0.70))

    # 14. UI click
    t = _time(0.045)
    click = _sweep_wave(0.045, 740.0, 1120.0, "triangle") * np.exp(-t * 55.0)
    write_wav(sfx_dir / "sfx_ui_click.wav", _normalize_peak(click, 0.52))

    # 15. Data Crate break
    t = _time(0.16)
    crate = _lowpass(_noise(0.16, seed=55), 0.35) * 0.55 + _sweep_wave(0.16, 420.0, 120.0, "square") * 0.35
    write_wav(sfx_dir / "sfx_crate_break.wav", _normalize_peak(crate * np.exp(-t * 18.0), 0.68))

    # 16. Powerup pickup fallback chime (richer 3-note FM chime)
    p_notes = [587.33, 880.0, 1174.66]
    p_parts = []
    for idx, freq in enumerate(p_notes):
        dur_n = 0.08 if idx < 2 else 0.18
        tn = _time(dur_n)
        tone = _fm_tone(dur_n, freq, freq * 1.02, mod_ratio=2.0, mod_index=1.8, mod_decay=18.0)
        p_parts.append(tone * _adsr(tn.size, 0.05, 0.2, 0.6, 0.35))
    write_wav(sfx_dir / "sfx_powerup_pickup.wav", _normalize_peak(np.concatenate(p_parts), 0.72))

    # 16a. Quick Save pickup (3.5" floppy drive latch double ka-chunk + warm rising 2-note FM save chime)
    qs_buf = np.zeros(int(SAMPLE_RATE * 0.34), dtype=np.float64)
    for cl_i, cl_off in enumerate((0.0, 0.055)):
        tc = _time(0.042)
        mech = (
            _bandpass(_noise(0.042, seed=101 + cl_i * 7), 0.05, 0.36) * 0.65
            + _sweep_wave(0.042, 290.0 + cl_i * 90.0, 95.0, "square") * 0.45
        ) * np.exp(-tc * 68.0)
        _mix_at(qs_buf, cl_off, mech, gain=0.95 if cl_i == 0 else 1.05)
    for ch_i, (ch_off, freq) in enumerate(((0.105, 523.25), (0.185, 783.99))):
        cdur = 0.11 if ch_i == 0 else 0.155
        tc = _time(cdur)
        chime = _fm_tone(cdur, freq, freq * 1.005, mod_ratio=2.0, mod_index=1.9, mod_decay=16.0)
        _mix_at(qs_buf, ch_off, chime * _adsr(tc.size, 0.04, 0.22, 0.55, 0.45), gain=0.88)
    write_wav(sfx_dir / "sfx_pickup_quick_save.wav", _normalize_peak(_soft_clip(qs_buf, 1.25), 0.76))

    # 16b. Green Tea pickup (gentle porcelain clink + soft bandpass steam shimmer + soothing warm maj7 swell)
    gt_buf = np.zeros(int(SAMPLE_RATE * 0.42), dtype=np.float64)
    tcl = _time(0.065)
    clink = _fm_tone(0.065, 2400.0, 2360.0, mod_ratio=2.76, mod_index=1.6, mod_decay=42.0) * np.exp(-tcl * 52.0)
    _mix_at(gt_buf, 0.0, clink, gain=0.68)
    tst = _time(0.24)
    steam = _bandpass(_noise(0.24, seed=121), 0.18, 0.58) * _adsr(tst.size, 0.18, 0.25, 0.45, 0.48)
    _mix_at(gt_buf, 0.03, steam, gain=0.40)
    tch = _time(0.36)
    chord = np.zeros_like(tch)
    for freq in (440.0, 554.37, 659.25, 830.61):
        chord += _fm_tone(0.36, freq, freq, mod_ratio=1.0, mod_index=0.65, mod_decay=9.0) * 0.28
    _mix_at(gt_buf, 0.055, chord * _adsr(tch.size, 0.14, 0.22, 0.58, 0.48), gain=0.95)
    write_wav(sfx_dir / "sfx_pickup_green_tea.wav", _normalize_peak(gt_buf, 0.70))

    # 16c. Espresso Shot pickup (crisp steam hiss + high-voltage turbo synth sweep + double electric sparks)
    es_buf = np.zeros(int(SAMPLE_RATE * 0.38), dtype=np.float64)
    thiss = _time(0.095)
    hiss = _bandpass(_noise(0.095, seed=131), 0.14, 0.65) * _adsr(thiss.size, 0.10, 0.20, 0.60, 0.40)
    _mix_at(es_buf, 0.0, hiss, gain=0.72)
    tsw = _time(0.29)
    turbo = (
        _fm_tone(0.29, 330.0, 1320.0, mod_ratio=2.0, mod_index=2.8, mod_decay=10.0) * 0.62
        + _lowpass(_sweep_wave(0.29, 330.0, 1320.0, "saw"), 0.42) * 0.38
    ) * _adsr(tsw.size, 0.06, 0.20, 0.58, 0.36)
    _mix_at(es_buf, 0.075, turbo, gain=0.92)
    for sp_off, f_sp in ((0.22, 1760.0), (0.29, 2349.3)):
        tsp = _time(0.065)
        spark = _fm_tone(0.065, f_sp, f_sp * 1.18, mod_ratio=3.0, mod_index=2.0, mod_decay=30.0) * np.exp(-tsp * 40.0)
        _mix_at(es_buf, sp_off, spark, gain=0.58)
    write_wav(sfx_dir / "sfx_pickup_espresso.wav", _normalize_peak(_soft_clip(es_buf, 1.35), 0.78))

    # 16d. Data Pull Magnet pickup (resonant electromagnetic hum + ascending sparkling vacuum arpeggio)
    mg_buf = np.zeros(int(SAMPLE_RATE * 0.40), dtype=np.float64)
    thm = _time(0.36)
    vib = 1.0 + 0.04 * np.sin(2.0 * np.pi * 24.0 * thm)
    hum_freqs = np.linspace(110.0, 220.0, thm.size) * vib
    hum_ph = 2.0 * np.pi * np.cumsum(hum_freqs) / SAMPLE_RATE
    hum = (np.sin(hum_ph) * 0.65 + _lowpass(2.0 * ((hum_ph / (2.0 * np.pi)) % 1.0) - 1.0, 0.25) * 0.35)
    _mix_at(mg_buf, 0.0, hum * _adsr(thm.size, 0.10, 0.20, 0.60, 0.40), gain=0.62)
    arp_notes = (523.25, 659.25, 783.99, 1046.50, 1567.98)
    for a_i, freq in enumerate(arp_notes):
        adur = 0.095 if a_i < 4 else 0.14
        ta = _time(adur)
        tone = _fm_tone(adur, freq, freq * 1.04, mod_ratio=2.5, mod_index=2.1, mod_decay=22.0)
        _mix_at(mg_buf, 0.02 + a_i * 0.055, tone * _adsr(ta.size, 0.05, 0.22, 0.45, 0.50), gain=0.68)
    write_wav(sfx_dir / "sfx_pickup_magnet.wav", _normalize_peak(_soft_clip(mg_buf, 1.25), 0.76))

    # 16e. Under Construction pickup (metallic barrier clang + punchy 2-tone hazard-shield lock-in)
    cn_buf = np.zeros(int(SAMPLE_RATE * 0.34), dtype=np.float64)
    tclg = _time(0.14)
    clang = (
        _fm_tone(0.14, 310.0, 285.0, mod_ratio=1.414, mod_index=4.2, mod_decay=22.0) * 0.68
        + _sweep_wave(0.14, 165.0, 64.0, "sine") * 0.48
        + _bandpass(_noise(0.14, seed=151), 0.08, 0.40) * 0.30
    ) * np.exp(-tclg * 22.0)
    _mix_at(cn_buf, 0.0, clang, gain=0.95)
    for l_i, (l_off, freq) in enumerate(((0.095, 440.0), (0.185, 587.33))):
        ldur = 0.10 if l_i == 0 else 0.155
        tl = _time(ldur)
        lock = (
            _fm_tone(ldur, freq, freq, mod_ratio=2.0, mod_index=2.2, mod_decay=16.0) * 0.65
            + _lowpass(_sweep_wave(ldur, freq, freq, "square"), 0.35) * 0.35
        )
        _mix_at(cn_buf, l_off, lock * _adsr(tl.size, 0.04, 0.20, 0.58, 0.42), gain=0.82)
    write_wav(sfx_dir / "sfx_pickup_construction.wav", _normalize_peak(_soft_clip(cn_buf, 1.35), 0.78))

    # 16f. <MARQUEE> pickup (classic 90s web-arcade fanfare cascade + sweeping bandpass banner whoosh)
    mq_buf = np.zeros(int(SAMPLE_RATE * 0.44), dtype=np.float64)
    twh = _time(0.42)
    whoosh_a = _bandpass(_noise(0.42, seed=161), 0.04, 0.28)
    whoosh_b = _bandpass(_noise(0.42, seed=167), 0.14, 0.56)
    pan_curve = np.sin(np.pi * np.linspace(0.0, 1.0, twh.size))
    _mix_at(mq_buf, 0.0, (whoosh_a * (1.0 - pan_curve) + whoosh_b * pan_curve) * pan_curve, gain=0.58)
    for m_i, freq in enumerate((659.25, 783.99, 987.77, 1318.51)):
        mdur = 0.09 if m_i < 3 else 0.19
        tm = _time(mdur)
        tone = (
            _fm_tone(mdur, freq, freq * 1.01, mod_ratio=2.0, mod_index=2.0, mod_decay=16.0) * 0.72
            + _lowpass(_sweep_wave(mdur, freq, freq, "square"), 0.40) * 0.28
        )
        _mix_at(mq_buf, 0.02 + m_i * 0.068, tone * _adsr(tm.size, 0.04, 0.20, 0.60, 0.40), gain=0.82)
    write_wav(sfx_dir / "sfx_pickup_marquee.wav", _normalize_peak(_soft_clip(mq_buf, 1.25), 0.76))

    # 17. rm -rf Purge screen-clear (crisp mechanical Enter-key snap -> 15ms gap -> seismic sub drop + digital shatter)
    pg_buf = np.zeros(int(SAMPLE_RATE * 0.62), dtype=np.float64)
    tk = _time(0.045)
    enter_key = (
        _bandpass(_noise(0.045, seed=71), 0.08, 0.48) * 0.65
        + _sweep_wave(0.045, 920.0, 220.0, "square") * 0.42
    ) * np.exp(-tk * 65.0)
    _mix_at(pg_buf, 0.0, enter_key, gain=0.85)
    tboom = _time(0.56)
    purge = (
        _sweep_wave(0.56, 190.0, 28.0, "sine") * 0.74
        + _lowpass(_sweep_wave(0.56, 260.0, 38.0, "saw"), 0.28) * 0.45
        + _lowpass(_noise(0.56, seed=77), 0.20) * 0.56
        + _bandpass(_noise(0.56, seed=79), 0.16, 0.60) * np.exp(-tboom * 14.0) * 0.42
    ) * np.exp(-tboom * 5.0)
    _mix_at(pg_buf, 0.060, _soft_clip(purge, 1.6), gain=1.0)
    write_wav(sfx_dir / "sfx_purge_nuke.wav", _normalize_peak(pg_buf, 0.84))

    # 18. Wave alert chime (2-tone terminal warning)
    w_parts = []
    for freq in (659.25, 880.0):
        tn = _time(0.13)
        tone = np.sin(2.0 * np.pi * freq * tn) * 0.6 + np.sign(np.sin(2.0 * np.pi * freq * tn)) * 0.2
        w_parts.append(tone * _adsr(tn.size, 0.05, 0.2, 0.6, 0.35))
    write_wav(sfx_dir / "sfx_wave_alert.wav", _normalize_peak(np.concatenate(w_parts), 0.68))

    # 19. Git Revert boomerang (bandpass blade Doppler whoosh + dual opposing FM rewind zip)
    t = _time(0.22)
    b_whoosh = _bandpass(_noise(0.22, seed=47), 0.06, 0.36) * np.sin(np.pi * np.linspace(0.0, 1.0, t.size))
    half = t.size // 2
    f_curve = np.concatenate([np.linspace(340.0, 960.0, half), np.linspace(960.0, 410.0, t.size - half)])
    b_ph = 2.0 * np.pi * np.cumsum(f_curve) / SAMPLE_RATE
    b_mod = 2.0 * np.pi * np.cumsum(f_curve * 2.0) / SAMPLE_RATE
    b_fm = np.sin(b_ph + 1.8 * np.exp(-t * 9.0) * np.sin(b_mod))
    b_env = _adsr(t.size, 0.08, 0.22, 0.55, 0.42)
    write_wav(sfx_dir / "sfx_boomerang.wav", _normalize_peak((b_fm * 0.68 + b_whoosh * 0.46) * b_env, 0.70))

    # 20. Firewall ignition (warm low flame puff + 3 crisp bandpass ember crackle pops)
    fw_buf = np.zeros(int(SAMPLE_RATE * 0.18), dtype=np.float64)
    tfw = _time(0.18)
    puff = (
        _lowpass(_sweep_wave(0.18, 160.0, 72.0, "saw"), 0.22) * 0.55
        + _lowpass(_noise(0.18, seed=53), 0.20) * 0.50
    ) * np.exp(-tfw * 14.0)
    _mix_at(fw_buf, 0.0, puff, gain=0.88)
    for cr_i, cr_off in enumerate((0.015, 0.062, 0.110)):
        tcr = _time(0.032)
        pop_c = _bandpass(_noise(0.032, seed=181 + cr_i * 13), 0.16, 0.62) * np.exp(-tcr * 82.0)
        _mix_at(fw_buf, cr_off, pop_c, gain=0.72 - cr_i * 0.12)
    write_wav(sfx_dir / "sfx_firewall.wav", _normalize_peak(_soft_clip(fw_buf, 1.3), 0.66))

    # 20b. Garbage Collector Drone zap (2-step telemetry lock chirp -> crisp FM plasma zap)
    dr_buf = np.zeros(int(SAMPLE_RATE * 0.13), dtype=np.float64)
    td1 = _time(0.030)
    lock_chirp = _fm_tone(0.030, 1320.0, 1380.0, mod_ratio=2.0, mod_index=1.2, mod_decay=45.0) * np.exp(-td1 * 38.0)
    _mix_at(dr_buf, 0.0, lock_chirp, gain=0.65)
    td2 = _time(0.10)
    zap = (
        _fm_tone(0.10, 1760.0, 540.0, mod_ratio=2.5, mod_index=2.4, mod_decay=28.0) * 0.72
        + _sweep_wave(0.10, 620.0, 210.0, "triangle") * 0.34
    ) * np.exp(-td2 * 28.0)
    _mix_at(dr_buf, 0.026, zap, gain=0.95)
    write_wav(sfx_dir / "sfx_drone_zap.wav", _normalize_peak(dr_buf, 0.60))

    # 20c. Ultimate Weapon Evolution fanfare (rising shimmer -> lush C-major-9 FM power chord + warm sub swell)
    ev_buf = np.zeros(int(SAMPLE_RATE * 0.78), dtype=np.float64)
    t_sw = _time(0.24)
    rise = (
        _fm_tone(0.24, 392.0, 1568.0, mod_ratio=2.0, mod_index=2.6, mod_decay=6.0) * 0.55
        + _bandpass(_noise(0.24, seed=211), 0.14, 0.62) * np.linspace(0.1, 1.0, t_sw.size) * 0.35
    ) * _adsr(t_sw.size, 0.12, 0.15, 0.70, 0.25)
    _mix_at(ev_buf, 0.0, rise, gain=0.72)
    t_ch = _time(0.60)
    sub_sw = _sweep_wave(0.60, 130.81, 130.81, "sine") * _adsr(t_ch.size, 0.06, 0.20, 0.62, 0.45)
    _mix_at(ev_buf, 0.16, sub_sw, gain=0.58)
    chord_freqs = (523.25, 659.25, 783.99, 987.77, 1174.66)  # C5-E5-G5-B5-D6 (Cmaj9)
    for c_i, freq in enumerate(chord_freqs):
        cdur = 0.56 - c_i * 0.025
        tc = _time(cdur)
        voice = (
            _fm_tone(cdur, freq, freq * 1.003, mod_ratio=2.0, mod_index=2.2, mod_decay=7.5) * 0.68
            + np.sin(2.0 * np.pi * freq * 0.5 * tc) * 0.22
        ) * _adsr(tc.size, 0.04, 0.22, 0.58, 0.48)
        _mix_at(ev_buf, 0.16 + c_i * 0.032, voice, gain=0.42)
    write_wav(sfx_dir / "sfx_weapon_evolve.wav", _normalize_peak(_soft_clip(ev_buf, 1.28), 0.84))

    # 21. Boss incoming siren (3 ominous warning pulses)
    s_parts = []
    for _ in range(3):
        tn = _time(0.24)
        siren = _sweep_wave(0.24, 190.0, 360.0, "saw") * 0.45 + _sweep_wave(0.24, 95.0, 180.0, "square") * 0.25
        s_parts.append(_lowpass(siren, 0.35) * _adsr(tn.size, 0.08, 0.2, 0.65, 0.25))
    write_wav(sfx_dir / "sfx_boss_siren.wav", _normalize_peak(np.concatenate(s_parts), 0.76))

    # 22. Boss AoE slam impact
    t = _time(0.46)
    slam = (
        _sweep_wave(0.46, 150.0, 32.0, "sine") * 0.72
        + _sweep_wave(0.46, 240.0, 48.0, "saw") * 0.32
        + _lowpass(_noise(0.46, seed=88), 0.22) * 0.52
    )
    write_wav(sfx_dir / "sfx_boss_slam.wav", _normalize_peak(_soft_clip(slam, 1.45) * np.exp(-t * 6.0), 0.82))

    # 23. Boss Upgrade Chest fanfare
    c_notes = [523.25, 659.25, 783.99, 1046.50, 1318.51]
    c_parts = []
    for idx, freq in enumerate(c_notes):
        dur_n = 0.08 if idx < 4 else 0.28
        tn = _time(dur_n)
        tone = _fm_tone(dur_n, freq, freq * 1.015, mod_ratio=2.0, mod_index=1.8, mod_decay=14.0)
        c_parts.append(tone * _adsr(tn.size, 0.04, 0.2, 0.65, 0.35))
    write_wav(sfx_dir / "sfx_chest_open.wav", _normalize_peak(np.concatenate(c_parts), 0.76))

    # 24. Final Boss Defeated Victory Fanfare
    v_notes = [523.25, 659.25, 783.99, 1046.50, 987.77, 1046.50]
    v_parts = []
    for idx, freq in enumerate(v_notes):
        dur_n = 0.11 if idx < 5 else 0.42
        tn = _time(dur_n)
        tone = (
            np.sin(2.0 * np.pi * freq * tn) * 0.55
            + np.sin(2.0 * np.pi * freq * 0.5 * tn) * 0.25
            + np.sign(np.sin(2.0 * np.pi * freq * tn)) * 0.14
        )
        v_parts.append(_lowpass(tone, 0.5) * _adsr(tn.size, 0.04, 0.2, 0.7, 0.35))
    write_wav(sfx_dir / "sfx_victory.wav", _normalize_peak(np.concatenate(v_parts), 0.78))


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
