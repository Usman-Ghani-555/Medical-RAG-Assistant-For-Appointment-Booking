import streamlit as st
import sys
import json
from pathlib import Path

# Add project root to sys.path so we can import backend
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from backend.rag_engine import MedicalAssistant

assistant = MedicalAssistant()

st.title("🏥 Smart Medical Appointment Assistant")

# Load all available symptoms for suggestions
@st.cache_data
def load_symptoms():
    doctors_file = project_root / "data" / "doctors.json"
    try:
        with open(doctors_file, 'r') as f:
            doctors = json.load(f)
        symptoms = set()
        for doctor in doctors:
            symptoms.update(doctor.get("symptoms", []))
        return sorted(list(symptoms))
    except:
        return []

available_symptoms = load_symptoms()

# Initialize session state
if "booking" not in st.session_state:
    st.session_state.booking = None
if "confirm_clicked" not in st.session_state:
    st.session_state.confirm_clicked = False
if "symptom_suggestions" not in st.session_state:
    st.session_state.symptom_suggestions = []

# User input form
with st.form("patient_form"):
    name = st.text_input("Name")
    email = st.text_input("Email")
    
    # Symptom selection with suggestions
    col1, col2 = st.columns([2, 1])
    with col1:
        symptoms = st.text_area("Describe your symptoms or select from suggestions")
    
    with col2:
        st.markdown("**Quick Select:**")
        selected_symptom = st.selectbox(
            "Choose common symptoms",
            options=[""] + available_symptoms,
            key="symptom_select",
            label_visibility="collapsed"
        )
        if selected_symptom:
            symptoms = selected_symptom if not symptoms.strip() else symptoms + ", " + selected_symptom
    
    # Show matching suggestions as user types
    if symptoms.strip():
        search_text = symptoms.lower().split()[-1] if symptoms.strip() else ""
        if len(search_text) > 1:
            matching = [s for s in available_symptoms if search_text in s.lower()]
            if matching:
                st.caption("📋 Matching symptoms:")
                for match in matching[:5]:  # Show top 5 suggestions
                    st.text(f"• {match}")
    
    find_doctor_btn = st.form_submit_button("Find Doctor")

if find_doctor_btn:
    if not name.strip():
        st.error("Please provide your name")
    elif not email.strip():
        st.error("Please provide your email")
    elif not symptoms.strip():
        st.error("Please describe your symptoms")
    else:
        result = assistant.handle_symptoms(symptoms, name, email)
        st.session_state.booking = result
        st.session_state.user_name = name
        st.session_state.user_email = email

# Show booking result if available
if st.session_state.booking:
    result = st.session_state.booking
    
    if result["success"]:
        st.info(result["message"])
        
        if st.button("Confirm Appointment"):
            st.session_state.confirm_clicked = True
        
        if st.session_state.confirm_clicked:
            msg = assistant.confirm_booking(
                result["doctor"], 
                result["slot"], 
                st.session_state.user_name, 
                st.session_state.user_email
            )
            st.success(msg)
            st.session_state.booking = None  # Reset for next appointment
            st.session_state.confirm_clicked = False
    else:
        st.error(result["message"])

