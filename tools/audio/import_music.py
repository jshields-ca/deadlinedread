#!/usr/bin/env python3
"""Import Flow Music / DAW WAV exports into seamless game-ready Godot music loops.

Supports 16-bit PCM, 24-bit PCM, 32-bit PCM, and 32-bit IEEE Float WAV files.
Trims leading/trailing silence, applies equal-power loop crossfading, normalizes to
-1.5 dBFS, and writes bgm_<zone>.ogg (if ffmpeg is installed) or seamless 16-bit WAV
with Godot native loop .wav.import metadata.

Usage:
  python tools/audio/import_music.py
  python tools/audio/import_music.py --input path/to/track.wav --zone blueprint
"""

from __future__ import annotations

import argparse
import pathlib
import shutil
import struct
import subprocess
import sys
import wave

import numpy as np

SUPPORTED_ZONES = ("blueprint", "code", "circuit", "boss", "title")
TARGET_SR = 44100


def read_wav_flexible(path: pathlib.Path) -> tuple[np.ndarray, int]:
    """Read 16/24/32-bit PCM or 32-bit IEEE float WAV into (N, C) float32 [-1, 1]."""
    raw = path.read_bytes()
    if raw[:4] != b"RIFF" or raw[8:12] != b"WAVE":
        raise ValueError(f"Unsupported WAV container: {path}")

    pos = 12
    fmt_tag = 1
    channels = 2
    sample_rate = 44100
    bits_per_sample = 16
    data_bytes = b""

    while pos + 8 <= len(raw):
        chunk_id = raw[pos : pos + 4]
        chunk_size = struct.unpack_from("<I", raw, pos + 4)[0]
        chunk_start = pos + 8
        chunk_end = min(len(raw), chunk_start + chunk_size)
        if chunk_id == b"fmt ":
            fmt_tag, channels, sample_rate, _, _, bits_per_sample = struct.unpack_from(
                "<HHIIHH", raw, chunk_start
            )
            if fmt_tag == 0xFFFE and chunk_size >= 26:
                sub_tag = struct.unpack_from("<H", raw, chunk_start + 24)[0]
                fmt_tag = sub_tag
        elif chunk_id == b"data":
            data_bytes = raw[chunk_start:chunk_end]
        pos = chunk_end + (chunk_size % 2)

    if not data_bytes:
        raise ValueError(f"WAV contains no audio data chunk: {path}")

    if fmt_tag == 3 and bits_per_sample == 32:
        samples = np.frombuffer(data_bytes, dtype="<f4").astype(np.float32)
    elif fmt_tag == 1 and bits_per_sample == 16:
        samples = np.frombuffer(data_bytes, dtype="<i2").astype(np.float32) / 32768.0
    elif fmt_tag == 1 and bits_per_sample == 32:
        samples = np.frombuffer(data_bytes, dtype="<i4").astype(np.float32) / 2147483648.0
    elif fmt_tag == 1 and bits_per_sample == 24:
        b = np.frombuffer(data_bytes, dtype=np.uint8)
        triples = b[: (b.size // 3) * 3].reshape(-1, 3)
        vals = (
            triples[:, 0].astype(np.int32)
            | (triples[:, 1].astype(np.int32) << 8)
            | (triples[:, 2].astype(np.int32) << 16)
        )
        vals = np.where(vals >= 0x800000, vals - 0x1000000, vals)
        samples = vals.astype(np.float32) / 8388608.0
    else:
        raise ValueError(f"Unsupported WAV encoding fmt={fmt_tag}, bits={bits_per_sample} in {path}")

    frame_count = samples.size // max(1, channels)
    audio = samples[: frame_count * channels].reshape(frame_count, channels)
    return audio, sample_rate


def resample_audio(audio: np.ndarray, src_sr: int, dst_sr: int) -> np.ndarray:
    """Linear-interpolated high-quality resample along time axis."""
    if src_sr == dst_sr or audio.shape[0] < 2:
        return audio
    n_src = audio.shape[0]
    n_dst = max(1, int(round(n_src * (dst_sr / float(src_sr)))))
    x_src = np.linspace(0.0, float(n_src - 1), n_src, dtype=np.float64)
    x_dst = np.linspace(0.0, float(n_src - 1), n_dst, dtype=np.float64)
    out = np.empty((n_dst, audio.shape[1]), dtype=np.float32)
    for ch in range(audio.shape[1]):
        out[:, ch] = np.interp(x_dst, x_src, audio[:, ch]).astype(np.float32)
    return out


def process_loop(
    audio: np.ndarray,
    sample_rate: int,
    crossfade_sec: float = 1.2,
    silence_db: float = -45.0,
) -> np.ndarray:
    """Trim silence, equal-power crossfade the seam, and normalize to -1.5 dBFS."""
    thresh = 10.0 ** (silence_db / 20.0)
    env = np.max(np.abs(audio), axis=1)
    active = np.where(env > thresh)[0]
    if active.size > 0:
        pad = min(int(0.02 * sample_rate), int(active[0]))
        start = max(0, int(active[0]) - pad)
        end = min(audio.shape[0], int(active[-1]) + int(0.02 * sample_rate) + 1)
        audio = audio[start:end]

    audio = resample_audio(audio, sample_rate, TARGET_SR)

    fade_n = int(min(crossfade_sec * TARGET_SR, audio.shape[0] * 0.25))
    if fade_n > 64 and audio.shape[0] > fade_n * 2:
        t = np.linspace(0.0, np.pi * 0.5, fade_n, dtype=np.float32)[:, None]
        fade_in = np.sin(t)
        fade_out = np.cos(t)
        head = audio[:fade_n]
        tail = audio[-fade_n:]
        body = audio[fade_n:-fade_n]
        blended = head * fade_in + tail * fade_out
        audio = np.concatenate([blended, body], axis=0)

    peak = float(np.max(np.abs(audio)))
    target_peak = 10.0 ** (-1.5 / 20.0)
    if peak > 1e-6:
        audio = (audio / peak) * target_peak
    return np.clip(audio, -1.0, 1.0)


def write_wav_16bit(path: pathlib.Path, audio: np.ndarray, sample_rate: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.clip(audio * 32767.0, -32768.0, 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(audio.shape[1])
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())


def write_wav_import(wav_path: pathlib.Path, zone: str) -> None:
    import_path = pathlib.Path(str(wav_path) + ".import")
    content = (
        "[remap]\n\n"
        'importer="wav"\n'
        'type="AudioStreamWAV"\n\n'
        "[deps]\n\n"
        f'source_file="res://assets/audio/music/bgm_{zone}.wav"\n\n'
        "[params]\n\n"
        "force/8_bit=false\n"
        "force/mono=false\n"
        "force/max_rate=false\n"
        "force/max_rate_hz=44100\n"
        "edit/trim=false\n"
        "edit/normalize=false\n"
        "edit/loop_mode=1\n"
        "edit/loop_begin=0\n"
        "edit/loop_end=-1\n"
        "compress/mode=0\n"
    )
    if import_path.exists():
        lines = import_path.read_text(encoding="utf-8").splitlines()
        out_lines: list[str] = []
        overrides = {
            "edit/loop_mode=": "edit/loop_mode=1",
            "edit/loop_begin=": "edit/loop_begin=0",
            "edit/loop_end=": "edit/loop_end=-1",
            "compress/mode=": "compress/mode=0",
        }
        for line in lines:
            replaced = False
            for prefix, val in overrides.items():
                if line.startswith(prefix):
                    out_lines.append(val)
                    replaced = True
                    break
            if not replaced:
                out_lines.append(line)
        import_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    else:
        import_path.write_text(content, encoding="utf-8")


def infer_zone(filename: str) -> str | None:
    lower = filename.lower()
    for zone in SUPPORTED_ZONES:
        if zone in lower:
            return zone
    return None


def import_track(src: pathlib.Path, music_dir: pathlib.Path, zone: str, crossfade: float, fmt: str) -> None:
    audio, sr = read_wav_flexible(src)
    looped = process_loop(audio, sr, crossfade_sec=crossfade)
    wav_out = music_dir / f"bgm_{zone}.wav"
    write_wav_16bit(wav_out, looped, TARGET_SR)

    ffmpeg = shutil.which("ffmpeg")
    if fmt in ("auto", "ogg") and ffmpeg:
        ogg_out = music_dir / f"bgm_{zone}.ogg"
        subprocess.run(
            [ffmpeg, "-y", "-i", str(wav_out), "-c:a", "libvorbis", "-q:a", "6", str(ogg_out)],
            check=True,
        )
        print(f"Imported [{zone}] -> {ogg_out} ({looped.shape[0] / TARGET_SR:.1f}s seamless OGG)")
    else:
        write_wav_import(wav_out, zone)
        print(f"Imported [{zone}] -> {wav_out} ({looped.shape[0] / TARGET_SR:.1f}s seamless WAV)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Import Flow Music WAV tracks into Godot music assets.")
    parser.add_argument("--input", type=pathlib.Path, help="Single input WAV file to import")
    parser.add_argument("--zone", choices=SUPPORTED_ZONES, help="Target game zone for --input")
    parser.add_argument("--crossfade", type=float, default=1.2, help="Loop crossfade duration in seconds")
    parser.add_argument("--format", choices=("auto", "wav", "ogg"), default="wav", help="Output format")
    args = parser.parse_args()

    repo_root = pathlib.Path(__file__).resolve().parent.parent.parent
    raw_dir = repo_root / "tools" / "audio" / "raw_music"
    music_dir = repo_root / "game" / "assets" / "audio" / "music"

    if args.input:
        zone = args.zone or infer_zone(args.input.stem)
        if not zone:
            print(f"Could not infer zone from {args.input.name}; pass --zone ({', '.join(SUPPORTED_ZONES)})")
            return 1
        import_track(args.input, music_dir, zone, args.crossfade, args.format)
        return 0

    wavs = sorted(raw_dir.glob("*.wav"))
    if not wavs:
        print(f"No raw WAV files found in {raw_dir}. Drop Flow Music exports named blueprint/code/circuit/boss.wav")
        return 0

    imported = 0
    for wav_file in wavs:
        zone = infer_zone(wav_file.stem)
        if not zone:
            print(f"Skipping {wav_file.name}: filename must contain one of {', '.join(SUPPORTED_ZONES)}")
            continue
        import_track(wav_file, music_dir, zone, args.crossfade, args.format)
        imported += 1

    print(f"Done: imported {imported} Flow Music track(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
