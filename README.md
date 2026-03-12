# Robot Eye Animation

A small Python desktop app that renders an eyes-only robot display in a compact `tkinter` window.

## Design Direction

The visual direction now follows `FluxGarage/RoboEyes` most closely.

- The art is centered on large screen eyes rather than a full cartoon face.
- The animation behavior focuses on idle life: looking around, blinking, squinting, and brief alert expressions.
- The target platforms are desktop only: Windows, macOS, and Linux.

Python is a reasonable choice for that scope because `tkinter` is bundled broadly, the app is lightweight, and no browser shell is required.

## Current Features

- eyes-only visor layout in a small desktop window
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
    └── main.py
```

## Run the App

From the project root:

```bash
python3 -m src
```

## Notes

- The window size is controlled by the `pixel_size` in `src/main.py`.
- The current work is focused on refining the eye art, not on adding a full head or body.
