# Copyright (c) 2025, jignesh_nesscale and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import get_url, formatdate

ASSIGN_MAP = {
    "ITR": "jignesh@nesscale.com",
    "GST Filing": "jigneshchaudhary757@gmail.com",
    "Audit": "jignesh@nesscale.com",
    "TDS": "jignesh@nesscale.com",
}

class ServiceRequest(Document):

    def after_insert(self):
        send_custom_email(
            recipients=self.client_email,
            subject="New Service Request Created",
            message=f"""
            <p>Dear {self.client_name},</p>
            <p>We have received your service request (<strong>Reference No:</strong> {self.name}) 
            on {formatdate(self.creation, "dd MMMM, yyyy")}.</p>
            <p>Our team will review the details and get back to you shortly.</p>
            <p>Regards,<br>Respected</p>
            """
        )

    def on_update(self):
        if self.has_value_changed("workflow_state"):
            send_custom_email(
                recipients=self.client_email,
                subject="Service Request Workflow Update",
                message=f"""
                <p>Dear {self.client_name},</p>
                <p>The workflow status of your request (<strong>Reference No:</strong> {self.name}) 
                has been updated to: <strong>{self.workflow_state}</strong>.</p>
                <p>If you have any questions, feel free to contact us.</p>
                <p>Regards,<br>Respected</p>
                """
            )

def before_insert(doc, method=None):
    """Assign request to predefined user based on service type."""
    if not doc.assigned_to:
        doc.assigned_to = ASSIGN_MAP.get(doc.service_type)

@frappe.whitelist()
def send_for_signature(docname: str):
    doc = frappe.get_doc("Service Request", docname)

    doc.signature_status = "Pending"
    doc.save(ignore_permissions=True)

    file_url = get_url("/files/signature.png")

    doc.signed_file = file_url
    doc.signature_status = "Signed"
    doc.save(ignore_permissions=True)

    frappe.db.commit()
    return {"ok": True, "file_url": file_url}

def send_custom_email(recipients, subject, message):
    """Send HTML email with basic error handling."""
    if not recipients:
        frappe.log_error("No recipients provided for email", "Email Error")
        return

    try:
        frappe.sendmail(
            recipients=[recipients] if isinstance(recipients, str) else recipients,
            subject=subject,
            message=message,
            now=True
        )
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), f"Email Sending Failed: {subject}")
