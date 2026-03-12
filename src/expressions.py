"""Eye-centric robot rendering inspired by RoboEyes-style expressions."""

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
    gaze_x: int = 0
    gaze_y: int = 0
    brightness: float = 0.95
    visor_glow: float = 0.4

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


class FaceDesign:
    """Build a compact eyes-only robot display from high-level pose data."""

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
    RNG = random.Random()

    @classmethod
    def initial_pose(cls) -> FacePose:
        """Return the default resting pose."""
        return FacePose(
            gaze_y=-1,
            brightness=0.92,
            visor_glow=0.45,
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
            brightness=0.92,
            visor_glow=0.45,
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
            AnimationFrame(replace(glance, brightness=0.96), cls.RNG.randint(220, 360)),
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
            brightness=0.98,
            visor_glow=0.52,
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
            brightness=0.88,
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
            brightness=1.0,
            visor_glow=0.62,
        )
        return [
            AnimationFrame(base, cls.RNG.randint(300, 620)),
            AnimationFrame(alert, cls.RNG.randint(280, 520)),
            AnimationFrame(base, cls.RNG.randint(500, 900)),
        ]

    @classmethod
    def _idle_drift_sequence(cls, base: FacePose) -> list[AnimationFrame]:
        gaze_x, gaze_y = cls._random_gaze()
        drift = replace(base, gaze_x=gaze_x, gaze_y=gaze_y, brightness=0.94)
        settle = replace(base, gaze_x=gaze_x // 2, gaze_y=gaze_y)
        return [
            AnimationFrame(base, cls.RNG.randint(350, 700)),
            AnimationFrame(drift, cls.RNG.randint(340, 620)),
            AnimationFrame(settle, cls.RNG.randint(260, 420)),
            AnimationFrame(base, cls.RNG.randint(520, 960)),
        ]

    @classmethod
    def render_pose(cls, pose: FacePose) -> list[list[str]]:
        """Render an eye pose into a compact 64x32 color grid."""
        art = cls._blank()
        cls._add_background_glow(art)
        cls._add_visor(art, pose)
        cls._add_eye(
            art,
            center_x=20,
            center_y=16,
            openness=pose.left_eye_open,
            mode=pose.mode_for("left"),
            lid_tilt=pose.left_lid_tilt,
            gaze_x=pose.gaze_x,
            gaze_y=pose.gaze_y,
            brightness=pose.brightness,
        )
        cls._add_eye(
            art,
            center_x=44,
            center_y=16,
            openness=pose.right_eye_open,
            mode=pose.mode_for("right"),
            lid_tilt=pose.right_lid_tilt,
            gaze_x=pose.gaze_x,
            gaze_y=pose.gaze_y,
            brightness=pose.brightness,
        )
        cls._add_status_lights(art, pose)
        return art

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

    @classmethod
    def _add_background_glow(cls, art: list[list[str]]) -> None:
        cls._fill_circle(art, 32, 16, 28, cls.SHADOW)
        cls._fill_circle(art, 32, 15, 22, cls.FRAME_DARK)
        cls._fill_circle(art, 32, 15, 16, cls.BG)

    @classmethod
    def _add_visor(cls, art: list[list[str]], pose: FacePose) -> None:
        cls._fill_rounded_rect(art, 5, 6, 54, 20, 8, cls.SHADOW)
        cls._fill_rounded_rect(art, 4, 5, 54, 20, 8, cls.FRAME_DARK)
        cls._fill_rounded_rect(art, 5, 4, 54, 20, 8, cls.FRAME)
        cls._fill_rounded_rect(art, 8, 7, 48, 14, 6, cls.SCREEN)

        cls._draw_line(art, 9, 8, 54, 8, cls.FRAME_HIGHLIGHT, thickness=2)
        cls._draw_line(art, 10, 20, 53, 20, cls.SCREEN_SHADE, thickness=2)

        glow_color = cls.GLOW_SOFT if pose.visor_glow > 0.55 else cls.ACCENT_SOFT
        cls._fill_rect(art, 9, 22, 10, 1, glow_color)
        cls._fill_rect(art, 45, 22, 10, 1, glow_color)

    @classmethod
    def _add_status_lights(cls, art: list[list[str]], pose: FacePose) -> None:
        light_color = cls.GLOW if pose.brightness > 0.96 else cls.ACCENT
        cls._fill_rect(art, 28, 2, 3, 1, cls.ACCENT)
        cls._fill_rect(art, 32, 2, 4, 1, light_color)

    @classmethod
    def _add_eye(
        cls,
        art: list[list[str]],
        center_x: int,
        center_y: int,
        openness: float,
        mode: str,
        lid_tilt: float,
        gaze_x: int,
        gaze_y: int,
        brightness: float,
    ) -> None:
        if mode == "sleep":
            cls._add_sleep_eye(art, center_x, center_y)
            return

        openness = max(0.0, min(1.0, openness))
        if openness <= 0.08:
            cls._add_closed_eye(art, center_x, center_y)
            return

        width = 18
        base_height = 10
        if mode == "wide":
            base_height = 12
        elif mode == "narrow":
            base_height = 8

        height = max(4, round(3 + openness * base_height))
        radius = max(2, height // 2)
        left = center_x - width // 2
        top = center_y - height // 2

        cls._fill_rounded_rect(art, left - 1, top - 1, width + 2, height + 2, radius + 1, cls.ACCENT_SOFT)
        cls._fill_rounded_rect(art, left, top, width, height, radius, cls.GLOW)

        lid_close = round((1.0 - openness) * 4)
        for offset_x in range(width):
            x = left + offset_x
            relative_x = offset_x - (width // 2)
            tilt_offset = round((relative_x / max(1, width // 2)) * lid_tilt * 3)
            upper_cover = max(0, lid_close + tilt_offset)
            lower_cover = max(0, lid_close - tilt_offset)
            for step in range(upper_cover):
                cls._set(art, x, top + step, cls.SCREEN)
            for step in range(lower_cover):
                cls._set(art, x, top + height - 1 - step, cls.SCREEN)

        cls._draw_line(art, left + 2, top + 1, left + width - 3, top + 1, cls.GLOW_SOFT, thickness=1)

        pupil_x = max(left + 4, min(left + width - 5, center_x + gaze_x))
        pupil_y = max(top + 2, min(top + height - 3, center_y + gaze_y))
        pupil_radius_x = 2 if mode != "narrow" else 1
        pupil_radius_y = 2 if mode == "wide" else 1
        cls._fill_ellipse(art, pupil_x, pupil_y, pupil_radius_x, pupil_radius_y, cls.PUPIL)

        if brightness > 0.94:
            cls._fill_circle(art, pupil_x - 1, pupil_y - 1, 1, cls.GLOW_SOFT)

    @classmethod
    def _add_closed_eye(cls, art: list[list[str]], center_x: int, center_y: int) -> None:
        points = [
            (center_x - 8, center_y),
            (center_x - 4, center_y),
            (center_x - 1, center_y - 1),
            (center_x + 2, center_y),
            (center_x + 7, center_y),
        ]
        cls._draw_curve(art, points, cls.GLOW, thickness=2)

    @classmethod
    def _add_sleep_eye(cls, art: list[list[str]], center_x: int, center_y: int) -> None:
        points = [
            (center_x - 8, center_y),
            (center_x - 4, center_y + 1),
            (center_x - 1, center_y),
            (center_x + 2, center_y + 1),
            (center_x + 7, center_y),
        ]
        cls._draw_curve(art, points, cls.ALERT, thickness=2)
