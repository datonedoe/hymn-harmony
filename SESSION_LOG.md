# Session Log - Vietnamese Catholic Hymn Harmonizer

## Latest Session: January 17, 2026

**Detailed notes:** See `SESSION_NOTES.md` for comprehensive documentation.

## Project Overview

This repo contains **three parallel implementations** of a Vietnamese Catholic hymn harmonizer:

| Directory | Description | Status |
|-----------|-------------|--------|
| `claude-dangbanh/` | Claude-built implementation | Fully functional |
| `gemini-dangbanh/` | Gemini-built implementation | See its own SESSION_LOG.md |
| `openai-dangbanh/` | OpenAI-built implementation | Check directory for status |

## Quick Resume Guide

### To continue with Claude implementation:
```bash
cd claude-dangbanh
source .venv/bin/activate
python -m hymn_harmony.cli --help
```

### Test hymns available:
- `DangBanh.musicxml` - "Dâng Bánh" (simple hymn)
- `tua_lan_tram_huong.mscz` - "Tựa Làn Trầm Hương" (full MuseScore)
- `tua_lan_tram_huong-Organ-single-nochords.mxl` - Cleaned melody for re-harmonization

### Best output to evaluate:
`claude-dangbanh/test_output/TuaLanTramHuong_Choir_Organ.wav` (12 MB)
- Final refined SATB + Organ arrangement
- Consonant harmonization with proper MIDI dynamics

## What's Next

1. **Listen to the output WAV files** and evaluate harmonization quality
2. **Adjust** chord progressions or voice leading if needed
3. **Try more hymns** to test generalization
4. **Improve web UI** if command-line workflow is too cumbersome
