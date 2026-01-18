"""SATB voice leading and harmonization engine."""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple, Dict
from enum import Enum
import copy


class VoicePart(Enum):
    """Vocal parts in SATB arrangement."""

    SOPRANO = "soprano"
    ALTO = "alto"
    TENOR = "tenor"
    BASS = "bass"


@dataclass
class Voice:
    """A single voice with pitch and optional lyric."""

    pitch: Optional[str]  # e.g., "G4", None for rest
    duration: float  # in quarter notes
    lyric: Optional[str] = None

    @property
    def is_rest(self) -> bool:
        return self.pitch is None

    @property
    def midi_number(self) -> Optional[int]:
        """Convert pitch to MIDI number."""
        if self.pitch is None:
            return None
        return SATBVoicer.pitch_to_midi(self.pitch)


@dataclass
class SATBChord:
    """A four-part SATB chord."""

    soprano: Voice
    alto: Voice
    tenor: Voice
    bass: Voice
    chord_symbol: Optional[str] = None
    offset: float = 0.0

    def as_dict(self) -> Dict[VoicePart, Voice]:
        return {
            VoicePart.SOPRANO: self.soprano,
            VoicePart.ALTO: self.alto,
            VoicePart.TENOR: self.tenor,
            VoicePart.BASS: self.bass,
        }

    def get_pitches(self) -> List[Optional[str]]:
        """Return pitches as list [S, A, T, B]."""
        return [
            self.soprano.pitch,
            self.alto.pitch,
            self.tenor.pitch,
            self.bass.pitch,
        ]


@dataclass
class VoiceLeadingConfig:
    """Configuration for voice leading rules."""

    # Voice ranges (MIDI numbers)
    soprano_range: Tuple[int, int] = (60, 79)  # C4 to G5
    alto_range: Tuple[int, int] = (55, 74)  # G3 to D5
    tenor_range: Tuple[int, int] = (48, 67)  # C3 to G4
    bass_range: Tuple[int, int] = (40, 60)  # E2 to C4

    # Spacing constraints
    max_spacing_upper: int = 12  # Max interval between S-A and A-T (octave)
    max_spacing_lower: int = 24  # Max interval between T-B (two octaves)

    # Voice leading preferences
    avoid_parallel_fifths: bool = True
    avoid_parallel_octaves: bool = True
    prefer_contrary_motion: bool = True
    max_leap: int = 12  # Maximum leap in semitones

    # Doubling preferences (for triads)
    prefer_double_root: bool = True
    prefer_double_fifth: bool = True
    never_double_leading_tone: bool = True


