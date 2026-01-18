import music21
from music21 import chord, stream, note, interval, pitch, key, roman

class ChurchHarmonizer:
    def __init__(self, melody_part):
        self.melody = melody_part
        self.key = self.analyze_key()
        
    def analyze_key(self):
        """Analyzes the key of the melody."""
        return self.melody.analyze('key')

    def harmonize(self):
        """
        Generates a 4-part SATB harmonization.
        Returns a music21.stream.Score.
        """
        # Create parts
        soprano = self.melody  # Use the original melody as Soprano
        alto = stream.Part()
        tenor = stream.Part()
        bass = stream.Part()
        
        soprano.id = 'Soprano'
        alto.id = 'Alto'
        tenor.id = 'Tenor'
        bass.id = 'Bass'

        # Flatten melody to get notes
        flat_melody = soprano.flat.notesAndRests
        
        # Scale degrees to Chord mapping (Simplified Functional Harmony)
        # 1: I, IV, vi
        # 2: ii, V, vii
        # 3: I, iii, vi
        # 4: ii, IV, vii
        # 5: I, iii, V
        # 6: ii, IV, vi
        # 7: iii, V, vii
        
        # We will prioritize I, IV, V for a strong hymn sound
        
        last_alto = None
        last_tenor = None
        
        for n in flat_melody:
            if isinstance(n, note.Rest):
                alto.append(note.Rest(duration=n.duration))
                tenor.append(note.Rest(duration=n.duration))
                bass.append(note.Rest(duration=n.duration))
                continue
                
            # It's a note or chord
            if n.isChord:
                m_pitch = n.sortAscending().pitches[-1] # Take highest note
            else:
                m_pitch = n.pitch
            
            m_degree = self.key.getScaleDegreeFromPitch(m_pitch)
            
            # Simple decision logic for chord selection
            # Prioritize Tonic (I), Dominant (V), Subdominant (IV)
            
            chosen_chord_root = None
            
            # Map scale degree to a likely chord root (scale degree of root)
            # Default mapping for Major
            degree_map = {
                1: 1, # I
                2: 5, # V
                3: 1, # I
                4: 4, # IV
                5: 1, # I (or V) - let's check context or alternate
                6: 4, # IV
                7: 5  # V
            }
            
            # Adjust for Minor Key
            is_minor = (self.key.mode == 'minor')
            
            if is_minor:
                # i, iv, V (major), VI
                degree_map = {
                    1: 1, # i
                    2: 5, # V (Dominant)
                    3: 1, # i
                    4: 4, # iv
                    5: 1, # i (or V)
                    6: 4, # iv (or VI)
                    7: 5  # V (Dominant)
                }
            
            chosen_chord_root = degree_map.get(m_degree, 1)

            # Special case for scale degree 5 in Melody:
            # In major: usually I or V.
            # In minor: usually i or V.
            if m_degree == 5:
                # Simple heuristic: toggle or random?
                # For church music, if it's a long note, likely Tonic.
                # If short passing, could be V.
                # Let's default to Tonic (1) as it's safe, unless it's the end of a phrase (V).
                pass

            # Build the chord
            # For Minor keys, we want the Dominant (V) to be Major (Harmonic Minor)
            # RomanNumeral(5, key) gives v (minor) by default in natural minor.
            # We must specify "major" for V if we want proper cadence.
            
            rn_str = str(chosen_chord_root)
            if is_minor and chosen_chord_root == 5:
                # Force Major V
                rn = roman.RomanNumeral('V', self.key)
            else:
                rn = roman.RomanNumeral(chosen_chord_root, self.key)
            
            chord_pitches = rn.pitches
            
            # VOICING LOGIC (Minimizing Voice Movement)
            # 1. Bass: Root of the chord (placed in lower octave)
            # Use the root from the generated RomanNumeral to ensure we match the chord
            bass_root = rn.root()
            bass_p = pitch.Pitch(bass_root.name)
            bass_p.octave = 2 if bass_p.name < 'C' else 3 
            while bass_p.midi > 55: bass_p.octave -= 1
            while bass_p.midi < 36: bass_p.octave += 1

            # 2. Alto and Tenor
            # Generate valid candidates for Alto (A) and Tenor (T)
            # Constraints: Bass < T < A < Soprano (melody)
            # Ranges (approx): T (C3-G4), A (G3-D5)
            
            candidates = []
            for cp in chord_pitches:
                p_name = cp.name
                for oct in [3, 4]:
                    p = pitch.Pitch(p_name + str(oct))
                    if p.midi > bass_p.midi and p.midi < m_pitch.midi:
                        candidates.append(p)
            
            candidates.sort(key=lambda x: x.midi)
            
            # Select A and T from candidates
            best_alto = None
            best_tenor = None
            
            if len(candidates) >= 2:
                # We have at least 2 notes between Bass and Soprano.
                # Try to pick ones that minimize movement from previous chord
                
                if not last_alto or not last_tenor:
                    # First chord: Open voicing
                    best_alto = candidates[-1]
                    best_tenor = candidates[-2]
                else:
                    # Find pair (t, a) that minimizes (|t - last_t| + |a - last_a|)
                    min_cost = float('inf')
                    for i in range(len(candidates)):
                        for j in range(i + 1, len(candidates)):
                            t_cand = candidates[i]
                            a_cand = candidates[j]
                            
                            cost = abs(t_cand.midi - last_tenor.midi) + abs(a_cand.midi - last_alto.midi)
                            if cost < min_cost:
                                min_cost = cost
                                best_tenor = t_cand
                                best_alto = a_cand
            
            elif len(candidates) == 1:
                # Only one note fits. Double it? Or double Bass/Soprano?
                # Let's double the valid candidate
                best_alto = candidates[0]
                best_tenor = candidates[0]
            else:
                # Emergency fallback (should be rare in valid ranges)
                best_alto = pitch.Pitch('G4')
                best_tenor = pitch.Pitch('E4')

            # Update history
            last_alto = best_alto
            last_tenor = best_tenor

            # Create Note objects
            an = note.Note(best_alto)
            tn = note.Note(best_tenor)
            bn = note.Note(bass_p)
            
            an.duration = n.duration
            tn.duration = n.duration
            bn.duration = n.duration
            
            alto.append(an)
            tenor.append(tn)
            bass.append(bn)

        # Combine parts into a Score
        full_score = stream.Score()
        
        # Ensure all parts have measures for consistency
        soprano_m = soprano.makeMeasures() if not soprano.hasMeasures() else soprano
        alto_m = alto.makeMeasures()
        tenor_m = tenor.makeMeasures()
        bass_m = bass.makeMeasures()

        full_score.insert(0, soprano_m)
        full_score.insert(0, alto_m)
        full_score.insert(0, tenor_m)
        full_score.insert(0, bass_m)
        
        return full_score

