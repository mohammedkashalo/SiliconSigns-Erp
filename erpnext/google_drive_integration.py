import frappe
import os
from frappe.utils.background_jobs import enqueue
from erpnext.google_drive_auth import get_gdrive_service
from googleapiclient.http import MediaFileUpload

def after_insert_file(doc, method=None):
    # run in background so upload is not blocked
    enqueue(sync_to_gdrive, doc_dict=doc.as_dict())

def sync_to_gdrive(doc_dict=None):
    doc = frappe._dict(doc_dict)

    try:
        # 1. Get parent doctype + document name
        attached_to_doctype = doc.attached_to_doctype
        frappe.log_error("attached to",attached_to_doctype)
        attached_to_name = doc.attached_to_name
        frappe.log_error("attached to name",attached_to_name)


        if not attached_to_doctype or not attached_to_name:
            return

        # 2. Get customer if exists
        customer = None
        if frappe.db.has_column(attached_to_doctype, "customer"):
            customer = frappe.db.get_value(attached_to_doctype, attached_to_name, "customer")
            frappe.log_error("customer",customer)
        if not customer:
            customer = "General"

        # 3. Init Drive service (already authenticated)
        service = get_gdrive_service()
        frappe.log_error("service",service)

        # 4. Create/check folders
        customer_folder_id = get_or_create_folder(service, customer)
        frappe.log_error("customer_folder_id",customer_folder_id)
        doctype_folder_id = get_or_create_folder(service, attached_to_doctype, parent_id=customer_folder_id)
        frappe.log_error("doctype_folder_id",doctype_folder_id)

        document_folder_id = get_or_create_folder(service, attached_to_name, parent_id=doctype_folder_id)
        frappe.log_error("document_folder_id",document_folder_id)


        # 5. Upload the file
        upload_file_to_drive(service, doc, document_folder_id)
        frappe.log_error("uploading")

    except Exception:
        frappe.log_error(frappe.get_traceback(), "Google Drive Sync Failed")


def get_or_create_folder(service, folder_name, parent_id=None):
    query = f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
    if parent_id:
        query += f" and '{parent_id}' in parents"

    results = service.files().list(q=query, spaces='drive', fields="files(id, name)").execute()
    items = results.get('files', [])

    if items:
        return items[0]['id']

    metadata = {
        'name': folder_name,
        'mimeType': 'application/vnd.google-apps.folder'
    }
    if parent_id:
        metadata['parents'] = [parent_id]

    folder = service.files().create(body=metadata, fields='id').execute()
    return folder.get('id')


def upload_file_to_drive(service, doc, parent_id):
    file_path = get_local_file_path(doc)
    if not os.path.exists(file_path):
        frappe.log_error(f"File not found: {file_path}", "Google Drive Upload Error")
        return

    metadata = {
        'name': doc.file_name,
        'parents': [parent_id]
    }
    media = MediaFileUpload(file_path, resumable=True)
    service.files().create(body=metadata, media_body=media, fields='id').execute()


def get_local_file_path(doc):
    if doc.file_url and doc.file_url.startswith("/files/"):
        return frappe.get_site_path("public", doc.file_url.lstrip("/"))
    return doc.get("file_url") or ""


def get_drive_user_info():
    service = get_gdrive_service()
    about = service.about().get(fields="user").execute()
    return about.get("user", {})