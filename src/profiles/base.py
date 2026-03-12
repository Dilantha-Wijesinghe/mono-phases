"""Shared profile types and eye-rendering helpers."""

from __future__ import annotations

import random
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class FacePose:
    """Parameterized eye pose used to render expressive idle animation."""

    left_eye_open: float = 1.0
    right_eye_open: float = 1.0
    left_lid_tilt: float = 0.0
    right_lid_tilt: float = 0.0
    eye_mode: str = "normal"
    left_eye_mode: str | None = None
    right_eye_mode: str | None = None
    gaze_x: float = 0
    gaze_y: float = 0
    brightness: float = 0.95
    visor_glow: float = 0.4
    left_eye_height_offset: float = 0.0
    right_eye_height_offset: float = 0.0
    tired_eyelid: float = 0.0
    angry_eyelid: float = 0.0
    happy_eyelid: float = 0.0

    def mode_for(self, side: str) -> str:
        """Return the configured rendering mode for a given eye."""
        if side == "left" and self.left_eye_mode is not None:
            return self.left_eye_mode
        if side == "right" and self.right_eye_mode is not None:
            return self.right_eye_mode
        return self.eye_mode


@dataclass(frozen=True)
class AnimationFrame:
    """A timed animation frame."""

    pose: FacePose
    duration_ms: int


class ProfileRuntime:
    """Mutable animation runtime used for smooth per-tick profile updates."""

    def initial_frame(self) -> AnimationFrame:
        raise NotImplementedError

    def advance(self) -> AnimationFrame:
        raise NotImplementedError


