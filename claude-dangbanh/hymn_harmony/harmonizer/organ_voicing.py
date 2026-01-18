"""Organ voicing for hymn accompaniment."""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple, Dict
from .voice_leading import SATBChord, Voice, SATBVoicer


@dataclass
class OrganVoice:
    """A single organ voice (can contain multiple notes for chords)."""

    pitches: List[str]  # List of pitches (e.g., ["C4", "E4", "G4"])
    duration: float  # in quarter notes

    @property
    def is_rest(self) -> bool:
        return len(self.pitches) == 0


@dataclass
class OrganChord:
    """Three-staff organ voicing: right hand, left hand, pedal."""

    right_hand: OrganVoice  # Melody + upper harmony
    left_hand: OrganVoice  # Mid-range harmony
    pedal: OrganVoice  # Bass notes (usually single note)
    offset: float = 0.0
    chord_symbol: Optional[str] = None


@dataclass
class OrganVoicingConfig:
    """Configuration for organ voicing."""

    # Range constraints (MIDI numbers)
    rh_range: Tuple[int, int] = (60, 84)  # C4 to C6
    lh_range: Tuple[int, int] = (48, 72)  # C3 to C5
    pedal_range: Tuple[int, int] = (36, 55)  # C2 to G3

    # Voicing preferences
    pedal_doubles_bass: bool = True  # Pedal doubles SATB bass
    include_melody_in_rh: bool = True  # RH includes soprano melody
    max_rh_notes: int = 4  # Maximum notes in right hand
    max_lh_notes: int = 4  # Maximum notes in left hand

    # Style options
    hymn_style: str = "traditional"  # traditional, romantic, contemporary


