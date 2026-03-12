"""Compatibility exports for the saved brain_fry profile."""

from .profiles import AnimationFrame, FacePose
from .profiles.brain_fry import BrainFryDesign as FaceDesign

__all__ = ["AnimationFrame", "FaceDesign", "FacePose"]
