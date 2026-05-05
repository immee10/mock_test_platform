from frappe.model.document import Document
from frappe.utils import add_to_date


class MockTestAttempt(Document):
    def validate(self):
        if self.started_at and self.duration_minutes:
            self.ends_at = add_to_date(self.started_at, minutes=self.duration_minutes)
