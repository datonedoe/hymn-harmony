# Gemini DangBanh - Hymn Harmonizer

This project converts simple hymn melodies (MusicXML or Text) into full 4-part (SATB) church-style harmonizations.

## Quick Start

1.  **Install Dependencies**:
    ```bash
    pip install -r gemini-dangbanh/requirements.txt
    ```

2.  **Run Harmonizer**:
    ```bash
    # For MusicXML files (Best results)
    python3 gemini-dangbanh/main.py path/to/your_song.musicxml -o gemini-dangbanh/output

    # For Text files (Simple format)
    python3 gemini-dangbanh/main.py gemini-dangbanh/nhu_hat_mien.txt -o gemini-dangbanh/output
    ```

3.  **Check Output**:
    Results (MIDI and MusicXML) are saved in `gemini-dangbanh/output/`.

## Input Formats

### MusicXML (`.musicxml`, `.mxl`)
Export your melody from MuseScore, Finale, or Sibelius. Ensure it has a Key Signature defined.

### Text Format (`.txt`)
Create a text file with the following structure:
```text
KEY: G Minor
TIME: 2/4
# NoteName Duration (in quarter notes)
D4 0.5
G4 1.0
...
```

## Features
- **Church Style Harmony**: Prioritizes Functional Harmony (I, IV, V).
- **Voice Leading**: Minimizes leaps in inner voices (Alto/Tenor).
- **Minor Key Support**: Automatically handles Harmonic Minor for proper cadences.