import argparse
import os
import sys
from src import omr, harmonizer, midi_gen, text_parser
import music21

def create_demo_melody():
    """Creates a simple melody (Ode to Joy) for testing."""
    s = music21.stream.Part()
    # E E F G G F E D C C D E E D D
    notes = ['E4', 'E4', 'F4', 'G4', 'G4', 'F4', 'E4', 'D4', 'C4', 'C4', 'D4', 'E4', 'E4', 'D4', 'D4']
    durs =  [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1.5, 0.5, 2]
    
    for n_str, d in zip(notes, durs):
        n = music21.note.Note(n_str)
        n.duration.quarterLength = d
        s.append(n)
    
    return s

def main():
    parser = argparse.ArgumentParser(description="Gemini DangBanh - Hymn Harmonizer")
    parser.add_argument('input', nargs='?', help="Input file path (MusicXML, MIDI, TXT). If not provided, runs in DEMO mode.")
    parser.add_argument('--output', '-o', default='output', help="Output directory")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.output):
        os.makedirs(args.output)
    
    melody_part = None
    input_name = "demo"
    
    if args.input:
        print(f"Processing file: {args.input}")
        input_name = os.path.splitext(os.path.basename(args.input))[0]
        ext = os.path.splitext(args.input)[1].lower()
        
        score = None
        if ext == '.txt':
            score = text_parser.parse_text_file(args.input)
        else:
            score = omr.parse_input(args.input)
            
        if score:
            melody_part = omr.extract_melody(score)
        else:
            print("Failed to load input file.")
            sys.exit(1)
    else:
        print("No input file provided. Running in DEMO mode (Ode to Joy).")
        melody_part = create_demo_melody()

    if not melody_part:
        print("Could not extract melody.")
        sys.exit(1)

    print("Harmonizing...")
    h = harmonizer.ChurchHarmonizer(melody_part)
    full_score = h.harmonize()
    
    # Save outputs
    midi_path = os.path.join(args.output, f"{input_name}_harmonized.mid")
    xml_path = os.path.join(args.output, f"{input_name}_harmonized.musicxml")
    
    midi_gen.generate_midi(full_score, midi_path)
    midi_gen.generate_musicxml(full_score, xml_path)
    
    print("Done!")

if __name__ == "__main__":
    main()
