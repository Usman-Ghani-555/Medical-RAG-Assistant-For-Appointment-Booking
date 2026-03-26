import json
import os

def load_doctors():
    base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    filepath = os.path.join(base_path, "data", "doctors.json")
    with open(filepath) as f:
        return json.load(f)
    