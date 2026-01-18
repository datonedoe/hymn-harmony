#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path
from typing import Iterable, List, Optional, Tuple

from music21 import (
    chord,
    converter,
    instrument,
    key as m21key,
    meter,
    note,
    pitch as m21pitch,
    roman,
    stream,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate harmony for a MusicXML score.")
    parser.add_argument("input", help="Input MusicXML file")
    parser.add_argument("output", help="Output MusicXML file")
    parser.add_argument(
        "--style",
        default="rich7",
        choices=["rich7", "simple", "gospel"],
        help="Harmony style preset",
    )
    parser.add_argument(
        "--voicing",
        default="satb",
        choices=["satb", "ensemble"],
        help="Voicing mode",
    )
    parser.add_argument("--key", default=None, help="Override key (e.g., C, Eb, F#)")
    parser.add_argument(
        "--melody-part-index",
        type=int,
        default=0,
        help="Index of the melody part to harmonize",
    )
    return parser.parse_args()

VOICE_RANGES = {
    "soprano": ("C4", "A5"),
    "alto": ("G3", "D5"),
    "tenor": ("C3", "A4"),
    "bass": ("E2", "C4"),
}


def analyze_key(score: stream.Score, override: Optional[str]) -> m21key.Key:
    if override:
        return m21key.Key(override)
    try:
        return score.analyze("key")
    except Exception:
        return m21key.Key("C")


def get_melody_part(score: stream.Score, index: int) -> stream.Part:
    parts = score.parts
    if not parts:
        raise ValueError("No parts found in the input score.")
    if index < 0 or index >= len(parts):
        raise ValueError(f"Melody part index out of range: {index}")
    return parts[index]


def find_first_melody_pitch(measure: stream.Measure) -> Optional[note.Note]:
    for element in measure.recurse().notes:
        if isinstance(element, note.Note):
            return element
    return None


def build_roman_candidates(style: str) -> List[str]:
    if style == "simple":
        return ["I", "vi", "ii", "V", "IV", "iii"]
    if style == "gospel":
        return ["I7", "vi7", "ii7", "V7", "IV7", "V7", "I7"]
    return ["I7", "vi7", "ii7", "V7", "IV7", "iii7", "viiø7"]


def choose_chord(
    key_obj: m21key.Key,
    melody_pitch: Optional[note.Note],
    measure_index: int,
    total_measures: int,
    style: str,
) -> chord.Chord:
    if total_measures >= 2 and measure_index == total_measures - 2:
        target_roman = "V7" if style != "simple" else "V"
        return chord.Chord(roman.RomanNumeral(target_roman, key_obj).pitches)
    if measure_index == total_measures - 1:
        target_roman = "I7" if style != "simple" else "I"
        return chord.Chord(roman.RomanNumeral(target_roman, key_obj).pitches)

    candidates = build_roman_candidates(style)
    melody_pc = melody_pitch.pitch.pitchClass if melody_pitch else None

    for rn in candidates:
        chord_pitches = roman.RomanNumeral(rn, key_obj).pitches
        if melody_pc is None:
            return chord.Chord(chord_pitches)
        if any(p.pitchClass == melody_pc for p in chord_pitches):
            return chord.Chord(chord_pitches)

    return chord.Chord(roman.RomanNumeral("I", key_obj).pitches)


def pitches_in_range(
    pitch_classes: Iterable[int],
    low: note.Note,
    high: note.Note,
) -> List[note.Note]:
    candidates: List[note.Note] = []
    for octave in range(low.pitch.octave - 1, high.pitch.octave + 2):
        for pc in pitch_classes:
            p = note.Note()
            p.pitch.pitchClass = pc
            p.pitch.octave = octave
            if low.pitch <= p.pitch <= high.pitch:
                candidates.append(p)
    return candidates


def choose_pitch(
    pitch_classes: Iterable[int],
    low: note.Note,
    high: note.Note,
    previous: Optional[note.Note],
    max_pitch: Optional[note.Note],
    prefer_high: bool,
) -> Optional[note.Note]:
    candidates = pitches_in_range(pitch_classes, low, high)
    if max_pitch:
        candidates = [c for c in candidates if c.pitch < max_pitch.pitch]
    if not candidates:
        return None

    if previous:
        candidates.sort(key=lambda p: abs(p.pitch.midi - previous.pitch.midi))
        return candidates[0]

    candidates.sort(key=lambda p: p.pitch.midi)
    return candidates[-1] if prefer_high else candidates[0]


def normalize_to_range(target: note.Note, low: note.Note, high: note.Note) -> note.Note:
    pitch_obj = m21pitch.Pitch(target.pitch.nameWithOctave)
    while pitch_obj < low.pitch:
        pitch_obj.octave += 1
    while pitch_obj > high.pitch:
        pitch_obj.octave -= 1
    return note.Note(pitch_obj)


def build_satb_measure(
    harmony_chord: chord.Chord,
    melody_note: Optional[note.Note],
    duration_quarter: float,
    previous_pitches: dict,
) -> Tuple[note.Note, note.Note, note.Note, note.Note]:
    ranges = {
        name: (note.Note(low), note.Note(high))
        for name, (low, high) in VOICE_RANGES.items()
    }

    chord_pcs = [p.pitchClass for p in harmony_chord.pitches]
    root_pc = harmony_chord.root().pitchClass if harmony_chord.root() else chord_pcs[0]

    if melody_note:
        soprano = normalize_to_range(melody_note, *ranges["soprano"])
    else:
        soprano = choose_pitch(
            chord_pcs,
            *ranges["soprano"],
            previous_pitches.get("soprano"),
            None,
            True,
        ) or note.Note("C4")

    alto = choose_pitch(
        chord_pcs,
        *ranges["alto"],
        previous_pitches.get("alto"),
        soprano,
        True,
    )
    tenor = choose_pitch(
        chord_pcs,
        *ranges["tenor"],
        previous_pitches.get("tenor"),
        alto,
        True,
    )
    bass = choose_pitch(
        [root_pc] + chord_pcs,
        *ranges["bass"],
        previous_pitches.get("bass"),
        tenor,
        False,
    )

    for voice, n in {
        "soprano": soprano,
        "alto": alto,
        "tenor": tenor,
        "bass": bass,
    }.items():
        if n is None:
            n = note.Note("C4")
        n.duration.quarterLength = duration_quarter
        previous_pitches[voice] = n

    return soprano, alto or note.Note("E4"), tenor or note.Note("C3"), bass or note.Note("C2")


def add_signature_elements(measure: stream.Measure, source_measure: stream.Measure, key_obj: m21key.Key) -> None:
    if source_measure.timeSignature:
        measure.insert(0, meter.TimeSignature(source_measure.timeSignature.ratioString))
    if source_measure.keySignature:
        measure.insert(0, source_measure.keySignature)
    else:
        measure.insert(0, m21key.KeySignature(key_obj.sharps))


def main() -> int:
    args = parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)

    if not input_path.exists():
        print(f"Input not found: {input_path}", file=sys.stderr)
        return 1

    score = converter.parse(str(input_path))
    key_obj = analyze_key(score, args.key)
    melody_part = get_melody_part(score, args.melody_part_index)

    measures = list(melody_part.getElementsByClass(stream.Measure))
    if not measures:
        print("No measures found in the melody part.", file=sys.stderr)
        return 1

    harmony_parts: List[stream.Part] = []
    previous_pitches = {"soprano": None, "alto": None, "tenor": None, "bass": None}

    if args.voicing == "satb":
        part_defs = [
            ("Soprano", instrument.Soprano()),
            ("Alto", instrument.Alto()),
            ("Tenor", instrument.Tenor()),
            ("Bass", instrument.Bass()),
        ]
        for name, inst in part_defs:
            part = stream.Part()
            part.id = name.lower()
            part.partName = name
            part.insert(0, inst)
            harmony_parts.append(part)
            score.append(part)
    else:
        part = stream.Part()
        part.id = "ensemble"
        part.partName = "Ensemble"
        part.insert(0, instrument.Piano())
        harmony_parts.append(part)
        score.append(part)

    for idx, measure in enumerate(measures):
        melody_note = find_first_melody_pitch(measure)
        harmony_chord = choose_chord(key_obj, melody_note, idx, len(measures), args.style)
        bar_duration = measure.barDuration if hasattr(measure, "barDuration") else None
        duration_quarter = (
            bar_duration.quarterLength if bar_duration else measure.duration.quarterLength
        )

        if args.voicing == "satb":
            soprano, alto, tenor, bass = build_satb_measure(
                harmony_chord, melody_note, duration_quarter, previous_pitches
            )
            notes_by_voice = [soprano, alto, tenor, bass]
            for part, voice_note in zip(harmony_parts, notes_by_voice, strict=True):
                new_measure = stream.Measure(number=measure.number)
                add_signature_elements(new_measure, measure, key_obj)
                new_measure.insert(0, voice_note)
                part.append(new_measure)
        else:
            new_measure = stream.Measure(number=measure.number)
            add_signature_elements(new_measure, measure, key_obj)
            harmony_chord.duration.quarterLength = duration_quarter
            new_measure.insert(0, harmony_chord)
            harmony_parts[0].append(new_measure)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    score.write("musicxml", fp=str(output_path))
    print(f"Wrote harmonized MusicXML: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
