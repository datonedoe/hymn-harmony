# Vietnamese Catholic Hymn Harmonizer - Session Notes

**Last Session:** January 17, 2026

## What Was Built

A complete PDF-to-SATB pipeline for harmonizing Vietnamese Catholic hymns with OMR (Optical Music Recognition), harmonization engine, and multi-format output.

### Project Structure: `claude-dangbanh/`

```
claude-dangbanh/
├── hymn_harmony/
│   ├── core/
│   │   ├── chord_parser.py      # Parses chord symbols (Dm7, Gmaj7, etc.)
│   │   ├── voice_leading.py     # SATB voice leading with range/spacing validation
│   │   └── satb_voicer.py       # Generates SATB voicings from chords
│   ├── input/
│   │   └── omr_processor.py     # PDF/image to MusicXML via OMR (homr/oemer)
│   ├── output/
│   │   ├── midi_exporter.py     # Multi-format MIDI with church instrumentation
│   │   ├── pdf_generator.py     # Sheet music PDF with Vietnamese lyric support
│   │   └── audio_synth.py       # FluidSynth audio synthesis with organ soundfonts
│   ├── ui/
│   │   └── app.py               # Gradio web interface
│   └── cli.py                   # Command-line interface with 3 modes
├── tests/
│   ├── test_chord_parser.py     # Chord parsing unit tests
│   └── test_voice_leading.py    # Voice leading validation tests
└── requirements.txt             # Python dependencies
```

## Key Capabilities

1. **OMR Processing**: Convert PDF sheet music to MusicXML using `homr` or `oemer` libraries
2. **Chord Parsing**: Parse complex chord symbols including:
   - Extended chords (Gmaj7, Am7, Bm7, Cmaj7)
   - Secondary dominants (A7 as V7/V)
   - Borrowed chords from parallel minor (Cm, F)
   - Suspended chords (D7sus4)
   - Slash/inversion chords (G/B)
3. **SATB Voice Leading**: Proper voice ranges, spacing rules, smooth voice leading
4. **Multi-format Output**: MIDI, WAV audio, PDF sheet music

## Test Files Used

| File | Description |
|------|-------------|
| `DangBanh.musicxml` | "Dâng Bánh" hymn - tested OMR and basic pipeline |
| `DangBanh_ndv.pdf` | PDF source for OMR testing |
| `tua_lan_tram_huong.mscz` | "Tựa Làn Trầm Hương" MuseScore source |
| `tua_lan_tram_huong-Organ-single.mxl` | Simplified single-staff organ part |
| `tua_lan_tram_huong-Organ-single-nochords.mxl` | Chord symbols stripped for re-harmonization |

## Harmonization Approaches Tested

### 1. Basic SATB Harmonization
- Standard I-IV-V progressions
- Default voice leading constraints

### 2. Advanced Jazz-Influenced Harmonization
- Extended chords (maj7, m7)
- Secondary dominants
- Borrowed chords from parallel minor
- Tighter voice leading (max 7 semitone leaps)
- Baroque embellishments (passing tones)

### 3. Melody-Focused Arrangement
- Velocity-based dynamics: melody at 100, accompaniment at 55-70
- Waltz-style broken chord patterns for 3/4 time
- Accompaniment placed below melody register

### 4. Full 7-Part Arrangement (SATB + Organ)
- Soprano: velocity 95 (melody prominence)
- Alto/Tenor: velocity 60 (harmonic support)
- Bass: velocity 70 (foundation)
- Organ RH/LH/Pedal: velocity 45-65 (soft accompaniment)
- General MIDI: Choir Aahs (#52) + Church Organ (#19)

## Final Refined Version

**Key improvements in final harmonization:**
- Melody-aware chord selection (chord must contain melody pitch as chord tone)
- Voice leading limited to 4 semitone max leaps
- Proper voice doubling: alto=3rds/7ths, tenor=5ths/roots, bass=roots
- Volume balance: soprano 90, alto/tenor 55, bass 65, organ 45
- General MIDI Choir Aahs (#53) for SATB, Church Organ (#20) for organ

**Output files in `claude-dangbanh/test_output/`:**

| File | Size | Description |
|------|------|-------------|
| `TuaLanTramHuong_Choir_Organ.mid` | 5 KB | **Final refined** - 7-part SATB + Organ |
| `TuaLanTramHuong_Choir_Organ.wav` | 12 MB | Audio of final refined version |
| `TuaLanTramHuong_SATB_Organ.mid` | 5 KB | Previous 7-part attempt |
| `TuaLanTramHuong_SATB_advanced.mid` | 3 KB | SATB with velocity prominence |
| `TuaLanTramHuong_melody_focused.mid` | 2.5 KB | Melody-focused arrangement |
| `TuaLanTramHuong_advanced.mid` | 6 KB | Jazz chords + baroque embellishments |
| `TuaLanTramHuong_advanced.wav` | 72 MB | Full advanced harmonization audio |
| `TuaLanTramHuong_harmonized.*` | - | Basic harmonization (mid, wav, pdf) |
| `TuaLanTramHuong_satb.*` | - | Standard SATB (mid, pdf) |
| `DangBanh_*.mid/wav/pdf` | - | "Dâng Bánh" hymn outputs |

## Dependencies Installed

### Python (in virtual environment)
```bash
cd claude-dangbanh
source venv/bin/activate  # or create: python -m venv venv
pip install -r requirements.txt
```

Key packages: `music21`, `midiutil`, `fluidsynth`, `homr`, `oemer`

### System (via Homebrew)
```bash
brew install fluidsynth musescore
```

### Soundfont
- GeneralUser GS soundfont downloaded for audio synthesis

## Where We Left Off

1. **Complete pipeline validated** with "Tựa Làn Trầm Hương" Vietnamese hymn
2. **Refined harmonization** with consonant chord selection and proper MIDI dynamics
3. **Ready for user feedback** on harmonization quality

## Next Steps / Ideas

- [ ] Evaluate audio quality of refined harmonization
- [ ] Adjust chord progressions if dissonances remain
- [ ] Fine-tune volume balance based on listening tests
- [ ] Try different harmonization styles for different liturgical contexts
- [ ] Add more Vietnamese hymns to test generalization
- [ ] Improve OMR accuracy for handwritten scores
- [ ] Build out Gradio web interface for easier use

## Quick Start Commands

```bash
# Activate environment
cd claude-dangbanh
source venv/bin/activate

# Run CLI
python -m hymn_harmony.cli --help

# Run tests
pytest tests/

# Start web UI
python -m hymn_harmony.ui.app
```

## Notes on Vietnamese Hymn Processing

- MuseScore files (.mscz) need conversion to MusicXML first
- Use `mscore -o output.musicxml input.mscz` for conversion
- Multi-staff organ scores can be simplified to single melody line
- Chord symbols can be stripped for re-harmonization experiments
