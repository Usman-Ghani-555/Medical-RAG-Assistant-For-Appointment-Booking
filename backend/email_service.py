import base64
import smtplib
from email.mime.text import MIMEText
import os
from google.oauth2 import service_account
from googleapiclient.discovery import build
from backend.config import EMAIL_SENDER, EMAIL_PASSWORD, SMTP_SERVER, SMTP_PORT, GOOGLE_SERVICE_ACCOUNT_FILE

GMAIL_SCOPES = ['https://www.googleapis.com/auth/gmail.send']

def _get_gmail_service():
    base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cred_path = os.path.join(base_path, 'credentials', 'google_credentials.json')
    
    if not os.path.exists(cred_path):
        raise FileNotFoundError(f"Google credentials file not found at: {cred_path}")
    
    creds = service_account.Credentials.from_service_account_file(cred_path, scopes=GMAIL_SCOPES)
    return build('gmail', 'v1', credentials=creds)

def send_email(to_email, subject, content):
    try:
        service = _get_gmail_service()
        message = MIMEText(content)
        message['to'] = to_email
        message['subject'] = subject
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        send_message = {'raw': raw_message}
        service.users().messages().send(userId='me', body=send_message).execute()
    except Exception as gmail_err:
        # Fallback to SMTP
        try:
            if not EMAIL_SENDER or not EMAIL_PASSWORD:
                raise ValueError("EMAIL_SENDER and EMAIL_PASSWORD must be set in .env or credentials.json")
            
            msg = MIMEText(content)
            msg['Subject'] = subject
            msg['From'] = EMAIL_SENDER
            msg['To'] = to_email
            
            server = smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT)
            server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            server.send_message(msg)
            server.quit()
            
            print(f"[INFO] Email sent via SMTP to {to_email}")
            
        except smtplib.SMTPAuthenticationError as e:
            print(f"[ERROR] SMTP Authentication failed: {e}")
            print("\n*** IMPORTANT: Gmail App Password Required ***")
            print("Gmail no longer allows regular passwords for SMTP.")
            print("To fix this:")
            print("1. Go to https://myaccount.google.com/apppasswords")
            print("2. Select 'Mail' and 'Windows Computer'")
            print("3. Google will generate a 16-character app password")
            print("4. Copy that password and set it in .env as: EMAIL_PASSWORD=<16-char-password>")
            print("5. Restart the app")
            print("\nFor now, email sending is SKIPPED (appointment still confirmed).")
            
        except Exception as e:
            print(f"[WARNING] Could not send email via SMTP: {e}")
            print(f"Email was not sent to {to_email}, but appointment is still confirmed.")