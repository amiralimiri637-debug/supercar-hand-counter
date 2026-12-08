# -*- coding: utf-8 -*-
"""
Supercar Hand Counter  (v1.2.0)
----------------------------------------------------------------------
Show your hand to the webcam; a real supercar appears for every number
of raised fingers (even with both hands, up to 10).

Features:
- Two hands at once, 0-10 fingers, 10 cars
- Secret car easter egg when you make a fist
- Save a snapshot with the S key
- Smooth cross-fade when cars change
- Hand skeleton, live FPS, clean minimal English UI

First run: the hand model is downloaded automatically (~8 MB, one time).
Missing car photos show a clean placeholder card until you add your own.

Run:    python supercar_counter.py
Help:   python supercar_counter.py --help
"""

import argparse
import datetime
import math
import os
import sys
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ------------------------------------------------------------------
# Paths and settings
# ------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
ASSETS = BASE_DIR / "assets"
MODEL_PATH = ASSETS / "models" / "hand_landmarker.task"
CARS_DIR = ASSETS / "cars"
CAPTURES_DIR = BASE_DIR / "captures"

# Official MediaPipe model (downloaded automatically on the first run)
MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
             "hand_landmarker/float16/1/hand_landmarker.task")

WINDOW_W, WINDOW_H = 1280, 720
VIDEO_W, VIDEO_H = 960, 720
PANEL_W = WINDOW_W - VIDEO_W          # 320

PH_W, PH_H = 280, 186                 # car photo size inside the card
CARD_MARGIN = 10                      # shadow margin around the car card
FADE_SECONDS = 0.22                   # cross-fade duration when cars change
TOAST_SECONDS = 1.5                   # how long the "Saved!" message stays
MAX_FINGERS = 10                      # counting cap (two hands)

# Colors (RGB)
COLOR_TEXT_DARK = (17, 24, 39)        # #111827
COLOR_TEXT_GRAY = (107, 114, 128)     # #6B7280
COLOR_TEXT_LIGHT = (156, 163, 175)    # #9CA3AF
COLOR_BORDER = (229, 231, 235)        # #E5E7EB
COLOR_PH_BG = (243, 244, 246)         # #F3F4F6
COLOR_BADGE_BG = (249, 250, 251)      # #F9FAFB

# Fingertip markers on the video image (BGR: orange)
COLOR_ACCENT_BGR = (11, 158, 245)

# Standard hand-skeleton connections (21 landmarks)
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),           # thumb
    (0, 5), (5, 6), (6, 7), (7, 8),           # index
    (5, 9), (9, 10), (10, 11), (11, 12),      # middle
    (9, 13), (13, 14), (14, 15), (15, 16),    # ring
    (13, 17), (17, 18), (18, 19), (19, 20),   # pinky
    (0, 17),                                   # wrist to pinky base
]

# One car per finger count (1 to 10)
CARS = {
    1: dict(file="car_1.jpg", name="Lamborghini Aventador", sub="Yellow"),
    2: dict(file="car_2.jpg", name="Ferrari", sub="Red"),
    3: dict(file="car_3.jpg", name="Bugatti Chiron", sub="Blue"),
    4: dict(file="car_4.jpg", name="McLaren 720S", sub="Orange"),
    5: dict(file="car_5.jpg", name="Porsche 911 Carrera", sub="White"),
    6: dict(file="car_6.jpg", name="Aston Martin", sub="Green"),
    7: dict(file="car_7.jpg", name="Audi R8", sub="Grey"),
    8: dict(file="car_8.jpg", name="Mercedes-AMG GT", sub="Silver"),
    9: dict(file="car_9.jpg", name="Nissan GT-R", sub="Blue"),
    10: dict(file="car_10.jpg", name="Koenigsegg", sub="Black"),
}

# Secret car for the fist pose (easter egg)
SECRET_CAR = dict(file="secret.jpg", name="Lamborghini Veneno", sub="Secret easter egg")

try:
    import mediapipe as mp
except ImportError:
    mp = None


# ------------------------------------------------------------------
# Fonts: clean system fonts with a safe fallback (Windows / macOS / Linux)
# ------------------------------------------------------------------
_FONT_CANDIDATES = {
    True: [   # bold
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/calibrib.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ],
    False: [  # regular
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/calibri.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ],
}


class Fonts:
    """Loads the first available system font and caches every size."""

    def __init__(self):
        self._cache = {}

    def get(self, size, bold=False):
        key = (size, bold)
        if key not in self._cache:
            font = None
            for path in _FONT_CANDIDATES[bool(bold)]:
                try:
                    font = ImageFont.truetype(path, size)
                    break
                except Exception:
                    continue
            if font is None:
                font = ImageFont.load_default()
            self._cache[key] = font
        return self._cache[key]


