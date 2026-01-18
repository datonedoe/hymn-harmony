import music21
import os

def generate_midi(score, output_path):
    """
    Writes the score to a MIDI file.
    """
    try:
        score.write('midi', fp=output_path)
        print(f"MIDI generated at: {output_path}")
        return True
    except Exception as e:
        print(f"Error generating MIDI: {e}")
        return False

def generate_musicxml(score, output_path):
    """
    Writes the score to a MusicXML file.
    """
    try:
        score.write('musicxml', fp=output_path)
        print(f"MusicXML generated at: {output_path}")
        return True
    except Exception as e:
        print(f"Error generating MusicXML: {e}")
        return False
