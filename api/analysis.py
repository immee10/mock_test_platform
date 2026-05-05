import frappe
from frappe.utils import flt, now_datetime, time_diff_in_seconds


def update_attempt_metrics(doc, method=None):
    if doc.started_at and doc.submitted_at:
        doc.time_taken_seconds = time_diff_in_seconds(doc.submitted_at, doc.started_at)


@frappe.whitelist()
def get_student_dashboard(student=None):
    student = student or frappe.session.user
    if student != frappe.session.user and "Education Admin" not in frappe.get_roles():
        frappe.throw("Not permitted", frappe.PermissionError)

    attempts = frappe.get_all(
        "Mock Test Attempt",
        filters={"student": student, "status": "Submitted"},
        fields=[
            "name",
            "test_paper",
            "score",
            "total_marks",
            "accuracy_percent",
            "time_taken_seconds",
            "submitted_at",
            "result_status",
        ],
        order_by="submitted_at desc",
        limit=50,
    )

    total_score = sum(flt(row.score) for row in attempts)
    total_marks = sum(flt(row.total_marks) for row in attempts)

    return {
        "summary": {
            "tests_attempted": len(attempts),
            "average_score_percent": (total_score / total_marks * 100) if total_marks else 0,
            "average_accuracy_percent": (
                sum(flt(row.accuracy_percent) for row in attempts) / len(attempts)
                if attempts
                else 0
            ),
        },
        "recent_attempts": attempts,
        "topic_breakdown": get_topic_breakdown(student),
    }


@frappe.whitelist()
def get_topic_breakdown(student=None):
    student = student or frappe.session.user
    rows = frappe.db.sql(
        """
        select
            q.subject,
            q.chapter,
            q.topic,
            count(a.name) as attempted,
            sum(case when a.is_correct = 1 then 1 else 0 end) as correct,
            sum(a.time_spent_seconds) as time_spent_seconds
        from `tabMock Attempt Answer` a
        inner join `tabMock Test Attempt` t on t.name = a.parent
        inner join `tabMock Question` q on q.name = a.question
        where t.student = %s and t.status = 'Submitted'
        group by q.subject, q.chapter, q.topic
        order by q.subject, q.chapter, q.topic
        """,
        student,
        as_dict=True,
    )

    for row in rows:
        row["accuracy_percent"] = (flt(row.correct) / flt(row.attempted) * 100) if row.attempted else 0
    return rows
