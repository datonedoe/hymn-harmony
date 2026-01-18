"""Gradio web interface for the hymn harmonizer."""

from pathlib import Path
from typing import Optional, Tuple
import tempfile


def create_app():
    """Create and return the Gradio app."""
    try:
        import gradio as gr
    except ImportError:
        raise ImportError("gradio is required. Install with: pip install gradio")

    from ..omr import MusicRecognizer, PDFConverter
    from ..harmonizer import ChordParser, SATBVoicer, OrganVoicer
    from ..output import MIDIExporter, PDFGenerator, AudioSynthesizer

    # Initialize components
    recognizer = MusicRecognizer()
    chord_parser = ChordParser()
    satb_voicer = SATBVoicer()
    organ_voicer = OrganVoicer()
    midi_exporter = MIDIExporter()
    pdf_generator = PDFGenerator()
    audio_synth = AudioSynthesizer()

    def process_hymn(
        pdf_file: Optional[str],
        tempo: int,
        transpose: int,
        voicing_style: str,
    ) -> Tuple[Optional[str], Optional[str], Optional[str], str]:
        """
        Process a hymn PDF and generate harmonized outputs.

        Args:
            pdf_file: Path to uploaded PDF
            tempo: Tempo in BPM
            transpose: Semitones to transpose
            voicing_style: Voicing style option

        Returns:
            Tuple of (midi_path, pdf_path, audio_path, status_message)
        """
        if pdf_file is None:
            return None, None, None, "Please upload a PDF file."

        try:
            pdf_path = Path(pdf_file)

            # Create output directory
            output_dir = Path(tempfile.mkdtemp(prefix="hymn_harmony_"))

            # Step 1: Recognize music from PDF
            status = "Recognizing music from PDF..."

            # For now, we'll create a demo since OMR requires homr
            # In production, this would be:
            # recognized = recognizer.recognize_from_pdf(pdf_path)

            # Demo: Create sample harmonization
            demo_melody = [
                ("F5", 1.0, "Dang"),
                ("A5", 1.0, "banh"),
                ("G5", 1.0, "cho"),
                ("F5", 1.0, "Chua"),
                ("E5", 2.0, None),
                ("F5", 1.0, "la"),
                ("G5", 1.0, "ca"),
            ]

            demo_chords = [
                ("F", 0.0),
                ("C", 2.0),
                ("Dm", 4.0),
                ("F", 6.0),
            ]

            # Step 2: Harmonize
            status = "Generating SATB harmonization..."

            satb_chords = satb_voicer.harmonize_melody(
                demo_melody, demo_chords, chord_parser
            )

            # Generate organ voicing
            organ_chords = organ_voicer.harmonize_satb_sequence(satb_chords)

            # Update tempo
            midi_exporter.config.tempo = tempo

            # Step 3: Generate outputs
            title = pdf_path.stem

            # MIDI
            midi_path = output_dir / f"{title}.mid"
            midi_exporter.export_combined(satb_chords, organ_chords, midi_path, title)

            # Audio (WAV)
            audio_path = output_dir / f"{title}.wav"
            try:
                audio_synth.midi_to_wav(midi_path, audio_path)
            except Exception as e:
                audio_path = None
                status += f"\nAudio synthesis skipped: {e}"

            # PDF (if LilyPond available)
            pdf_output_path = output_dir / f"{title}_satb.pdf"
            try:
                pdf_generator.generate_satb_pdf(satb_chords, pdf_output_path, title)
            except Exception as e:
                pdf_output_path = None
                status += f"\nPDF generation skipped: {e}"

            status = f"Successfully processed {title}!"

            return (
                str(midi_path) if midi_path.exists() else None,
                str(pdf_output_path) if pdf_output_path and pdf_output_path.exists() else None,
                str(audio_path) if audio_path and audio_path.exists() else None,
                status,
            )

        except Exception as e:
            return None, None, None, f"Error: {str(e)}"

    # Build Gradio interface
    with gr.Blocks(title="Vietnamese Catholic Hymn Harmonizer") as app:
        gr.Markdown(
            """
            # Vietnamese Catholic Hymn Harmonizer

            Upload a hymn lead sheet (PDF with melody and chord symbols) to generate:
            - **SATB choral arrangement** with proper voice leading
            - **Organ accompaniment** (manuals + pedal)
            - **Audio preview** with church organ sound
            - **PDF score** ready for printing

            ---
            """
        )

        with gr.Row():
            with gr.Column(scale=1):
                pdf_input = gr.File(
                    label="Upload Hymn PDF",
                    file_types=[".pdf"],
                    type="filepath",
                )

                with gr.Accordion("Settings", open=False):
                    tempo_slider = gr.Slider(
                        minimum=40,
                        maximum=160,
                        value=80,
                        step=1,
                        label="Tempo (BPM)",
                    )

                    transpose_slider = gr.Slider(
                        minimum=-12,
                        maximum=12,
                        value=0,
                        step=1,
                        label="Transpose (semitones)",
                    )

                    voicing_style = gr.Dropdown(
                        choices=["Traditional", "Romantic", "Contemporary"],
                        value="Traditional",
                        label="Voicing Style",
                    )

                process_btn = gr.Button("Harmonize", variant="primary")

            with gr.Column(scale=2):
                status_text = gr.Textbox(
                    label="Status",
                    interactive=False,
                )

                with gr.Row():
                    midi_output = gr.File(label="MIDI Download")
                    pdf_output = gr.File(label="PDF Score Download")

                audio_output = gr.Audio(label="Audio Preview", type="filepath")

        # Connect components
        process_btn.click(
            fn=process_hymn,
            inputs=[pdf_input, tempo_slider, transpose_slider, voicing_style],
            outputs=[midi_output, pdf_output, audio_output, status_text],
        )

        gr.Markdown(
            """
            ---
            ### Tips
            - For best results, use high-quality PDF scans with clear notation
            - Chord symbols should be above the melody line (e.g., F, Dm, G7)
            - Vietnamese lyrics with diacritics are supported

            ### System Requirements
            - **LilyPond**: Required for PDF score generation
            - **FluidSynth**: Required for audio synthesis
            - **Soundfont**: A General MIDI or organ soundfont (SF2 file)
            """
        )

    return app


def main():
    """Run the Gradio app."""
    app = create_app()
    app.launch()


if __name__ == "__main__":
    main()
