import frappe
from frappe import _

def get_context(context):
    survey_name = frappe.form_dict.get("survey") or "Silicon signs Survey"
    survey = frappe.get_doc("Survey", survey_name)

    # Convert child table (Survey Question) to plain dict list
    questions = []
    for idx, q in enumerate(survey.questions, start=1):
        code = f"Q{idx}"
        print("qs",q.code)
        questions.append({
            "question": q.question,
            "question_type": q.question_type,
            "options": q.options,
            "condition": q.condition,
            "code": code
        })

    context.survey = survey
    context.questions = questions  # safe for tojson
    return context

@frappe.whitelist()
def save_response(survey, question, answer):
    """Save each answer"""
    doc = frappe.get_doc({
        "doctype": "Survey Response",
        "survey": survey,
        "question": question,
        "answer": answer,
        "user": frappe.session.user
    })
    doc.insert(ignore_permissions=True)
    return {"status": "ok"}
