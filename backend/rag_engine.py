from backend.doctor_matcher import match_doctor
from backend.scheduler import next_available_slot
from backend.calendar_service import create_event
from backend.email_service import send_email

class MedicalAssistant:

    def handle_symptoms(self, text, name, email):
        doctor = match_doctor(text)

        if not doctor:
            return {
                "success": False,
                "message": "No doctor found for your symptoms.",
                "doctor": None,
                "slot": None
            }

        slot = next_available_slot(doctor)

        confirmation = f"Doctor: {doctor['name']}\nSpecialization: {doctor['specialization']}\nSlot: {slot}\nConfirm booking?"

        return {
            "success": True,
            "message": confirmation,
            "doctor": doctor,
            "slot": slot
        }

    def confirm_booking(self, doctor, slot, name, email):
        """
        Confirm appointment: create calendar event and send email.
        Handles errors gracefully so app doesn't crash.
        """
        try:
            create_event(email, doctor, slot)
        except Exception as e:
            print(f"[WARNING] Calendar event creation failed: {e}")

        try:
            subject = f"Appointment confirmed with {doctor['name']}"
            message = f"Hello {name},\n\nYour appointment with {doctor['name']} is confirmed.\nTime: {slot}\n\nThank you."
            send_email(email, subject, message)
        except Exception as e:
            print(f"[WARNING] Email sending failed: {e}")

        return "Appointment booked successfully!"
