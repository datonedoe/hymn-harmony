"""Audio synthesis from MIDI using FluidSynth."""

from pathlib import Path
from typing import Optional
import subprocess
import tempfile


class AudioSynthesizer:
    """Synthesize audio from MIDI using FluidSynth and soundfonts."""

    # Default soundfont locations to search
    DEFAULT_SOUNDFONT_PATHS = [
        # macOS
        "/usr/local/share/soundfonts/default.sf2",
        "/opt/homebrew/share/soundfonts/default.sf2",
        "/usr/share/sounds/sf2/FluidR3_GM.sf2",
        # Linux
        "/usr/share/soundfonts/FluidR3_GM.sf2",
        "/usr/share/sounds/sf2/FluidR3_GM.sf2",
        "/usr/share/soundfonts/default.sf2",
        # Common locations
        "~/.local/share/soundfonts/default.sf2",
    ]

    def __init__(
        self,
        soundfont_path: Optional[str] = None,
        fluidsynth_path: Optional[str] = None,
    ):
        """
        Initialize audio synthesizer.

        Args:
            soundfont_path: Path to SF2 soundfont file
            fluidsynth_path: Path to FluidSynth executable
        """
        self.soundfont_path = soundfont_path or self._find_soundfont()
        self.fluidsynth_path = fluidsynth_path or self._find_fluidsynth()

    def _find_soundfont(self) -> Optional[str]:
        """Find a soundfont file."""
        for path_str in self.DEFAULT_SOUNDFONT_PATHS:
            path = Path(path_str).expanduser()
            if path.exists():
                return str(path)
        return None

    def _find_fluidsynth(self) -> str:
        """Find FluidSynth executable."""
        candidates = [
            "fluidsynth",
            "/usr/local/bin/fluidsynth",
            "/usr/bin/fluidsynth",
            "/opt/homebrew/bin/fluidsynth",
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

        return "fluidsynth"

    def midi_to_wav(
        self,
        midi_path: Path | str,
        output_path: Path | str,
        gain: float = 1.0,
        sample_rate: int = 44100,
    ) -> Path:
        """
        Convert MIDI file to WAV using FluidSynth.

        Args:
            midi_path: Path to input MIDI file
            output_path: Path for output WAV file
            gain: Audio gain multiplier
            sample_rate: Sample rate in Hz

        Returns:
            Path to generated WAV file
        """
        midi_path = Path(midi_path)
        output_path = Path(output_path)

        if not midi_path.exists():
            raise FileNotFoundError(f"MIDI file not found: {midi_path}")

        if not self.soundfont_path:
            raise RuntimeError(
                "No soundfont found. Please install one or specify soundfont_path.\n"
                "On macOS: brew install fluid-synth\n"
                "Then download a soundfont like FluidR3_GM.sf2"
            )

        # Build FluidSynth command
        cmd = [
            self.fluidsynth_path,
            "-ni",  # No interactive mode
            "-g", str(gain),  # Gain
            "-r", str(sample_rate),  # Sample rate
            "-F", str(output_path),  # Output file
            self.soundfont_path,
            str(midi_path),
        ]

        # Run FluidSynth
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300,  # 5 minute timeout
        )

        if result.returncode != 0:
            raise RuntimeError(f"FluidSynth failed:\n{result.stderr}")

        if not output_path.exists():
            raise RuntimeError("FluidSynth did not produce an output file")

        return output_path

    def midi_to_mp3(
        self,
        midi_path: Path | str,
        output_path: Path | str,
        bitrate: str = "192k",
        gain: float = 1.0,
    ) -> Path:
        """
        Convert MIDI file to MP3.

        Args:
            midi_path: Path to input MIDI file
            output_path: Path for output MP3 file
            bitrate: MP3 bitrate
            gain: Audio gain multiplier

        Returns:
            Path to generated MP3 file
        """
        midi_path = Path(midi_path)
        output_path = Path(output_path)

        # First convert to WAV
        with tempfile.TemporaryDirectory() as tmpdir:
            wav_path = Path(tmpdir) / "temp.wav"
            self.midi_to_wav(midi_path, wav_path, gain=gain)

            # Convert WAV to MP3 using pydub or ffmpeg
            try:
                from pydub import AudioSegment

                audio = AudioSegment.from_wav(str(wav_path))
                audio.export(str(output_path), format="mp3", bitrate=bitrate)
            except ImportError:
                # Try ffmpeg directly
                result = subprocess.run(
                    [
                        "ffmpeg", "-y",
                        "-i", str(wav_path),
                        "-b:a", bitrate,
                        str(output_path),
                    ],
                    capture_output=True,
                    text=True,
                )
                if result.returncode != 0:
                    raise RuntimeError(
                        f"MP3 conversion failed. Install pydub or ffmpeg.\n{result.stderr}"
                    )

        return output_path

    def synthesize_with_organ_soundfont(
        self,
        midi_path: Path | str,
        output_path: Path | str,
        organ_soundfont: Optional[str] = None,
    ) -> Path:
        """
        Synthesize MIDI with a church organ soundfont.

        Args:
            midi_path: Path to input MIDI file
            output_path: Path for output audio file
            organ_soundfont: Path to organ-specific soundfont

        Returns:
            Path to generated audio file
        """
        # Use organ soundfont if provided
        original_sf = self.soundfont_path

        if organ_soundfont:
            if not Path(organ_soundfont).exists():
                raise FileNotFoundError(f"Organ soundfont not found: {organ_soundfont}")
            self.soundfont_path = organ_soundfont

        try:
            # Determine output format from extension
            output_path = Path(output_path)
            if output_path.suffix.lower() == ".mp3":
                return self.midi_to_mp3(midi_path, output_path)
            else:
                return self.midi_to_wav(midi_path, output_path)
        finally:
            self.soundfont_path = original_sf

    def get_soundfont_info(self) -> dict:
        """Get information about the current soundfont."""
        if not self.soundfont_path:
            return {"available": False, "path": None}

        return {
            "available": True,
            "path": self.soundfont_path,
            "exists": Path(self.soundfont_path).exists(),
        }
