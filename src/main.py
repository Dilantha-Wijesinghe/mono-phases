"""Module entrypoint for the robot eye application."""

from __future__ import annotations

import argparse

from .app import RobotFaceApp
from .profiles import DEFAULT_PROFILE, get_profile, profile_names


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI parser for launching a profile."""
    parser = argparse.ArgumentParser(description="Launch an animated robot eye profile.")
    parser.add_argument(
        "--profile",
        default=DEFAULT_PROFILE,
        choices=profile_names(),
        help="Select which robot eye profile to run.",
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    """Start the robot eye app."""
    args = build_parser().parse_args(argv)
    RobotFaceApp(profile=get_profile(args.profile)).start()


if __name__ == "__main__":
    main()
