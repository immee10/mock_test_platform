import frappe
from frappe import _
from frappe.model.document import Document


class MockQuestion(Document):
    def validate(self):
        if self.question_type == "Objective" and not self.correct_option:
            frappe.throw(_("Correct Option is required for objective questions."))
