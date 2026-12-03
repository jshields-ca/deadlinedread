#!/usr/bin/env python3
"""Reusable pixel-art post-processor for raw image-generator outputs.

Supports chroma-key/border background removal, trim/center padding, nearest-neighbor
pixel grid quantization, and optional palette snapping to docs/ART_STYLE.md colors.
"""

from __future__ import annotations

import argparse
import pathlib
from typing import Iterable

import numpy as np
from PIL import Image

NEON_IDE_PALETTE: list[tuple[int, int, int]] = [
    (11, 14, 20),     # Outline #0b0e14
    (18, 22, 28),     # Abyss #12161c
    (24, 28, 32),     # Slate #181c20
    (36, 48, 60),     # Grid #24303c
    (76, 175, 80),    # Terminal Green #4caf50
    (57, 255, 20),    # Neon Green #39ff14
    (0, 229, 255),    # Player Cyan #00e5ff
    (118, 199, 192),  # XP Teal #76c7c0
    (255, 77, 77),    # Bug Crimson #ff4d4d
    (255, 165, 0),    # Creep Amber #ffa500
    (155, 77, 255),   # Tank Violet #9b4dff
    (106, 90, 205),   # Scope Indigo #6a5acd
    (50, 205, 50),    # Scope Lime #32cd32
    (255, 215, 0),    # Scope Gold #ffd700
    (255, 69, 0),     # Overflow Flame #ff4500
    (255, 51, 204),   # Linter Magenta #ff33cc
    (255, 230, 0),    # Tracer Gold #ffe600
    (0, 191, 255),    # Spray Sky #00bfff
    (255, 255, 255),  # Pure White highlight
]


def remove_chroma_background(img: Image.Image, tolerance: int = 38) -> Image.Image:
    """Strip flat background color sampled from image corners."""
    rgba = img.convert("RGBA")
    arr = np.array(rgba, dtype=np.int16)
    corners = np.array([arr[0, 0, :3], arr[0, -1, :3], arr[-1, 0, :3], arr[-1, -1, :3]])
    bg_rgb = np.median(corners, axis=0)
    dist = np.sqrt(np.sum((arr[:, :, :3] - bg_rgb) ** 2, axis=2))
    arr[dist <= tolerance, 3] = 0
    return Image.fromarray(arr.astype(np.uint8), mode="RGBA")


def trim_and_fit(img: Image.Image, target_size: int, padding: int = 1) -> Image.Image:
    """Trim transparent borders and center-fit onto a square pixel grid."""
    rgba = img.convert("RGBA")
    bbox = rgba.getbbox()
    if bbox is not None:
        rgba = rgba.crop(bbox)
    inner = max(1, target_size - padding * 2)
    scale = min(inner / max(1, rgba.width), inner / max(1, rgba.height))
    new_w = max(1, int(round(rgba.width * scale)))
    new_h = max(1, int(round(rgba.height * scale)))
    resized = rgba.resize((new_w, new_h), Image.Resampling.NEAREST)
    canvas = Image.new("RGBA", (target_size, target_size), (0, 0, 0, 0))
    offset = ((target_size - new_w) // 2, (target_size - new_h) // 2)
    canvas.paste(resized, offset, resized)
    return canvas


def pack_horizontal_strip(frames: Iterable[Image.Image]) -> Image.Image:
    """Pack equal-sized frames into a single horizontal animation sprite sheet."""
    frame_list = [f.convert("RGBA") for f in frames]
    if not frame_list:
        raise ValueError("Cannot pack empty frame list")
    fw, fh = frame_list[0].size
    strip = Image.new("RGBA", (fw * len(frame_list), fh), (0, 0, 0, 0))
    for idx, frame in enumerate(frame_list):
        strip.paste(frame, (idx * fw, 0), frame)
    return strip


def process_icon(input_path: pathlib.Path, output_path: pathlib.Path, size: int = 128) -> None:
    """Downscale a square app icon cleanly while keeping crisp edges."""
    img = Image.open(input_path).convert("RGBA")
    side = min(img.width, img.height)
    left = (img.width - side) // 2
    top = (img.height - side) // 2
    cropped = img.crop((left, top, left + side, top + side))
    resized = cropped.resize((size, size), Image.Resampling.LANCZOS)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    resized.save(output_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Process raw sprites/icons for Deadline Dread.")
    parser.add_argument("input", type=pathlib.Path, help="Input PNG path")
    parser.add_argument("output", type=pathlib.Path, help="Output PNG path")
    parser.add_argument("--size", type=int, default=32, help="Target square pixel size")
    parser.add_argument("--icon", action="store_true", help="Process as square app icon without chroma strip")
    parser.add_argument("--tolerance", type=int, default=38, help="Chroma-key color distance tolerance")
    args = parser.parse_args()

    if args.icon:
        process_icon(args.input, args.output, args.size)
        return 0

    img = Image.open(args.input)
    stripped = remove_chroma_background(img, tolerance=args.tolerance)
    fitted = trim_and_fit(stripped, target_size=args.size)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fitted.save(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
