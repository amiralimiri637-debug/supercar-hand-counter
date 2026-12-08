# Changelog

## v1.2.0 (2026-12-09)

- Fully English interface: on-screen text, gallery panel, terminal messages and code comments
- No bundled fonts: uses clean system fonts (Arial / Segoe UI / DejaVu) with a safe fallback
- Hand model auto-download on first run from the official Google MediaPipe URL (~8 MB, one time)
- Missing car photos no longer stop the app: a clean placeholder card is shown instead
- The repo no longer ships photo/font/model binaries, so it stays small and clone-friendly
- Removed the Persian README — the whole project is now English-only

## v1.1.0

- Two-hand support: count up to 10 fingers (10 supercars)
- Secret easter egg: a hidden Lamborghini Veneno appears when you make a fist
- Photo snapshot: press S to save the current frame to `captures/`
- Smooth cross-fade transition when cars change
- New cars: Aston Martin, Audi R8, Mercedes-AMG GT, Nissan GT-R, Koenigsegg
- GitHub-ready packaging: bilingual README with badges, MIT license, changelog

## v1.0.0

- First release
- Finger counting (0-5) with MediaPipe Hand Landmarker (Tasks API)
- 5 real supercar photos in a minimal white gallery panel
- Hand skeleton overlay with orange fingertips
- Live FPS and finger-count chips
- Count stabilizer
- Persian UI with Vazirmatn font (Raqm + reshaper/bidi fallback)
- Works fully offline (bundled hand_landmarker.task model)
