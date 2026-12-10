#!/usr/bin/env python3
"""Shared parametric 3D-normal, metallic/AO material mask, and emissive layer helpers.

Produces crisp part-aware OpenGL normal maps (green = +Y = UP, neutral flat 1px outlines
with ZERO outer bubble-bevel), R=metallic/G=AO material masks (_m.png), and self-lit
emissive pixel layers (_e.png) for Art Direction v2 Hi-Bit sprites.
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

from generate_pixel_assets import pack_horizontal_strip, render_pixel_grid  # noqa: E402


class LayerCanvas:
    """Simultaneously paints diffuse, part-aware 3D normal, material mask, and emissive grids."""

    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.grid: list[list[str]] = [["."] * width for _ in range(height)]
        self.egrid: list[list[str]] = [["."] * width for _ in range(height)]
        self.nbuf = np.zeros((height, width, 3), dtype=np.float32)
        self.nbuf[:, :, 2] = 1.0
        self.mbuf = np.zeros((height, width, 3), dtype=np.float32)
        self.mbuf[:, :, 1] = 1.0
        self.mbuf[:, :, 2] = 1.0

    def plot(self, x: int, y: int, ch: str) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.grid[y][x] = ch

    def eplot(self, x: int, y: int, ch: str) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.grid[y][x] = ch
            self.egrid[y][x] = ch

    def set_n(self, x: int, y: int, nx: float, ny: float, nz: float = 0.0) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if nz <= 0.0:
                nz = math.sqrt(max(0.18, 1.0 - min(0.82, nx * nx + ny * ny)))
            ln = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
            self.nbuf[y, x, 0] = nx / ln
            self.nbuf[y, x, 1] = ny / ln
            self.nbuf[y, x, 2] = nz / ln

    def set_m(self, x: int, y: int, metal: float = -1.0, ao: float = -1.0) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if metal >= 0.0:
                self.mbuf[y, x, 0] = metal
            if ao >= 0.0:
                self.mbuf[y, x, 1] = ao

    def fill_box_3d(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        bevel: int = 2,
        metal: float = 0.0,
        ao: float = 1.0,
    ) -> None:
        """Write chamfered 3D box normals (flat front face + angled top/bottom/side bevels)."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = 0.0
                ny = 0.0
                if x < x0 + bevel:
                    nx = -0.68
                elif x > x1 - bevel:
                    nx = 0.68
                if y < y0 + bevel:
                    ny = 0.68
                elif y > y1 - bevel:
                    ny = -0.68
                self.set_n(x, y, nx, ny)
                self.set_m(x, y, metal=metal, ao=ao)

    def fill_cylinder_x(
        self,
        x0: int,
        x1: int,
        y0: int,
        y1: int,
        ny: float = 0.0,
        strength: float = 0.75,
        metal: float = 0.0,
        ao: float = 1.0,
    ) -> None:
        """Write horizontal wrap-around cylinder normals across x0..x1."""
        cx = (x0 + x1) * 0.5
        hw = max(1.0, (x1 - x0) * 0.5)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                u = (x - cx) / hw
                self.set_n(x, y, max(-0.88, min(0.88, u * strength)), ny)
                self.set_m(x, y, metal=metal, ao=ao)

    def fill_sphere_3d(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        strength: float = 0.85,
        metal: float = 0.0,
        ao: float = 1.0,
    ) -> None:
        """Write true 3D dome/ellipsoid normals (OpenGL green = +Y = UP)."""
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                ux = (x - cx) / max(1.0, rx)
                uy = (y - cy) / max(1.0, ry)
                if ux * ux + uy * uy <= 1.08:
                    nx = max(-0.90, min(0.90, ux * strength))
                    ny = max(-0.90, min(0.90, -uy * strength))
                    self.set_n(x, y, nx, ny)
                    self.set_m(x, y, metal=metal, ao=ao)

    def to_images(
        self,
        palette: dict[str, tuple[int, int, int, int]],
        auto_outline: bool = True,
    ) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
        """Render (diffuse, normal_map, material_mask, emissive) RGBA frame tuple."""
        diffuse = render_pixel_grid(["".join(r) for r in self.grid], palette, scale=1, auto_outline=auto_outline)
        emissive = render_pixel_grid(["".join(r) for r in self.egrid], palette, scale=1, auto_outline=False)
        d_arr = np.asarray(diffuse, dtype=np.uint8)
        alpha_mask = (d_arr[:, :, 3] > 0).astype(np.uint8) * 255

        n_out = np.zeros((self.h, self.w, 4), dtype=np.uint8)
        n_out[:, :, 0] = np.clip((self.nbuf[:, :, 0] * 0.5 + 0.5) * 255.0, 0.0, 255.0).astype(np.uint8)
        n_out[:, :, 1] = np.clip((self.nbuf[:, :, 1] * 0.5 + 0.5) * 255.0, 0.0, 255.0).astype(np.uint8)
        n_out[:, :, 2] = np.clip((self.nbuf[:, :, 2] * 0.5 + 0.5) * 255.0, 0.0, 255.0).astype(np.uint8)
        n_out[:, :, 3] = alpha_mask

        m_out = np.zeros((self.h, self.w, 4), dtype=np.uint8)
        m_out[:, :, 0] = np.clip(self.mbuf[:, :, 0] * 255.0, 0.0, 255.0).astype(np.uint8)
        m_out[:, :, 1] = np.clip(self.mbuf[:, :, 1] * 255.0, 0.0, 255.0).astype(np.uint8)
        m_out[:, :, 2] = np.clip(self.mbuf[:, :, 2] * 255.0, 0.0, 255.0).astype(np.uint8)
        m_out[:, :, 3] = alpha_mask

        return (
            diffuse,
            Image.fromarray(n_out, mode="RGBA"),
            Image.fromarray(m_out, mode="RGBA"),
            emissive,
        )


def save_multilayer_strip(
    frames: list[tuple[Image.Image, Image.Image, Image.Image, Image.Image]],
    out_path: pathlib.Path,
) -> None:
    """Pack and save diffuse (.png), 3D normal (_n.png), material mask (_m.png), and emissive (_e.png)."""
    pack_horizontal_strip([f[0] for f in frames]).save(out_path)
    pack_horizontal_strip([f[1] for f in frames]).save(out_path.with_name(out_path.stem + "_n.png"))
    pack_horizontal_strip([f[2] for f in frames]).save(out_path.with_name(out_path.stem + "_m.png"))
    pack_horizontal_strip([f[3] for f in frames]).save(out_path.with_name(out_path.stem + "_e.png"))
