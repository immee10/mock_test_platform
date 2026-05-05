from frappe.model.document import Document


class MockTestPaper(Document):
    def validate(self):
        self.total_marks = sum(row.marks or 0 for row in self.questions)
