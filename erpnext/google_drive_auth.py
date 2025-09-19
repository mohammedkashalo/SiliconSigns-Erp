import os
import frappe
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Define what permissions we need
SCOPES = ['https://www.googleapis.com/auth/drive']

def get_gdrive_service():
    site_path = frappe.get_site_path()
    frappe.log_error("site_path",site_path)
    creds_path = os.path.join(site_path, "credentials.json")  # place credentials.json in site folder
    frappe.log_error("creds_path",creds_path)

    token_path = os.path.join(site_path, "token.json")
    frappe.log_error("token_path",token_path)


    creds = None

    # Load existing token if available
    if os.path.exists(token_path):
        frappe.log_error("creds")
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)
        frappe.log_error("creds",creds)


    # If no token or expired, refresh/login again
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            frappe.log_error("555555555555555555555")
            # Run OAuth flow (will prompt once in console when first time run)
            flow = InstalledAppFlow.from_client_secrets_file(creds_path, SCOPES)
            creds = flow.run_local_server(port=56887)
        
        # Save token
        with open(token_path, "w") as token:
            token.write(creds.to_json())

    # Build Drive service
    service = build('drive', 'v3', credentials=creds)
    return service
