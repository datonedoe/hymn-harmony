import music21

def parse_text_file(file_path):
    """
    Parses a simple text file defining the melody.
    
    Format:
    KEY: F Major
    TIME: 3/4
    F4 1.0
    G4 1.0
    A4 1.5
    ...
    """
    s = music21.stream.Score()
    p = music21.stream.Part()
    p.id = 'Soprano'
    
    with open(file_path, 'r') as f:
        lines = f.readlines()
    
    current_key = 'C'
    current_time = '4/4'
    
    # Process Header
    for line in lines:
        line = line.strip()
        if not line or line.startswith('#'): continue
        
        if line.upper().startswith('KEY:'):
            k_str = line.split(':')[1].strip()
            # Handle "F Major" or "G Minor"
            if 'Major' in k_str:
                tonic = k_str.replace('Major', '').strip()
                p.append(music21.key.Key(tonic, 'major'))
            elif 'Minor' in k_str:
                tonic = k_str.replace('Minor', '').strip()
                p.append(music21.key.Key(tonic, 'minor'))
            else:
                p.append(music21.key.Key(k_str))
            continue
            
        if line.upper().startswith('TIME:'):
            t_str = line.split(':')[1].strip()
            p.append(music21.meter.TimeSignature(t_str))
            continue
            
        # Parse Notes
        # Expected: "NoteName Duration" or just "NoteName" (default 1.0)
        parts = line.split()
        note_str = parts[0]
        dur_val = 1.0
        
        if len(parts) > 1:
            try:
                dur_val = float(parts[1])
            except:
                pass # Default to 1.0
        
        if note_str.upper() == 'R':
            n = music21.note.Rest()
        else:
            try:
                n = music21.note.Note(note_str)
            except:
                print(f"Skipping invalid note: {note_str}")
                continue
                
        n.duration.quarterLength = dur_val
        p.append(n)
    
    # Organize into measures
    p.makeMeasures(inPlace=True)
    s.insert(0, p)
    return s