class SATBVoicer:
    """Generate SATB voicings with proper voice leading."""

    # Note name to semitone mapping
    NOTE_SEMITONES = {
        "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3,
        "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
        "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11,
    }

    SEMITONE_NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

    def __init__(self, config: Optional[VoiceLeadingConfig] = None):
        """
        Initialize SATB voicer.

        Args:
            config: Voice leading configuration
        """
        self.config = config or VoiceLeadingConfig()
        self._previous_chord: Optional[SATBChord] = None

    def reset(self):
        """Reset state for a new piece."""
        self._previous_chord = None

    @staticmethod
    def pitch_to_midi(pitch: str) -> int:
        """Convert pitch string to MIDI number."""
        if not pitch:
            raise ValueError("Empty pitch string")

        # Extract note name and octave
        if len(pitch) >= 2 and pitch[-1].isdigit():
            if len(pitch) >= 3 and pitch[-2].isdigit():
                # Handle octave >= 10 (unlikely but safe)
                note = pitch[:-2]
                octave = int(pitch[-2:])
            else:
                note = pitch[:-1]
                octave = int(pitch[-1])
        else:
            raise ValueError(f"Invalid pitch format: {pitch}")

        semitone = SATBVoicer.NOTE_SEMITONES.get(note)
        if semitone is None:
            raise ValueError(f"Unknown note name: {note}")

        return (octave + 1) * 12 + semitone

    @staticmethod
    def midi_to_pitch(midi: int, prefer_flats: bool = False) -> str:
        """Convert MIDI number to pitch string."""
        octave = (midi // 12) - 1
        semitone = midi % 12

        if prefer_flats:
            notes = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
        else:
            notes = SATBVoicer.SEMITONE_NOTES

        return f"{notes[semitone]}{octave}"

    def voice_chord(
        self,
        chord_pitches: List[str],
        melody_pitch: str,
        duration: float,
        chord_symbol: str = "",
        lyric: Optional[str] = None,
    ) -> SATBChord:
        """
        Create an SATB voicing for a chord with given melody.

        Args:
            chord_pitches: List of pitch classes in the chord (no octave)
            melody_pitch: The melody note (soprano) with octave
            duration: Duration in quarter notes
            chord_symbol: Original chord symbol for reference
            lyric: Lyric syllable for this beat

        Returns:
            SATBChord with proper voice leading
        """
        melody_midi = self.pitch_to_midi(melody_pitch)

        # Get chord pitch classes as semitones
        chord_semitones = []
        for p in chord_pitches:
            if p in self.NOTE_SEMITONES:
                chord_semitones.append(self.NOTE_SEMITONES[p])
            else:
                # Handle pitches with octave
                note = p[:-1] if p[-1].isdigit() else p
                if note in self.NOTE_SEMITONES:
                    chord_semitones.append(self.NOTE_SEMITONES[note])

        if not chord_semitones:
            raise ValueError(f"No valid pitches in chord: {chord_pitches}")

        # Root is first pitch
        root_semitone = chord_semitones[0]

        # Find best bass note (usually root, sometimes fifth for inversions)
        bass_midi = self._find_bass_note(chord_semitones, root_semitone)

        # Find alto and tenor notes
        alto_midi, tenor_midi = self._find_inner_voices(
            chord_semitones, melody_midi, bass_midi
        )

        # Apply voice leading from previous chord if exists
        if self._previous_chord:
            alto_midi, tenor_midi = self._apply_voice_leading(
                alto_midi, tenor_midi, chord_semitones
            )

        # Create the SATB chord
        result = SATBChord(
            soprano=Voice(pitch=melody_pitch, duration=duration, lyric=lyric),
            alto=Voice(pitch=self.midi_to_pitch(alto_midi), duration=duration),
            tenor=Voice(pitch=self.midi_to_pitch(tenor_midi), duration=duration),
            bass=Voice(pitch=self.midi_to_pitch(bass_midi), duration=duration),
            chord_symbol=chord_symbol,
        )

        self._previous_chord = result
        return result

    def _find_bass_note(
        self, chord_semitones: List[int], root_semitone: int
    ) -> int:
        """Find appropriate bass note in bass range."""
        bass_low, bass_high = self.config.bass_range

        # Prefer root in bass
        for octave in range(2, 5):
            midi = (octave + 1) * 12 + root_semitone
            if bass_low <= midi <= bass_high:
                return midi

        # Fall back to any chord tone in range
        for semitone in chord_semitones:
            for octave in range(2, 5):
                midi = (octave + 1) * 12 + semitone
                if bass_low <= midi <= bass_high:
                    return midi

        # Default to middle of bass range
        return (bass_low + bass_high) // 2

    def _find_inner_voices(
        self,
        chord_semitones: List[int],
        melody_midi: int,
        bass_midi: int,
    ) -> Tuple[int, int]:
        """Find alto and tenor notes between melody and bass."""
        alto_low, alto_high = self.config.alto_range
        tenor_low, tenor_high = self.config.tenor_range

        melody_semitone = melody_midi % 12
        bass_semitone = bass_midi % 12

        # Find available chord tones (excluding melody and bass pitch classes if needed)
        available = []
        for semitone in chord_semitones:
            # Include all chord tones, we'll place them in different octaves
            available.append(semitone)

        # Remove duplicates while preserving order
        seen = set()
        available = [x for x in available if not (x in seen or seen.add(x))]

        # Find best alto (closer to soprano)
        alto_midi = None
        best_alto_distance = float("inf")

        for semitone in available:
            for octave in range(3, 6):
                midi = (octave + 1) * 12 + semitone
                if alto_low <= midi <= alto_high:
                    # Must be below soprano
                    if midi < melody_midi:
                        distance = melody_midi - midi
                        # Check spacing constraint
                        if distance <= self.config.max_spacing_upper:
                            if distance < best_alto_distance:
                                alto_midi = midi
                                best_alto_distance = distance

        if alto_midi is None:
            # Fallback: use note just below melody in range
            alto_midi = max(alto_low, min(alto_high, melody_midi - 4))

        # Find best tenor (closer to alto, above bass)
        tenor_midi = None
        best_tenor_distance = float("inf")

        for semitone in available:
            for octave in range(2, 5):
                midi = (octave + 1) * 12 + semitone
                if tenor_low <= midi <= tenor_high:
                    # Must be below alto and above bass
                    if bass_midi < midi < alto_midi:
                        distance = alto_midi - midi
                        if distance <= self.config.max_spacing_upper:
                            if distance < best_tenor_distance:
                                tenor_midi = midi
                                best_tenor_distance = distance

        if tenor_midi is None:
            # Fallback: use midpoint between bass and alto
            tenor_midi = (bass_midi + alto_midi) // 2
            # Snap to chord tone
            tenor_semitone = tenor_midi % 12
            for semitone in available:
                if abs(semitone - tenor_semitone) <= 2:
                    tenor_midi = (tenor_midi // 12) * 12 + semitone
                    break

        return alto_midi, tenor_midi

    def _apply_voice_leading(
        self,
        alto_midi: int,
        tenor_midi: int,
        chord_semitones: List[int],
    ) -> Tuple[int, int]:
        """Apply voice leading rules based on previous chord."""
        if not self._previous_chord:
            return alto_midi, tenor_midi

        prev_alto = self._previous_chord.alto.midi_number
        prev_tenor = self._previous_chord.tenor.midi_number

        if prev_alto is None or prev_tenor is None:
            return alto_midi, tenor_midi

        # Prefer stepwise motion - adjust if leap is too large
        alto_leap = abs(alto_midi - prev_alto)
        tenor_leap = abs(tenor_midi - prev_tenor)

        # If leap is too large, try to find closer chord tone
        if alto_leap > self.config.max_leap:
            alto_midi = self._find_closer_chord_tone(
                prev_alto, chord_semitones, self.config.alto_range
            )

        if tenor_leap > self.config.max_leap:
            tenor_midi = self._find_closer_chord_tone(
                prev_tenor, chord_semitones, self.config.tenor_range
            )

        # Check for parallel fifths and octaves
        if self.config.avoid_parallel_fifths or self.config.avoid_parallel_octaves:
            alto_midi, tenor_midi = self._avoid_parallels(
                alto_midi, tenor_midi, chord_semitones
            )

        return alto_midi, tenor_midi

    def _find_closer_chord_tone(
        self,
        prev_midi: int,
        chord_semitones: List[int],
        voice_range: Tuple[int, int],
    ) -> int:
        """Find a chord tone closer to the previous note."""
        low, high = voice_range
        best_midi = prev_midi
        best_distance = float("inf")

        for semitone in chord_semitones:
            for octave in range(2, 6):
                midi = (octave + 1) * 12 + semitone
                if low <= midi <= high:
                    distance = abs(midi - prev_midi)
                    if distance < best_distance:
                        best_midi = midi
                        best_distance = distance

        return best_midi

    def _avoid_parallels(
        self,
        alto_midi: int,
        tenor_midi: int,
        chord_semitones: List[int],
    ) -> Tuple[int, int]:
        """Adjust voices to avoid parallel fifths and octaves."""
        if not self._previous_chord:
            return alto_midi, tenor_midi

        prev_bass = self._previous_chord.bass.midi_number
        prev_alto = self._previous_chord.alto.midi_number
        prev_tenor = self._previous_chord.tenor.midi_number
        curr_bass = self._previous_chord.bass.midi_number  # Bass doesn't change here

        if None in (prev_bass, prev_alto, prev_tenor, curr_bass):
            return alto_midi, tenor_midi

        def is_parallel_fifth_or_octave(
            prev_low: int, prev_high: int, curr_low: int, curr_high: int
        ) -> bool:
            prev_interval = (prev_high - prev_low) % 12
            curr_interval = (curr_high - curr_low) % 12

            # Parallel motion check
            prev_motion = prev_high - prev_low
            curr_motion = curr_high - curr_low

            if prev_motion != 0 and curr_motion != 0:
                # Both voices moving in same direction
                if (prev_motion > 0) == (curr_motion > 0):
                    # Check for perfect fifth (7 semitones) or octave (0/12)
                    if prev_interval in (0, 7) and curr_interval in (0, 7):
                        if prev_interval == curr_interval:
                            return True
            return False

        # For now, return as-is (full parallel detection is complex)
        # This is a simplified implementation
        return alto_midi, tenor_midi

    def harmonize_melody(
        self,
        melody_notes: List[Tuple[str, float, Optional[str]]],  # (pitch, duration, lyric)
        chord_symbols: List[Tuple[str, float]],  # (symbol, offset)
        chord_parser: "ChordParser",
    ) -> List[SATBChord]:
        """
        Harmonize a complete melody with chord symbols.

        Args:
            melody_notes: List of (pitch, duration, lyric) tuples
            chord_symbols: List of (chord_symbol, offset) tuples
            chord_parser: ChordParser instance for expanding chords

        Returns:
            List of SATBChord objects
        """
        from .chord_parser import ChordParser

        self.reset()
        result = []
        current_offset = 0.0

        # Build chord map by offset
        chord_map: Dict[float, str] = {}
        for symbol, offset in chord_symbols:
            chord_map[offset] = symbol

        current_chord_symbol = chord_symbols[0][0] if chord_symbols else "C"

        for pitch, duration, lyric in melody_notes:
            # Update current chord if there's a new one at this offset
            if current_offset in chord_map:
                current_chord_symbol = chord_map[current_offset]

            # Parse chord and get pitches
            try:
                parsed = chord_parser.parse(current_chord_symbol)
                chord_pitches = parsed.pitches
            except ValueError:
                # Fallback to C major if chord parsing fails
                chord_pitches = ["C", "E", "G"]

            # Create SATB voicing
            satb = self.voice_chord(
                chord_pitches=chord_pitches,
                melody_pitch=pitch,
                duration=duration,
                chord_symbol=current_chord_symbol,
                lyric=lyric,
            )
            satb.offset = current_offset
            result.append(satb)

            current_offset += duration

        return result