class OrganVoicer:
    """Generate organ accompaniment voicings."""

    def __init__(self, config: Optional[OrganVoicingConfig] = None):
        """
        Initialize organ voicer.

        Args:
            config: Organ voicing configuration
        """
        self.config = config or OrganVoicingConfig()

    def voice_from_satb(self, satb: SATBChord) -> OrganChord:
        """
        Create organ voicing from an SATB chord.

        Traditional hymn organ style:
        - Right Hand: Soprano + Alto (melody on top)
        - Left Hand: Tenor (+ optional doubling)
        - Pedal: Bass

        Args:
            satb: SATB chord to convert

        Returns:
            OrganChord with three-staff voicing
        """
        duration = satb.soprano.duration

        # Right hand: Soprano and Alto
        rh_pitches = []
        if satb.soprano.pitch and self.config.include_melody_in_rh:
            rh_pitches.append(satb.soprano.pitch)
        if satb.alto.pitch:
            rh_pitches.append(satb.alto.pitch)

        # Sort by pitch (highest first for melody on top)
        rh_pitches.sort(key=lambda p: SATBVoicer.pitch_to_midi(p), reverse=True)

        # Left hand: Tenor
        lh_pitches = []
        if satb.tenor.pitch:
            lh_pitches.append(satb.tenor.pitch)

        # Pedal: Bass
        pedal_pitches = []
        if satb.bass.pitch:
            bass_midi = SATBVoicer.pitch_to_midi(satb.bass.pitch)
            # Ensure bass is in pedal range
            pedal_low, pedal_high = self.config.pedal_range
            if bass_midi < pedal_low:
                # Transpose up an octave
                bass_midi += 12
            elif bass_midi > pedal_high:
                # Transpose down an octave
                bass_midi -= 12
            pedal_pitches.append(SATBVoicer.midi_to_pitch(bass_midi))

        return OrganChord(
            right_hand=OrganVoice(pitches=rh_pitches, duration=duration),
            left_hand=OrganVoice(pitches=lh_pitches, duration=duration),
            pedal=OrganVoice(pitches=pedal_pitches, duration=duration),
            offset=satb.offset,
            chord_symbol=satb.chord_symbol,
        )

    def voice_chord(
        self,
        chord_pitches: List[str],
        melody_pitch: str,
        bass_pitch: str,
        duration: float,
        chord_symbol: str = "",
    ) -> OrganChord:
        """
        Create organ voicing directly from chord data.

        Args:
            chord_pitches: Chord tones (pitch classes, no octave)
            melody_pitch: Melody note with octave
            bass_pitch: Bass note with octave
            duration: Duration in quarter notes
            chord_symbol: Original chord symbol

        Returns:
            OrganChord
        """
        melody_midi = SATBVoicer.pitch_to_midi(melody_pitch)
        bass_midi = SATBVoicer.pitch_to_midi(bass_pitch)

        # Right hand: melody on top, fill in with chord tones below
        rh_pitches = [melody_pitch]

        # Add chord tones in RH range, below melody
        for pitch_class in chord_pitches:
            semitone = SATBVoicer.NOTE_SEMITONES.get(pitch_class, 0)

            # Find octave that puts this below melody but in RH range
            for octave in range(5, 2, -1):
                midi = (octave + 1) * 12 + semitone
                if self.config.rh_range[0] <= midi <= self.config.rh_range[1]:
                    if midi < melody_midi:
                        pitch = SATBVoicer.midi_to_pitch(midi)
                        if pitch not in rh_pitches:
                            rh_pitches.append(pitch)
                            if len(rh_pitches) >= self.config.max_rh_notes:
                                break
                        break

            if len(rh_pitches) >= self.config.max_rh_notes:
                break

        # Sort RH pitches high to low
        rh_pitches.sort(key=lambda p: SATBVoicer.pitch_to_midi(p), reverse=True)

        # Left hand: chord tones in LH range
        lh_pitches = []
        rh_lowest = min(SATBVoicer.pitch_to_midi(p) for p in rh_pitches)

        for pitch_class in chord_pitches:
            semitone = SATBVoicer.NOTE_SEMITONES.get(pitch_class, 0)

            for octave in range(4, 2, -1):
                midi = (octave + 1) * 12 + semitone
                if self.config.lh_range[0] <= midi <= self.config.lh_range[1]:
                    if midi < rh_lowest and midi > bass_midi:
                        pitch = SATBVoicer.midi_to_pitch(midi)
                        if pitch not in lh_pitches:
                            lh_pitches.append(pitch)
                            if len(lh_pitches) >= self.config.max_lh_notes:
                                break
                        break

            if len(lh_pitches) >= self.config.max_lh_notes:
                break

        # Sort LH pitches
        lh_pitches.sort(key=lambda p: SATBVoicer.pitch_to_midi(p), reverse=True)

        # Pedal: bass note, transposed to pedal range if needed
        pedal_midi = bass_midi
        pedal_low, pedal_high = self.config.pedal_range

        while pedal_midi > pedal_high:
            pedal_midi -= 12
        while pedal_midi < pedal_low:
            pedal_midi += 12

        pedal_pitches = [SATBVoicer.midi_to_pitch(pedal_midi)]

        return OrganChord(
            right_hand=OrganVoice(pitches=rh_pitches, duration=duration),
            left_hand=OrganVoice(pitches=lh_pitches, duration=duration),
            pedal=OrganVoice(pitches=pedal_pitches, duration=duration),
            chord_symbol=chord_symbol,
        )

    def harmonize_satb_sequence(
        self, satb_chords: List[SATBChord]
    ) -> List[OrganChord]:
        """
        Convert a sequence of SATB chords to organ voicings.

        Args:
            satb_chords: List of SATB chords

        Returns:
            List of organ chords
        """
        return [self.voice_from_satb(satb) for satb in satb_chords]

    def add_passing_tones(
        self, organ_chords: List[OrganChord], style: str = "hymn"
    ) -> List[OrganChord]:
        """
        Add passing tones and embellishments for a more flowing accompaniment.

        Args:
            organ_chords: Original organ chord sequence
            style: Style of embellishment (hymn, baroque, romantic)

        Returns:
            Enhanced organ chord sequence
        """
        # For hymn style, keep it simple - minimal embellishment
        if style == "hymn" or not organ_chords:
            return organ_chords

        result = []
        for i, chord in enumerate(organ_chords):
            result.append(chord)

            # Add simple passing tones between chords with large leaps
            if i < len(organ_chords) - 1:
                next_chord = organ_chords[i + 1]

                # Check pedal movement for possible passing tone
                if chord.pedal.pitches and next_chord.pedal.pitches:
                    curr_pedal = SATBVoicer.pitch_to_midi(chord.pedal.pitches[0])
                    next_pedal = SATBVoicer.pitch_to_midi(next_chord.pedal.pitches[0])

                    interval = abs(next_pedal - curr_pedal)

                    # Add passing tone for intervals larger than a third
                    if interval > 4 and chord.pedal.duration >= 1.0:
                        # Create a passing tone at half duration
                        passing_midi = (curr_pedal + next_pedal) // 2
                        passing_pitch = SATBVoicer.midi_to_pitch(passing_midi)

                        # Adjust original chord duration
                        chord.pedal.duration /= 2

                        # Insert passing tone chord
                        passing_chord = OrganChord(
                            right_hand=OrganVoice(
                                pitches=chord.right_hand.pitches,
                                duration=chord.pedal.duration,
                            ),
                            left_hand=OrganVoice(
                                pitches=chord.left_hand.pitches,
                                duration=chord.pedal.duration,
                            ),
                            pedal=OrganVoice(
                                pitches=[passing_pitch],
                                duration=chord.pedal.duration,
                            ),
                            offset=chord.offset + chord.pedal.duration,
                        )
                        result.append(passing_chord)

        return result
