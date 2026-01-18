"""Chord symbol parsing and pitch expansion."""

from dataclasses import dataclass
from typing import List, Optional, Tuple
import re


@dataclass
class ParsedChord:
    """A parsed chord with its component pitches."""

    symbol: str  # Original symbol, e.g., "Dm7"
    root: str  # Root note, e.g., "D"
    quality: str  # major, minor, diminished, augmented
    extensions: List[str]  # 7, 9, 11, 13, etc.
    alterations: List[str]  # b5, #9, etc.
    bass_note: Optional[str] = None  # For slash chords, e.g., C/G
    pitches: List[str] = None  # Expanded pitches in ascending order

    def __post_init__(self):
        if self.pitches is None:
            self.pitches = []


class ChordParser:
    """Parse chord symbols and expand them to pitches."""

    # Mapping of note names to semitone values (C = 0)
    NOTE_TO_SEMITONE = {
        "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3,
        "E": 4, "Fb": 4, "E#": 5, "F": 5, "F#": 6, "Gb": 6,
        "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10,
        "B": 11, "Cb": 11, "B#": 0,
    }

    # Semitone to note name (prefer sharps by default)
    SEMITONE_TO_NOTE = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

    # Chord quality patterns
    QUALITY_PATTERNS = {
        "major": r"^(M|maj|Maj|Major)?$",
        "minor": r"^(m|min|Min|minor|-)?$",
        "diminished": r"^(dim|o|°)$",
        "augmented": r"^(aug|\+)$",
        "dominant": r"^(dom)?$",
    }

    # Interval definitions (semitones from root)
    INTERVALS = {
        "1": 0, "b2": 1, "2": 2, "#2": 3, "b3": 3, "3": 4,
        "#3": 5, "4": 5, "#4": 6, "b5": 6, "5": 7, "#5": 8,
        "b6": 8, "6": 9, "#6": 10, "b7": 10, "7": 11,
        "b9": 13, "9": 14, "#9": 15, "11": 17, "#11": 18,
        "b13": 20, "13": 21,
    }

    def __init__(self, prefer_flats: bool = False):
        """
        Initialize chord parser.

        Args:
            prefer_flats: Use flats instead of sharps for accidentals
        """
        self.prefer_flats = prefer_flats
        if prefer_flats:
            self.SEMITONE_TO_NOTE = [
                "C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"
            ]

    def parse(self, chord_symbol: str) -> ParsedChord:
        """
        Parse a chord symbol into its components.

        Args:
            chord_symbol: Chord symbol string (e.g., "Dm7", "G7", "C/G")

        Returns:
            ParsedChord with parsed components and expanded pitches
        """
        chord_symbol = chord_symbol.strip()
        if not chord_symbol:
            raise ValueError("Empty chord symbol")

        # Handle slash chords (e.g., C/G)
        bass_note = None
        if "/" in chord_symbol:
            parts = chord_symbol.split("/")
            chord_symbol = parts[0]
            bass_note = parts[1].strip()

        # Extract root note
        root_match = re.match(r"^([A-Ga-g][#b]?)", chord_symbol)
        if not root_match:
            raise ValueError(f"Invalid chord symbol: {chord_symbol}")

        root = root_match.group(1)
        root = root[0].upper() + root[1:] if len(root) > 1 else root.upper()
        remainder = chord_symbol[len(root_match.group(1)):]

        # Determine quality and extensions
        quality, extensions, alterations = self._parse_quality_and_extensions(remainder)

        # Create parsed chord
        chord = ParsedChord(
            symbol=chord_symbol + (f"/{bass_note}" if bass_note else ""),
            root=root,
            quality=quality,
            extensions=extensions,
            alterations=alterations,
            bass_note=bass_note,
        )

        # Expand to pitches
        chord.pitches = self._expand_to_pitches(chord)

        return chord

    def _parse_quality_and_extensions(
        self, remainder: str
    ) -> Tuple[str, List[str], List[str]]:
        """Parse chord quality and extensions from the remainder string."""
        extensions = []
        alterations = []

        # Default to major
        quality = "major"

        if not remainder:
            return quality, extensions, alterations

        # Check for minor
        if remainder.startswith(("m", "min", "-")) and not remainder.startswith(("maj", "M")):
            quality = "minor"
            # Remove minor indicator
            if remainder.startswith("min"):
                remainder = remainder[3:]
            elif remainder.startswith("m"):
                remainder = remainder[1:]
            elif remainder.startswith("-"):
                remainder = remainder[1:]

        # Check for diminished
        elif remainder.startswith(("dim", "o", "°")):
            quality = "diminished"
            if remainder.startswith("dim"):
                remainder = remainder[3:]
            else:
                remainder = remainder[1:]

        # Check for augmented
        elif remainder.startswith(("aug", "+")):
            quality = "augmented"
            if remainder.startswith("aug"):
                remainder = remainder[3:]
            else:
                remainder = remainder[1:]

        # Check for major 7 (Maj7, M7)
        elif remainder.startswith(("Maj", "maj", "M")) and len(remainder) > 1:
            if remainder[1:].startswith("7"):
                extensions.append("maj7")
                remainder = remainder[4:] if remainder.startswith(("Maj", "maj")) else remainder[2:]

        # Parse remaining extensions
        # Look for 7, 9, 11, 13, sus, add, etc.
        ext_pattern = r"(7|9|11|13|6|sus[24]?|add\d+|b5|#5|b9|#9|#11|b13)"
        for match in re.finditer(ext_pattern, remainder):
            ext = match.group(1)
            if ext.startswith(("b", "#")):
                alterations.append(ext)
            else:
                extensions.append(ext)

        return quality, extensions, alterations

    def _expand_to_pitches(self, chord: ParsedChord) -> List[str]:
        """Expand a parsed chord to a list of pitch names (no octave)."""
        pitches = [chord.root]
        root_semitone = self.NOTE_TO_SEMITONE[chord.root]

        # Add third
        if chord.quality == "major":
            third_interval = 4  # Major third
        elif chord.quality == "minor":
            third_interval = 3  # Minor third
        elif chord.quality == "diminished":
            third_interval = 3  # Minor third
        elif chord.quality == "augmented":
            third_interval = 4  # Major third
        else:
            third_interval = 4  # Default to major

        # Check for sus chords
        if "sus4" in chord.extensions:
            third_interval = 5  # Perfect fourth
        elif "sus2" in chord.extensions:
            third_interval = 2  # Major second

        third_semitone = (root_semitone + third_interval) % 12
        pitches.append(self.SEMITONE_TO_NOTE[third_semitone])

        # Add fifth
        if chord.quality == "diminished":
            fifth_interval = 6  # Diminished fifth
        elif chord.quality == "augmented":
            fifth_interval = 8  # Augmented fifth
        elif "b5" in chord.alterations:
            fifth_interval = 6  # Flat five
        elif "#5" in chord.alterations:
            fifth_interval = 8  # Sharp five
        else:
            fifth_interval = 7  # Perfect fifth

        fifth_semitone = (root_semitone + fifth_interval) % 12
        pitches.append(self.SEMITONE_TO_NOTE[fifth_semitone])

        # Add seventh if present
        if "7" in chord.extensions:
            if chord.quality == "diminished":
                seventh_interval = 9  # Diminished seventh
            else:
                seventh_interval = 10  # Minor seventh (dominant)
            seventh_semitone = (root_semitone + seventh_interval) % 12
            pitches.append(self.SEMITONE_TO_NOTE[seventh_semitone])
        elif "maj7" in chord.extensions:
            seventh_semitone = (root_semitone + 11) % 12  # Major seventh
            pitches.append(self.SEMITONE_TO_NOTE[seventh_semitone])

        # Add sixth if present
        if "6" in chord.extensions:
            sixth_semitone = (root_semitone + 9) % 12
            pitches.append(self.SEMITONE_TO_NOTE[sixth_semitone])

        # Add ninth if present
        if "9" in chord.extensions:
            ninth_semitone = (root_semitone + 14) % 12
            pitches.append(self.SEMITONE_TO_NOTE[ninth_semitone])
        if "b9" in chord.alterations:
            ninth_semitone = (root_semitone + 13) % 12
            pitches.append(self.SEMITONE_TO_NOTE[ninth_semitone])
        if "#9" in chord.alterations:
            ninth_semitone = (root_semitone + 15) % 12
            pitches.append(self.SEMITONE_TO_NOTE[ninth_semitone])

        return pitches

    def get_chord_pitches_with_octave(
        self, chord: ParsedChord, bass_octave: int = 2
    ) -> List[str]:
        """
        Get chord pitches with specific octave assignments.

        Args:
            chord: Parsed chord
            bass_octave: Octave for the bass note

        Returns:
            List of pitches with octaves (e.g., ["C2", "E3", "G3"])
        """
        if not chord.pitches:
            return []

        result = []
        current_octave = bass_octave

        # Bass note
        bass = chord.bass_note if chord.bass_note else chord.root
        result.append(f"{bass}{current_octave}")

        # Chord tones in higher octave
        current_octave += 1
        prev_semitone = self.NOTE_TO_SEMITONE.get(bass, 0)

        for pitch in chord.pitches:
            if pitch == chord.root and not chord.bass_note:
                # Skip root if it's already the bass
                continue

            semitone = self.NOTE_TO_SEMITONE.get(pitch, 0)

            # Move up an octave if we would go down
            if semitone <= prev_semitone:
                current_octave += 1

            result.append(f"{pitch}{current_octave}")
            prev_semitone = semitone

        return result

    def transpose(self, chord_symbol: str, semitones: int) -> str:
        """
        Transpose a chord symbol by a number of semitones.

        Args:
            chord_symbol: Original chord symbol
            semitones: Number of semitones to transpose (positive = up)

        Returns:
            Transposed chord symbol
        """
        parsed = self.parse(chord_symbol)

        # Transpose root
        root_semitone = self.NOTE_TO_SEMITONE[parsed.root]
        new_root_semitone = (root_semitone + semitones) % 12
        new_root = self.SEMITONE_TO_NOTE[new_root_semitone]

        # Transpose bass if present
        new_bass = None
        if parsed.bass_note:
            bass_semitone = self.NOTE_TO_SEMITONE[parsed.bass_note]
            new_bass_semitone = (bass_semitone + semitones) % 12
            new_bass = self.SEMITONE_TO_NOTE[new_bass_semitone]

        # Reconstruct chord symbol
        # Remove old root, add new root
        new_symbol = new_root + parsed.symbol[len(parsed.root):]
        if "/" in new_symbol:
            new_symbol = new_symbol.split("/")[0]
        if new_bass:
            new_symbol += f"/{new_bass}"

        return new_symbol
