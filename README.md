# Medical RAG Appointment Assistant

This project is a small Retrieval-Augmented-Generation (RAG) based assistant to help users find appropriate doctors and book appointments.

Quick start (local development)

1. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

2. Install dependencies

```powershell
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and set values (or set environment variables)

4. Run the Streamlit frontend

```powershell
streamlit run frontend/app.py
```

Run with Docker

```bash
docker build -t medical-rag .
docker run -p 8501:8501 --env-file .env medical-rag
```

Security notes

- Do NOT commit real credentials; use environment variables or a secret manager in production.
- `credentials/credentials.json` should only be used as a local fallback and is ignored by `.gitignore`.
