# Supercar Hand Counter

<p align="center">
  <b>Show your hand to the webcam — a real supercar appears for every finger you raise.</b><br>
  Raise both hands and count up to 10. Make a fist... and a secret car shows up.
</p>

<p align="center">
  <a href="#features">Features</a> |
  <a href="#installation">Installation</a> |
  <a href="#how-it-works">How it works</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.9%2B-blue" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="License">
  <img src="https://img.shields.io/badge/OpenCV-4.x-red" alt="OpenCV">
  <img src="https://img.shields.io/badge/MediaPipe-Hand%20Landmarker-orange" alt="MediaPipe">
</p>

<!-- Pro tip: record a short GIF with your webcam (OBS / Win+G), save it as docs/demo.gif
     and add this under the title:
     <img src="docs/demo.gif" width="760" alt="demo"> -->

## Why this repo?

A small, fun computer-vision toy: MediaPipe tracks 21 landmarks on your hand, a
rotation-invariant joint-angle algorithm counts the raised fingers, and a clean minimal
gallery swaps in a supercar photo with a smooth fade — one car per finger count,
from 1 to 10, plus one hidden easter egg. Great as a weekend CV project, a demo for
students, or just to show off in front of friends.

## Features

- Counts 0-10 fingers (both hands at once) with Google's Hand Landmarker
- 10 supercars + 1 secret easter egg for a fist
- Works out of the box: the hand model is downloaded automatically on the first run,
  and missing car photos simply show a clean placeholder card
- Minimal white gallery panel with soft shadows and rounded corners
- Hand skeleton overlay with orange fingertip markers
- Live FPS and finger-count chips
- Count stabilizer (no flickering between cars)
- Smooth cross-fade when cars change
- Save the current frame as a photo with one key
- Fully English UI with clean system fonts (no extra font packages needed)

## Car table

| Fingers | Car |
|--------:|-----|
| 1 | Lamborghini Aventador (yellow) |
| 2 | Ferrari (red) |
| 3 | Bugatti Chiron (blue) |
| 4 | McLaren 720S (orange) |
| 5 | Porsche 911 Carrera (white) |
| 6 | Aston Martin (green) |
| 7 | Audi R8 (grey) |
| 8 | Mercedes-AMG GT (silver) |
| 9 | Nissan GT-R (blue) |
| 10 | Koenigsegg (black) |
| 0 (fist) | Lamborghini Veneno — secret easter egg |

## Installation

Python 3.9+ (64-bit) is required.

```bash
# 1) clone
git clone https://github.com/amiralimiri637-debug/supercar-hand-counter.git
cd supercar-hand-counter

# 2) create a virtual environment (recommended)
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux / macOS:
source venv/bin/activate

# 3) install dependencies
pip install -r requirements.txt
```

## Run

```bash
python supercar_counter.py
```

On the very first run the app downloads the hand tracking model (~8 MB) from the
official Google MediaPipe site and saves it to `assets/models/`. This happens once;
after that everything runs offline.

The window is 1280x720: the mirrored webcam with the hand skeleton on the left,
the car gallery panel on the right.

| Key | Action |
|-----|--------|
| `S` | Save the current frame to `captures/` |
| `Q` / `ESC` | Quit |

You can also run on a video file or a different camera:

```bash
python supercar_counter.py --source 1                    # second camera
python supercar_counter.py --source my_video.mp4         # video file
```

## Add your own car photos (optional)

The app runs without any photos: each missing photo shows a clean placeholder card
with the expected file name. To see real cars, put your own images in `assets/cars/`
with exactly these names:

```
car_1.jpg  car_2.jpg  car_3.jpg ... car_10.jpg  secret.jpg
```

Any size works — the app crops the photo to fit. `secret.jpg` is the surprise shown
when you make a fist. Please only use photos you have the right to use; this repo
does not ship any car photos.

## How it works

The `hand_landmarker.task` model (downloaded on the first run) returns 21 landmarks
per hand. For the four fingers, the angle at the PIP joint (between MCP and TIP) is
computed; an angle close to 180 degrees means the finger is straight. For the thumb,
the distance from the tip to the pinky base is compared with the distances of the
joints behind it. Both checks are rotation invariant and work for either hand.
A state stabilizer accepts a new count only after it repeats for a few frames,
so cars never flicker.

## Project structure

```
supercar-hand-counter/
├── supercar_counter.py       main app
├── requirements.txt
├── LICENSE
└── assets/
    ├── models/               hand_landmarker.task lands here (auto-download)
    └── cars/                 your car photos go here (optional)
        └── README.txt        naming guide
```

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `ModuleNotFoundError: No module named 'cv2'` | Run `python -m pip install -r requirements.txt` in the same Python you run the app with |
| Camera does not open | Close other apps using the webcam, or try `--source 1` |
| Hand not detected | Keep 30-80 cm from the camera with decent lighting; show the full palm |
| Fingers counted wrongly | Spread your fingers; touching fingers may confuse the joints |
| Model download failed (no internet) | Download `hand_landmarker.task` yourself (the app prints the link) and save it to `assets/models/` |
| Placeholder cards instead of cars | That is normal without photos — add `car_1.jpg` ... `secret.jpg` to `assets/cars/` |

## Making changes from your own computer

The repo lives at [github.com/amiralimiri637-debug/supercar-hand-counter](https://github.com/amiralimiri637-debug/supercar-hand-counter).
Clone it, edit, commit and push:

```bash
git clone https://github.com/amiralimiri637-debug/supercar-hand-counter.git
cd supercar-hand-counter
# ... edit files ...
git add .
git commit -m "Describe your change"
git push
```

Things that help people find and understand the repo (all optional, nothing fake):

1. Add topics in the About section: `python` `opencv` `mediapipe` `computer-vision` `hand-tracking` `finger-counter`
2. Record a 15-30 second GIF of yourself switching cars and put it in `docs/demo.gif`,
   then add it under the title (the commented snippet above).
3. In repo Settings, upload a screenshot as the social preview image.

## Roadmap

- [ ] Camera shutter sound when a car appears
- [ ] Portrait/selfie mode with the car parked behind you
- [ ] Multiplayer challenge: who counts fastest
- [ ] Web version (MediaPipe Tasks JS)

## Contributing

PRs are welcome! For big changes please open an issue first.

## Credits & licenses

- Code: MIT (see [LICENSE](LICENSE))
- Hand tracking model `hand_landmarker.task`: Google MediaPipe, Apache License 2.0
  (downloaded at runtime from Google's official model site — nothing is bundled here)
- Car photos: NOT included in this repo. You add your own images and you are
  responsible for having the rights to use them.

## License

[MIT](LICENSE)
