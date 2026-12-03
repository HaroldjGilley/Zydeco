# Zydeco

A simple, single-purpose app: search YouTube for existing channel names.

## Usage

1. Open `index.html` in a browser (no build step, no server required).
2. Paste a free [YouTube Data API v3 key](https://console.cloud.google.com/apis/credentials) into the API key field (saved locally in your browser only).
3. Type a channel name into the search box and press **Search**.

Matching channels are listed with their thumbnail, name, and description — click any result to open it on YouTube.

## Memory Lane Coloring Studio

`memory-coloring-studio.html` builds personal memory coloring books for people living with dementia or Alzheimer's,
from family photos of people, homes, pets and places. It outputs a KDP-ready interior PDF and full-wrap cover PDF at 300 DPI.
Open the file in Chrome or Edge, or install the published artifact as a desktop app.

How photos become coloring pages with the AI artist (the default, for a professional look):
- Each photo is sent to OpenAI's image model (`gpt-image-2.6-sunburst`, edits endpoint), which redraws it as bold, closed-line coloring art
  that keeps the people, poses, glasses and setting. The prompt bans shading, texture, logos and printed writing, and asks for fewer shapes at later stages.
- The drawing is made in the exact shape of the picture box it prints in, with the whole photo fitted inside, so nobody is cropped out.
- The app then cleans the drawing: any border the model drew is removed, every line is thinned to its centre and redrawn with one round pen
  at an exact printed width (1.3 / 1.6 / 1.8 mm by stage, adjustable per page). The prompt asks for closed areas only, with no line ending in empty space.
  The picture frame prints at the same weight, so every shape is closed.
- The browser page cannot reach OpenAI, so calls run through `curl` in the installed desktop app (it asks once for permission to run programs).
  The person's API key is kept in `~/.memory-lane-studio/openai-auth.txt` on their own computer, never in the page or project file.
- Each drawing takes about a minute and is charged to the person's OpenAI account. Finished drawings are kept in the browser's storage and
  inside saved project files, so a photo is only paid for again when "Redraw this page" is pressed; "Previous drawing" goes back for free.
- The checklist reports pages not yet drawn, photos OpenAI declined, and pages with several spaces narrower than 3.5 mm.
- Sample pages are never sent. Without the desktop app or a key, pages fall back to the built-in drawing below.

Built-in line drawing (free; photos never leave the computer):
- The Informative Drawings "anime style" model (`ai/drawing.wasm`, MIT) draws the scene, after automatic tone correction for dark or faded prints.
- The UltraFace face detector (`ai/faces.wasm`, Apache-2.0) finds every face; each is redrawn from a close-up and blended in, so faces stay recognizable.
- The MediaPipe selfie segmentation model (`ai/segment.wasm`, Apache-2.0) finds the people, so each person gets one clean outline and the background can be calmed.
- The drawing is split into pen strokes. Busy texture (leaves, grass, printed shirts) is dropped, any stroke that runs alongside a kept stroke
  closer than the chosen line spacing is removed (crossings are kept), small gaps are bridged, loose ends are closed and stray short marks are removed.
  Every space between lines is at least the line spacing wide (3.2 / 4.5 / 6 mm for early / middle / later stage), sized for unsteady hands.
- Strokes are redrawn with a round pen at an exact printed width (0.9 / 1.2 / 1.5 mm by stage; adjustable per page).
- Drawing runs in background workers (`ai/worker.js`) and every finished drawing is kept in the browser's storage, so each photo is drawn once.
- The Export tab's "Ready to publish?" checklist flags unnamed pages, blurry photos, duplicates, samples and unfinished drawings.

Photo sharpener (every photo prints at 300 DPI or better):
- Any photo that would print under 300 DPI is enlarged once on the person's computer with Real-ESRGAN general x4v3
  (`ai/sharpen.wasm`, BSD-3-Clause, converted to ONNX), up to 4x, with a quarter of the plain enlargement mixed back so skin keeps its texture.
  The enlarged photo is kept in the project, so it is never redone. It runs in the background after photos are added, and export finishes any still pending.
- Each page remembers the picture its coloring page was drawn from (`artSrc`), so sharpening a photo, or replacing it with a sharper copy
  of the same picture, keeps the drawing: nothing is redrawn and nothing is charged again.
- Added photos keep up to 7000 px on the long side. The setting is "Sharpen photos to 300 DPI" under Print setup (on by default).
