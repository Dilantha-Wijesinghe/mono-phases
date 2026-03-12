# Robot Eye Animation

A small Python desktop app that renders profile-based robot eyes in a compact `tkinter` window.

## Design Direction

The app now supports multiple named profiles. Each profile owns its own art style, window resolution, pixel size, and idle behavior.

- `brain_fry` preserves the current custom neon visor design.
- `roboeyes_ref` moves closer to `FluxGarage/RoboEyes` with a tighter, more rectangular eye language.
- The target platforms are desktop only: Windows, macOS, and Linux.

Python is a reasonable choice for that scope because `tkinter` is bundled broadly, the app is lightweight, and no browser shell is required.

## Current Features

- eyes-only visor layout in a small desktop window
- profile-based rendering selected from the CLI
- randomized idle animation instead of a fixed loop
- blinking, double blinks, glances, squints, curious looks, and alert poses
- no third-party dependencies

## Project Structure

```text
.
├── README.md
└── src
    ├── __init__.py
    ├── __main__.py
    ├── app.py
    ├── canvas.py
    ├── expressions.py
    ├── main.py
    └── profiles
        ├── __init__.py
        ├── base.py
        ├── brain_fry.py
        └── roboeyes_ref.py
```

## Run the App

From the project root:

```bash
python3 -m src
```

Select a profile explicitly:

```bash
python3 -m src --profile brain_fry
python3 -m src --profile roboeyes_ref
```

## Notes

- `brain_fry` is the default when `--profile` is omitted.
- The window size now comes from the selected profile rather than a hard-coded value in `src/main.py`.