# ------------------------------------------------------------------
# Hand model: downloaded automatically on the very first run
# ------------------------------------------------------------------
def _download_progress(count, block_size, total_size):
    if total_size > 0:
        percent = min(100, int(count * block_size * 100 / total_size))
        if percent >= _download_progress.last_reported + 10:
            _download_progress.last_reported = percent
            print(f"  {percent}%")
            sys.stdout.flush()


_download_progress.last_reported = 0


def ensure_model():
    """Returns True when the hand model file exists (downloads it if needed)."""
    if MODEL_PATH.exists():
        return True
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    print("First run: downloading the hand tracking model (~8 MB, one time only)...")
    _download_progress.last_reported = 0
    tmp_path = str(MODEL_PATH) + ".part"
    try:
        import urllib.request
        urllib.request.urlretrieve(MODEL_URL, tmp_path, _download_progress)
        os.replace(tmp_path, str(MODEL_PATH))
        print("Model downloaded OK -> " + str(MODEL_PATH))
        return True
    except Exception as exc:
        print("Download failed:", exc)
        print("You can do it manually: open this address in a browser,")
        print("  " + MODEL_URL)
        print("and save the file as:")
        print("  " + str(MODEL_PATH))
        try:
            os.remove(tmp_path)
        except OSError:
            pass
        return False


# ------------------------------------------------------------------
# Finger counting algorithm
# ------------------------------------------------------------------
def _angle(a, b, c):
    """Angle between vectors b->a and b->c, in degrees."""
    v1x, v1y = a[0] - b[0], a[1] - b[1]
    v2x, v2y = c[0] - b[0], c[1] - b[1]
    dot = v1x * v2x + v1y * v2y
    norm = math.hypot(v1x, v1y) * math.hypot(v2x, v2y)
    if norm == 0:
        return 180.0
    cosang = max(-1.0, min(1.0, dot / norm))
    return math.degrees(math.acos(cosang))


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def count_fingers(lm):
    """Counts raised fingers (0-5) from the 21 hand landmarks.

    Four fingers (index to pinky): if the PIP joint angle is close to
    180 degrees, the finger is straight and counted as raised.
    Thumb: raised when its tip is farther from the pinky base than the
    joints behind it. Both checks are rotation invariant.
    """
    count = 0
    for mcp, pip, tip in [(5, 6, 8), (9, 10, 12), (13, 14, 16), (17, 18, 20)]:
        if _angle(lm[mcp], lm[pip], lm[tip]) > 160.0:
            count += 1
    if _dist(lm[4], lm[17]) > max(_dist(lm[3], lm[17]), _dist(lm[2], lm[17])):
        count += 1
    return count


class StableState:
    """State stabilizer (hand presence + finger count).

    A new state is accepted only after it repeats for a few frames in
    a row, so cars and the number never flicker.
    """

    def __init__(self, need=3):
        self.need = need
        self.last_raw = None
        self.streak = 0
        self.value = (False, 0)

    def update(self, raw):
        if raw == self.last_raw:
            self.streak += 1
        else:
            self.last_raw = raw
            self.streak = 1
        if self.streak >= self.need and raw != self.value:
            self.value = raw
        return self.value


# ------------------------------------------------------------------
# Hand detection with the MediaPipe Tasks API
# ------------------------------------------------------------------
class HandDetector:
    def __init__(self, model_path, running_mode="VIDEO", num_hands=2):
        if mp is None:
            raise ImportError("mediapipe is not installed. Run: pip install -r requirements.txt")
        from mediapipe.tasks import python as mp_tasks
        from mediapipe.tasks.python import vision

        mode = vision.RunningMode.VIDEO if running_mode == "VIDEO" else vision.RunningMode.IMAGE
        options = vision.HandLandmarkerOptions(
            base_options=mp_tasks.BaseOptions(model_asset_path=str(model_path)),
            running_mode=mode,
            num_hands=num_hands,
            min_hand_detection_confidence=0.6,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self._detector = vision.HandLandmarker.create_from_options(options)
        self._mode = running_mode

    def detect(self, frame_bgr, ts_ms=0):
        """Takes a BGR frame and returns a list of hands.
        Each hand is a list of 21 landmarks with pixel coordinates."""
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=np.ascontiguousarray(rgb),
        )
        if self._mode == "VIDEO":
            result = self._detector.detect_for_video(image, int(ts_ms))
        else:
            result = self._detector.detect(image)

        h, w = frame_bgr.shape[:2]
        hands = []
        if result.hand_landmarks:
            for lms in result.hand_landmarks:
                hands.append([(p.x * w, p.y * h) for p in lms])
        return hands


