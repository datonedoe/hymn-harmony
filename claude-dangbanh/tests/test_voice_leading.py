"""Tests for SATB voice leading functionality."""

import pytest
from hymn_harmony.harmonizer.voice_leading import (
    SATBVoicer,
    SATBChord,
    Voice,
    VoiceLeadingConfig,
)
from hymn_harmony.harmonizer.chord_parser import ChordParser


class TestSATBVoicer:
    """Test suite for SATB voice leading."""

    @pytest.fixture
    def voicer(self):
        return SATBVoicer()

    @pytest.fixture
    def chord_parser(self):
        return ChordParser()

    def test_pitch_to_midi(self):
        """Test pitch string to MIDI number conversion."""
        assert SATBVoicer.pitch_to_midi("C4") == 60
        assert SATBVoicer.pitch_to_midi("A4") == 69
        assert SATBVoicer.pitch_to_midi("C5") == 72
        assert SATBVoicer.pitch_to_midi("G3") == 55

    def test_midi_to_pitch(self):
        """Test MIDI number to pitch string conversion."""
        assert SATBVoicer.midi_to_pitch(60) == "C4"
        assert SATBVoicer.midi_to_pitch(69) == "A4"
        assert SATBVoicer.midi_to_pitch(72) == "C5"

    def test_voice_chord_creates_satb(self, voicer):
        """Test that voice_chord creates a proper SATB chord."""
        satb = voicer.voice_chord(
            chord_pitches=["C", "E", "G"],
            melody_pitch="G5",
            duration=1.0,
            chord_symbol="C",
        )

        assert satb.soprano.pitch == "G5"
        assert satb.soprano.duration == 1.0
        assert satb.alto.pitch is not None
        assert satb.tenor.pitch is not None
        assert satb.bass.pitch is not None

    def test_voice_leading_soprano_on_top(self, voicer):
        """Test that soprano is always the highest voice."""
        satb = voicer.voice_chord(
            chord_pitches=["C", "E", "G"],
            melody_pitch="C5",
            duration=1.0,
        )

        soprano_midi = SATBVoicer.pitch_to_midi(satb.soprano.pitch)
        alto_midi = SATBVoicer.pitch_to_midi(satb.alto.pitch)
        tenor_midi = SATBVoicer.pitch_to_midi(satb.tenor.pitch)
        bass_midi = SATBVoicer.pitch_to_midi(satb.bass.pitch)

        assert soprano_midi >= alto_midi
        assert alto_midi >= tenor_midi
        assert tenor_midi >= bass_midi

    def test_voice_chord_with_lyric(self, voicer):
        """Test that lyrics are passed to soprano voice."""
        satb = voicer.voice_chord(
            chord_pitches=["F", "A", "C"],
            melody_pitch="F5",
            duration=1.0,
            chord_symbol="F",
            lyric="La",
        )

        assert satb.soprano.lyric == "La"

    def test_harmonize_melody(self, voicer, chord_parser):
        """Test harmonizing a complete melody."""
        melody = [
            ("C5", 1.0, "Do"),
            ("D5", 1.0, "Re"),
            ("E5", 1.0, "Mi"),
            ("F5", 1.0, "Fa"),
        ]

        chords = [
            ("C", 0.0),
            ("G", 2.0),
        ]

        result = voicer.harmonize_melody(melody, chords, chord_parser)

        assert len(result) == 4
        assert result[0].soprano.pitch == "C5"
        assert result[0].soprano.lyric == "Do"
        assert result[1].soprano.pitch == "D5"
        assert result[2].chord_symbol == "G"  # Chord changes at offset 2

    def test_voice_ranges_respected(self, voicer):
        """Test that voices stay within their ranges."""
        config = voicer.config

        satb = voicer.voice_chord(
            chord_pitches=["C", "E", "G"],
            melody_pitch="C5",
            duration=1.0,
        )

        soprano_midi = SATBVoicer.pitch_to_midi(satb.soprano.pitch)
        alto_midi = SATBVoicer.pitch_to_midi(satb.alto.pitch)
        tenor_midi = SATBVoicer.pitch_to_midi(satb.tenor.pitch)
        bass_midi = SATBVoicer.pitch_to_midi(satb.bass.pitch)

        assert config.soprano_range[0] <= soprano_midi <= config.soprano_range[1]
        assert config.alto_range[0] <= alto_midi <= config.alto_range[1]
        assert config.tenor_range[0] <= tenor_midi <= config.tenor_range[1]
        assert config.bass_range[0] <= bass_midi <= config.bass_range[1]

    def test_reset_clears_previous(self, voicer):
        """Test that reset clears the previous chord state."""
        voicer.voice_chord(["C", "E", "G"], "C5", 1.0)
        assert voicer._previous_chord is not None

        voicer.reset()
        assert voicer._previous_chord is None


class TestVoiceLeadingConfig:
    """Test voice leading configuration."""

    def test_default_config(self):
        """Test default configuration values."""
        config = VoiceLeadingConfig()

        assert config.soprano_range == (60, 79)
        assert config.alto_range == (55, 74)
        assert config.avoid_parallel_fifths is True
        assert config.max_leap == 12

    def test_custom_config(self):
        """Test custom configuration."""
        config = VoiceLeadingConfig(
            max_leap=7,
            prefer_contrary_motion=False,
        )

        assert config.max_leap == 7
        assert config.prefer_contrary_motion is False


class TestSATBChord:
    """Test SATB chord data structure."""

    def test_get_pitches(self):
        """Test getting pitches as list."""
        satb = SATBChord(
            soprano=Voice(pitch="C5", duration=1.0),
            alto=Voice(pitch="E4", duration=1.0),
            tenor=Voice(pitch="G3", duration=1.0),
            bass=Voice(pitch="C3", duration=1.0),
        )

        pitches = satb.get_pitches()
        assert pitches == ["C5", "E4", "G3", "C3"]

    def test_as_dict(self):
        """Test converting to dictionary."""
        satb = SATBChord(
            soprano=Voice(pitch="C5", duration=1.0),
            alto=Voice(pitch="E4", duration=1.0),
            tenor=Voice(pitch="G3", duration=1.0),
            bass=Voice(pitch="C3", duration=1.0),
        )

        d = satb.as_dict()
        assert len(d) == 4
        assert d[Voice.SOPRANO if hasattr(Voice, 'SOPRANO') else list(d.keys())[0]].pitch is not None


class TestVoice:
    """Test Voice data structure."""

    def test_is_rest(self):
        """Test rest detection."""
        note = Voice(pitch="C4", duration=1.0)
        rest = Voice(pitch=None, duration=1.0)

        assert not note.is_rest
        assert rest.is_rest

    def test_midi_number(self):
        """Test MIDI number property."""
        voice = Voice(pitch="C4", duration=1.0)
        assert voice.midi_number == 60

        rest = Voice(pitch=None, duration=1.0)
        assert rest.midi_number is None
