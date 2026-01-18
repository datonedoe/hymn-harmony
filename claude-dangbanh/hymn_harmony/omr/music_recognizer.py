"""Music recognition using OMR (Optical Music Recognition)."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Tuple
import tempfile


@dataclass
class RecognizedNote:
    """A note extracted from OMR."""

    pitch: str  # e.g., "C4", "F#5"
    duration: float  # in quarter notes
    offset: float  # position in quarter notes
    lyric: Optional[str] = None


@dataclass
class RecognizedChord:
    """A chord symbol extracted from OMR."""

    symbol: str  # e.g., "F", "C7", "Dm"
    offset: float  # position in quarter notes


@dataclass
class RecognizedMeasure:
    """A measure of recognized music."""

    number: int
    notes: List[RecognizedNote] = field(default_factory=list)
    chords: List[RecognizedChord] = field(default_factory=list)


@dataclass
class RecognizedScore:
    """Complete recognized score from OMR."""

    title: Optional[str] = None
    key: Optional[str] = None
    time_signature: Tuple[int, int] = (4, 4)
    measures: List[RecognizedMeasure] = field(default_factory=list)
    musicxml_path: Optional[Path] = None


class MusicRecognizer:
    """
    OMR-based music recognition using homr library.

    Falls back to music21's MusicXML parsing if homr is unavailable.
    """

    def __init__(self, use_gpu: bool = False):
        """
        Initialize the music recognizer.

        Args:
            use_gpu: Whether to use GPU acceleration for OMR
        """
        self.use_gpu = use_gpu
        self._homr_available = self._check_homr()

    def _check_homr(self) -> bool:
        """Check if homr is available."""
        try:
            import homr
            return True
        except ImportError:
            return False

    def recognize_from_image(self, image_path: Path | str) -> RecognizedScore:
        """
        Recognize music from an image file.

        Args:
            image_path: Path to the image file

        Returns:
            RecognizedScore with extracted music data
        """
        image_path = Path(image_path)
        if not image_path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")

        if self._homr_available:
            return self._recognize_with_homr(image_path)
        else:
            raise ImportError(
                "homr is required for image recognition. Install with: pip install homr"
            )

    def _recognize_with_homr(self, image_path: Path) -> RecognizedScore:
        """Use homr for OMR."""
        import homr

        # Create temp directory for MusicXML output
        with tempfile.TemporaryDirectory(prefix="hymn_harmony_") as tmpdir:
            output_dir = Path(tmpdir)

            # Run homr recognition
            result = homr.recognize(
                str(image_path),
                output_dir=str(output_dir),
            )

            # Find generated MusicXML
            musicxml_files = list(output_dir.glob("*.musicxml")) + list(
                output_dir.glob("*.xml")
            )

            if not musicxml_files:
                raise RuntimeError("homr did not produce MusicXML output")

            # Parse the MusicXML
            return self.parse_musicxml(musicxml_files[0])

    def recognize_from_pdf(self, pdf_path: Path | str) -> RecognizedScore:
        """
        Recognize music from a PDF file.

        Args:
            pdf_path: Path to the PDF file

        Returns:
            RecognizedScore with extracted music data
        """
        from .pdf_converter import PDFConverter

        pdf_path = Path(pdf_path)
        converter = PDFConverter(dpi=300)

        # Convert PDF to images
        with tempfile.TemporaryDirectory(prefix="hymn_harmony_") as tmpdir:
            output_dir = Path(tmpdir)
            image_paths = converter.convert(pdf_path, output_dir)

            # For now, process first page only
            # TODO: Handle multi-page scores
            if image_paths:
                return self.recognize_from_image(image_paths[0])
            else:
                raise RuntimeError("PDF conversion produced no images")

    def parse_musicxml(self, musicxml_path: Path | str) -> RecognizedScore:
        """
        Parse a MusicXML file using music21.

        Args:
            musicxml_path: Path to MusicXML file

        Returns:
            RecognizedScore with parsed music data
        """
        try:
            import music21
        except ImportError:
            raise ImportError("music21 is required. Install with: pip install music21")

        musicxml_path = Path(musicxml_path)
        score = music21.converter.parse(str(musicxml_path))

        result = RecognizedScore(musicxml_path=musicxml_path)

        # Extract title
        if score.metadata and score.metadata.title:
            result.title = score.metadata.title

        # Extract key signature
        keys = score.flatten().getElementsByClass("KeySignature")
        if keys:
            key = keys[0]
            result.key = key.asKey().name

        # Extract time signature
        time_sigs = score.flatten().getElementsByClass("TimeSignature")
        if time_sigs:
            ts = time_sigs[0]
            result.time_signature = (ts.numerator, ts.denominator)

        # Process measures
        parts = score.parts
        if not parts:
            return result

        # Use first part (melody)
        melody_part = parts[0]

        for measure in melody_part.getElementsByClass("Measure"):
            rec_measure = RecognizedMeasure(number=measure.number)

            # Extract notes
            for element in measure.notesAndRests:
                if isinstance(element, music21.note.Note):
                    lyric_text = None
                    if element.lyric:
                        lyric_text = element.lyric

                    rec_note = RecognizedNote(
                        pitch=element.nameWithOctave,
                        duration=float(element.quarterLength),
                        offset=float(element.offset),
                        lyric=lyric_text,
                    )
                    rec_measure.notes.append(rec_note)

            # Extract chord symbols
            for cs in measure.getElementsByClass("ChordSymbol"):
                rec_chord = RecognizedChord(
                    symbol=cs.figure,
                    offset=float(cs.offset),
                )
                rec_measure.chords.append(rec_chord)

            result.measures.append(rec_measure)

        return result

    def parse_musicxml_to_music21(self, musicxml_path: Path | str) -> "music21.stream.Score":
        """
        Parse MusicXML and return the music21 Score object directly.

        Args:
            musicxml_path: Path to MusicXML file

        Returns:
            music21 Score object for further processing
        """
        import music21

        return music21.converter.parse(str(musicxml_path))
