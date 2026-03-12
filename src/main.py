"""Module entrypoint for the robot face application."""

from __future__ import annotations

from .app import RobotFaceApp


def main() -> None:
    """Start the robot face app."""
    RobotFaceApp(pixel_size=8).start()


if __name__ == "__main__":
    main()
