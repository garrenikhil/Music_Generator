import streamlit as st
import pickle
import numpy as np
from tensorflow.keras.models import load_model
import tempfile
import os
from music21 import stream, note, chord, tempo, meter, key
import base64
import time
from datetime import datetime
import json

# -------------------------------
# Page setup
# -------------------------------
st.set_page_config(
    page_title="🎵 Patrician Music Studio", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Old Money Style CSS with fixed text colors
st.markdown("""
<style>
    /* Import Classic Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Crimson+Text:ital,wght@0,400;0,600;0,700;1,400&family=Playfair+Display:wght@400;500;600;700&display=swap');
    
    * {
        font-family: 'Crimson Text', serif;
    }
    
    /* Sidebar text color fixes */
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #FAF0E6 0%, #F5E6D3 100%);
        border-right: 1px solid #8B4513;
    }
    
    /* All sidebar text */
    .sidebar .stMarkdown, 
    .sidebar .stMarkdown h3,
    .sidebar .stMarkdown p,
    .sidebar .stMarkdown div,
    .sidebar .stRadio label,
    .sidebar .stFileUploader label,
    .sidebar .stMetric,
    .sidebar .stMetric label,
    .sidebar .stCaption {
        color: #654321 !important;
    }
    
    /* Radio button labels */
    .sidebar .stRadio > label {
        color: #654321 !important;
        font-weight: 600;
    }
    
    /* Section headers in sidebar */
    .sidebar h3 {
        color: #8B4513 !important;
        font-family: 'Playfair Display', serif;
        border-bottom: 2px solid #D4AF37;
        padding-bottom: 8px;
    }
    
    /* Dropdown text colors */
    .stSelectbox label,
    .stSlider label,
    .stNumberInput label,
    .stButton button {
        color: #654321 !important;
    }
    
    /* Dropdown options */
    .stSelectbox > div > div > div {
        color: #654321 !important;
        background-color: #FAF0E6;
    }
    
    /* Selected dropdown text */
    .stSelectbox > div > div > div[data-baseweb="select"] > div {
        color: #654321 !important;
    }
    
    /* Dropdown menu items */
    [data-baseweb="select"] div {
        color: #654321 !important;
    }
    
    /* Main header with old world elegance */
    .main-header {
        background: 
            linear-gradient(135deg, rgba(139, 69, 19, 0.9) 0%, rgba(101, 67, 33, 0.9) 50%, rgba(74, 55, 47, 0.9) 100%),
            url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100"><rect width="100" height="100" fill="rgba(120, 81, 45, 0.1)"/><path d="M20,20 L80,20 L80,80 L20,80 Z" fill="none" stroke="rgba(205, 170, 125, 0.2)" stroke-width="2"/><path d="M30,30 L70,30 L70,70 L30,70 Z" fill="none" stroke="rgba(205, 170, 125, 0.15)" stroke-width="1"/></svg>');
        background-size: 200% 200%, 100px 100px;
        animation: gradientShift 12s ease infinite;
        padding: 3rem 2rem;
        border-radius: 8px;
        color: #F5F5DC;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(101, 67, 33, 0.3);
        position: relative;
        overflow: hidden;
        border: 1px solid #8B4513;
    }
    
    .main-header::before {
        content: "♫";
        position: absolute;
        font-size: 8rem;
        opacity: 0.08;
        top: -20px;
        left: 10%;
        color: #D4AF37;
        font-family: 'Playfair Display', serif;
    }
    
    .main-header::after {
        content: "♪";
        position: absolute;
        font-size: 6rem;
        opacity: 0.08;
        bottom: -10px;
        right: 10%;
        color: #D4AF37;
        font-family: 'Playfair Display', serif;
    }
    
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    .main-header h1 {
        font-size: 3.2rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        font-family: 'Playfair Display', serif;
        color: #F5F5DC;
        letter-spacing: 0.5px;
    }
    
    .main-header p {
        font-size: 1.3rem;
        opacity: 0.9;
        font-weight: 400;
        font-style: italic;
        color: #DEB887;
    }
    
    /* Generation card with parchment style */
    .generation-card {
        background: 
            linear-gradient(to bottom, #FDF5E6, #FAEBD7),
            repeating-linear-gradient(
                0deg,
                transparent,
                transparent 19px,
                rgba(139, 69, 19, 0.08) 19px,
                rgba(139, 69, 19, 0.08) 21px
            );
        padding: 2.5rem;
        border-radius: 4px;
        border: 1px solid #8B4513;
        box-shadow: 0 4px 20px rgba(101, 67, 33, 0.15);
        margin-bottom: 1.5rem;
        position: relative;
        color: #654321;
    }
    
    .generation-card::before {
        content: "✻";
        position: absolute;
        font-size: 3rem;
        opacity: 0.1;
        top: 20px;
        right: 30px;
        transform: rotate(15deg);
        color: #8B4513;
        font-family: 'Playfair Display', serif;
    }
    
    /* Info cards with antique styling */
    .info-card {
        background: linear-gradient(135deg, #F5F5DC 0%, #DEB887 100%);
        padding: 1.8rem;
        border-radius: 4px;
        border: 1px solid #8B4513;
        box-shadow: 0 4px 15px rgba(139, 69, 19, 0.2);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        color: #654321;
        position: relative;
    }
    
    .info-card::before {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #8B4513, #D4AF37, #8B4513);
    }
    
    .info-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 6px 25px rgba(139, 69, 19, 0.3);
    }
    
    .model-info {
        background: linear-gradient(135deg, #FFF8DC 0%, #F5DEB3 100%);
        padding: 1.8rem;
        border-radius: 4px;
        border: 1px solid #8B4513;
        box-shadow: 0 4px 15px rgba(139, 69, 19, 0.2);
        color: #654321;
        position: relative;
    }
    
    .model-info::before {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #8B4513, #CD853F, #8B4513);
    }
    
    /* Composer card styling */
    .composer-card {
        background: linear-gradient(135deg, #FAF0E6 0%, #F5E6D3 100%);
        padding: 1.2rem;
        border-radius: 3px;
        border-left: 4px solid #8B4513;
        margin: 0.5rem 0;
        box-shadow: 0 2px 8px rgba(139, 69, 19, 0.1);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
        color: #654321;
        border: 1px solid #DEB887;
    }
    
    .composer-card::before {
        content: "♫";
        position: absolute;
        font-size: 2.5rem;
        color: rgba(139, 69, 19, 0.08);
        right: 10px;
        top: 50%;
        transform: translateY(-50%) rotate(-15deg);
        font-family: 'Playfair Display', serif;
    }
    
    .composer-card:hover {
        transform: translateX(3px);
        box-shadow: 0 4px 12px rgba(139, 69, 19, 0.2);
        border-left-color: #D4AF37;
    }
    
    /* Status badges */
    .status-badge {
        display: inline-block;
        padding: 0.5rem 1.2rem;
        border-radius: 2px;
        font-weight: 600;
        font-size: 0.9rem;
        margin: 0.25rem;
        font-family: 'Playfair Display', serif;
        border: 1px solid;
    }
    
    .status-ready {
        background: linear-gradient(135deg, #556B2F, #6B8E23);
        color: #F5F5DC;
        box-shadow: 0 2px 8px rgba(85, 107, 47, 0.3);
        border-color: #6B8E23;
    }
    
    .status-pending {
        background: linear-gradient(135deg, #BC8F8F, #A0522D);
        color: #F5F5DC;
        box-shadow: 0 2px 8px rgba(160, 82, 45, 0.3);
        border-color: #A0522D;
    }
    
    /* Download button enhancement */
    .download-btn {
        display: inline-block;
        background: linear-gradient(135deg, #8B4513, #A0522D);
        color: #F5F5DC;
        padding: 1rem 2.5rem;
        border-radius: 2px;
        text-decoration: none;
        font-weight: 600;
        font-size: 1.1rem;
        box-shadow: 0 4px 15px rgba(139, 69, 19, 0.4);
        transition: all 0.3s ease;
        text-align: center;
        margin: 1rem 0;
        border: 1px solid #A0522D;
        font-family: 'Playfair Display', serif;
        letter-spacing: 0.5px;
    }
    
    .download-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(139, 69, 19, 0.5);
        text-decoration: none;
        color: #F5F5DC;
        background: linear-gradient(135deg, #A0522D, #8B4513);
    }
    
    /* Metric cards */
    .metric-card {
        background: linear-gradient(135deg, #FAF0E6, #F5E6D3);
        padding: 1.5rem;
        border-radius: 3px;
        text-align: center;
        box-shadow: 0 2px 10px rgba(139, 69, 19, 0.1);
        border-top: 3px solid #8B4513;
        border: 1px solid #DEB887;
        color: #654321;
    }
    
    .metric-value {
        font-size: 2.2rem;
        font-weight: 600;
        color: #8B4513;
        margin: 0.5rem 0;
        font-family: 'Playfair Display', serif;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: #A0522D;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* Section headers */
    .section-header {
        font-size: 1.6rem;
        font-weight: 600;
        color: #8B4513;
        margin: 1.5rem 0 1rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #D4AF37;
        font-family: 'Playfair Display', serif;
        letter-spacing: 0.5px;
    }
    
    /* Feature list */
    .feature-list {
        background: linear-gradient(135deg, #FFF8DC 0%, #FFEBCD 100%);
        padding: 1.8rem;
        border-radius: 3px;
        margin: 1rem 0;
        border: 1px solid #DEB887;
        color: #654321;
    }
    
    .feature-item {
        padding: 0.6rem 0;
        font-size: 1rem;
        color: #654321;
        border-bottom: 1px solid rgba(139, 69, 19, 0.1);
    }
    
    .feature-item::before {
        content: "◈ ";
        color: #8B4513;
        font-weight: bold;
        font-family: 'Playfair Display', serif;
    }
    
    /* Animation for generation */
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.7; }
    }
    
    .generating {
        animation: pulse 1.5s ease-in-out infinite;
        color: #8B4513;
        font-style: italic;
    }
    
    /* Custom button styling */
    .stButton > button {
        border-radius: 2px;
        font-weight: 600;
        border: 1px solid #8B4513;
        transition: all 0.3s ease;
        background: linear-gradient(135deg, #8B4513, #A0522D);
        color: #F5F5DC;
        font-family: 'Playfair Display', serif;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(139, 69, 19, 0.3);
        background: linear-gradient(135deg, #A0522D, #8B4513);
        color: #F5F5DC;
        border: 1px solid #A0522D;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background-color: #FAF0E6;
        padding: 8px 8px 0 8px;
        border-radius: 4px 4px 0 0;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 4px 4px 0 0;
        padding: 12px 24px;
        font-weight: 600;
        background-color: #F5E6D3;
        border: 1px solid #DEB887;
        border-bottom: none;
        color: #654321;
        font-family: 'Playfair Display', serif;
    }
    
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        background-color: #8B4513;
        color: #F5F5DC;
        border-color: #8B4513;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        padding: 2.5rem;
        background: linear-gradient(135deg, #FAF0E6 0%, #F5E6D3 100%);
        border-radius: 4px;
        margin-top: 2rem;
        border: 1px solid #8B4513;
        color: #654321;
    }
    
    .footer h3 {
        color: #8B4513;
        font-family: 'Playfair Display', serif;
        margin-bottom: 1rem;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        font-weight: 600;
        color: #8B4513;
        border-radius: 3px;
        background-color: #FAF0E6;
        border: 1px solid #DEB887;
        font-family: 'Playfair Display', serif;
    }
    
    /* Progress bar enhancement */
    .stProgress > div > div {
        background: linear-gradient(90deg, #8B4513, #D4AF37);
    }
    
    /* Visualization container */
    .viz-container {
        background: linear-gradient(135deg, #FAF0E6, #F5E6D3);
        padding: 1.8rem;
        border-radius: 3px;
        box-shadow: 0 4px 15px rgba(139, 69, 19, 0.1);
        margin: 1rem 0;
        border: 1px solid #DEB887;
        color: #654321;
    }
    
    /* History item */
    .history-item {
        background: linear-gradient(135deg, #FAF0E6 0%, #F5E6D3 100%);
        padding: 1.2rem;
        border-radius: 3px;
        margin: 0.5rem 0;
        border-left: 4px solid #8B4513;
        cursor: pointer;
        transition: all 0.3s ease;
        border: 1px solid #DEB887;
        color: #654321;
    }
    
    .history-item:hover {
        transform: translateX(3px);
        background: linear-gradient(135deg, #F5E6D3 0%, #FAF0E6 100%);
        border-left-color: #D4AF37;
    }
    
    /* Input field styling */
    .stTextInput > div > div > input {
        border: 1px solid #8B4513;
        border-radius: 2px;
        background-color: #FAF0E6;
        color: #654321;
    }
    
    .stNumberInput > div > div > input {
        border: 1px solid #8B4513;
        border-radius: 2px;
        background-color: #FAF0E6;
        color: #654321;
    }
    
    .stSelectbox > div > div > div {
        border: 1px solid #8B4513;
        border-radius: 2px;
        background-color: #FAF0E6;
        color: #654321;
    }
    
    .stSlider > div > div > div {
        color: #8B4513;
    }
    
    /* Radio button styling */
    .stRadio > div {
        background-color: #FAF0E6;
        padding: 10px;
        border-radius: 3px;
        border: 1px solid #DEB887;
    }
    
    /* Checkbox styling */
    .stCheckbox > div > label {
        color: #654321;
    }
    
    /* Success and error messages */
    .stSuccess {
        background-color: #F0FFF0;
        border: 1px solid #556B2F;
        color: #556B2F;
    }
    
    .stError {
        background-color: #FFF0F0;
        border: 1px solid #A0522D;
        color: #A0522D;
    }
    
    /* Info message styling */
    .stInfo {
        background-color: #F0F8FF;
        border: 1px solid #4682B4;
        color: #654321;
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------
# Session State Initialization
# -------------------------------
if 'generation_history' not in st.session_state:
    st.session_state.generation_history = []
if 'current_composition' not in st.session_state:
    st.session_state.current_composition = None
if 'favorites' not in st.session_state:
    st.session_state.favorites = []
if 'user_preferences' not in st.session_state:
    st.session_state.user_preferences = {
        'default_composer': 'Bach',
        'default_duration': 200,
        'default_temperature': 1.0,
        'auto_save': True
    }

# -------------------------------
# Enhanced Helper Functions
# -------------------------------
@st.cache_resource
def load_bundled_model():
    """Load the pre-trained model and mappings"""
    try:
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
    
    midi_stream.append(tempo.TempoIndication(number=bpm))
    midi_stream.append(meter.TimeSignature('4/4'))
    midi_stream.append(key.KeySignature(0))
    
    for note_string in generated_notes:
        if '.' in note_string:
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
        else:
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
    href = f'<a href="data:audio/midi;base64,{b64}" download="{filename}" class="download-btn">📜 Download Composition</a>'
    return href

def analyze_composition(notes):
    """Analyze the generated composition"""
    analysis = {
        'total_notes': len(notes),
        'unique_notes': len(set(notes)),
        'chords': len([n for n in notes if '.' in n]),
        'melodic_range': 0,
        'rhythm_variety': 0,
        'complexity': len(set(notes)) / len(notes) if len(notes) > 0 else 0
    }
    
    # Calculate pitch range (simplified)
    try:
        pitches = []
        for n in notes:
            if '.' not in n:  # Single notes
                pitches.append(int(n))
        if pitches:
            analysis['melodic_range'] = max(pitches) - min(pitches)
    except:
        pass
    
    return analysis

def save_composition_to_history(composition_data):
    """Save composition to history"""
    composition_data['timestamp'] = datetime.now().isoformat()
    composition_data['id'] = len(st.session_state.generation_history)
    st.session_state.generation_history.insert(0, composition_data)
    
    # Keep only last 20 compositions
    if len(st.session_state.generation_history) > 20:
        st.session_state.generation_history = st.session_state.generation_history[:20]

# -------------------------------
# New Visualization Functions
# -------------------------------
def create_note_distribution_chart(notes):
    """Create a simple note distribution visualization"""
    from collections import Counter
    note_counts = Counter(notes)
    
    # Create a simple bar chart using streamlit
    chart_data = {
        'Note': list(note_counts.keys())[:20],  # Top 20 notes
        'Frequency': list(note_counts.values())[:20]
    }
    
    return chart_data

def create_timeline_visualization(notes):
    """Create a simple timeline of note types"""
    timeline_data = []
    for i, note_val in enumerate(notes[:50]):  # First 50 notes for preview
        note_type = 'chord' if '.' in note_val else 'note'
        timeline_data.append({
            'position': i,
            'type': note_type,
            'value': note_val
        })
    return timeline_data

# -------------------------------
# Load Models
# -------------------------------
model, note2ind, ind2note = load_bundled_model()

# -------------------------------
# Enhanced Sidebar with Old Money Style
# -------------------------------
st.sidebar.markdown("### 🎻 Patrician Studio")
st.sidebar.markdown("---")

# Navigation
page = st.sidebar.radio("Navigation", ["🎹 Compose", "📊 Library", "📜 Archives", "⚙️ Study"])

use_bundled = st.sidebar.radio(
    "**Collection Source:**",
    ["🎵 Estate Collection", "📤 Personal Library"],
    label_visibility="visible"
)

uploaded_model = None
uploaded_mapping = None

if use_bundled == "📤 Personal Library":
    st.sidebar.markdown("#### Add to Collection")
    uploaded_model = st.sidebar.file_uploader("Model Manuscript (.h5)", type=["h5"])
    uploaded_mapping = st.sidebar.file_uploader("Musical Notation (.pkl)", type=["pkl"])

st.sidebar.markdown("---")

# Model status in sidebar
if use_bundled == "🎵 Estate Collection":
    if model is not None:
        st.sidebar.markdown('<span class="status-badge status-ready">✅ Collection Ready</span>', unsafe_allow_html=True)
        st.sidebar.caption("Curated from five master composers")
    else:
        st.sidebar.markdown('<span class="status-badge status-pending">⚠️ Collection Unavailable</span>', unsafe_allow_html=True)
else:
    if uploaded_model and uploaded_mapping:
        st.sidebar.markdown('<span class="status-badge status-ready">✅ Personal Library</span>', unsafe_allow_html=True)
    else:
        st.sidebar.markdown('<span class="status-badge status-pending">📤 Awaiting Manuscripts</span>', unsafe_allow_html=True)

st.sidebar.markdown("---")

# Composer portraits in sidebar
st.sidebar.markdown("#### 🎼 The Masters")

composer_info_sidebar = {
    "Bach": {"icon": "🎹", "years": "1685-1750", "era": "Baroque"},
    "Beethoven": {"icon": "🎵", "years": "1770-1827", "era": "Classical"},
    "Chopin": {"icon": "🌹", "years": "1810-1849", "era": "Romantic"},
    "Schubert": {"icon": "🎭", "years": "1797-1828", "era": "Romantic"},
    "Albeniz": {"icon": "🏰", "years": "1860-1909", "era": "Nationalist"}
}

for comp, info in composer_info_sidebar.items():
    st.sidebar.markdown(
        f'<div style="background: linear-gradient(90deg, rgba(139, 69, 19, 0.1), transparent); '
        f'padding: 10px; border-radius: 3px; margin: 6px 0; border-left: 3px solid #8B4513; border: 1px solid rgba(139, 69, 19, 0.3);">'
        f'<strong>{info["icon"]} {comp}</strong><br><small style="color: #8B4513;">{info["years"]} • {info["era"]}</small></div>',
        unsafe_allow_html=True
    )

# Quick Stats
if st.session_state.generation_history:
    st.sidebar.markdown("---")
    st.sidebar.markdown("#### 📈 Collection Stats")
    total_compositions = len(st.session_state.generation_history)
    favorite_compositions = len(st.session_state.favorites)
    st.sidebar.metric("Total Compositions", total_compositions)
    st.sidebar.metric("Favorites", favorite_compositions)

# -------------------------------
# Main Content - Different Pages
# -------------------------------
st.markdown("""
<div class="main-header">
    <h1>Patrician Music Studio</h1>
    <p>Where tradition meets innovation in musical composition</p>
</div>
""", unsafe_allow_html=True)

# Check for working model
working_model = None
working_note2ind = None
working_ind2note = None

if use_bundled == "🎵 Estate Collection" and model is not None:
    working_model = model
    working_note2ind = note2ind
    working_ind2note = ind2note
elif use_bundled == "📤 Personal Library" and uploaded_model and uploaded_mapping:
    try:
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
        st.error(f"Error loading personal library: {str(e)}")

# -------------------------------
# Page: Compose
# -------------------------------
if page == "🎹 Compose":
    col1, col2 = st.columns([2.5, 1.5])

    with col1:
        if working_model is not None:
            st.markdown('<div class="generation-card">', unsafe_allow_html=True)
            
            st.markdown('<p class="section-header">Composition Parameters</p>', unsafe_allow_html=True)
            
            # Settings in columns
            row1_col1, row1_col2, row1_col3 = st.columns(3)
            
            with row1_col1:
                composer = st.selectbox("🎭 **Master's Style**", 
                                       ["Bach", "Beethoven", "Chopin", "Schubert", "Albeniz"],
                                       index=["Bach", "Beethoven", "Chopin", "Schubert", "Albeniz"].index(
                                           st.session_state.user_preferences['default_composer']))
            
            with row1_col2:
                genre = st.selectbox("📜 **Musical Era**", 
                                   ["Baroque", "Classical", "Romantic", "Modern", "Traditional"])
            
            with row1_col3:
                duration = st.slider("🎵 **Musical Phrases**", 
                                   min_value=50, max_value=500, step=25, 
                                   value=st.session_state.user_preferences['default_duration'])
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            row2_col1, row2_col2, row2_col3 = st.columns(3)
            
            with row2_col1:
                temperature = st.slider("🔥 **Artistic License**", 
                                      min_value=0.3, max_value=2.0, step=0.1, 
                                      value=st.session_state.user_preferences['default_temperature'],
                                      help="Higher = more inventive, Lower = more traditional")
            
            with row2_col2:
                bpm = st.slider("⏱️ **Tempo**", 
                              min_value=60, max_value=200, step=10, value=120)
            
            with row2_col3:
                seed = st.number_input("🌱 **Manuscript Seed**", 
                                     min_value=0, max_value=10000, value=42,
                                     help="Consistent seed for reproducible compositions")
            
            # Advanced settings
            with st.expander("🔧 Connoisseur Settings"):
                adv_col1, adv_col2 = st.columns(2)
                with adv_col1:
                    timesteps = st.slider("Sequence Depth", 30, 100, 50)
                with adv_col2:
                    top_k = st.slider("Artistic Selection", 1, 50, 10)
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Generate button
            st.markdown("<br>", unsafe_allow_html=True)
            generate_col1, generate_col2 = st.columns([3, 1])
            
            with generate_col1:
                if st.button("🎼 Compose Piece", type="primary", use_container_width=True):
                    np.random.seed(seed)
                    
                    with st.spinner(f'🎵 Composing in the style of {composer}...'):
                        try:
                            note_indices = list(working_note2ind.values())
                            start_index = np.random.randint(0, len(note_indices) - timesteps)
                            pattern = note_indices[start_index:start_index + timesteps]
                            
                            output_notes = []
                            progress_bar = st.progress(0)
                            status_text = st.empty()
                            
                            for i in range(duration):
                                status_text.markdown(f'<p class="generating">Crafting phrase {i+1}/{duration}...</p>', unsafe_allow_html=True)
                                
                                prediction_input = np.reshape(pattern, (1, len(pattern), 1))
                                prediction = working_model.predict(prediction_input, verbose=0)[0]
                                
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
                            status_text.empty()
                            
                            # Analyze composition
                            analysis = analyze_composition(output_notes)
                            
                            # Save to session state
                            composition_data = {
                                'composer': composer,
                                'genre': genre,
                                'notes': output_notes,
                                'duration': duration,
                                'temperature': temperature,
                                'bpm': bpm,
                                'analysis': analysis,
                                'seed': seed
                            }
                            
                            st.session_state.current_composition = composition_data
                            save_composition_to_history(composition_data)
                            
                            st.success(f"✨ Successfully composed {len(output_notes)} phrases in {composer}'s tradition!")
                            
                        except Exception as e:
                            st.error(f"❌ Composition error: {str(e)}")
            
            with generate_col2:
                if st.session_state.current_composition:
                    current_comp = st.session_state.current_composition
                    if current_comp not in st.session_state.favorites:
                        if st.button("⭐ Archive", use_container_width=True):
                            st.session_state.favorites.append(current_comp)
                            st.success("Added to family archives!")
                    else:
                        if st.button("💛 Archived", use_container_width=True, disabled=True):
                            pass
            
            # Display current composition if exists
            if st.session_state.current_composition:
                current_comp = st.session_state.current_composition
                
                # Results
                tab1, tab2, tab3, tab4 = st.tabs(["📜 Manuscript", "🎵 Notation", "📊 Analysis", "🎨 Review"])
                
                with tab1:
                    try:
                        midi_stream = create_midi_from_notes(current_comp['notes'], current_comp['bpm'])
                        filename = f"{current_comp['composer']}_{current_comp['genre']}_composition.mid"
                        download_link = get_download_link(midi_stream, filename)
                        
                        st.markdown('<p class="section-header">Musical Manuscript</p>', unsafe_allow_html=True)
                        st.markdown(download_link, unsafe_allow_html=True)
                        
                        st.info("💡 **Note:** This manuscript can be performed using modern musical instruments or digital players.")
                        
                        st.markdown("**Preview (First 20 Phrases):**")
                        preview_notes = current_comp['notes'][:20]
                        st.code(" | ".join(preview_notes), language=None)
                        
                    except Exception as e:
                        st.error(f"Manuscript creation error: {str(e)}")
                
                with tab2:
                    st.markdown('<p class="section-header">Complete Musical Notation</p>', unsafe_allow_html=True)
                    notes_text = " ".join(current_comp['notes'])
                    st.text_area("Full composition:", value=notes_text, height=250, key="notes_display")
                
                with tab3:
                    st.markdown('<p class="section-header">Composition Analysis</p>', unsafe_allow_html=True)
                    
                    met_col1, met_col2, met_col3, met_col4 = st.columns(4)
                    
                    with met_col1:
                        st.markdown(f"""
                        <div class="metric-card">
                            <div class="metric-label">Total Phrases</div>
                            <div class="metric-value">{current_comp['analysis']['total_notes']}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with met_col2:
                        st.markdown(f"""
                        <div class="metric-card">
                            <div class="metric-label">Unique Themes</div>
                            <div class="metric-value">{current_comp['analysis']['unique_notes']}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with met_col3:
                        st.markdown(f"""
                        <div class="metric-card">
                            <div class="metric-label">Harmonies</div>
                            <div class="metric-value">{current_comp['analysis']['chords']}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with met_col4:
                        st.markdown(f"""
                        <div class="metric-card">
                            <div class="metric-label">Complexity</div>
                            <div class="metric-value">{current_comp['analysis']['complexity']:.2f}</div>
                        </div>
                        """, unsafe_allow_html=True)
                
                with tab4:
                    st.markdown('<p class="section-header">Artistic Review</p>', unsafe_allow_html=True)
                    
                    # Note distribution
                    chart_data = create_note_distribution_chart(current_comp['notes'])
                    if chart_data['Note']:
                        st.bar_chart(chart_data, x='Note', y='Frequency', use_container_width=True)
                    
                    # Timeline preview
                    timeline_data = create_timeline_visualization(current_comp['notes'])
                    if timeline_data:
                        st.write("**Musical Progression (First 50 phrases):**")
                        for item in timeline_data:
                            emoji = "🎹" if item['type'] == 'note' else "🎶"
                            st.write(f"{emoji} Measure {item['position']}: {item['value']}")
        
        else:
            # Welcome screen
            if use_bundled == "🎵 Estate Collection":
                st.markdown("""
                <div class="info-card">
                    <h3>⚠️ Estate Collection Unavailable</h3>
                    <p>The curated musical manuscripts are not presently accessible.</p>
                    <div class="feature-list">
                        <div class="feature-item">Ensure the <code>models/</code> directory contains the estate collection</div>
                        <div class="feature-item">Verify <code>multi_composer_model.h5</code> is present</div>
                        <div class="feature-item">Confirm <code>note_mappings.pkl</code> is available</div>
                        <div class="feature-item">Restart the studio application</div>
                    </div>
                    <p><strong>Alternative:</strong> Switch to "Personal Library" mode to use your own manuscripts.</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div class="info-card">
                    <h2>Welcome to the Patrician Studio</h2>
                    <p style="font-size: 1.1rem;">A sanctuary for musical composition and tradition.</p>
                    <br>
                    <h4>To Begin Your Work:</h4>
                    <div class="feature-list">
                        <div class="feature-item"><strong>.h5 manuscript</strong> - Your trained musical model</div>
                        <div class="feature-item"><strong>.pkl notation</strong> - Musical phrase mappings</div>
                    </div>
                    <br>
                    <p><strong>Available Masters:</strong> Bach, Beethoven, Chopin, Schubert, Albeniz</p>
                </div>
                """, unsafe_allow_html=True)

    with col2:
        st.markdown('<p class="section-header">Studio Status</p>', unsafe_allow_html=True)
        
        if working_model is not None:
            st.markdown("""
            <div class="model-info">
                <h4>✅ Studio Active</h4>
                <p><strong>Method:</strong> LSTM Neural Architecture</p>
                <p><strong>Tradition:</strong> Multi-composer classical</p>
                <p><strong>Masters:</strong> 5 esteemed composers</p>
                <p><strong>Status:</strong> Ready for composition</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("🔄 Studio awaiting manuscripts")
        
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<p class="section-header">The Great Masters</p>', unsafe_allow_html=True)
        
        composer_details = {
            "🎹 Johann Sebastian Bach": "Baroque master of counterpoint and mathematical precision in musical architecture.",
            "🎵 Ludwig van Beethoven": "Revolutionary spirit bridging Classical tradition with Romantic expression.",
            "🌹 Frédéric Chopin": "Poet of the piano, crafting nocturnes of exquisite emotional depth.",
            "🎭 Franz Schubert": "Master of melody, creator of over 600 exquisite art songs.",
            "🏰 Isaac Albéniz": "Spanish nationalist, painting vibrant landscapes through piano works."
        }
        
        for comp, desc in composer_details.items():
            with st.expander(comp):
                st.markdown(f'<div class="composer-card">{desc}</div>', unsafe_allow_html=True)

# -------------------------------
# Page: Library (formerly Analytics)
# -------------------------------
elif page == "📊 Library":
    st.markdown('<p class="section-header">Musical Library</p>', unsafe_allow_html=True)
    
    if not st.session_state.generation_history:
        st.info("The library awaits your compositions. Begin your work in the Compose studio.")
    else:
        col1, col2 = st.columns(2)
        
        with col1:
            # Composer distribution
            composers = [comp['composer'] for comp in st.session_state.generation_history]
            composer_counts = {comp: composers.count(comp) for comp in set(composers)}
            
            st.write("**Composer Preferences:**")
            for comp, count in composer_counts.items():
                st.write(f"• {comp}: {count} compositions")
            
            # Most used settings
            avg_duration = np.mean([comp['duration'] for comp in st.session_state.generation_history])
            avg_temperature = np.mean([comp['temperature'] for comp in st.session_state.generation_history])
            
            st.metric("Average Composition Length", f"{avg_duration:.0f} phrases")
            st.metric("Average Artistic License", f"{avg_temperature:.2f}")
        
        with col2:
            # Complexity over time
            complexities = [comp['analysis']['complexity'] for comp in st.session_state.generation_history]
            if complexities:
                st.write("**Artistic Development:**")
                st.line_chart(complexities)
            
            # Recent activity
            st.write("**Recent Works:**")
            for i, comp in enumerate(st.session_state.generation_history[:5]):
                st.write(f"{i+1}. {comp['composer']} - {comp['duration']} phrases")

# -------------------------------
# Page: Archives (formerly History)
# -------------------------------
elif page == "📜 Archives":
    st.markdown('<p class="section-header">Family Archives</p>', unsafe_allow_html=True)
    
    history_tab1, history_tab2 = st.tabs(["All Compositions", "Archived Favorites"])
    
    with history_tab1:
        if not st.session_state.generation_history:
            st.info("The archives await your musical contributions.")
        else:
            for i, composition in enumerate(st.session_state.generation_history):
                with st.container():
                    col1, col2, col3 = st.columns([3, 1, 1])
                    
                    with col1:
                        st.markdown(f"""
                        <div class="history-item">
                            <strong>{composition['composer']} - {composition['genre']}</strong><br>
                            <small>{composition['duration']} phrases • License: {composition['temperature']} • {composition['analysis']['unique_notes']} unique themes</small>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with col2:
                        if st.button("Review", key=f"view_{i}"):
                            st.session_state.current_composition = composition
                            st.success("Composition retrieved! Return to Compose studio to review.")
                    
                    with col3:
                        if composition in st.session_state.favorites:
                            if st.button("💛", key=f"unfav_{i}"):
                                st.session_state.favorites.remove(composition)
                                st.rerun()
                        else:
                            if st.button("⭐", key=f"fav_{i}"):
                                st.session_state.favorites.append(composition)
                                st.rerun()
    
    with history_tab2:
        if not st.session_state.favorites:
            st.info("No archived favorites yet. Mark exceptional compositions for preservation.")
        else:
            for i, composition in enumerate(st.session_state.favorites):
                with st.container():
                    col1, col2 = st.columns([4, 1])
                    
                    with col1:
                        st.markdown(f"""
                        <div class="history-item">
                            <strong>⭐ {composition['composer']} - {composition['genre']}</strong><br>
                            <small>{composition['duration']} phrases • License: {composition['temperature']}</small>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with col2:
                        if st.button("Retrieve", key=f"load_fav_{i}"):
                            st.session_state.current_composition = composition
                            st.success("Archived composition retrieved! Return to Compose studio.")

# -------------------------------
# Page: Study (formerly Settings)
# -------------------------------
elif page == "⚙️ Study":
    st.markdown('<p class="section-header">Studio Configuration</p>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Preferred Settings")
        
        default_composer = st.selectbox(
            "Default Master",
            ["Bach", "Beethoven", "Chopin", "Schubert", "Albeniz"],
            index=["Bach", "Beethoven", "Chopin", "Schubert", "Albeniz"].index(
                st.session_state.user_preferences['default_composer'])
        )
        
        default_duration = st.slider(
            "Default Composition Length",
            min_value=50, max_value=500, step=25,
            value=st.session_state.user_preferences['default_duration']
        )
        
        default_temperature = st.slider(
            "Default Artistic License",
            min_value=0.3, max_value=2.0, step=0.1,
            value=st.session_state.user_preferences['default_temperature']
        )
        
        auto_save = st.checkbox(
            "Automatically archive compositions",
            value=st.session_state.user_preferences['auto_save']
        )
    
    with col2:
        st.subheader("Collection Management")
        
        if st.button("Export Musical Archives"):
            if st.session_state.generation_history:
                history_json = json.dumps(st.session_state.generation_history, indent=2)
                st.download_button(
                    "Download Archive",
                    history_json,
                    file_name="musical_archives.json"
                )
            else:
                st.warning("No compositions to archive")
        
        if st.button("Clear Archives"):
            if st.checkbox("Confirm archival clearance"):
                st.session_state.generation_history = []
                st.session_state.favorites = []
                st.success("Archives cleared!")
        
        st.markdown("---")
        st.subheader("About the Studio")
        st.write("**Patrician Music Studio**")
        st.write("Established 2024")
        st.write("Preserving musical tradition through innovation")
    
    # Save preferences
    if st.button("Save Configuration"):
        st.session_state.user_preferences = {
            'default_composer': default_composer,
            'default_duration': default_duration,
            'default_temperature': default_temperature,
            'auto_save': auto_save
        }
        st.success("Studio configuration preserved!")

# Footer
st.markdown("""
<div class="footer">
    <h3>Patrician Music Studio</h3>
    <p>Where musical heritage meets artificial intelligence</p>
    <p style="margin-top: 1rem; color: #8B4513;">
        Est. 2024 • Preserving tradition • Advancing artistry
    </p>
</div>
""", unsafe_allow_html=True)