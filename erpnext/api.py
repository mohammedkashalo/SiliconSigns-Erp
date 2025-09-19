import frappe


@frappe.whitelist()
@frappe.whitelist()
def save_response(survey, question, answer):
    frappe.log_error("question",question)
    frappe.log_error("answer",answer)
    doc = frappe.get_doc({
        "doctype": "Survey Response",
        "survey": survey,
        "respondant_name": frappe.session.user or "Guest",
        "respondant_email": frappe.session.user or "Guest",
        "answer": [
            {
                "doctype": "Survey Answer",  # child table doctype
                "question": question,
                "answer": answer
            }
        ]
    })
    doc.insert()
    frappe.db.commit()
    return {"status": "success"}



