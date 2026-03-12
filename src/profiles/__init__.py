"""Profile registry for robot eye designs."""

from __future__ import annotations

from .base import AnimationFrame, FacePose, RobotProfile
from .brain_fry import BrainFryDesign
from .roboeyes_ref import RoboEyesReferenceDesign

DEFAULT_PROFILE = "brain_fry"

PROFILES: dict[str, RobotProfile] = {
    "brain_fry": RobotProfile(
        name="brain_fry",
        window_title="Robot Eyes: Brain Fry",
        pixel_size=8,
        design=BrainFryDesign,
    ),
    "roboeyes_ref": RobotProfile(
        name="roboeyes_ref",
        window_title="Mono's Eyes",
        pixel_size=6,
        design=RoboEyesReferenceDesign,
    ),
}


def get_profile(name: str) -> RobotProfile:
    """Return a registered robot eye profile by name."""
    return PROFILES[name]


def profile_names() -> tuple[str, ...]:
    """Return sorted available profile names."""
    return tuple(sorted(PROFILES))


__all__ = [
    "AnimationFrame",
    "DEFAULT_PROFILE",
    "FacePose",
    "PROFILES",
    "RobotProfile",
    "get_profile",
    "profile_names",
]
