"""MIDI export functionality using music21."""

from pathlib import Path
from typing import List, Optional
from dataclasses import dataclass

from ..harmonizer.voice_leading import SATBChord, VoicePart
from ..harmonizer.organ_voicing import OrganChord


@dataclass
class MIDIExportConfig:
    """Configuration for MIDI export."""

    tempo: int = 80  # BPM
    time_signature: tuple = (4, 4)

    # MIDI channels (0-indexed)
    soprano_channel: int = 0
    alto_channel: int = 1
    tenor_channel: int = 2
    bass_channel: int = 3
    organ_rh_channel: int = 4
    organ_lh_channel: int = 5
    organ_pedal_channel: int = 6

    # MIDI programs (General MIDI instruments)
    choir_program: int = 52  # Choir Aahs
    organ_program: int = 19  # Church Organ

    # Volume levels (0-127)
    choir_volume: int = 80
    organ_volume: int = 100


class MIDIExporter:
    """Export harmonized scores to MIDI format."""

    def __init__(self, config: Optional[MIDIExportConfig] = None):
        """
        Initialize MIDI exporter.

        Args:
            config: MIDI export configuration
        """
        self.config = config or MIDIExportConfig()

    def export_satb(
        self,
        satb_chords: List[SATBChord],
        output_path: Path | str,
        title: str = "Hymn",
    ) -> Path:
        """
        Export SATB arrangement to MIDI file.

        Args:
            satb_chords: List of SATB chords
            output_path: Path for output MIDI file
            title: Score title

        Returns:
            Path to created MIDI file
        """
        try:
            import music21
        except ImportError:
            raise ImportError("music21 is required. Install with: pip install music21")

        output_path = Path(output_path)

        # Create score with four parts
        score = music21.stream.Score()
        score.metadata = music21.metadata.Metadata()
        score.metadata.title = title

        # Add tempo
        tempo = music21.tempo.MetronomeMark(number=self.config.tempo)

        # Create parts
        soprano = music21.stream.Part()
        soprano.partName = "Soprano"
        soprano.id = "Soprano"

        alto = music21.stream.Part()
        alto.partName = "Alto"
        alto.id = "Alto"

        tenor = music21.stream.Part()
        tenor.partName = "Tenor"
        tenor.id = "Tenor"

        bass = music21.stream.Part()
        bass.partName = "Bass"
        bass.id = "Bass"

        # Add tempo to first part
        soprano.append(tempo)

        # Add time signature to all parts
        ts = music21.meter.TimeSignature(
            f"{self.config.time_signature[0]}/{self.config.time_signature[1]}"
        )
        soprano.append(ts)
        alto.append(music21.meter.TimeSignature(
            f"{self.config.time_signature[0]}/{self.config.time_signature[1]}"
        ))
        tenor.append(music21.meter.TimeSignature(
            f"{self.config.time_signature[0]}/{self.config.time_signature[1]}"
        ))
        bass.append(music21.meter.TimeSignature(
            f"{self.config.time_signature[0]}/{self.config.time_signature[1]}"
        ))

        # Set MIDI instruments
        soprano.insert(0, music21.instrument.Instrument())
        soprano[0].midiProgram = self.config.choir_program
        alto.insert(0, music21.instrument.Instrument())
        alto[0].midiProgram = self.config.choir_program
        tenor.insert(0, music21.instrument.Instrument())
        tenor[0].midiProgram = self.config.choir_program
        bass.insert(0, music21.instrument.Instrument())
        bass[0].midiProgram = self.config.choir_program

        # Add notes
        for satb in satb_chords:
            # Soprano
            if satb.soprano.pitch:
                n = music21.note.Note(satb.soprano.pitch)
                n.quarterLength = satb.soprano.duration
                if satb.soprano.lyric:
                    n.lyric = satb.soprano.lyric
                soprano.append(n)
            else:
                r = music21.note.Rest()
                r.quarterLength = satb.soprano.duration
                soprano.append(r)

            # Alto
            if satb.alto.pitch:
                n = music21.note.Note(satb.alto.pitch)
                n.quarterLength = satb.alto.duration
                alto.append(n)
            else:
                r = music21.note.Rest()
                r.quarterLength = satb.alto.duration
                alto.append(r)

            # Tenor
            if satb.tenor.pitch:
                n = music21.note.Note(satb.tenor.pitch)
                n.quarterLength = satb.tenor.duration
                tenor.append(n)
            else:
                r = music21.note.Rest()
                r.quarterLength = satb.tenor.duration
                tenor.append(r)

            # Bass
            if satb.bass.pitch:
                n = music21.note.Note(satb.bass.pitch)
                n.quarterLength = satb.bass.duration
                bass.append(n)
            else:
                r = music21.note.Rest()
                r.quarterLength = satb.bass.duration
                bass.append(r)

        # Add parts to score
        score.append(soprano)
        score.append(alto)
        score.append(tenor)
        score.append(bass)

        # Write MIDI file
        mf = music21.midi.translate.music21ObjectToMidiFile(score)
        mf.open(str(output_path), "wb")
        mf.write()
        mf.close()

        return output_path

    def export_organ(
        self,
        organ_chords: List[OrganChord],
        output_path: Path | str,
        title: str = "Hymn Organ",
    ) -> Path:
        """
        Export organ arrangement to MIDI file.

        Args:
            organ_chords: List of organ chords
            output_path: Path for output MIDI file
            title: Score title

        Returns:
            Path to created MIDI file
        """
        import music21

        output_path = Path(output_path)

        score = music21.stream.Score()
        score.metadata = music21.metadata.Metadata()
        score.metadata.title = title

        # Create three staves for organ
        rh = music21.stream.Part()
        rh.partName = "Right Hand"
        rh.id = "RH"

        lh = music21.stream.Part()
        lh.partName = "Left Hand"
        lh.id = "LH"

        pedal = music21.stream.Part()
        pedal.partName = "Pedal"
        pedal.id = "Pedal"

        # Add tempo and time signature
        tempo = music21.tempo.MetronomeMark(number=self.config.tempo)
        rh.append(tempo)

        ts = music21.meter.TimeSignature(
            f"{self.config.time_signature[0]}/{self.config.time_signature[1]}"
        )
        rh.append(ts)
        lh.append(music21.meter.TimeSignature(
            f"{self.config.time_signature[0]}/{self.config.time_signature[1]}"
        ))
        pedal.append(music21.meter.TimeSignature(
            f"{self.config.time_signature[0]}/{self.config.time_signature[1]}"
        ))

        # Set organ instrument
        for part in [rh, lh, pedal]:
            inst = music21.instrument.Instrument()
            inst.midiProgram = self.config.organ_program
            part.insert(0, inst)

        # Add notes
        for organ in organ_chords:
            # Right hand (can be chord)
            if organ.right_hand.pitches:
                if len(organ.right_hand.pitches) == 1:
                    n = music21.note.Note(organ.right_hand.pitches[0])
                    n.quarterLength = organ.right_hand.duration
                    rh.append(n)
                else:
                    c = music21.chord.Chord(organ.right_hand.pitches)
                    c.quarterLength = organ.right_hand.duration
                    rh.append(c)
            else:
                r = music21.note.Rest()
                r.quarterLength = organ.right_hand.duration
                rh.append(r)

            # Left hand (can be chord)
            if organ.left_hand.pitches:
                if len(organ.left_hand.pitches) == 1:
                    n = music21.note.Note(organ.left_hand.pitches[0])
                    n.quarterLength = organ.left_hand.duration
                    lh.append(n)
                else:
                    c = music21.chord.Chord(organ.left_hand.pitches)
                    c.quarterLength = organ.left_hand.duration
                    lh.append(c)
            else:
                r = music21.note.Rest()
                r.quarterLength = organ.left_hand.duration
                lh.append(r)

            # Pedal (usually single note)
            if organ.pedal.pitches:
                n = music21.note.Note(organ.pedal.pitches[0])
                n.quarterLength = organ.pedal.duration
                pedal.append(n)
            else:
                r = music21.note.Rest()
                r.quarterLength = organ.pedal.duration
                pedal.append(r)

        # Add parts to score
        score.append(rh)
        score.append(lh)
        score.append(pedal)

        # Write MIDI file
        mf = music21.midi.translate.music21ObjectToMidiFile(score)
        mf.open(str(output_path), "wb")
        mf.write()
        mf.close()

        return output_path

    def export_combined(
        self,
        satb_chords: List[SATBChord],
        organ_chords: List[OrganChord],
        output_path: Path | str,
        title: str = "Hymn",
    ) -> Path:
        """
        Export combined SATB + organ arrangement to MIDI.

        Args:
            satb_chords: List of SATB chords
            organ_chords: List of organ chords
            output_path: Path for output MIDI file
            title: Score title

        Returns:
            Path to created MIDI file
        """
        import music21

        output_path = Path(output_path)

        score = music21.stream.Score()
        score.metadata = music21.metadata.Metadata()
        score.metadata.title = title

        # Create all seven parts
        parts = {
            "Soprano": music21.stream.Part(),
            "Alto": music21.stream.Part(),
            "Tenor": music21.stream.Part(),
            "Bass": music21.stream.Part(),
            "Organ RH": music21.stream.Part(),
            "Organ LH": music21.stream.Part(),
            "Organ Pedal": music21.stream.Part(),
        }

        for name, part in parts.items():
            part.partName = name
            part.id = name

        # Add tempo
        tempo = music21.tempo.MetronomeMark(number=self.config.tempo)
        parts["Soprano"].append(tempo)

        # Add time signatures
        ts_str = f"{self.config.time_signature[0]}/{self.config.time_signature[1]}"
        for part in parts.values():
            part.append(music21.meter.TimeSignature(ts_str))

        # Set instruments
        choir_parts = ["Soprano", "Alto", "Tenor", "Bass"]
        organ_parts = ["Organ RH", "Organ LH", "Organ Pedal"]

        for name in choir_parts:
            inst = music21.instrument.Instrument()
            inst.midiProgram = self.config.choir_program
            parts[name].insert(0, inst)

        for name in organ_parts:
            inst = music21.instrument.Instrument()
            inst.midiProgram = self.config.organ_program
            parts[name].insert(0, inst)

        # Add SATB notes
        for satb in satb_chords:
            for voice_name, voice in [
                ("Soprano", satb.soprano),
                ("Alto", satb.alto),
                ("Tenor", satb.tenor),
                ("Bass", satb.bass),
            ]:
                if voice.pitch:
                    n = music21.note.Note(voice.pitch)
                    n.quarterLength = voice.duration
                    if voice_name == "Soprano" and voice.lyric:
                        n.lyric = voice.lyric
                    parts[voice_name].append(n)
                else:
                    r = music21.note.Rest()
                    r.quarterLength = voice.duration
                    parts[voice_name].append(r)

        # Add organ notes
        for organ in organ_chords:
            # RH
            if organ.right_hand.pitches:
                if len(organ.right_hand.pitches) == 1:
                    n = music21.note.Note(organ.right_hand.pitches[0])
                    n.quarterLength = organ.right_hand.duration
                    parts["Organ RH"].append(n)
                else:
                    c = music21.chord.Chord(organ.right_hand.pitches)
                    c.quarterLength = organ.right_hand.duration
                    parts["Organ RH"].append(c)
            else:
                r = music21.note.Rest()
                r.quarterLength = organ.right_hand.duration
                parts["Organ RH"].append(r)

            # LH
            if organ.left_hand.pitches:
                if len(organ.left_hand.pitches) == 1:
                    n = music21.note.Note(organ.left_hand.pitches[0])
                    n.quarterLength = organ.left_hand.duration
                    parts["Organ LH"].append(n)
                else:
                    c = music21.chord.Chord(organ.left_hand.pitches)
                    c.quarterLength = organ.left_hand.duration
                    parts["Organ LH"].append(c)
            else:
                r = music21.note.Rest()
                r.quarterLength = organ.left_hand.duration
                parts["Organ LH"].append(r)

            # Pedal
            if organ.pedal.pitches:
                n = music21.note.Note(organ.pedal.pitches[0])
                n.quarterLength = organ.pedal.duration
                parts["Organ Pedal"].append(n)
            else:
                r = music21.note.Rest()
                r.quarterLength = organ.pedal.duration
                parts["Organ Pedal"].append(r)

        # Add all parts to score
        for part in parts.values():
            score.append(part)

        # Write MIDI file
        mf = music21.midi.translate.music21ObjectToMidiFile(score)
        mf.open(str(output_path), "wb")
        mf.write()
        mf.close()

        return output_path