class BaseEyeDesign:
    """Base class for profile-specific eye designs."""

    WIDTH = 64
    HEIGHT = 32

    BG = "#04080d"
    SHADOW = "#08111a"
    FRAME_DARK = "#0d1722"
    FRAME = "#122130"
    FRAME_HIGHLIGHT = "#1f3447"
    SCREEN = "#050c13"
    SCREEN_SHADE = "#09131d"
    GLOW = "#66ffd7"
    GLOW_SOFT = "#d9fff5"
    PUPIL = "#08161d"
    ACCENT = "#3f7da8"
    ACCENT_SOFT = "#7cb0d1"
    ALERT = "#ffd166"

    REST_BRIGHTNESS = 0.92
    REST_VISOR_GLOW = 0.45
    RNG = random.Random()

    @classmethod
    def initial_pose(cls) -> FacePose:
        """Return the default resting pose."""
        return FacePose(
            gaze_y=-1,
            brightness=cls.REST_BRIGHTNESS,
            visor_glow=cls.REST_VISOR_GLOW,
        )

    @classmethod
    def idle_sequence(cls, current_pose: FacePose | None = None) -> list[AnimationFrame]:
        """Return the next randomized idle sequence."""
        base = cls._normalize_pose(current_pose or cls.initial_pose())
        roll = cls.RNG.random()

        if roll < 0.2:
            return cls._blink_sequence(base)
        if roll < 0.32:
            return cls._double_blink_sequence(base)
        if roll < 0.5:
            return cls._glance_sequence(base)
        if roll < 0.66:
            return cls._curious_sequence(base)
        if roll < 0.8:
            return cls._squint_sequence(base)
        if roll < 0.9:
            return cls._alert_sequence(base)
        return cls._idle_drift_sequence(base)

    @classmethod
    def _normalize_pose(cls, pose: FacePose) -> FacePose:
        """Reset transient expression state while preserving current gaze bias."""
        return replace(
            pose,
            left_eye_open=1.0,
            right_eye_open=1.0,
            left_lid_tilt=0.0,
            right_lid_tilt=0.0,
            eye_mode="normal",
            left_eye_mode=None,
            right_eye_mode=None,
            brightness=cls.REST_BRIGHTNESS,
            visor_glow=cls.REST_VISOR_GLOW,
        )

    @classmethod
    def _random_gaze(cls) -> tuple[int, int]:
        return cls.RNG.choice([-3, -2, -1, 0, 1, 2, 3]), cls.RNG.choice([-1, 0, 1])

    @classmethod
    def _blink_sequence(cls, base: FacePose) -> list[AnimationFrame]:
        blink_target = replace(base, gaze_x=base.gaze_x, gaze_y=base.gaze_y)
        return [
            AnimationFrame(blink_target, cls.RNG.randint(500, 1100)),
            AnimationFrame(replace(blink_target, left_eye_open=0.45, right_eye_open=0.45), 80),
            AnimationFrame(replace(blink_target, left_eye_open=0.05, right_eye_open=0.05, eye_mode="sleep"), 110),
            AnimationFrame(replace(blink_target, left_eye_open=0.45, right_eye_open=0.45), 80),
            AnimationFrame(blink_target, cls.RNG.randint(420, 850)),
        ]

    @classmethod
    def _double_blink_sequence(cls, base: FacePose) -> list[AnimationFrame]:
        sequence = cls._blink_sequence(base)
        return sequence + [
            AnimationFrame(replace(base, left_eye_open=0.05, right_eye_open=0.05, eye_mode="sleep"), 90),
            AnimationFrame(base, cls.RNG.randint(500, 900)),
        ]

    @classmethod
    def _glance_sequence(cls, base: FacePose) -> list[AnimationFrame]:
        gaze_x, gaze_y = cls._random_gaze()
        glance = replace(base, gaze_x=gaze_x, gaze_y=gaze_y)
        return [
            AnimationFrame(base, cls.RNG.randint(320, 760)),
            AnimationFrame(replace(glance, brightness=min(1.0, cls.REST_BRIGHTNESS + 0.04)), cls.RNG.randint(220, 360)),
            AnimationFrame(replace(glance, gaze_x=-gaze_x // 2, gaze_y=gaze_y), cls.RNG.randint(160, 280)),
            AnimationFrame(base, cls.RNG.randint(480, 900)),
        ]

    @classmethod
    def _curious_sequence(cls, base: FacePose) -> list[AnimationFrame]:
        gaze_x, gaze_y = cls._random_gaze()
        curious = replace(
            base,
            left_eye_open=1.0,
            right_eye_open=0.55,
            left_lid_tilt=-0.2,
            right_lid_tilt=0.5,
            right_eye_mode="narrow",
            gaze_x=max(-3, min(3, gaze_x + 1)),
            gaze_y=gaze_y,
            brightness=min(1.0, cls.REST_BRIGHTNESS + 0.06),
            visor_glow=cls.REST_VISOR_GLOW + 0.07,
        )
        return [
            AnimationFrame(base, cls.RNG.randint(280, 560)),
            AnimationFrame(curious, cls.RNG.randint(420, 720)),
            AnimationFrame(base, cls.RNG.randint(380, 760)),
        ]

    @classmethod
    def _squint_sequence(cls, base: FacePose) -> list[AnimationFrame]:
        gaze_x, gaze_y = cls._random_gaze()
        squint = replace(
            base,
            left_eye_open=0.48,
            right_eye_open=0.48,
            left_lid_tilt=0.35,
            right_lid_tilt=-0.35,
            gaze_x=gaze_x,
            gaze_y=gaze_y,
            brightness=max(0.0, cls.REST_BRIGHTNESS - 0.04),
        )
        return [
            AnimationFrame(base, cls.RNG.randint(280, 640)),
            AnimationFrame(squint, cls.RNG.randint(360, 680)),
            AnimationFrame(base, cls.RNG.randint(420, 900)),
        ]

    @classmethod
    def _alert_sequence(cls, base: FacePose) -> list[AnimationFrame]:
        gaze_x, gaze_y = cls._random_gaze()
        alert = replace(
            base,
            eye_mode="wide",
            left_eye_open=1.0,
            right_eye_open=1.0,
            gaze_x=gaze_x,
            gaze_y=gaze_y - 1,
            brightness=min(1.0, cls.REST_BRIGHTNESS + 0.08),
            visor_glow=cls.REST_VISOR_GLOW + 0.12,
        )
        return [
            AnimationFrame(base, cls.RNG.randint(300, 620)),
            AnimationFrame(alert, cls.RNG.randint(280, 520)),
            AnimationFrame(base, cls.RNG.randint(500, 900)),
        ]

    @classmethod
    def _idle_drift_sequence(cls, base: FacePose) -> list[AnimationFrame]:
        gaze_x, gaze_y = cls._random_gaze()
        drift = replace(base, gaze_x=gaze_x, gaze_y=gaze_y, brightness=min(1.0, cls.REST_BRIGHTNESS + 0.02))
        settle = replace(base, gaze_x=gaze_x // 2, gaze_y=gaze_y)
        return [
            AnimationFrame(base, cls.RNG.randint(350, 700)),
            AnimationFrame(drift, cls.RNG.randint(340, 620)),
            AnimationFrame(settle, cls.RNG.randint(260, 420)),
            AnimationFrame(base, cls.RNG.randint(520, 960)),
        ]

    @classmethod
    def render_pose(cls, pose: FacePose) -> list[list[str]]:
        """Render a pose for the design."""
        raise NotImplementedError

    @classmethod
    def create_runtime(cls) -> ProfileRuntime | None:
        """Return a per-tick runtime when a profile needs continuous animation."""
        return None

    @classmethod
    def _blank(cls) -> list[list[str]]:
        return [[cls.BG] * cls.WIDTH for _ in range(cls.HEIGHT)]

    @classmethod
    def _set(cls, art: list[list[str]], x: int, y: int, color: str) -> None:
        if 0 <= x < cls.WIDTH and 0 <= y < cls.HEIGHT:
            art[y][x] = color

    @classmethod
    def _fill_rect(
        cls,
        art: list[list[str]],
        x: int,
        y: int,
        width: int,
        height: int,
        color: str,
    ) -> None:
        for yy in range(y, y + height):
            for xx in range(x, x + width):
                cls._set(art, xx, yy, color)

    @classmethod
    def _fill_circle(cls, art: list[list[str]], center_x: int, center_y: int, radius: int, color: str) -> None:
        r2 = radius * radius
        for yy in range(center_y - radius, center_y + radius + 1):
            for xx in range(center_x - radius, center_x + radius + 1):
                dx = xx - center_x
                dy = yy - center_y
                if dx * dx + dy * dy <= r2:
                    cls._set(art, xx, yy, color)

    @classmethod
    def _fill_ellipse(
        cls,
        art: list[list[str]],
        center_x: int,
        center_y: int,
        radius_x: int,
        radius_y: int,
        color: str,
    ) -> None:
        if radius_x <= 0 or radius_y <= 0:
            return
        for yy in range(center_y - radius_y, center_y + radius_y + 1):
            for xx in range(center_x - radius_x, center_x + radius_x + 1):
                dx = (xx - center_x) / radius_x
                dy = (yy - center_y) / radius_y
                if dx * dx + dy * dy <= 1.0:
                    cls._set(art, xx, yy, color)

    @classmethod
    def _fill_rounded_rect(
        cls,
        art: list[list[str]],
        x: int,
        y: int,
        width: int,
        height: int,
        radius: int,
        color: str,
    ) -> None:
        radius = max(0, min(radius, width // 2, height // 2))
        if radius == 0:
            cls._fill_rect(art, x, y, width, height, color)
            return

        cls._fill_rect(art, x + radius, y, width - 2 * radius, height, color)
        cls._fill_rect(art, x, y + radius, radius, height - 2 * radius, color)
        cls._fill_rect(art, x + width - radius, y + radius, radius, height - 2 * radius, color)
        cls._fill_circle(art, x + radius, y + radius, radius, color)
        cls._fill_circle(art, x + width - radius - 1, y + radius, radius, color)
        cls._fill_circle(art, x + radius, y + height - radius - 1, radius, color)
        cls._fill_circle(art, x + width - radius - 1, y + height - radius - 1, radius, color)

    @classmethod
    def _fill_triangle(
        cls,
        art: list[list[str]],
        p1: tuple[int, int],
        p2: tuple[int, int],
        p3: tuple[int, int],
        color: str,
    ) -> None:
        min_x = max(0, min(p1[0], p2[0], p3[0]))
        max_x = min(cls.WIDTH - 1, max(p1[0], p2[0], p3[0]))
        min_y = max(0, min(p1[1], p2[1], p3[1]))
        max_y = min(cls.HEIGHT - 1, max(p1[1], p2[1], p3[1]))

        def edge(a: tuple[int, int], b: tuple[int, int], point: tuple[int, int]) -> int:
            return (point[0] - a[0]) * (b[1] - a[1]) - (point[1] - a[1]) * (b[0] - a[0])

        area = edge(p1, p2, p3)
        if area == 0:
            cls._draw_line(art, p1[0], p1[1], p2[0], p2[1], color)
            cls._draw_line(art, p2[0], p2[1], p3[0], p3[1], color)
            cls._draw_line(art, p3[0], p3[1], p1[0], p1[1], color)
            return

        for yy in range(min_y, max_y + 1):
            for xx in range(min_x, max_x + 1):
                point = (xx, yy)
                w1 = edge(p1, p2, point)
                w2 = edge(p2, p3, point)
                w3 = edge(p3, p1, point)
                if area > 0:
                    inside = w1 >= 0 and w2 >= 0 and w3 >= 0
                else:
                    inside = w1 <= 0 and w2 <= 0 and w3 <= 0
                if inside:
                    cls._set(art, xx, yy, color)

    @classmethod
    def _draw_line(
        cls,
        art: list[list[str]],
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        color: str,
        thickness: int = 1,
    ) -> None:
        steps = max(abs(x2 - x1), abs(y2 - y1), 1)
        radius = max(0, thickness // 2)
        for step in range(steps + 1):
            t = step / steps
            xx = round(x1 + (x2 - x1) * t)
            yy = round(y1 + (y2 - y1) * t)
            if radius == 0:
                cls._set(art, xx, yy, color)
            else:
                cls._fill_circle(art, xx, yy, radius, color)

    @classmethod
    def _draw_curve(
        cls,
        art: list[list[str]],
        points: list[tuple[int, int]],
        color: str,
        thickness: int = 1,
    ) -> None:
        for start, end in zip(points, points[1:]):
            cls._draw_line(art, start[0], start[1], end[0], end[1], color, thickness=thickness)


@dataclass(frozen=True)
class RobotProfile:
    """Public profile metadata and delegated rendering behavior."""

    name: str
    window_title: str
    pixel_size: int
    design: type[BaseEyeDesign]

    @property
    def width(self) -> int:
        return self.design.WIDTH

    @property
    def height(self) -> int:
        return self.design.HEIGHT

    @property
    def bg(self) -> str:
        return self.design.BG

    def initial_pose(self) -> FacePose:
        return self.design.initial_pose()

    def idle_sequence(self, current_pose: FacePose | None = None) -> list[AnimationFrame]:
        return self.design.idle_sequence(current_pose)

    def render_pose(self, pose: FacePose) -> list[list[str]]:
        return self.design.render_pose(pose)

    def create_runtime(self) -> ProfileRuntime | None:
        return self.design.create_runtime()
