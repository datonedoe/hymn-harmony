"""PDF sheet music generation using LilyPond."""

from pathlib import Path
from typing import List, Optional
import subprocess
import tempfile

from ..harmonizer.voice_leading import SATBChord
from ..harmonizer.organ_voicing import OrganChord


class PDFGenerator:
    """Generate PDF sheet music from harmonized scores."""

    # LilyPond pitch names
    PITCH_TO_LILY = {
        "C": "c", "C#": "cis", "Db": "des", "D": "d", "D#": "dis",
        "Eb": "ees", "E": "e", "F": "f", "F#": "fis", "Gb": "ges",
        "G": "g", "G#": "gis", "Ab": "aes", "A": "a", "A#": "ais",
        "Bb": "bes", "B": "b",
    }

    def __init__(self, lilypond_path: Optional[str] = None):
        """
        Initialize PDF generator.

        Args:
            lilypond_path: Path to LilyPond executable (auto-detect if None)
        """
        self.lilypond_path = lilypond_path or self._find_lilypond()

    def _find_lilypond(self) -> str:
        """Find LilyPond executable."""
        # Common locations
        candidates = [
            "lilypond",
            "/usr/local/bin/lilypond",
            "/usr/bin/lilypond",
            "/opt/homebrew/bin/lilypond",
            "/Applications/LilyPond.app/Contents/Resources/bin/lilypond",
        ]

        for path in candidates:
            try:
                result = subprocess.run(
                    [path, "--version"],
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
                if result.returncode == 0:
                    return path
            except (subprocess.TimeoutExpired, FileNotFoundError):
                continue

        return "lilypond"  # Hope it's in PATH

    def pitch_to_lilypond(self, pitch: str) -> str:
        """
        Convert pitch string to LilyPond notation.

        Args:
            pitch: Pitch like "C4", "F#5"

        Returns:
            LilyPond pitch like "c'", "fis''"
        """
        if not pitch:
            return "r"  # Rest

        # Extract note and octave
        if pitch[-1].isdigit():
            if len(pitch) >= 3 and pitch[-2].isdigit():
                note = pitch[:-2]
                octave = int(pitch[-2:])
            else:
                note = pitch[:-1]
                octave = int(pitch[-1])
        else:
            note = pitch
            octave = 4

        lily_note = self.PITCH_TO_LILY.get(note, note.lower())

        # LilyPond octave markers: c is C4, c' is C5, c'' is C6, c, is C3
        octave_diff = octave - 4
        if octave_diff > 0:
            lily_note += "'" * octave_diff
        elif octave_diff < 0:
            lily_note += "," * abs(octave_diff)

        return lily_note

    def duration_to_lilypond(self, duration: float) -> str:
        """
        Convert quarter-note duration to LilyPond duration.

        Args:
            duration: Duration in quarter notes

        Returns:
            LilyPond duration string (e.g., "4", "2", "8")
        """
        # Map common durations
        duration_map = {
            4.0: "1",  # Whole
            3.0: "2.",  # Dotted half
            2.0: "2",  # Half
            1.5: "4.",  # Dotted quarter
            1.0: "4",  # Quarter
            0.75: "8.",  # Dotted eighth
            0.5: "8",  # Eighth
            0.25: "16",  # Sixteenth
        }

        if duration in duration_map:
            return duration_map[duration]

        # Default to quarter note for unusual durations
        return "4"

    def escape_lyric(self, lyric: str) -> str:
        """Escape Vietnamese lyrics for LilyPond."""
        if not lyric:
            return ""

        # LilyPond handles Unicode well, just escape special chars
        lyric = lyric.replace('"', '\\"')
        lyric = lyric.replace("_", r"\_")

        return lyric

    def generate_satb_lilypond(
        self,
        satb_chords: List[SATBChord],
        title: str = "Hymn",
        composer: str = "",
        key: str = "c \\major",
        time_sig: str = "4/4",
    ) -> str:
        """
        Generate LilyPond source for SATB score.

        Args:
            satb_chords: List of SATB chords
            title: Score title
            composer: Composer name
            key: LilyPond key signature
            time_sig: Time signature

        Returns:
            LilyPond source code as string
        """
        # Build voice content
        soprano_notes = []
        alto_notes = []
        tenor_notes = []
        bass_notes = []
        lyrics = []

        for satb in satb_chords:
            dur = self.duration_to_lilypond(satb.soprano.duration)

            # Soprano
            s_pitch = self.pitch_to_lilypond(satb.soprano.pitch)
            soprano_notes.append(f"{s_pitch}{dur}")

            # Alto
            a_pitch = self.pitch_to_lilypond(satb.alto.pitch)
            alto_notes.append(f"{a_pitch}{dur}")

            # Tenor
            t_pitch = self.pitch_to_lilypond(satb.tenor.pitch)
            tenor_notes.append(f"{t_pitch}{dur}")

            # Bass
            b_pitch = self.pitch_to_lilypond(satb.bass.pitch)
            bass_notes.append(f"{b_pitch}{dur}")

            # Lyrics
            if satb.soprano.lyric:
                lyrics.append(self.escape_lyric(satb.soprano.lyric))

        soprano_str = " ".join(soprano_notes)
        alto_str = " ".join(alto_notes)
        tenor_str = " ".join(tenor_notes)
        bass_str = " ".join(bass_notes)
        lyrics_str = " ".join(lyrics) if lyrics else ""

        template = f'''\\version "2.24.0"

\\header {{
  title = "{title}"
  composer = "{composer}"
}}

global = {{
  \\key {key}
  \\time {time_sig}
}}

soprano = \\relative c'' {{
  \\global
  {soprano_str}
  \\bar "|."
}}

alto = \\relative c' {{
  \\global
  {alto_str}
}}

tenor = \\relative c' {{
  \\global
  {tenor_str}
}}

bass = \\relative c {{
  \\global
  {bass_str}
}}

verse = \\lyricmode {{
  {lyrics_str}
}}

\\score {{
  \\new ChoirStaff <<
    \\new Staff = "sa" <<
      \\new Voice = "soprano" {{ \\voiceOne \\soprano }}
      \\new Voice = "alto" {{ \\voiceTwo \\alto }}
    >>
    \\new Lyrics \\lyricsto "soprano" \\verse
    \\new Staff = "tb" <<
      \\clef bass
      \\new Voice = "tenor" {{ \\voiceOne \\tenor }}
      \\new Voice = "bass" {{ \\voiceTwo \\bass }}
    >>
  >>
  \\layout {{ }}
  \\midi {{ \\tempo 4 = 80 }}
}}
'''
        return template

    def generate_organ_lilypond(
        self,
        organ_chords: List[OrganChord],
        title: str = "Hymn (Organ)",
        composer: str = "",
        key: str = "c \\major",
        time_sig: str = "4/4",
    ) -> str:
        """
        Generate LilyPond source for organ score.

        Args:
            organ_chords: List of organ chords
            title: Score title
            composer: Composer name
            key: LilyPond key signature
            time_sig: Time signature

        Returns:
            LilyPond source code as string
        """
        rh_notes = []
        lh_notes = []
        pedal_notes = []

        for organ in organ_chords:
            dur = self.duration_to_lilypond(organ.right_hand.duration)

            # Right hand (may be chord)
            if organ.right_hand.pitches:
                if len(organ.right_hand.pitches) == 1:
                    rh_notes.append(
                        f"{self.pitch_to_lilypond(organ.right_hand.pitches[0])}{dur}"
                    )
                else:
                    pitches = " ".join(
                        self.pitch_to_lilypond(p) for p in organ.right_hand.pitches
                    )
                    rh_notes.append(f"<{pitches}>{dur}")
            else:
                rh_notes.append(f"r{dur}")

            # Left hand
            if organ.left_hand.pitches:
                if len(organ.left_hand.pitches) == 1:
                    lh_notes.append(
                        f"{self.pitch_to_lilypond(organ.left_hand.pitches[0])}{dur}"
                    )
                else:
                    pitches = " ".join(
                        self.pitch_to_lilypond(p) for p in organ.left_hand.pitches
                    )
                    lh_notes.append(f"<{pitches}>{dur}")
            else:
                lh_notes.append(f"r{dur}")

            # Pedal
            if organ.pedal.pitches:
                pedal_notes.append(
                    f"{self.pitch_to_lilypond(organ.pedal.pitches[0])}{dur}"
                )
            else:
                pedal_notes.append(f"r{dur}")

        rh_str = " ".join(rh_notes)
        lh_str = " ".join(lh_notes)
        pedal_str = " ".join(pedal_notes)

        template = f'''\\version "2.24.0"

\\header {{
  title = "{title}"
  composer = "{composer}"
  instrument = "Organ"
}}

global = {{
  \\key {key}
  \\time {time_sig}
}}

right = \\relative c'' {{
  \\global
  {rh_str}
  \\bar "|."
}}

left = \\relative c' {{
  \\global
  {lh_str}
}}

pedal = \\relative c {{
  \\global
  {pedal_str}
}}

\\score {{
  <<
    \\new PianoStaff <<
      \\new Staff = "right" {{ \\right }}
      \\new Staff = "left" {{ \\clef bass \\left }}
    >>
    \\new Staff = "pedal" {{ \\clef bass \\pedal }}
  >>
  \\layout {{ }}
  \\midi {{ \\tempo 4 = 80 }}
}}
'''
        return template

    def compile_lilypond(
        self,
        lily_source: str,
        output_path: Path | str,
    ) -> Path:
        """
        Compile LilyPond source to PDF.

        Args:
            lily_source: LilyPond source code
            output_path: Desired output PDF path

        Returns:
            Path to generated PDF
        """
        output_path = Path(output_path)

        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            lily_file = tmpdir / "score.ly"

            # Write LilyPond source
            lily_file.write_text(lily_source, encoding="utf-8")

            # Compile
            result = subprocess.run(
                [
                    self.lilypond_path,
                    "-o", str(tmpdir / "score"),
                    str(lily_file),
                ],
                capture_output=True,
                text=True,
                cwd=tmpdir,
            )

            if result.returncode != 0:
                raise RuntimeError(f"LilyPond compilation failed:\n{result.stderr}")

            # Find generated PDF
            pdf_file = tmpdir / "score.pdf"
            if not pdf_file.exists():
                raise RuntimeError("LilyPond did not produce a PDF file")

            # Copy to output location
            output_path.parent.mkdir(parents=True, exist_ok=True)
            import shutil
            shutil.copy(pdf_file, output_path)

        return output_path

    def generate_satb_pdf(
        self,
        satb_chords: List[SATBChord],
        output_path: Path | str,
        title: str = "Hymn",
        composer: str = "",
        key: str = "c \\major",
        time_sig: str = "4/4",
    ) -> Path:
        """
        Generate PDF for SATB arrangement.

        Args:
            satb_chords: List of SATB chords
            output_path: Output PDF path
            title: Score title
            composer: Composer name
            key: Key signature
            time_sig: Time signature

        Returns:
            Path to generated PDF
        """
        lily_source = self.generate_satb_lilypond(
            satb_chords, title, composer, key, time_sig
        )
        return self.compile_lilypond(lily_source, output_path)

    def generate_organ_pdf(
        self,
        organ_chords: List[OrganChord],
        output_path: Path | str,
        title: str = "Hymn (Organ)",
        composer: str = "",
        key: str = "c \\major",
        time_sig: str = "4/4",
    ) -> Path:
        """
        Generate PDF for organ arrangement.

        Args:
            organ_chords: List of organ chords
            output_path: Output PDF path
            title: Score title
            composer: Composer name
            key: Key signature
            time_sig: Time signature

        Returns:
            Path to generated PDF
        """
        lily_source = self.generate_organ_lilypond(
            organ_chords, title, composer, key, time_sig
        )
        return self.compile_lilypond(lily_source, output_path)
