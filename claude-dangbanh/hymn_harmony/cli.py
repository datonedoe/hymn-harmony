"""Command-line interface for the hymn harmonizer."""

import argparse
from pathlib import Path
import sys


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Vietnamese Catholic Hymn Harmonizer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Launch web UI
  hymn-harmony ui

  # Process a PDF file
  hymn-harmony process input.pdf -o output/

  # Convert MusicXML to SATB MIDI
  hymn-harmony convert score.musicxml -o satb.mid
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # UI command
    ui_parser = subparsers.add_parser("ui", help="Launch web interface")
    ui_parser.add_argument(
        "--port", type=int, default=7860, help="Port for web server"
    )
    ui_parser.add_argument(
        "--share", action="store_true", help="Create public link"
    )

    # Process command
    process_parser = subparsers.add_parser(
        "process", help="Process a hymn PDF"
    )
    process_parser.add_argument("input", type=Path, help="Input PDF file")
    process_parser.add_argument(
        "-o", "--output", type=Path, default=Path("."), help="Output directory"
    )
    process_parser.add_argument(
        "--tempo", type=int, default=80, help="Tempo in BPM"
    )
    process_parser.add_argument(
        "--transpose", type=int, default=0, help="Semitones to transpose"
    )
    process_parser.add_argument(
        "--no-pdf", action="store_true", help="Skip PDF generation"
    )
    process_parser.add_argument(
        "--no-audio", action="store_true", help="Skip audio synthesis"
    )

    # Convert command
    convert_parser = subparsers.add_parser(
        "convert", help="Convert MusicXML to harmonized output"
    )
    convert_parser.add_argument("input", type=Path, help="Input MusicXML file")
    convert_parser.add_argument(
        "-o", "--output", type=Path, required=True, help="Output file"
    )
    convert_parser.add_argument(
        "--format",
        choices=["midi", "pdf", "wav", "mp3"],
        help="Output format (auto-detected from extension)",
    )

    args = parser.parse_args()

    if args.command == "ui":
        from .ui import create_app

        app = create_app()
        app.launch(server_port=args.port, share=args.share)

    elif args.command == "process":
        process_pdf(args)

    elif args.command == "convert":
        convert_musicxml(args)

    else:
        parser.print_help()


def process_pdf(args):
    """Process a hymn PDF file."""
    from .omr import MusicRecognizer
    from .harmonizer import ChordParser, SATBVoicer, OrganVoicer
    from .output import MIDIExporter, PDFGenerator, AudioSynthesizer

    input_path = args.input
    output_dir = args.output
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Processing {input_path}...")

    # Initialize components
    recognizer = MusicRecognizer()
    chord_parser = ChordParser()
    satb_voicer = SATBVoicer()
    organ_voicer = OrganVoicer()
    midi_exporter = MIDIExporter()
    midi_exporter.config.tempo = args.tempo

    try:
        # Recognize music from PDF
        print("  Recognizing music...")
        recognized = recognizer.recognize_from_pdf(input_path)

        # Extract melody and chords
        melody_notes = []
        chord_symbols = []

        for measure in recognized.measures:
            for note in measure.notes:
                melody_notes.append((note.pitch, note.duration, note.lyric))
            for chord in measure.chords:
                chord_symbols.append((chord.symbol, chord.offset))

        if not melody_notes:
            print("  Warning: No notes found in PDF")
            return

        # Harmonize
        print("  Harmonizing...")
        satb_chords = satb_voicer.harmonize_melody(
            melody_notes, chord_symbols, chord_parser
        )
        organ_chords = organ_voicer.harmonize_satb_sequence(satb_chords)

        # Generate outputs
        title = input_path.stem

        # MIDI
        midi_path = output_dir / f"{title}.mid"
        print(f"  Generating MIDI: {midi_path}")
        midi_exporter.export_combined(satb_chords, organ_chords, midi_path, title)

        # PDF
        if not args.no_pdf:
            pdf_path = output_dir / f"{title}_satb.pdf"
            print(f"  Generating PDF: {pdf_path}")
            try:
                pdf_gen = PDFGenerator()
                pdf_gen.generate_satb_pdf(satb_chords, pdf_path, title)
            except Exception as e:
                print(f"  PDF generation failed: {e}")

        # Audio
        if not args.no_audio:
            wav_path = output_dir / f"{title}.wav"
            print(f"  Generating audio: {wav_path}")
            try:
                audio_synth = AudioSynthesizer()
                audio_synth.midi_to_wav(midi_path, wav_path)
            except Exception as e:
                print(f"  Audio synthesis failed: {e}")

        print("Done!")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def convert_musicxml(args):
    """Convert MusicXML to harmonized output."""
    from .omr import MusicRecognizer
    from .harmonizer import ChordParser, SATBVoicer, OrganVoicer
    from .output import MIDIExporter, PDFGenerator, AudioSynthesizer

    input_path = args.input
    output_path = args.output

    # Determine format
    fmt = args.format
    if not fmt:
        suffix = output_path.suffix.lower()
        fmt_map = {".mid": "midi", ".midi": "midi", ".pdf": "pdf", ".wav": "wav", ".mp3": "mp3"}
        fmt = fmt_map.get(suffix, "midi")

    print(f"Converting {input_path} to {fmt}...")

    # Parse MusicXML
    recognizer = MusicRecognizer()
    recognized = recognizer.parse_musicxml(input_path)

    # Extract melody and chords
    melody_notes = []
    chord_symbols = []

    for measure in recognized.measures:
        for note in measure.notes:
            melody_notes.append((note.pitch, note.duration, note.lyric))
        for chord in measure.chords:
            chord_symbols.append((chord.symbol, chord.offset))

    if not melody_notes:
        print("No notes found in MusicXML", file=sys.stderr)
        sys.exit(1)

    # Harmonize
    chord_parser = ChordParser()
    satb_voicer = SATBVoicer()
    organ_voicer = OrganVoicer()

    satb_chords = satb_voicer.harmonize_melody(melody_notes, chord_symbols, chord_parser)
    organ_chords = organ_voicer.harmonize_satb_sequence(satb_chords)

    title = input_path.stem
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if fmt == "midi":
        midi_exporter = MIDIExporter()
        midi_exporter.export_combined(satb_chords, organ_chords, output_path, title)

    elif fmt == "pdf":
        pdf_gen = PDFGenerator()
        pdf_gen.generate_satb_pdf(satb_chords, output_path, title)

    elif fmt in ("wav", "mp3"):
        import tempfile

        midi_exporter = MIDIExporter()
        audio_synth = AudioSynthesizer()

        with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as tmp:
            tmp_midi = Path(tmp.name)

        midi_exporter.export_combined(satb_chords, organ_chords, tmp_midi, title)

        if fmt == "wav":
            audio_synth.midi_to_wav(tmp_midi, output_path)
        else:
            audio_synth.midi_to_mp3(tmp_midi, output_path)

        tmp_midi.unlink()

    print(f"Output written to {output_path}")


if __name__ == "__main__":
    main()
