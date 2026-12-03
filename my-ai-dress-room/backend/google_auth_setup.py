"""Run once: python google_auth_setup.py — opens a browser for Google OAuth 2.0 and saves token.json."""
from google_auth_oauthlib.flow import InstalledAppFlow
import config
from services.drive_service import SCOPES

flow = InstalledAppFlow.from_client_secrets_file(config.GOOGLE_CLIENT_SECRET_FILE, SCOPES)
creds = flow.run_local_server(port=0)
open(config.GOOGLE_TOKEN_FILE, "w").write(creds.to_json())
print("Saved", config.GOOGLE_TOKEN_FILE)
