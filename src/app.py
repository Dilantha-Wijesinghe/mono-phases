"""Application controller for the animated robot eyes."""

from __future__ import annotations

import tkinter as tk
from collections import deque

from .canvas import PixelArtCanvas
from .profiles import AnimationFrame, RobotProfile
from .profiles.base import ProfileRuntime


class RobotFaceApp:
    """Controls frame timing and window lifecycle."""

    def __init__(self, profile: RobotProfile):
        self.profile = profile
        self.root = tk.Tk()
        self.root.title(profile.window_title)
        self.root.resizable(False, False)
        self.root.configure(bg=profile.bg)

        window_width = profile.width * profile.pixel_size
        window_height = profile.height * profile.pixel_size
        self.root.update_idletasks()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")

        self.canvas = PixelArtCanvas(
            self.root,
            width=profile.width,
            height=profile.height,
            pixel_size=profile.pixel_size,
            bg=profile.bg,
        )
        self.runtime: ProfileRuntime | None = profile.create_runtime()
        self.pending_frames: deque[AnimationFrame] = deque()
        if self.runtime is not None:
            self.current_frame = self.runtime.initial_frame()
        else:
            self.current_frame = AnimationFrame(profile.initial_pose(), 900)
        self.running = True

        self.root.protocol("WM_DELETE_WINDOW", self.stop)
        self._draw_frame(self.current_frame)

    def _draw_frame(self, frame: AnimationFrame) -> None:
        art = self.profile.render_pose(frame.pose)
        self.canvas.draw_grid(art)

    def _ensure_pending_frames(self) -> None:
        if self.pending_frames:
            return
        sequence = self.profile.idle_sequence(self.current_frame.pose)
        self.pending_frames.extend(sequence)

    def _advance_frame(self) -> None:
        if not self.running:
            return
        if self.runtime is not None:
            self.current_frame = self.runtime.advance()
            self._draw_frame(self.current_frame)
            self.animate()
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
