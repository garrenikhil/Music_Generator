import streamlit as st
import pickle
import numpy as np
from tensorflow.keras.models import load_model
import tempfile
import os
from music21 import stream, note, chord, tempo, meter, key
import base64

# -------------------------------
# Page setup
# -------------------------------
st.set_page_config(
    page_title="🎵 Multi-Composer Music Generator", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .generation-card {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #667eea;
    }
    .info-card {
        background: #e3f2fd;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #90caf9;
    }
    .model-info {
        background: #f1f8e9;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #8bc34a;
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------
# Helper Functions
# -------------------------------
@st.cache_resource
def load_bundled_model():
    """Load the pre-trained model and mappings"""
    try:
        # These files should be in your app directory
        model = load_model("models/multi_composer_model.h5")
        with open("models/note_mappings.pkl", "rb") as f:
            mappings = pickle.load(f)
        
        if isinstance(mappings, dict) and 'note2ind' in mappings:
            note2ind = mappings['note2ind']
            ind2note = mappings['ind2note']
        else:
            note2ind = mappings
            ind2note = {i: n for n, i in note2ind.items()}
        
        return model, note2ind, ind2note
    except FileNotFoundError:
        return None, None, None
    except Exception as e:
        st.error(f"Error loading bundled model: {str(e)}")
        return None, None, None

def create_midi_from_notes(generated_notes, bpm=120):
    """Convert generated notes to a MIDI stream"""
    midi_stream = stream.Stream()
    
    # Add tempo and time signature
    midi_stream.append(tempo.TempoIndication(number=bpm))
    midi_stream.append(meter.TimeSignature('4/4'))
    midi_stream.append(key.KeySignature(0))  # C major
    
    for note_string in generated_notes:
        if '.' in note_string:  # It's a chord
            chord_notes = note_string.split('.')
            try:
                chord_obj = chord.Chord([int(n) for n in chord_notes])
                chord_obj.quarterLength = 0.5
                midi_stream.append(chord_obj)
            except:
                try:
                    note_obj = note.Note(chord_notes[0])
                    note_obj.quarterLength = 0.5
                    midi_stream.append(note_obj)
                except:
                    continue
        else:  # It's a single note
            try:
                note_obj = note.Note(note_string)
                note_obj.quarterLength = 0.5
                midi_stream.append(note_obj)
            except:
                continue
    
    return midi_stream

def get_download_link(midi_stream, filename="generated_music.mid"):
    """Create a download link for the MIDI file"""
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mid')
    midi_stream.write('midi', fp=temp_file.name)
    
    with open(temp_file.name, 'rb') as f:
        midi_bytes = f.read()
    
    os.unlink(temp_file.name)
    
    b64 = base64.b64encode(midi_bytes).decode()
    href = f'<a href="data:audio/midi;base64,{b64}" download="{filename}" style="text-decoration: none; background: #667eea; color: white; padding: 0.5rem 1rem; border-radius: 5px;">📥 Download MIDI File</a>'
    return href

# -------------------------------
# Load Models
# -------------------------------
model, note2ind, ind2note = load_bundled_model()

# -------------------------------
# Sidebar
# -------------------------------
st.sidebar.header("🎼 App Mode")

# Choose between bundled model or upload
use_bundled = st.sidebar.radio(
    "Select Model Source:",
    ["🎵 Use Built-in Models (Ready to Go!)", "📤 Upload Custom Model"]
)

uploaded_model = None
uploaded_mapping = None

if use_bundled == "📤 Upload Custom Model":
    st.sidebar.subheader("Upload Your Files")
    uploaded_model = st.sidebar.file_uploader("Upload Model (.h5)", type=["h5"])
    uploaded_mapping = st.sidebar.file_uploader("Upload Mappings (.pkl)", type=["pkl"])

# Model status
if use_bundled == "🎵 Use Built-in Models (Ready to Go!)":
    if model is not None:
        st.sidebar.success("✅ Built-in model ready!")
        st.sidebar.info("🎭 Trained on: Bach, Beethoven, Chopin, Schubert, Albeniz")
    else:
        st.sidebar.error("❌ Built-in model not found")
        st.sidebar.info("Please upload your own model files")
else:
    if uploaded_model and uploaded_mapping:
        st.sidebar.success("✅ Custom model uploaded!")
    else:
        st.sidebar.info("👆 Upload both .h5 and .pkl files")

# Composer and genre lists
composer_list = ["Bach", "Beethoven", "Chopin", "Schubert", "Albeniz"]
genre_list = ["Classical", "Romantic", "Baroque", "Modern"]

# -------------------------------
# Main Content
# -------------------------------
st.markdown("""
<div class="main-header">
    <h1>🎼 Multi-Composer Music Generator</h1>
    <p>Generate beautiful classical music in the style of famous composers using LSTM neural networks</p>
</div>
""", unsafe_allow_html=True)

# Check if we have a working model
working_model = None
working_note2ind = None
working_ind2note = None

if use_bundled == "🎵 Use Built-in Models (Ready to Go!)" and model is not None:
    working_model = model
    working_note2ind = note2ind
    working_ind2note = ind2note
elif use_bundled == "📤 Upload Custom Model" and uploaded_model and uploaded_mapping:
    try:
        # Load custom model
        with tempfile.NamedTemporaryFile(delete=False, suffix=".h5") as tmp:
            tmp.write(uploaded_model.read())
            tmp_path = tmp.name
        
        working_model = load_model(tmp_path)
        
        mappings = pickle.load(uploaded_mapping)
        if isinstance(mappings, dict) and 'note2ind' in mappings:
            working_note2ind = mappings['note2ind']
            working_ind2note = mappings['ind2note']
        else:
            working_note2ind = mappings
            working_ind2note = {i: n for n, i in working_note2ind.items()}
        
        os.unlink(tmp_path)
    except Exception as e:
        st.error(f"Error loading custom model: {str(e)}")

# Main interface
col1, col2 = st.columns([2, 1])

with col1:
    if working_model is not None:
        st.markdown('<div class="generation-card">', unsafe_allow_html=True)
        
        # Generation settings
        st.subheader("🎹 Generation Settings")
        
        settings_col1, settings_col2, settings_col3 = st.columns(3)
        
        with settings_col1:
            composer = st.selectbox("🎭 Composer Style", composer_list)
            genre = st.selectbox("🎶 Musical Genre", genre_list)
        
        with settings_col2:
            duration = st.slider("🎵 Number of Notes", 
                               min_value=50, max_value=500, step=25, value=200)
            temperature = st.slider("🔥 Creativity Level", 
                                  min_value=0.3, max_value=2.0, step=0.1, value=1.0,
                                  help="Higher = more creative/random, Lower = more structured")
        
        with settings_col3:
            bpm = st.slider("⏱️ Tempo (BPM)", 
                          min_value=60, max_value=200, step=10, value=120)
            seed = st.number_input("🌱 Random Seed", 
                                 min_value=0, max_value=10000, value=42,
                                 help="Same seed = same output (for reproducibility)")
        
        # Advanced settings
        with st.expander("🔧 Advanced Settings"):
            col_a, col_b = st.columns(2)
            with col_a:
                timesteps = st.slider("Sequence Length", min_value=30, max_value=100, value=50)
            with col_b:
                top_k = st.slider("Top-K Sampling", min_value=1, max_value=50, value=10,
                                help="Limit to top K most likely notes")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Generate button
        if st.button("🎼 Generate Music", type="primary", use_container_width=True):
            np.random.seed(seed)
            
            with st.spinner(f"🎵 Composing {duration} notes in {composer}'s style..."):
                try:
                    # Generation process
                    note_indices = list(working_note2ind.values())
                    start_index = np.random.randint(0, len(note_indices) - timesteps)
                    pattern = note_indices[start_index:start_index + timesteps]
                    
                    output_notes = []
                    progress_bar = st.progress(0)
                    
                    for i in range(duration):
                        prediction_input = np.reshape(pattern, (1, len(pattern), 1))
                        prediction = working_model.predict(prediction_input, verbose=0)[0]
                        
                        # Apply temperature and top-k sampling
                        prediction = np.log(prediction + 1e-9) / temperature
                        exp_preds = np.exp(prediction)
                        prediction = exp_preds / np.sum(exp_preds)
                        
                        if top_k < len(prediction):
                            top_indices = np.argpartition(prediction, -top_k)[-top_k:]
                            top_probs = prediction[top_indices]
                            top_probs = top_probs / np.sum(top_probs)
                            index = np.random.choice(top_indices, p=top_probs)
                        else:
                            index = np.random.choice(len(working_note2ind), p=prediction)
                        
                        result = working_ind2note[index]
                        output_notes.append(result)
                        
                        pattern.append(index)
                        pattern = pattern[1:]
                        
                        progress_bar.progress((i + 1) / duration)
                    
                    progress_bar.empty()
                    
                    # Display results
                    st.success(f"✅ Generated {len(output_notes)} notes in {composer}'s style!")
                    
                    # Results tabs
                    tab1, tab2, tab3 = st.tabs(["🎼 Download Music", "📝 View Notes", "📊 Analysis"])
                    
                    with tab1:
                        try:
                            midi_stream = create_midi_from_notes(output_notes, bpm)
                            filename = f"{composer.lower()}_{genre.lower()}_composition.mid"
                            download_link = get_download_link(midi_stream, filename)
                            
                            st.markdown("### 🎵 Your Generated Composition")
                            st.markdown(download_link, unsafe_allow_html=True)
                            st.info("💡 Download the MIDI file and open it in any music software (GarageBand, FL Studio, etc.) to listen!")
                            
                            # Preview
                            st.markdown("**🎼 Preview (First 20 Notes):**")
                            preview_notes = output_notes[:20]
                            st.code(" | ".join(preview_notes))
                            
                        except Exception as e:
                            st.error(f"MIDI creation error: {str(e)}")
                    
                    with tab2:
                        st.markdown("### 📝 Complete Note Sequence")
                        notes_text = " ".join(output_notes)
                        st.text_area("Copy these notes:", value=notes_text, height=200)
                    
                    with tab3:
                        st.markdown("### 📊 Composition Statistics")
                        col_a, col_b, col_c = st.columns(3)
                        
                        with col_a:
                            st.metric("Total Notes", len(output_notes))
                            st.metric("Unique Notes", len(set(output_notes)))
                        
                        with col_b:
                            chords = len([n for n in output_notes if '.' in n])
                            st.metric("Chords", chords)
                            st.metric("Single Notes", len(output_notes) - chords)
                        
                        with col_c:
                            st.metric("Temperature", f"{temperature:.1f}")
                            complexity = len(set(output_notes)) / len(output_notes)
                            st.metric("Complexity", f"{complexity:.2f}")
                
                except Exception as e:
                    st.error(f"Generation error: {str(e)}")
    
    else:
        # Instructions when no model is available
        if use_bundled == "🎵 Use Built-in Models (Ready to Go!)":
            st.markdown("""
            <div class="info-card">
                <h3>⚠️ Built-in Model Not Found</h3>
                <p>The pre-trained model files are not available. To set up the built-in models:</p>
                <ol>
                    <li>Create a <code>models/</code> folder in your app directory</li>
                    <li>Place your trained <code>multi_composer_model.h5</code> file there</li>
                    <li>Place your <code>note_mappings.pkl</code> file there</li>
                    <li>Restart the app</li>
                </ol>
                <p>Or switch to "Upload Custom Model" mode in the sidebar.</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="info-card">
                <h3>👋 Welcome to the Multi-Composer Music Generator!</h3>
                <p>Upload your trained model files to start generating music!</p>
                <br>
                <h4>📁 Required Files:</h4>
                <ul>
                    <li><strong>.h5 file</strong> - Your trained LSTM model</li>
                    <li><strong>.pkl file</strong> - Note mappings from training</li>
                </ul>
                <br>
                <p><strong>Supported composers:</strong> Bach, Beethoven, Chopin, Schubert, Albeniz</p>
            </div>
            """, unsafe_allow_html=True)

with col2:
    st.markdown("### 📊 Model Status")
    
    if working_model is not None:
        st.markdown("""
        <div class="model-info">
            <h4>✅ Model Ready!</h4>
            <p><strong>Type:</strong> LSTM Neural Network</p>
            <p><strong>Training:</strong> Multi-composer dataset</p>
            <p><strong>Composers:</strong> 5 classical masters</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("🔄 No model loaded")
    
    st.markdown("---")
    st.markdown("### 🎼 About the Composers")
    
    composer_info = {
        "Bach": "🎹 Baroque master (1685-1750) - Complex counterpoint and mathematical precision",
        "Beethoven": "🎵 Classical/Romantic bridge (1770-1827) - Emotional depth and innovation", 
        "Chopin": "🌹 Romantic virtuoso (1810-1849) - Expressive piano compositions",
        "Schubert": "🎭 Austrian lyricist (1797-1828) - Beautiful melodies and lieder",
        "Albeniz": "🇪🇸 Spanish nationalist (1860-1909) - Colorful, rhythmic piano works"
    }
    
    for composer, description in composer_info.items():
        with st.expander(f"Learn about {composer}"):
            st.write(description)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 1rem;'>
    <p>🎼 Multi-Composer Music Generator | Powered by LSTM Neural Networks 🧠</p>
    <p>🎵 No musical experience required - just click and create! 🎵</p>
</div>
""", unsafe_allow_html=True)