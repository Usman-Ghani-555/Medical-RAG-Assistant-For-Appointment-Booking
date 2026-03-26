import os
import json
from pathlib import Path
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    # dotenv is optional; env vars may be set by the environment in production
    pass


# Load credentials from credentials/credentials.json as a fallback only
def load_credentials():
    base_path = Path(__file__).resolve().parent.parent
    cred_file = base_path / 'credentials' / 'credentials.json'

    if not cred_file.exists():
        return {}

    try:
        with open(cred_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


_creds = load_credentials()


def _get(path_list, env_name=None, default=None):
    # environment variable overrides credentials file
    if env_name and os.getenv(env_name) is not None:
        return os.getenv(env_name)

    obj = _creds
    for key in path_list:
        if not isinstance(obj, dict):
            return default
        obj = obj.get(key)
        if obj is None:
            return default

    return obj


# OpenAI Configuration
OPENAI_API_KEY = _get(['openai', 'api_key'], env_name='OPENAI_API_KEY', default=None)
EMBED_MODEL = _get(['openai', 'embed_model'], env_name='EMBED_MODEL', default='text-embedding-3-small')
CHAT_MODEL = _get(['openai', 'chat_model'], env_name='CHAT_MODEL', default='gpt-4o-mini')

# Email Configuration
EMAIL_SENDER = _get(['email', 'sender'], env_name='EMAIL_SENDER', default=None)
EMAIL_PASSWORD = _get(['email', 'password'], env_name='EMAIL_PASSWORD', default=None)
SMTP_SERVER = _get(['email', 'smtp_server'], env_name='SMTP_SERVER', default='smtp.gmail.com')
SMTP_PORT = int(_get(['email', 'smtp_port'], env_name='SMTP_PORT', default=465))

# Google Configuration
GOOGLE_SERVICE_ACCOUNT_FILE = _get(['google', 'service_account_file'], env_name='GOOGLE_SERVICE_ACCOUNT_FILE', default=str(Path('credentials') / 'google_credentials.json'))


# Basic safety warnings (do not raise in production; just informative)
if not OPENAI_API_KEY:
    print('Warning: OPENAI_API_KEY not set. Set via environment variable or credentials/credentials.json')
if EMAIL_PASSWORD and EMAIL_PASSWORD == 'Usman@123':
    # example of detecting obvious default values
    print('Warning: default/example email password detected. Use secure secrets in production.')
