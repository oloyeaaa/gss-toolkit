"""
Tool: google_drive_upload
Purpose: Upload newsletter as a formatted Google Doc to a shared Google Drive folder
Inputs: title (str), html_content (str), folder_id (str)
Outputs: dict with success, data (doc_id, doc_url), error
Dependencies: google-api-python-client, google-auth, google-auth-oauthlib
Auth: OAuth2 (config/google-oauth-credentials.json + config/google-token.json)
"""

import os
import json
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaInMemoryUpload


SCOPES = ["https://www.googleapis.com/auth/drive.file"]
CONFIG_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "..", "config")
OAUTH_CREDENTIALS_PATH = os.path.join(CONFIG_DIR, "google-oauth-credentials.json")
TOKEN_PATH = os.path.join(CONFIG_DIR, "google-token.json")


def _get_drive_service():
    """Authenticate via OAuth2 and return a Google Drive API service.

    First run opens a browser for consent. Subsequent runs use the saved token.
    """
    creds = None

    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(OAUTH_CREDENTIALS_PATH):
                raise FileNotFoundError(
                    f"OAuth credentials not found at {OAUTH_CREDENTIALS_PATH}. "
                    "Download from Google Cloud Console: APIs & Services > Credentials > OAuth client ID (Desktop app)."
                )
            flow = InstalledAppFlow.from_client_secrets_file(OAUTH_CREDENTIALS_PATH, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(TOKEN_PATH, "w") as token_file:
            token_file.write(creds.to_json())
        print("[TOOL: google_drive_upload] Token saved for future use.")

    return build("drive", "v3", credentials=creds)


def google_drive_upload(
    title: str,
    html_content: str,
    folder_id: str,
) -> dict:
    """
    Upload HTML content as a Google Doc to a specific Drive folder.

    Google Drive auto-converts HTML to native Docs format, preserving
    headings, bold text, links, and formatting.

    Args:
        title: Document title
        html_content: Full HTML string (from markdown_to_html tool)
        folder_id: Google Drive folder ID to upload into

    Returns:
        dict: success (bool), data (doc info), error (str or None)
    """
    try:
        if not title:
            return {"success": False, "data": None, "error": "Missing required input: title"}
        if not html_content:
            return {"success": False, "data": None, "error": "Missing required input: html_content"}
        if not folder_id:
            return {"success": False, "data": None, "error": "Missing required input: folder_id"}

        service = _get_drive_service()

        file_metadata = {
            "name": title,
            "mimeType": "application/vnd.google-apps.document",
            "parents": [folder_id],
        }

        media = MediaInMemoryUpload(
            html_content.encode("utf-8"),
            mimetype="text/html",
            resumable=False,
        )

        file = service.files().create(
            body=file_metadata,
            media_body=media,
            fields="id, name, webViewLink",
        ).execute()

        doc_id = file.get("id")
        doc_url = file.get("webViewLink")

        print(f"[TOOL: google_drive_upload] Success. Doc ID: {doc_id}")
        return {
            "success": True,
            "data": {
                "doc_id": doc_id,
                "doc_url": doc_url,
                "title": file.get("name"),
            },
            "error": None,
        }

    except FileNotFoundError as e:
        print(f"[TOOL: google_drive_upload] Error: {str(e)}")
        return {"success": False, "data": None, "error": str(e)}

    except Exception as e:
        print(f"[TOOL: google_drive_upload] Error: {str(e)}")
        return {"success": False, "data": None, "error": str(e)}


if __name__ == "__main__":
    test_html = "<h1>Test Document</h1><p>This is a test upload.</p>"
    result = google_drive_upload(
        title="GSS Test Upload",
        html_content=test_html,
        folder_id="1rLzmyoq36qgYLErPpq-vF9gZF1bw-AD-",
    )
    print(json.dumps(result, indent=2))
