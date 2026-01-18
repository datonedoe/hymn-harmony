import music21
import os

def parse_input(file_path):
    """
    Parses the input file (MusicXML, MIDI, etc.) into a music21 Stream.
    
    Args:
        file_path (str): Path to the input file.
        
    Returns:
        music21.stream.Score: The parsed score.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
        
    try:
        score = music21.converter.parse(file_path)
        return score
    except Exception as e:
        print(f"Error parsing file: {e}")
        return None

def extract_melody(score):
    """
    Extracts the top-most part (assumed to be melody) from the score.
    """
    if not score:
        return None
        
    # If it has parts, take the first one (usually Soprano/Melody)
    if score.hasPartLikeStreams():
        return score.parts[0]
    else:
        # It might be a flat stream already
        return score
