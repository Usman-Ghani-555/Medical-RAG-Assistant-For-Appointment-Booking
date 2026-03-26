from backend.kb_loader import load_doctors

def match_doctor(symptoms_text):
    doctors = load_doctors()

    for doc in doctors:
        for s in doc["symptoms"]:
            if s.lower() in symptoms_text.lower():
                return doc

    return None
