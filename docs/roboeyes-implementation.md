# RoboEyes Reference Implementation

This document describes how the `roboeyes_ref` profile in this project was aligned with the upstream `FluxGarage/RoboEyes` library and how its motion model was adapted for smooth desktop rendering.

## Reference Source

The visual and motion reference was taken from:

- `references/RoboEyes/src/FluxGarage_RoboEyes.h`
- `references/RoboEyes/examples/i2c_SSD1306_Basics/i2c_SSD1306_Basics.ino`
- `references/RoboEyes/examples/spi_SSD1306_AnimationSequences/spi_SSD1306_AnimationSequences.ino`

The upstream library is header-only. Its core drawing model is:

- render on a `128x64` monochrome display
- draw two filled rounded rectangles as the base eyes
- animate by tweening current values toward target values every frame
- apply moods by masking the eye shapes with triangles and bottom overlays

## Files In This Port

- `src/profiles/roboeyes_ref.py`
- `src/profiles/base.py`
- `src/app.py`
- `tools/export_frames.py`

## Visual Port

The `roboeyes_ref` profile uses the same baseline eye geometry as the reference:

- eye width: `36`
- eye height: `36`
- border radius: `8`
- spacing between eyes: `10`
- canvas size: `128x64`

Expressions are implemented with the same primitive strategy as the upstream library:

- `tired`: top eyelids masked with opposing triangles
- `angry`: top eyelids masked with inverted opposing triangles
- `happy`: lower portion masked with a rounded rectangle
- `curious`: outer eye height grows when the gaze target reaches an edge

The triangle masking helper was added to `BaseEyeDesign` so the profile could reproduce the same eyelid cuts locally.

## Motion Port

The original app animated by swapping between coarse timed poses. That was good enough for the custom visor profile, but it did not match RoboEyes motion quality.

For `roboeyes_ref`, the app now uses a dedicated runtime animator:

- fixed update interval: `20 ms`
- mutable current state and next-target state
- per-frame tweening with midpoint interpolation, matching the upstream pattern
- automatic blinking and idle repositioning on randomized timers
- low-frequency expression changes built from the same RoboEyes shape system

The runtime starts with closed eyes and opens them smoothly, which mirrors the feel of the upstream examples.

## App Integration

Profiles can now provide an optional runtime animator through `create_runtime()`.

- Profiles without a runtime still use the existing queued `AnimationFrame` sequence model.
- `roboeyes_ref` provides a `RoboEyesRuntime`, so it updates continuously per tick.

This keeps the older `brain_fry` profile unchanged while letting the RoboEyes profile use a closer motion architecture.

## Headless Review Workflow

Because the local environment may not expose a GUI display server, `tools/export_frames.py` was added to render PNGs directly from profile output.

Examples:

```bash
python3 tools/export_frames.py --profile roboeyes_ref --preset default --preset angry
python3 tools/export_frames.py --profile roboeyes_ref --animate-frames 120 --output-dir artifacts/exports/runtime
```

This was used to inspect:

- startup opening frames
- idle movement
- edge-based curious motion
- angry, tired, happy, and blink shapes

## Verification

The implementation was validated by:

- compiling the changed Python modules with `python3 -m py_compile`
- exporting static PNG poses
- exporting longer animation sequences and checking representative frames visually

## Known Differences

This is a close desktop port, not a byte-for-byte clone of the Arduino library.

Differences that remain:

- rendering uses this project’s grid drawing helpers instead of Adafruit GFX
- the desktop app does not expose the full upstream public API yet
- some expression behavior is adapted to fit this app’s profile system

Even with those differences, the geometry, eyelid treatment, and smoothing model now follow the upstream implementation closely enough to use it as the design reference profile in this codebase.
