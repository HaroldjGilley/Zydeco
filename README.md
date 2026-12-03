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
Photos never leave the computer. Open the file in Chrome or Edge, or install the published artifact as a desktop app.

How photos become coloring pages (AI line drawing, the default):
- The Informative Drawings "anime style" model (`ai/drawing.wasm`, MIT) draws the scene, after automatic tone correction for dark or faded prints.
- The UltraFace face detector (`ai/faces.wasm`, Apache-2.0) finds every face; each is redrawn from a close-up and blended in, so faces stay recognizable.
- The MediaPipe selfie segmentation model (`ai/segment.wasm`, Apache-2.0) finds the people, so each person gets one clean outline and the background can be calmed.
- The drawing is split into pen strokes. Busy texture (leaves, grass, printed shirts) is dropped, any stroke that runs alongside a kept stroke
  closer than the chosen line spacing is removed (crossings are kept), small gaps are bridged, loose ends are closed and stray short marks are removed.
  Every space between lines is at least the line spacing wide (3.2 / 4.5 / 6 mm for early / middle / later stage), sized for unsteady hands.
- Strokes are redrawn with a round pen at an exact printed width (0.9 / 1.2 / 1.5 mm by stage; adjustable per page).
- Drawing runs in background workers (`ai/worker.js`) and every finished drawing is kept in the browser's storage, so each photo is drawn once.
- The Export tab's "Ready to publish?" checklist flags unnamed pages, blurry photos, duplicates, samples and unfinished drawings.
