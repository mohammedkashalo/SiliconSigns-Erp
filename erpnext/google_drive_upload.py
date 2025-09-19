import frappe
from googleapiclient.http import MediaFileUpload
from erpnext.google_drive_utils import get_gdrive_service
from frappe.integrations.doctype.google_drive.google_drive import get_google_drive_object

def after_insert_file(doc, method):
    """Upload File to Google Drive with Customer -> Doctype -> Document folder structure"""
    service, account = get_google_drive_object()

    if not doc.attached_to_doctype or not doc.attached_to_name:
        return  # skip orphaned files

    # try to fetch parent doc and customer
    customer_name = None
    try:
        parent_doc = frappe.get_doc(doc.attached_to_doctype, doc.attached_to_name)
        if hasattr(parent_doc, "customer"):
            customer_name = parent_doc.customer
    except Exception:
        pass

    if not customer_name:
        frappe.logger().info(f"No customer linked to {doc.attached_to_doctype} {doc.attached_to_name}")
        return


    # make folders
    customer_folder = get_or_create_folder(service, customer_name)
    doctype_folder = get_or_create_folder(service, doc.attached_to_doctype, customer_folder)
    document_folder = get_or_create_folder(service, doc.attached_to_name, doctype_folder)

    # upload file
    upload_file(service, doc, document_folder)


def get_or_create_folder(service, name, parent_id=None):
    """Return Google Drive folder ID by name, create if not exists."""
    query = f"name='{name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
    if parent_id:
        query += f" and '{parent_id}' in parents"

    results = service.files().list(q=query, spaces='drive', fields="files(id, name)").execute()
    items = results.get("files", [])

    if items:
        return items[0]["id"]

    metadata = {"name": name, "mimeType": "application/vnd.google-apps.folder"}
    if parent_id:
        metadata["parents"] = [parent_id]

    folder = service.files().create(body=metadata, fields="id").execute()
    return folder["id"]


def upload_file(service, doc, parent_id):
    """Upload frappe File to Google Drive."""
    # determine actual path
    if doc.file_url and doc.file_url.startswith("/files/"):
        file_path = frappe.get_site_path("public", doc.file_url.strip("/"))
    else:
        file_path = doc.get_full_path()

    metadata = {"name": doc.file_name, "parents": [parent_id]}
    media = MediaFileUpload(file_path, resumable=True)

    service.files().create(body=metadata, media_body=media, fields="id").execute()
