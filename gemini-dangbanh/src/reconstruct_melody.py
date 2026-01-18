import music21

def create_dang_banh_standard():
    score = music21.stream.Score()
    melody = music21.stream.Part()
    melody.id = 'Melody'
    
    # Key: F Major (1 flat)
    melody.append(music21.key.Key('F'))
    # Time: 3/4
    melody.append(music21.meter.TimeSignature('3/4'))
    
    # Helper to add notes
    def add(note_name, length, lyric=None):
        if note_name == 'r':
            n = music21.note.Rest()
        else:
            n = music21.note.Note(note_name)
        n.duration.quarterLength = length
        if lyric:
            n.lyric = lyric
        melody.append(n)

    # --- VERSE 1 ---
    # 1.2.3.4. Cùng dâng lên bàn thờ Chúa
    # Measures 1-4
    add('F4', 1.0, "Cùng")
    add('F4', 1.0, "dâng")
    add('G4', 1.0, "lên")
    
    add('A4', 1.5, "bàn")
    add('G4', 0.5, "thờ")
    add('F4', 1.0, "Chúa")
    
    add('G4', 1.0, "bánh")
    add('F4', 1.0, "miến")
    add('G4', 1.0, "với")
    
    add('A4', 3.0, "rượu") # Ties over or hold
    
    # nho, tinh hoa của ngàn đồng lúa
    # Measures 5-8
    add('C5', 1.0, "nho,")
    add('C5', 1.0, "tinh")
    add('C5', 1.0, "hoa")
    
    add('D5', 1.5, "của")
    add('C5', 0.5, "ngàn")
    add('Bb4', 1.0, "đồng")
    
    add('A4', 1.0, "lúa")
    add('G4', 1.0, "của")
    add('A4', 1.0, "lòng")
    
    n = music21.note.Note('F4')
    n.duration.quarterLength = 3.0
    n.lyric = "yêu"
    n.expressions.append(music21.expressions.Fermata())
    melody.append(n)
    
    # Chúa. Nguyện xin Cha lành...
    # Transition / Part B
    # Measures 9-12
    # "Chúa. (rest)"
    # Note: The structure often repeats or varies here.
    # Let's approximate the "Nguyện xin Cha lành" phrase
    
    # Pick up notes or next phrase
    add('A4', 1.5, "Nguyện")
    add('Bb4', 0.5, "xin")
    add('C5', 1.0, "Cha")
    
    add('D5', 1.0, "lành")
    add('C5', 1.0, "trông")
    add('A4', 1.0, "đến")
    
    add('G4', 1.5, "thánh")
    add('F4', 0.5, "hóa")
    add('G4', 1.0, "cho")
    
    add('A4', 3.0, "lễ")
    
    # dâng nhận...
    add('F4', 1.0, "dâng")
    add('A4', 1.0, "nhận")
    add('G4', 1.0, "về") # Approximate ending of verse
    
    # --- CHORUS (ĐK) ---
    # Rượu lành bánh thơm dâng về...
    # Usually modulation or higher range, but often stays in F
    
    add('C5', 1.0, "Rượu")
    add('A4', 1.0, "lành")
    add('F4', 1.0, "bánh")
    
    add('Bb4', 1.5, "thơm")
    add('A4', 0.5, "dâng")
    add('G4', 1.0, "về")
    
    add('C5', 1.0, "trước")
    add('D5', 1.0, "bàn")
    add('C5', 1.0, "thờ")
    
    add('F5', 2.0, "Chúa") # Climax note often F5
    add('r', 1.0)
    
    melody.makeMeasures(inPlace=True)
    score.append(melody)
    
    # Save
    output_path = 'gemini-dangbanh/src/DangBanh_Reconstructed.musicxml'
    score.write('musicxml', output_path)
    print(f"Reconstructed melody saved to {output_path}")

if __name__ == '__main__':
    create_dang_banh_standard()
