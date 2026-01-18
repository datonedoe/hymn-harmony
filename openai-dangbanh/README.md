# openai-dangbanh

Scaffold for the hymn harmony pipeline (OCR -> cleanup -> harmony -> render -> playback).

## Layout
- `data/`: inputs and intermediate notation files (PDF, MusicXML)
- `outputs/`: rendered PDFs, MIDI, and audio
- `scripts/`: automation scripts (OCR, harmony, render)
- `web/`: simple in-browser MusicXML viewer

## Quick start (suggested)
0) Python venv
   - `python3 -m venv .venv`
   - `.venv/bin/pip install music21`
1) OCR PDF -> MusicXML
   - `scripts/ocr_to_musicxml.sh data/DangBanh_ndv.pdf data/score.musicxml`
   - If you want the raw MXL, use `data/score.mxl` instead.
2) Clean score in MuseScore
   - See `scripts/clean_score.md`
3) Harmony (placeholder pass-through for now)
   - `openai-dangbanh/.venv/bin/python scripts/harmonize.py data/score.musicxml data/score_harmony.musicxml --style rich7 --voicing satb`
4) Render outputs
   - `scripts/render.sh data/score_harmony.musicxml outputs`
5) Web viewer
   - Open `web/index.html` and load `data/score.musicxml`

## Notes
- The harmony generator uses a simple measure-level chord plan with basic SATB voice leading.
- Add `web/verovio-toolkit.js` to enable MusicXML rendering in-browser.
- For better lyric OCR, ensure Tesseract languages are installed (e.g., `eng`, `vie`)
  and `TESSDATA_PREFIX` points to your tessdata directory (often `/opt/homebrew/share/tessdata`).
