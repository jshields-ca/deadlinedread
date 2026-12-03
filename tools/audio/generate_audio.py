#!/usr/bin/env python3
"""Deterministic procedural retro SFX and looping dark-synthwave soundtrack generator.

Generates 44.1kHz 16-bit PCM WAV files into game/assets/audio/ (All Rights Reserved — see LICENSE-ASSETS).
"""

from __future__ import annotations

import pathlib
import wave

import numpy as np

SAMPLE_RATE: int = 44100


def write_wav(path: pathlib.Path, samples: np.ndarray) -> None:
    """Normalize safely and write mono float32 [-1, 1] array as 16-bit PCM WAV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(samples, -1.0, 1.0)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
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


def _midi_to_hz(midi: int) -> float:
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def generate_music_loop(music_dir: pathlib.Path) -> None:
    """Synthesize a seamless 8-bar 124 BPM dark-synthwave / chiptune gameplay loop."""
    bpm = 124.0
    step_sec = 60.0 / bpm / 4.0  # 16th-note step
    total_steps = 128            # 8 bars * 16 steps
    total_samples = int(round(total_steps * step_sec * SAMPLE_RATE))
    mix = np.zeros(total_samples, dtype=np.float64)

    # Dark A-minor cyber progression: Am - F - C - G (2 bars each, repeating with variation)
    bass_roots = [45, 45, 41, 41, 48, 48, 43, 43]  # A2, F2, C3, G2
    arp_chords = [
        [57, 60, 64, 69],  # Am
        [57, 60, 64, 71],  # Am(add9)
        [53, 57, 60, 65],  # F
        [53, 57, 60, 64],  # Fmaj7
        [60, 64, 67, 72],  # C
        [60, 64, 67, 71],  # Cmaj7
        [55, 59, 62, 67],  # G
        [55, 59, 64, 67],  # G6
    ]
    lead_pattern = [
        76, 0, 72, 0, 71, 0, 69, 0, 72, 0, 76, 0, 79, 0, 76, 0,
        72, 0, 69, 0, 72, 0, 76, 0, 74, 0, 72, 0, 71, 0, 69, 0,
    ]

    rng = np.random.default_rng(2026)

    for step in range(total_steps):
        start = int(round(step * step_sec * SAMPLE_RATE))
        length = int(round(step_sec * SAMPLE_RATE))
        end = min(total_samples, start + length)
        n = end - start
        if n <= 0:
            continue
        t = np.arange(n, dtype=np.float64) / SAMPLE_RATE
        bar = step // 16
        in_bar = step % 16

        # Driving punchy 8th-note dual-detuned synthwave bassline
        if in_bar % 2 == 0:
            note = bass_roots[bar] + (12 if in_bar in (6, 14) else 0)
            hz = _midi_to_hz(note)
            saw_a = 2.0 * ((hz * t) % 1.0) - 1.0
            saw_b = 2.0 * ((hz * 1.006 * t) % 1.0) - 1.0
            sub = np.sin(2.0 * np.pi * hz * t)
            env = np.exp(-t * 9.5)
            mix[start:end] += ((saw_a + saw_b) * 0.11 + sub * 0.24) * env

        # Crisp 16th-note neon chiptune arpeggio
        chord = arp_chords[bar]
        arp_hz = _midi_to_hz(chord[in_bar % len(chord)])
        pulse_wave = np.where(((arp_hz * t) % 1.0) < 0.25, 1.0, -1.0)
        mix[start:end] += pulse_wave * np.exp(-t * 16.0) * 0.085

        # Brighter melodic synth lead on bars 4-7
        if bar >= 4:
            lead_note = lead_pattern[step % len(lead_pattern)]
            if lead_note > 0:
                lhz = _midi_to_hz(lead_note)
                lead = (
                    np.sin(2.0 * np.pi * lhz * t) * 0.55
                    + np.sign(np.sin(2.0 * np.pi * lhz * t)) * 0.26
                    + (2.0 * ((lhz * 0.997 * t) % 1.0) - 1.0) * 0.14
                )
                mix[start:end] += lead * _adsr(n, 0.05, 0.18, 0.60, 0.30) * 0.11

        # Punchier retro drum machine: tight kick, crisp snare + body, off-beat hi-hat
        if in_bar % 4 == 0:
            kick_freq = 165.0 * np.exp(-t * 42.0) + 46.0
            kick = np.sin(2.0 * np.pi * np.cumsum(kick_freq) / SAMPLE_RATE) * np.exp(-t * 16.0)
            mix[start:end] += np.tanh(kick * 1.6) * 0.34
        if in_bar in (4, 12):
            snare_noise = rng.uniform(-1.0, 1.0, n) * np.exp(-t * 24.0)
            snare_body = np.sin(2.0 * np.pi * 190.0 * t) * np.exp(-t * 32.0)
            mix[start:end] += snare_noise * 0.18 + snare_body * 0.12
        elif in_bar % 2 == 1:
            hat = rng.uniform(-1.0, 1.0, n) * np.exp(-t * 68.0)
            mix[start:end] += hat * 0.065

    # Warm master drive & seamless loop fade (2ms edges)
    mix = _lowpass(mix, 0.68)
    mix = np.tanh(mix * 1.25)
    fade = min(88, total_samples // 20)
    mix[:fade] *= np.linspace(0.0, 1.0, fade)
    mix[-fade:] *= np.linspace(1.0, 0.0, fade)
    peak = float(np.max(np.abs(mix)))
    if peak > 0.0:
        mix = (mix / peak) * 0.72

    write_wav(music_dir / "bgm_deadline.wav", mix.astype(np.float32))


def main() -> int:
    repo_root = pathlib.Path(__file__).resolve().parent.parent.parent
    audio_root = repo_root / "game" / "assets" / "audio"
    generate_sfx_bank(audio_root / "sfx")
    generate_music_loop(audio_root / "music")
    print(f"Generated retro SFX and looping music into {audio_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
