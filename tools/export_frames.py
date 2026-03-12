"""Render profile poses to PNG files without opening a GUI window."""

from __future__ import annotations

import argparse
import struct
import sys
import zlib
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.profiles import FacePose, get_profile


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export robot eye profile frames to PNG.")
    parser.add_argument("--profile", default="roboeyes_ref", help="Profile name to render.")
    parser.add_argument(
        "--preset",
        action="append",
        dest="presets",
        help="Preset pose to export. Repeat to export multiple presets. Defaults to 'default'.",
    )
    parser.add_argument("--output-dir", default="artifacts/exports", help="Directory for exported PNGs.")
    parser.add_argument("--scale", type=int, default=6, help="Pixel scaling factor for the output PNG.")
    parser.add_argument(
        "--animate-frames",
        type=int,
        default=0,
        help="Export a runtime animation sequence with the given number of frames.",
    )
    return parser.parse_args()


def chunk(name: bytes, payload: bytes) -> bytes:
    crc = zlib.crc32(name)
    crc = zlib.crc32(payload, crc)
    return struct.pack(">I", len(payload)) + name + payload + struct.pack(">I", crc & 0xFFFFFFFF)


def hex_to_rgb(color: str) -> tuple[int, int, int]:
    color = color.lstrip("#")
    return tuple(int(color[index:index + 2], 16) for index in (0, 2, 4))


def write_png(path: Path, art: list[list[str]], scale: int) -> None:
    height = len(art)
    width = len(art[0])
    rows: list[bytes] = []

    for row in art:
        scaled = b"".join(bytes(hex_to_rgb(color)) * scale for color in row)
        for _ in range(scale):
            rows.append(b"\x00" + scaled)

    raw = b"".join(rows)
    ihdr = struct.pack(">IIBBBBB", width * scale, height * scale, 8, 2, 0, 0, 0)
    png = b"".join(
        (
            b"\x89PNG\r\n\x1a\n",
            chunk(b"IHDR", ihdr),
            chunk(b"IDAT", zlib.compress(raw, level=9)),
            chunk(b"IEND", b""),
        )
    )
    path.write_bytes(png)


def build_presets(profile_name: str) -> dict[str, FacePose]:
    profile = get_profile(profile_name)
    design = profile.design
    base = profile.initial_pose()

    left_offset = -getattr(design, "LEFT_X_DEFAULT", 0)
    right_offset = getattr(design, "LEFT_X_MAX", 0) - getattr(design, "LEFT_X_DEFAULT", 0)
    up_offset = -getattr(design, "TOP_Y_DEFAULT", 0)
    down_offset = getattr(design, "TOP_Y_MAX", 0) - getattr(design, "TOP_Y_DEFAULT", 0)

    return {
        "default": base,
        "left": replace(base, gaze_x=left_offset, gaze_y=0),
        "right": replace(base, gaze_x=right_offset, gaze_y=0),
        "up": replace(base, gaze_x=0, gaze_y=up_offset),
        "down": replace(base, gaze_x=0, gaze_y=down_offset),
        "blink": replace(base, left_eye_open=0.03, right_eye_open=0.03, eye_mode="sleep"),
        "tired": replace(base, eye_mode="tired"),
        "angry": replace(base, eye_mode="angry"),
        "happy": replace(base, eye_mode="happy"),
    }


def main() -> None:
    args = parse_args()
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    profile = get_profile(args.profile)
    if args.animate_frames > 0:
        runtime = profile.create_runtime()
        if runtime is None:
            raise SystemExit(f"Profile '{args.profile}' does not provide a runtime animator")
        frame = runtime.initial_frame()
        for index in range(args.animate_frames):
            output_path = output_dir / f"{args.profile}-anim-{index:03d}.png"
            write_png(output_path, profile.render_pose(frame.pose), scale=max(1, args.scale))
            print(output_path)
            frame = runtime.advance()
        return

    presets = build_presets(args.profile)
    preset_names = args.presets or ["default"]

    for preset_name in preset_names:
        pose = presets[preset_name]
        art = profile.render_pose(pose)
        output_path = output_dir / f"{args.profile}-{preset_name}.png"
        write_png(output_path, art, scale=max(1, args.scale))
        print(output_path)


if __name__ == "__main__":
    main()
