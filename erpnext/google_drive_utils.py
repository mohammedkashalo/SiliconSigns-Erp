import frappe, json
import google.auth.transport.requests
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

import frappe
import json
import google.auth.transport.requests
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

def get_gdrive_service():
    """Return an authenticated Google Drive API service using stored token."""
    try:
        frappe.logger().info("Starting Google Drive service authentication...")

        settings = frappe.get_single("Google Settings")
        if not settings or not settings.get("token"):
            frappe.log_error("Google Drive not authenticated", "Google Drive")
            frappe.throw("Google Drive is not authenticated. Please authorize in Google Settings.")

        frappe.logger().info("Found Google Drive settings, loading token...")

        # full JSON string is stored in "token"
        token_data = json.loads(settings.get("token"))

        creds = Credentials.from_authorized_user_info(
            token_data,
            scopes=["https://www.googleapis.com/auth/drive"]
        )

        frappe.logger().info("Google credentials loaded.")

        # refresh token if expired
        if creds and creds.expired and creds.refresh_token:
            frappe.logger().info("Refreshing Google Drive credentials...")
            creds.refresh(google.auth.transport.requests.Request())
            settings.db_set("token", creds.to_json())
            frappe.logger().info("Google Drive token refreshed and saved.")

        service = build("drive", "v3", credentials=creds)
        frappe.logger().info("Google Drive service built successfully.")
        return service

    except Exception:
        frappe.log_error(frappe.get_traceback(), "Google Drive Service Error")
        raise