# ------------------------------------------------------------------
# Image helpers
# ------------------------------------------------------------------
def cover_crop_bgr(img, tw, th):
    """Resize keeping the aspect ratio, then center-crop to exactly tw x th."""
    h, w = img.shape[:2]
    scale = max(tw / w, th / h)
    nw, nh = max(tw, int(round(w * scale))), max(th, int(round(h * scale)))
    interp = cv2.INTER_AREA if scale < 1 else cv2.INTER_LANCZOS4
    img = cv2.resize(img, (nw, nh), interpolation=interp)
    x = (nw - tw) // 2
    y = (nh - th) // 2
    return img[y:y + th, x:x + tw].copy()


def make_missing_photo(car, w, h, fonts):
    """Placeholder image shown while the real car photo file is missing."""
    img = Image.new("RGB", (w, h), COLOR_PH_BG)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([1, 1, w - 2, h - 2], radius=12,
                        outline=COLOR_BORDER, width=2)
    d.text((w // 2, h // 2 - 16), car["name"], font=fonts.get(15, bold=True),
           fill=COLOR_TEXT_GRAY, anchor="mm")
    d.text((w // 2, h // 2 + 10), "Add this file to", font=fonts.get(11),
           fill=COLOR_TEXT_LIGHT, anchor="mm")
    d.text((w // 2, h // 2 + 27), "assets/cars/" + car["file"], font=fonts.get(11),
           fill=COLOR_TEXT_LIGHT, anchor="mm")
    return cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2BGR)


def rounded_mask(size, radius):
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, size[0] - 1, size[1] - 1], radius=radius, fill=255
    )
    return mask


def make_car_card(photo_bgr, w, h, margin):
    """Car card with rounded corners, light border and a soft shadow."""
    tw, th = w + 2 * margin, h + 2 * margin
    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))

    # Soft shadow
    shadow = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        [margin - 2, margin + 3, margin + w + 2, margin + h + 5],
        radius=13, fill=(0, 0, 0, 55),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(7))
    canvas.alpha_composite(shadow)

    # Photo with rounded corners
    photo = Image.fromarray(cv2.cvtColor(photo_bgr, cv2.COLOR_BGR2RGB))
    canvas.paste(photo, (margin, margin), rounded_mask((w, h), 12))

    # Thin border
    ImageDraw.Draw(canvas).rounded_rectangle(
        [margin, margin, margin + w - 1, margin + h - 1],
        radius=12, outline=COLOR_BORDER + (255,), width=1,
    )
    return canvas


