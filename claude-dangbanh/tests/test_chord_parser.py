"""Tests for chord parsing functionality."""

import pytest
from hymn_harmony.harmonizer.chord_parser import ChordParser, ParsedChord


class TestChordParser:
    """Test suite for ChordParser."""

    @pytest.fixture
    def parser(self):
        return ChordParser()

    def test_parse_major_chord(self, parser):
        """Test parsing a simple major chord."""
        chord = parser.parse("C")
        assert chord.root == "C"
        assert chord.quality == "major"
        assert "C" in chord.pitches
        assert "E" in chord.pitches
        assert "G" in chord.pitches

    def test_parse_minor_chord(self, parser):
        """Test parsing a minor chord."""
        chord = parser.parse("Dm")
        assert chord.root == "D"
        assert chord.quality == "minor"
        assert "D" in chord.pitches
        assert "F" in chord.pitches  # Minor third
        assert "A" in chord.pitches

    def test_parse_seventh_chord(self, parser):
        """Test parsing a dominant seventh chord."""
        chord = parser.parse("G7")
        assert chord.root == "G"
        assert "7" in chord.extensions
        assert "G" in chord.pitches
        assert "B" in chord.pitches
        assert "D" in chord.pitches
        assert "F" in chord.pitches  # Minor seventh

    def test_parse_major_seventh(self, parser):
        """Test parsing a major seventh chord."""
        chord = parser.parse("Cmaj7")
        assert chord.root == "C"
        assert "maj7" in chord.extensions
        assert "B" in chord.pitches  # Major seventh

    def test_parse_diminished(self, parser):
        """Test parsing a diminished chord."""
        chord = parser.parse("Bdim")
        assert chord.root == "B"
        assert chord.quality == "diminished"
        assert "B" in chord.pitches
        assert "D" in chord.pitches
        assert "F" in chord.pitches  # Diminished fifth

    def test_parse_augmented(self, parser):
        """Test parsing an augmented chord."""
        chord = parser.parse("Caug")
        assert chord.root == "C"
        assert chord.quality == "augmented"
        assert "C" in chord.pitches
        assert "E" in chord.pitches
        assert "G#" in chord.pitches  # Augmented fifth

    def test_parse_slash_chord(self, parser):
        """Test parsing a slash chord."""
        chord = parser.parse("C/G")
        assert chord.root == "C"
        assert chord.bass_note == "G"

    def test_parse_sharp_root(self, parser):
        """Test parsing a chord with sharp root."""
        chord = parser.parse("F#m")
        assert chord.root == "F#"
        assert chord.quality == "minor"

    def test_parse_flat_root(self, parser):
        """Test parsing a chord with flat root."""
        chord = parser.parse("Bb")
        assert chord.root == "Bb"
        assert chord.quality == "major"

    def test_parse_sus4(self, parser):
        """Test parsing a sus4 chord."""
        chord = parser.parse("Gsus4")
        assert chord.root == "G"
        assert "sus4" in chord.extensions

    def test_transpose(self, parser):
        """Test chord transposition."""
        # Transpose C up a perfect fifth
        transposed = parser.transpose("C", 7)
        assert transposed == "G"

        # Transpose Dm up a whole step
        transposed = parser.transpose("Dm", 2)
        assert transposed.startswith("E")  # Em

    def test_get_chord_pitches_with_octave(self, parser):
        """Test getting chord pitches with octave assignments."""
        chord = parser.parse("C")
        pitches = parser.get_chord_pitches_with_octave(chord, bass_octave=2)

        assert len(pitches) > 0
        assert "C2" in pitches  # Bass

    def test_invalid_chord_raises_error(self, parser):
        """Test that invalid chord symbols raise ValueError."""
        with pytest.raises(ValueError):
            parser.parse("")

        with pytest.raises(ValueError):
            parser.parse("123")


class TestParsedChord:
    """Test suite for ParsedChord dataclass."""

    def test_parsed_chord_creation(self):
        """Test creating a ParsedChord instance."""
        chord = ParsedChord(
            symbol="Dm7",
            root="D",
            quality="minor",
            extensions=["7"],
            alterations=[],
        )
        assert chord.symbol == "Dm7"
        assert chord.pitches == []  # Default empty list

    def test_parsed_chord_with_pitches(self):
        """Test creating a ParsedChord with pitches."""
        chord = ParsedChord(
            symbol="C",
            root="C",
            quality="major",
            extensions=[],
            alterations=[],
            pitches=["C", "E", "G"],
        )
        assert len(chord.pitches) == 3
