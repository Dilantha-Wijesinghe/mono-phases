"""Application controller for the animated robot eyes."""

from __future__ import annotations

import tkinter as tk
from collections import deque

from .canvas import PixelArtCanvas
from .expressions import AnimationFrame, FaceDesign


class RobotFaceApp:
    """Controls frame timing and window lifecycle."""

    def __init__(self, pixel_size: int = 8):
        self.root = tk.Tk()
        self.root.title("Robot Eyes")
        self.root.resizable(False, False)
        self.root.configure(bg=FaceDesign.BG)

        window_width = FaceDesign.WIDTH * pixel_size
        window_height = FaceDesign.HEIGHT * pixel_size
        self.root.update_idletasks()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")

        self.canvas = PixelArtCanvas(
            self.root,
            width=FaceDesign.WIDTH,
            height=FaceDesign.HEIGHT,
            pixel_size=pixel_size,
            bg=FaceDesign.BG,
        )
        self.pending_frames: deque[AnimationFrame] = deque()
        self.current_frame = AnimationFrame(FaceDesign.initial_pose(), 900)
        self.running = True

        self.root.protocol("WM_DELETE_WINDOW", self.stop)
        self._draw_frame(self.current_frame)

    def _draw_frame(self, frame: AnimationFrame) -> None:
        art = FaceDesign.render_pose(frame.pose)
        self.canvas.draw_grid(art)

    def _ensure_pending_frames(self) -> None:
        if self.pending_frames:
            return
        sequence = FaceDesign.idle_sequence(self.current_frame.pose)
        self.pending_frames.extend(sequence)

    def _advance_frame(self) -> None:
        if not self.running:
            return
        self._ensure_pending_frames()
        self.current_frame = self.pending_frames.popleft()
        self._draw_frame(self.current_frame)
        self.animate()

    def animate(self) -> None:
        if not self.running:
            return
        self.root.after(self.current_frame.duration_ms, self._advance_frame)

    def start(self) -> None:
        self.animate()
        self.root.mainloop()

    def stop(self) -> None:
        self.running = False
        self.root.destroy()