def make_placeholder_card(w, h, margin, fonts):
    """Empty card shown when no hand is in front of the camera."""
    tw, th = w + 2 * margin, h + 2 * margin
    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle(
        [margin, margin, margin + w - 1, margin + h - 1],
        radius=12, fill=COLOR_PH_BG + (255,), outline=COLOR_BORDER + (255,), width=1,
    )
    d.text((tw // 2, th // 2 - 12), "Show your hand", font=fonts.get(17),
           fill=COLOR_TEXT_LIGHT + (255,), anchor="mm")
    d.text((tw // 2, th // 2 + 16), "and the cars appear", font=fonts.get(13),
           fill=COLOR_TEXT_LIGHT + (255,), anchor="mm")
    return canvas


# ------------------------------------------------------------------
# Gallery panel (left of the camera image) with the cross-fade effect
# ------------------------------------------------------------------
class GalleryPanel:
    def __init__(self, fonts, width, height):
        self.fonts = fonts
        self.w, self.h = width, height

        self.cards = {}
        for k, v in CARS.items():
            self.cards[(True, k)] = (make_car_card(v["photo"], PH_W, PH_H, CARD_MARGIN),
                                     v["name"], v["sub"], COLOR_TEXT_DARK)
        self.cards[(True, 0)] = (make_car_card(SECRET_CAR["photo"], PH_W, PH_H, CARD_MARGIN),
                                 SECRET_CAR["name"], SECRET_CAR["sub"], COLOR_TEXT_DARK)
        self.cards[(False, 0)] = (make_placeholder_card(PH_W, PH_H, CARD_MARGIN, fonts),
                                  "Waiting for your hand", "", COLOR_TEXT_LIGHT)

        self._bg = self._build_static_bg()
        self._last_key = (False, 0)
        self._fade = None   # (previous key, new key, start time)

    def _build_static_bg(self):
        img = Image.new("RGB", (self.w, self.h), (255, 255, 255))
        d = ImageDraw.Draw(img)

        # Panel header
        d.text((self.w // 2, 36), "SUPERCAR GALLERY",
               font=self.fonts.get(20, bold=True), fill=COLOR_TEXT_DARK, anchor="mm")

        # Divider lines below the header and above the bottom bar
        d.line([(20, 64), (self.w - 20, 64)], fill=COLOR_BORDER, width=1)
        d.line([(20, 668), (self.w - 20, 668)], fill=COLOR_BORDER, width=1)

        # Finger-count circle
        cx, cy, r = self.w // 2, 470, 46
        d.ellipse([cx - r, cy - r, cx + r, cy + r],
                  fill=COLOR_BADGE_BG, outline=COLOR_BORDER, width=2)

        # Label under the circle
        d.text((cx, 544), "FINGERS", font=self.fonts.get(13),
               fill=COLOR_TEXT_GRAY, anchor="mm")

        # Key hints (bottom bar)
        d.text((self.w - 24, 700), "Quit: Q | Photo: S",
               font=self.fonts.get(13), fill=COLOR_TEXT_GRAY, anchor="rm")
        return img

    def render(self, count, fps, hand_present):
        key = (bool(hand_present), max(0, min(int(count), MAX_FINGERS)))
        now = time.time()

        if key != self._last_key:
            self._fade = (self._last_key, key, now)
            self._last_key = key

        card_new, name_new, sub_new, color_new = self.cards[key]
        card = card_new
        name, sub, color = name_new, sub_new, color_new

        # Cross-fade between the previous state and the new one
        if self._fade is not None:
            from_key, to_key, t0 = self._fade
            p = (now - t0) / FADE_SECONDS
            if p >= 1.0 or from_key == to_key:
                self._fade = None
            else:
                card_old, name_old, sub_old, color_old = self.cards[from_key]
                card = Image.blend(card_old, card_new, p)
                if p >= 0.5:
                    name, sub, color = name_new, sub_new, color_new
                else:
                    name, sub, color = name_old, sub_old, color_old

        img = self._bg.copy()
        d = ImageDraw.Draw(img)
        img.paste(card, (CARD_MARGIN, 74), card)

        if name:
            d.text((self.w // 2, 316), name,
                   font=self.fonts.get(19, bold=True), fill=color, anchor="mm")
        if sub:
            d.text((self.w // 2, 346), sub,
                   font=self.fonts.get(14), fill=COLOR_TEXT_GRAY, anchor="mm")

        # Number inside the circle
        d.text((self.w // 2, 470), str(key[1]), font=self.fonts.get(40, bold=True),
               fill=COLOR_TEXT_DARK, anchor="mm")

        # Live FPS (left side of the bottom bar)
        d.text((24, 700), f"FPS: {int(round(fps))}", font=self.fonts.get(13),
               fill=COLOR_TEXT_GRAY, anchor="lm")

        return np.asarray(img)[:, :, ::-1].copy()  # RGB -> BGR


# ------------------------------------------------------------------
# Overlays on the camera image (count chip, FPS, saved message)
# ------------------------------------------------------------------
def _chip(pil, d, text, font, x, y, fill, text_fill):
    bb = d.textbbox((0, 0), text, font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.rounded_rectangle([x, y, x + w + 26, y + h + 18], radius=16, fill=fill)
    d.text((x + (w + 26) // 2, y + (h + 18) // 2), text, font=font,
           fill=text_fill, anchor="mm")
    return y + h + 34


def draw_video_chips(frame_bgr, count, fps, fonts, toast=None):
    pil = Image.fromarray(cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)).convert("RGBA")
    d = ImageDraw.Draw(pil)

    y = _chip(pil, d, f"{count} fingers",
              fonts.get(18, bold=True), 14, 14, (17, 24, 39, 215), (255, 255, 255, 255))
    y = _chip(pil, d, f"FPS: {int(round(fps))}",
              fonts.get(13), 14, y, (17, 24, 39, 170), (229, 231, 235, 255))
    if toast:
        _chip(pil, d, toast, fonts.get(14, bold=True), 14, y,
              (5, 122, 85, 215), (255, 255, 255, 255))   # dark green

    return cv2.cvtColor(np.asarray(pil.convert("RGB")), cv2.COLOR_RGB2BGR)


def draw_skeleton(frame_bgr, hands):
    """Hand skeletons: white lines + orange fingertips."""
    for pts in hands:
        p = [(int(round(x)), int(round(y))) for x, y in pts]
        for a, b in HAND_CONNECTIONS:
            cv2.line(frame_bgr, p[a], p[b], (255, 255, 255), 2, cv2.LINE_AA)
        for i in range(21):
            cv2.circle(frame_bgr, p[i], 3, (255, 255, 255), -1, cv2.LINE_AA)
        for tip in (4, 8, 12, 16, 20):
            cv2.circle(frame_bgr, p[tip], 6, COLOR_ACCENT_BGR, -1, cv2.LINE_AA)
    return frame_bgr


# ------------------------------------------------------------------
# Main app
# ------------------------------------------------------------------
class SupercarApp:
    def __init__(self, running_mode="VIDEO"):
        if not ensure_model():
            sys.exit("ERROR: the hand model is missing, so the app cannot start.")
        if not CARS_DIR.exists():
            CARS_DIR.mkdir(parents=True, exist_ok=True)

        self.fonts = Fonts()
        self._load_photos()

        self.panel = GalleryPanel(self.fonts, PANEL_W, WINDOW_H)
        self.detector = HandDetector(MODEL_PATH, running_mode=running_mode)
        self.stab = StableState(need=1 if running_mode == "IMAGE" else 3)
        self.fps = 30.0
        self._t_prev = None
        self._toast = None          # (message text, end time)
        CAPTURES_DIR.mkdir(exist_ok=True)

    def _load_photos(self):
        entries = [(k, CARS[k]) for k in sorted(CARS)] + [(0, SECRET_CAR)]
        for _, v in entries:
            path = CARS_DIR / v["file"]
            img = cv2.imread(str(path)) if path.exists() else None
            if img is None:
                print("Car photo not found (placeholder shown): " + str(path))
                v["photo"] = make_missing_photo(v, PH_W, PH_H, self.fonts)
            else:
                v["photo"] = cover_crop_bgr(img, PH_W, PH_H)

    def _update_fps(self):
        now = time.time()
        if self._t_prev is not None:
            dt = now - self._t_prev
            if dt > 0:
                self.fps = 0.9 * self.fps + 0.1 * (1.0 / dt)
        self._t_prev = now

    def _toast_text(self):
        if self._toast and time.time() < self._toast[1]:
            return self._toast[0]
        self._toast = None
        return None

    def save_snapshot(self, out_frame):
        """Saves the current frame into captures/ and shows a message."""
        name = "snapshot_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S") + ".jpg"
        path = CAPTURES_DIR / name
        cv2.imwrite(str(path), out_frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
        self._toast = ("Saved!", time.time() + TOAST_SECONDS)
        return path

    def process_frame(self, frame_bgr, mirror=True):
        """Processes one webcam frame and returns the final 1280x720 output."""
        self._update_fps()
        frame = cover_crop_bgr(frame_bgr, VIDEO_W, VIDEO_H)
        if mirror:
            frame = cv2.flip(frame, 1)

        hands = self.detector.detect(frame, time.time() * 1000)
        raw = min(sum(count_fingers(h) for h in hands), MAX_FINGERS)
        hand_present = len(hands) > 0
        present, count = self.stab.update((hand_present, raw))

        frame = draw_skeleton(frame, hands)
        frame = draw_video_chips(frame, count, self.fps, self.fonts,
                                 toast=self._toast_text())
        panel_bgr = self.panel.render(count, self.fps, hand_present=present)
        return cv2.hconcat([frame, panel_bgr]), count

    def run(self, source=0):
        cap = cv2.VideoCapture(source if isinstance(source, int) else str(source))
        if isinstance(source, int):
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        if not cap.isOpened():
            sys.exit("ERROR: could not open the camera. Make sure the webcam is "
                     "connected and not used by another app.")

        print("Show your hand to the camera: 1-10 fingers = 10 supercars!")
        print("Make a fist to see the secret car. Photo: S | Quit: Q or ESC")
        while True:
            ok, frame = cap.read()
            if not ok:
                print("ERROR: the camera frame stream stopped.")
                break
            out, count = self.process_frame(frame, mirror=True)
            cv2.imshow("Supercar Hand Counter", out)
            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), 27):
                break
            if key == ord("s"):
                path = self.save_snapshot(out)
                print("Saved:", path)
        cap.release()
        cv2.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser(
        description="Supercar Hand Counter - show fingers to the webcam, see supercars")
    parser.add_argument("--source", default="0",
                        help="webcam number (default 0) or path to a video file")
    args = parser.parse_args()

    source = int(args.source) if str(args.source).isdigit() else args.source
    SupercarApp(running_mode="VIDEO").run(source)


if __name__ == "__main__":
    main()
