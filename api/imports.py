import csv
import io
import json

import frappe
from frappe import _


@frappe.whitelist()
def import_questions(payload, institute):
    """Import questions from a JSON array or CSV text posted by an institute user."""
    if "Institute Admin" not in frappe.get_roles() and "Question Manager" not in frappe.get_roles():
        frappe.throw(_("Only institute users can import questions."), frappe.PermissionError)

    rows = _parse_payload(payload)
    created = []
    for row in rows:
        doc = frappe.new_doc("Mock Question")
        doc.institute = institute
        doc.question_type = row.get("question_type") or "Objective"
        doc.question_text = row.get("question_text")
        doc.option_a = row.get("option_a")
        doc.option_b = row.get("option_b")
        doc.option_c = row.get("option_c")
        doc.option_d = row.get("option_d")
        doc.correct_option = row.get("correct_option")
        doc.solution = row.get("solution")
        doc.subject = row.get("subject")
        doc.chapter = row.get("chapter")
        doc.topic = row.get("topic")
        doc.unit = row.get("unit")
        doc.difficulty = row.get("difficulty") or "Medium"
        doc.source_type = row.get("source_type") or "Original"
        doc.exam_year = row.get("exam_year")
        doc.marks = row.get("marks") or 1
        doc.negative_marks = row.get("negative_marks") or 0
        doc.insert(ignore_permissions=False)
        created.append(doc.name)

    return {"created": created, "count": len(created)}


def _parse_payload(payload):
    if isinstance(payload, list):
        return payload

    text = payload or ""
    try:
        parsed = json.loads(text)
        if isinstance(parsed, list):
            return parsed
    except json.JSONDecodeError:
        pass

    reader = csv.DictReader(io.StringIO(text))
    return list(reader)
