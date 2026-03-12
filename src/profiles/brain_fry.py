"""The current custom visor design saved as the brain_fry profile."""

from __future__ import annotations

from .base import BaseEyeDesign, FacePose


class BrainFryDesign(BaseEyeDesign):
    """Compact visor design with a stylized neon screen."""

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

    @classmethod
    def render_pose(cls, pose: FacePose) -> list[list[str]]:
        """Render the current stylized visor design."""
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
