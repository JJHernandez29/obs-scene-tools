# OBS Scene Tools

Build three holding screens, two transparent overlays and a set of chat and alert styles for a 2560 × 1440 stream. Each holding screen pairs a PNG with a local HTML page that animates a small status indicator. The pages support reduced motion and load their artwork from the same directory.

![Starting screen rendered with the standard theme](docs/starting.png)

## Preview and build

Use Python 3.10 or newer. The first command prints a plan without creating files or opening a scene collection.

```sh
python build_stream_package.py
python -m pip install -r requirements.txt
python build_stream_package.py --build --label STUDIO
```

The explicit build creates a new `build/` folder under the current working directory. It refuses to overwrite an existing folder. To keep several versions, run the script by its full path from a fresh working directory each time.

Open `build/starting.html` in a browser for a local preview. Keep each HTML page beside its matching PNG. For the original typography, use a system with Georgia Italic and Segoe UI installed. The standard theme falls back to Pillow's default font.

## Compose a scene

In OBS, add a local Browser Source for each HTML page. Set its size to the full canvas. Add transparent PNGs as Image Sources. All positions below use the top-left corner of a 2560 × 1440 canvas.

| Scene | Source order from bottom to top | Placement |
| --- | --- | --- |
| Starting soon | `starting.html`, `starting-chat-panel.png`, optional chat | Place the 696 × 250 chat widget at (212, 1014). |
| Gameplay | Game capture, camera, `gameplay-frame.png` | Fit the camera to 520 × 293 at (1976, 64). Keep the frame at full canvas size. |
| Break | `brb.html`, optional chat | Place a 640 × 760 chat widget at (1776, 400). |
| Ending | `ending.html` | Use the full canvas. |

The [styles](styles/) folder includes a compact starting chat style, a larger break chat style and two alternative Streamlabs alert styles. Apply one matching style at a time in the widget editor. The two chat styles expect a `#log` container.

## Optional photo themes

The [theme modules](themes/) preserve three additional 1920 × 1080 frame renderers. They need local photos and their original Windows fonts. Supply your own media in a local directory. Only the selected renderer opens the named inputs, and only after an explicit build.

| Theme | Required inputs | Frame range | Fonts |
| --- | --- | --- | --- |
| `minimal` | `1.jpg` through `11.jpg` | 0–791 at 24 fps | Georgia Italic, Bahnschrift |
| `artistic` | `1.jpg` through `11.jpg` | 0–527 at 24 fps | Bahnschrift, Impact, Georgia, Georgia Bold Italic, Segoe Print |
| `studio` | `cover.jpg`, `banner.jpg`, `avatar.png` | 0–359 at 30 fps | Arial Bold, Bahnschrift, Impact |

Run this command in a directory with no existing `build/` folder to render a still preview.

```sh
python build_stream_package.py --theme minimal --media media --frame 48 --build
```

The preview is saved as `build/minimal.png`. For programmatic use, each module's `make_renderer(media_path)` returns a function that accepts a frame index and returns a Pillow image.

## Privacy and scope

This edition separates graphic generation from OBS profile management. It never opens OBS, edits live scenes, starts an output or connects to a streaming account. Add any capture devices or account-specific browser widgets directly in OBS. Keep recordings, photos, generated graphics and exported settings outside source control.

## Checks

After installing Pillow, run `python -m unittest discover -s tests`. The tests exercise the dry run, label validation, output dimensions, file counts and refusal to replace an existing build.

## Development notes

The October 2026 photo themes and November 2026 holding screens began as scripts for individual stream layouts. This standalone edition separates the renderers from machine-specific scene settings and adds explicit builds and repeatable checks.
