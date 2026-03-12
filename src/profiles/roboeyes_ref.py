"""RoboEyes-inspired profile closely matching FluxGarage geometry and motion."""

from __future__ import annotations

import random
from dataclasses import replace

from .base import AnimationFrame, BaseEyeDesign, FacePose, ProfileRuntime


class RoboEyesReferenceDesign(BaseEyeDesign):
    """A close monochrome port of the upstream RoboEyes default look."""

    WIDTH = 128
    HEIGHT = 64

    BG = "#000000"
    GLOW = "#f5f7fb"

    EYE_WIDTH = 36
    EYE_HEIGHT = 36
    EYE_RADIUS = 8
    SPACE_BETWEEN = 10
    CURIOUS_HEIGHT_OFFSET = 8

    LEFT_X_DEFAULT = (WIDTH - ((EYE_WIDTH * 2) + SPACE_BETWEEN)) // 2
    TOP_Y_DEFAULT = (HEIGHT - EYE_HEIGHT) // 2
    LEFT_X_MIN = 0
    LEFT_X_MAX = WIDTH - EYE_WIDTH - SPACE_BETWEEN - EYE_WIDTH
    TOP_Y_MIN = 0
    TOP_Y_MAX = HEIGHT - EYE_HEIGHT

    POSITION_OFFSETS: tuple[tuple[int, int], ...] = (
        (0, -TOP_Y_DEFAULT),
        (LEFT_X_MAX - LEFT_X_DEFAULT, -TOP_Y_DEFAULT),
        (LEFT_X_MAX - LEFT_X_DEFAULT, 0),
        (LEFT_X_MAX - LEFT_X_DEFAULT, TOP_Y_MAX - TOP_Y_DEFAULT),
        (0, TOP_Y_MAX - TOP_Y_DEFAULT),
        (-LEFT_X_DEFAULT, TOP_Y_MAX - TOP_Y_DEFAULT),
        (-LEFT_X_DEFAULT, 0),
        (-LEFT_X_DEFAULT, -TOP_Y_DEFAULT),
        (0, 0),
    )

    RNG = random.Random()

    @classmethod
    def initial_pose(cls) -> FacePose:
        return FacePose(
            left_eye_open=1.0,
            right_eye_open=1.0,
            gaze_x=0,
            gaze_y=0,
            brightness=1.0,
            visor_glow=0.0,
        )

    @classmethod
    def idle_sequence(cls, current_pose: FacePose | None = None) -> list[AnimationFrame]:
        base = cls._normalize_pose(current_pose or cls.initial_pose())
        roll = cls.RNG.random()

        if roll < 0.24:
            return cls._blink_sequence(base)
        if roll < 0.54:
            return cls._position_sequence(base)
        if roll < 0.72:
            return cls._curious_sequence(base)
        if roll < 0.84:
            return cls._mood_sequence(base, mood="happy")
        if roll < 0.92:
            return cls._mood_sequence(base, mood="tired")
        return cls._mood_sequence(base, mood="angry")

    @classmethod
    def _normalize_pose(cls, pose: FacePose) -> FacePose:
        return replace(
            pose,
            left_eye_open=1.0,
            right_eye_open=1.0,
            eye_mode="normal",
            left_eye_mode=None,
            right_eye_mode=None,
            brightness=1.0,
            visor_glow=0.0,
            left_eye_height_offset=0.0,
            right_eye_height_offset=0.0,
            tired_eyelid=0.0,
            angry_eyelid=0.0,
            happy_eyelid=0.0,
        )

    @classmethod
    def _random_offset(cls) -> tuple[int, int]:
        return cls.RNG.choice(cls.POSITION_OFFSETS)

    @classmethod
    def _blink_sequence(cls, base: FacePose) -> list[AnimationFrame]:
        return [
            AnimationFrame(base, cls.RNG.randint(700, 1400)),
            AnimationFrame(replace(base, left_eye_open=0.28, right_eye_open=0.28), 70),
            AnimationFrame(replace(base, left_eye_open=0.03, right_eye_open=0.03, eye_mode="sleep"), 90),
            AnimationFrame(replace(base, left_eye_open=0.28, right_eye_open=0.28), 70),
            AnimationFrame(base, cls.RNG.randint(500, 1000)),
        ]

    @classmethod
    def _position_sequence(cls, base: FacePose) -> list[AnimationFrame]:
        x1, y1 = cls._random_offset()
        x2, y2 = cls._random_offset()
        first = replace(base, gaze_x=x1, gaze_y=y1)
        second = replace(base, gaze_x=x2, gaze_y=y2)
        return [
            AnimationFrame(base, cls.RNG.randint(320, 720)),
            AnimationFrame(first, cls.RNG.randint(260, 560)),
            AnimationFrame(second, cls.RNG.randint(220, 460)),
            AnimationFrame(base, cls.RNG.randint(380, 840)),
        ]

    @classmethod
    def _curious_sequence(cls, base: FacePose) -> list[AnimationFrame]:
        direction = cls.RNG.choice(
            (
                -cls.LEFT_X_DEFAULT,
                cls.LEFT_X_MAX - cls.LEFT_X_DEFAULT,
            )
        )
        curious = replace(base, gaze_x=direction, gaze_y=0)
        return [
            AnimationFrame(base, cls.RNG.randint(280, 620)),
            AnimationFrame(curious, cls.RNG.randint(380, 720)),
            AnimationFrame(base, cls.RNG.randint(360, 780)),
        ]

    @classmethod
    def _mood_sequence(cls, base: FacePose, mood: str) -> list[AnimationFrame]:
        posed = replace(base, eye_mode=mood)
        return [
            AnimationFrame(base, cls.RNG.randint(260, 540)),
            AnimationFrame(posed, cls.RNG.randint(360, 700)),
            AnimationFrame(base, cls.RNG.randint(420, 900)),
        ]

    @classmethod
    def create_runtime(cls) -> ProfileRuntime | None:
        return RoboEyesRuntime(cls)

    @classmethod
    def render_pose(cls, pose: FacePose) -> list[list[str]]:
        art = cls._blank()

        left_x = cls._clamp(cls.LEFT_X_DEFAULT + round(pose.gaze_x), cls.LEFT_X_MIN, cls.LEFT_X_MAX)
        top_y = cls._clamp(cls.TOP_Y_DEFAULT + round(pose.gaze_y), cls.TOP_Y_MIN, cls.TOP_Y_MAX)

        right_x = left_x + cls.EYE_WIDTH + cls.SPACE_BETWEEN

        if pose.left_eye_height_offset or pose.right_eye_height_offset:
            left_height_offset = round(pose.left_eye_height_offset)
            right_height_offset = round(pose.right_eye_height_offset)
        else:
            left_height_offset = cls.CURIOUS_HEIGHT_OFFSET if left_x <= 10 else 0
            right_height_offset = cls.CURIOUS_HEIGHT_OFFSET if right_x >= cls.WIDTH - cls.EYE_WIDTH - 10 else 0

        left_height = cls._eye_height(pose.left_eye_open, pose.mode_for("left"), left_height_offset)
        right_height = cls._eye_height(pose.right_eye_open, pose.mode_for("right"), right_height_offset)

        left_y = top_y + (cls.EYE_HEIGHT - left_height) // 2 - (left_height_offset // 2)
        right_y = top_y + (cls.EYE_HEIGHT - right_height) // 2 - (right_height_offset // 2)

        cls._fill_rounded_rect(art, left_x, left_y, cls.EYE_WIDTH, left_height, cls.EYE_RADIUS, cls.GLOW)
        cls._fill_rounded_rect(art, right_x, right_y, cls.EYE_WIDTH, right_height, cls.EYE_RADIUS, cls.GLOW)

        cls._apply_mood_mask(
            art,
            left_x,
            left_y,
            left_height,
            pose.mode_for("left"),
            side="left",
            tired_eyelid=pose.tired_eyelid,
            angry_eyelid=pose.angry_eyelid,
            happy_eyelid=pose.happy_eyelid,
        )
        cls._apply_mood_mask(
            art,
            right_x,
            right_y,
            right_height,
            pose.mode_for("right"),
            side="right",
            tired_eyelid=pose.tired_eyelid,
            angry_eyelid=pose.angry_eyelid,
            happy_eyelid=pose.happy_eyelid,
        )

        return art

    @classmethod
    def _eye_height(cls, openness: float, mode: str, height_offset: int) -> int:
        if mode == "sleep":
            return 1 + height_offset
        open_ratio = max(0.03, min(1.0, openness))
        return max(1 + height_offset, round(cls.EYE_HEIGHT * open_ratio) + height_offset)

    @classmethod
    def _apply_mood_mask(
        cls,
        art: list[list[str]],
        left_x: int,
        top_y: int,
        eye_height: int,
        mode: str,
        side: str,
        tired_eyelid: float,
        angry_eyelid: float,
        happy_eyelid: float,
    ) -> None:
        tired_height = round(tired_eyelid) or (eye_height // 2 if mode == "tired" else 0)
        angry_height = round(angry_eyelid) or (eye_height // 2 if mode == "angry" else 0)
        happy_offset = round(happy_eyelid) or (eye_height // 2 if mode == "happy" else 0)

        if tired_height > 0:
            if side == "left":
                cls._fill_triangle(
                    art,
                    (left_x, top_y - 1),
                    (left_x + cls.EYE_WIDTH, top_y - 1),
                    (left_x, top_y + tired_height - 1),
                    cls.BG,
                )
            else:
                cls._fill_triangle(
                    art,
                    (left_x, top_y - 1),
                    (left_x + cls.EYE_WIDTH, top_y - 1),
                    (left_x + cls.EYE_WIDTH, top_y + tired_height - 1),
                    cls.BG,
                )

        if angry_height > 0:
            if side == "left":
                cls._fill_triangle(
                    art,
                    (left_x, top_y - 1),
                    (left_x + cls.EYE_WIDTH, top_y - 1),
                    (left_x + cls.EYE_WIDTH, top_y + angry_height - 1),
                    cls.BG,
                )
            else:
                cls._fill_triangle(
                    art,
                    (left_x, top_y - 1),
                    (left_x + cls.EYE_WIDTH, top_y - 1),
                    (left_x, top_y + angry_height - 1),
                    cls.BG,
                )

        if happy_offset > 0:
            cls._fill_rounded_rect(
                art,
                left_x - 1,
                (top_y + eye_height) - happy_offset + 1,
                cls.EYE_WIDTH + 2,
                cls.EYE_HEIGHT,
                cls.EYE_RADIUS,
                cls.BG,
            )

    @staticmethod
    def _clamp(value: int, lower: int, upper: int) -> int:
        return max(lower, min(upper, value))


class RoboEyesRuntime(ProfileRuntime):
    """Stateful tweened animation runtime modeled after the upstream library."""

    FRAME_INTERVAL_MS = 20

    def __init__(self, design: type[RoboEyesReferenceDesign]):
        self.design = design
        self.rng = design.RNG
        self.now_ms = 0

        self.autoblinker = True
        self.blink_interval_ms = 3000
        self.blink_variation_ms = 2000

        self.idle = True
        self.idle_interval_ms = 2000
        self.idle_variation_ms = 2000

        self.expression_interval_ms = 5000
        self.expression_variation_ms = 6000
        self.expression_end_ms = 0

        self.tired = False
        self.angry = False
        self.happy = False
        self.curious = False

        self.eye_l_open = False
        self.eye_r_open = False

        self.eye_l_width_default = design.EYE_WIDTH
        self.eye_l_height_default = design.EYE_HEIGHT
        self.eye_l_width_current = self.eye_l_width_default
        self.eye_l_height_current = 1
        self.eye_l_width_next = self.eye_l_width_default
        self.eye_l_height_next = self.eye_l_height_default
        self.eye_l_height_offset = 0
        self.eye_l_border_radius_default = design.EYE_RADIUS
        self.eye_l_border_radius_current = self.eye_l_border_radius_default
        self.eye_l_border_radius_next = self.eye_l_border_radius_default

        self.eye_r_width_default = design.EYE_WIDTH
        self.eye_r_height_default = design.EYE_HEIGHT
        self.eye_r_width_current = self.eye_r_width_default
        self.eye_r_height_current = 1
        self.eye_r_width_next = self.eye_r_width_default
        self.eye_r_height_next = self.eye_r_height_default
        self.eye_r_height_offset = 0
        self.eye_r_border_radius_default = design.EYE_RADIUS
        self.eye_r_border_radius_current = self.eye_r_border_radius_default
        self.eye_r_border_radius_next = self.eye_r_border_radius_default

        self.space_between_default = design.SPACE_BETWEEN
        self.space_between_current = self.space_between_default
        self.space_between_next = self.space_between_default

        self.eye_l_x_default = design.LEFT_X_DEFAULT
        self.eye_l_y_default = design.TOP_Y_DEFAULT
        self.eye_l_x = self.eye_l_x_default
        self.eye_l_y = self.eye_l_y_default
        self.eye_l_x_next = self.eye_l_x_default
        self.eye_l_y_next = self.eye_l_y_default

        self.eye_r_x_default = self.eye_l_x_default + self.eye_l_width_default + self.space_between_default
        self.eye_r_y_default = self.eye_l_y_default
        self.eye_r_x = self.eye_r_x_default
        self.eye_r_y = self.eye_r_y_default
        self.eye_r_x_next = self.eye_r_x_default
        self.eye_r_y_next = self.eye_r_y_default

        self.eyelids_tired_height = 0
        self.eyelids_tired_height_next = 0
        self.eyelids_angry_height = 0
        self.eyelids_angry_height_next = 0
        self.eyelids_happy_bottom_offset = 0
        self.eyelids_happy_bottom_offset_next = 0

        self.blink_timer = self._schedule(self.blink_interval_ms, self.blink_variation_ms)
        self.idle_animation_timer = self._schedule(self.idle_interval_ms, self.idle_variation_ms)
        self.expression_timer = self._schedule(self.expression_interval_ms, self.expression_variation_ms)

    def initial_frame(self) -> AnimationFrame:
        return AnimationFrame(self._pose_from_state(), self.FRAME_INTERVAL_MS)

    def advance(self) -> AnimationFrame:
        self.now_ms += self.FRAME_INTERVAL_MS
        self._update_state()
        return AnimationFrame(self._pose_from_state(), self.FRAME_INTERVAL_MS)

    def _update_state(self) -> None:
        if self.curious:
            if self.eye_l_x_next <= 10:
                self.eye_l_height_offset = self.design.CURIOUS_HEIGHT_OFFSET
            else:
                self.eye_l_height_offset = 0
            if self.eye_r_x_next >= self.design.WIDTH - self.eye_r_width_current - 10:
                self.eye_r_height_offset = self.design.CURIOUS_HEIGHT_OFFSET
            else:
                self.eye_r_height_offset = 0
        else:
            self.eye_l_height_offset = 0
            self.eye_r_height_offset = 0

        self.eye_l_height_current = (self.eye_l_height_current + self.eye_l_height_next + self.eye_l_height_offset) // 2
        self.eye_l_y += (self.eye_l_height_default - self.eye_l_height_current) // 2
        self.eye_l_y -= self.eye_l_height_offset // 2

        self.eye_r_height_current = (self.eye_r_height_current + self.eye_r_height_next + self.eye_r_height_offset) // 2
        self.eye_r_y += (self.eye_r_height_default - self.eye_r_height_current) // 2
        self.eye_r_y -= self.eye_r_height_offset // 2

        if self.eye_l_open and self.eye_l_height_current <= 1 + self.eye_l_height_offset:
            self.eye_l_height_next = self.eye_l_height_default
        if self.eye_r_open and self.eye_r_height_current <= 1 + self.eye_r_height_offset:
            self.eye_r_height_next = self.eye_r_height_default

        self.eye_l_width_current = (self.eye_l_width_current + self.eye_l_width_next) // 2
        self.eye_r_width_current = (self.eye_r_width_current + self.eye_r_width_next) // 2
        self.space_between_current = (self.space_between_current + self.space_between_next) // 2

        self.eye_l_x = (self.eye_l_x + self.eye_l_x_next) // 2
        self.eye_l_y = (self.eye_l_y + self.eye_l_y_next) // 2

        self.eye_r_x_next = self.eye_l_x_next + self.eye_l_width_current + self.space_between_current
        self.eye_r_y_next = self.eye_l_y_next
        self.eye_r_x = (self.eye_r_x + self.eye_r_x_next) // 2
        self.eye_r_y = (self.eye_r_y + self.eye_r_y_next) // 2

        self.eye_l_border_radius_current = (self.eye_l_border_radius_current + self.eye_l_border_radius_next) // 2
        self.eye_r_border_radius_current = (self.eye_r_border_radius_current + self.eye_r_border_radius_next) // 2

        if self.autoblinker and self.now_ms >= self.blink_timer:
            self.blink()
            self.blink_timer = self._schedule(self.blink_interval_ms, self.blink_variation_ms)

        if self.idle and self.now_ms >= self.idle_animation_timer:
            self.eye_l_x_next = self._random_position(self._constraint_x())
            self.eye_l_y_next = self._random_position(self._constraint_y())
            self.idle_animation_timer = self._schedule(self.idle_interval_ms, self.idle_variation_ms)

        if self.expression_end_ms and self.now_ms >= self.expression_end_ms:
            self._set_expression("normal")
            self.expression_end_ms = 0
            self.expression_timer = self._schedule(self.expression_interval_ms, self.expression_variation_ms)
        elif self.expression_end_ms == 0 and self.now_ms >= self.expression_timer:
            self._set_expression(self.rng.choice(("curious", "happy", "tired", "angry")))
            self.expression_end_ms = self.now_ms + self.rng.randint(800, 1800)

        self.eyelids_tired_height_next = self.eye_l_height_current // 2 if self.tired else 0
        self.eyelids_angry_height_next = self.eye_l_height_current // 2 if self.angry else 0
        self.eyelids_happy_bottom_offset_next = self.eye_l_height_current // 2 if self.happy else 0

        self.eyelids_tired_height = (self.eyelids_tired_height + self.eyelids_tired_height_next) // 2
        self.eyelids_angry_height = (self.eyelids_angry_height + self.eyelids_angry_height_next) // 2
        self.eyelids_happy_bottom_offset = (
            self.eyelids_happy_bottom_offset + self.eyelids_happy_bottom_offset_next
        ) // 2

    def close(self) -> None:
        self.eye_l_height_next = 1
        self.eye_r_height_next = 1
        self.eye_l_open = False
        self.eye_r_open = False

    def open(self) -> None:
        self.eye_l_open = True
        self.eye_r_open = True

    def blink(self) -> None:
        self.close()
        self.open()

    def _set_expression(self, expression: str) -> None:
        self.tired = expression == "tired"
        self.angry = expression == "angry"
        self.happy = expression == "happy"
        self.curious = expression == "curious"

    def _pose_from_state(self) -> FacePose:
        left_open = max(0.0, (self.eye_l_height_current - self.eye_l_height_offset) / self.eye_l_height_default)
        right_open = max(0.0, (self.eye_r_height_current - self.eye_r_height_offset) / self.eye_r_height_default)
        return FacePose(
            left_eye_open=left_open,
            right_eye_open=right_open,
            gaze_x=self.eye_l_x - self.eye_l_x_default,
            gaze_y=self.eye_l_y - self.eye_l_y_default,
            brightness=1.0,
            visor_glow=0.0,
            left_eye_height_offset=self.eye_l_height_offset,
            right_eye_height_offset=self.eye_r_height_offset,
            tired_eyelid=self.eyelids_tired_height,
            angry_eyelid=self.eyelids_angry_height,
            happy_eyelid=self.eyelids_happy_bottom_offset,
        )

    def _schedule(self, base_ms: int, variation_ms: int) -> int:
        if variation_ms <= 0:
            return self.now_ms + base_ms
        return self.now_ms + base_ms + self.rng.randrange(variation_ms)

    def _random_position(self, limit: int) -> int:
        if limit <= 1:
            return 0
        return self.rng.randrange(limit)

    def _constraint_x(self) -> int:
        return self.design.WIDTH - self.eye_l_width_current - self.space_between_current - self.eye_r_width_current

    def _constraint_y(self) -> int:
        return self.design.HEIGHT - self.eye_l_height_default
