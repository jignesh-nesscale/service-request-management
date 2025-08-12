// Copyright (c) 2025, jignesh_nesscale and contributors
// For license information, please see license.txt

frappe.ui.form.on('Service Request', {
  refresh(frm) {
    if (!frm.is_new() && frm.doc.workflow_state === 'In Progress') {
      frm.add_custom_button('Send for Signature', () => {
        frappe.call({
          method: 'service_request_management.service_request_mng.doctype.service_request.service_request.send_for_signature',
          args: { docname: frm.doc.name },
          callback: () => {
            frm.reload_doc();
            frappe.msgprint('Sent for signature (mock).');
          }
        });
      });
    }
  }
});
