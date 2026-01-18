# Session Log - January 17, 2026

## Goal
Create a system to auto-harmonize Vietnamese hymns (from PDF or MusicXML) into a "church-y" 4-part SATB style suitable for organ or choir.

## Achievements

### 1. Project Structure (`gemini-dangbanh/`)
We established a dedicated workspace independent of previous LLM attempts.
- **`src/harmonizer.py`**: The core engine.
    - **Features**: 
        - Functional Harmony analysis (I, IV, V detection).
        - **Voice Leading**: Minimizes movement between chords for a smooth, chorale-like sound.
        - **Minor Key Support**: Correctly handles Harmonic Minor (Major V in minor keys) which is crucial for the "church" sound.
        - **Voice Ranges**: Keeps Alto/Tenor/Bass in singable ranges.
- **`src/text_parser.py`**: A fallback input method allowing users to type notes as text if OMR fails.

### 2. Workflows Established
We identified that direct PDF OMR by the LLM is unreliable ("blindness"). The working solutions are:

**Workflow A: MusicXML Input (Recommended)**
1.  Convert PDF to `.musicxml` or `.mxl` using MuseScore/ScanScore.
2.  Run: `python3 gemini-dangbanh/main.py path/to/file.musicxml -o gemini-dangbanh/output`

**Workflow B: Text Input (Fallback)**
1.  Write notes in a `.txt` file (see `gemini-dangbanh/nhu_hat_mien.txt` for format).
2.  Run: `python3 gemini-dangbanh/main.py path/to/file.txt -o gemini-dangbanh/output`

### 3. Successful Harmonizations
We successfully generated SATB MIDI and Sheet Music for:
1.  **Dâng Bánh (Nguyễn Duy Vi)**:
    - *Method*: Manual reconstruction via `src/reconstruct_melody.py`.
    - *Output*: `gemini-dangbanh/output/DangBanh_Reconstructed_harmonized.mid`
2.  **Như Hạt Miến (Lm. Thành Tâm)**:
    - *Method*: Text Input (`nhu_hat_mien.txt`).
    - *Output*: `gemini-dangbanh/output/nhu_hat_mien_harmonized.mid`
3.  **Tựa Làn Trầm Hương**:
    - *Method*: MusicXML Input (`tua_lan_tram_huong-Organ-single-nochords.mxl`).
    - *Output*: `gemini-dangbanh/output/tua_lan_tram_huong-Organ-single-nochords_harmonized.mid`

## Next Steps / To Do
- **Organ Specifics**: Currently outputs 4 distinct voices. Could be refined to export specifically for Grand Staff (Piano/Organ) + Pedal.
- **Chord Refinement**: Add support for 7th chords (V7) and inversions to make the bass line more melodic (stepwise motion).
- **UI**: A simple drag-and-drop web UI could replace the CLI.

## How to Resume
1.  Activate environment (ensure `music21`, `mido` are installed).
2.  To harmonize a new song, convert it to MusicXML.
3.  Run the `main.py` script.
