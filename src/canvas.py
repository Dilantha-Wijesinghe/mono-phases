"""Canvas utilities for grid-based pixel art rendering."""

from __future__ import annotations

import tkinter as tk


class PixelArtCanvas:
    """Canvas for rendering pixel art on a fixed grid."""

    def __init__(self, master: tk.Widget, width: int, height: int, pixel_size: int = 10, bg: str = "#07111c"):
        self.width = width
        self.height = height
        self.pixel_size = pixel_size
        self.bg = bg
        self.canvas = tk.Canvas(
            master,
            width=width * pixel_size,
            height=height * pixel_size,
            bg=bg,
            highlightthickness=0,
        )
        self.canvas.pack()
        self._pixels: list[list[int]] = []
        self._colors: list[list[str]] = [[bg] * width for _ in range(height)]

        for y in range(height):
            row: list[int] = []
            for x in range(width):
                x1 = x * self.pixel_size
                y1 = y * self.pixel_size
                x2 = x1 + self.pixel_size
                y2 = y1 + self.pixel_size
                rect = self.canvas.create_rectangle(x1, y1, x2, y2, fill=bg, outline="")
                row.append(rect)
            self._pixels.append(row)

    def clear(self) -> None:
        """Clear all pixels from the canvas."""
        for y in range(self.height):
            for x in range(self.width):
                if self._colors[y][x] != self.bg:
                    self.canvas.itemconfig(self._pixels[y][x], fill=self.bg)
                    self._colors[y][x] = self.bg

    def set_pixel(self, x: int, y: int, color: str) -> None:
        """Set a single grid cell to a color."""
        new_color = color or self.bg
        if self._colors[y][x] == new_color:
            return
        self.canvas.itemconfig(self._pixels[y][x], fill=new_color)
        self._colors[y][x] = new_color

    def draw_grid(self, art: list[list[str]]) -> None:
        """Draw a 2D color grid."""
        if len(art) != self.height or any(len(row) != self.width for row in art):
            raise ValueError("Art dimensions do not match canvas dimensions")
        for y, row in enumerate(art):
            for x, color in enumerate(row):
                self.set_pixel(x, y, color)
        self.canvas.update_idletasks()
