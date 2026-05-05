import json
from datetime import datetime, timezone

import frappe
from frappe import _
from frappe.utils import now_datetime, time_diff_in_seconds


def _as_json(value):
    if isinstance(value, str):
        return json.loads(value)
    return value or {}


def _require_student_access(student):
    if "Student" not in frappe.get_roles():
        frappe.throw(_("Only students can attempt tests."), frappe.PermissionError)
    if student and student != frappe.session.user:
        frappe.throw(_("You cannot access another student's test attempt."), frappe.PermissionError)


@frappe.whitelist(allow_guest=True)
def get_available_tests(test_type=None, subject=None, institute=None):
    filters = {"is_published": 1}
    papers = frappe.get_all(
        "Mock Test Paper",
        filters=filters,
        fields=["name", "test_name", "series", "duration_minutes", "total_marks", "passing_marks"],
        order_by="modified desc",
    )

    data = []
    for paper in papers:
        series = frappe.get_doc("Mock Test Series", paper.series)
        if test_type and series.test_type != test_type:
            continue
        if subject and series.subject != subject:
            continue
        if institute and series.institute != institute:
            continue
        if series.enabled:
            paper.update(
                {
                    "test_type": series.test_type,
                    "subject": series.subject,
                    "chapter": series.chapter,
                    "topic": series.topic,
                    "unit": series.unit,
                    "institute": series.institute,
                    "is_paid": series.is_paid,
                }
            )
            data.append(paper)
    return data


@frappe.whitelist()
def start_test_attempt(test_paper):
    student = frappe.session.user
    _require_student_access(student)

    paper = frappe.get_doc("Mock Test Paper", test_paper)
    if not paper.is_published:
        frappe.throw(_("This test is not available yet."))

    attempt = frappe.new_doc("Mock Test Attempt")
    attempt.student = student
    attempt.test_paper = paper.name
    attempt.status = "In Progress"
    attempt.started_at = now_datetime()
    attempt.duration_minutes = paper.duration_minutes
    attempt.total_marks = paper.total_marks
    attempt.passing_marks = paper.passing_marks or 0
    attempt.insert(ignore_permissions=False)

    return {
        "attempt": attempt.name,
        "duration_minutes": paper.duration_minutes,
        "ends_at": attempt.ends_at,
        "questions": _get_attempt_questions(paper.name),
    }


def _get_attempt_questions(test_paper):
    questions = frappe.get_all(
        "Mock Test Paper Question",
        filters={"parent": test_paper},
        fields=["question", "marks", "negative_marks", "idx"],
        order_by="idx asc",
    )
    data = []
    for row in questions:
        question = frappe.get_doc("Mock Question", row.question)
        data.append(
            {
                "question": question.name,
                "question_text": question.question_text,
                "question_type": question.question_type,
                "options": {
                    "a": question.option_a,
                    "b": question.option_b,
                    "c": question.option_c,
                    "d": question.option_d,
                },
                "marks": row.marks,
                "negative_marks": row.negative_marks,
            }
        )
    return data


@frappe.whitelist()
def save_answer(attempt, question, selected_option=None, written_answer=None, time_spent_seconds=0):
    doc = frappe.get_doc("Mock Test Attempt", attempt)
    _require_student_access(doc.student)
    _ensure_attempt_open(doc)

    existing = None
    for answer in doc.answers:
        if answer.question == question:
            existing = answer
            break

    answer = existing or doc.append("answers", {})
    answer.question = question
    answer.selected_option = selected_option
    answer.written_answer = written_answer
    answer.time_spent_seconds = int(time_spent_seconds or 0)
    doc.save(ignore_permissions=False)

    return {"saved": True}


@frappe.whitelist()
def submit_test_attempt(attempt):
    doc = frappe.get_doc("Mock Test Attempt", attempt)
    _require_student_access(doc.student)
    _ensure_attempt_open(doc, allow_expired=True)

    _score_attempt(doc)
    doc.status = "Submitted"
    doc.submitted_at = now_datetime()
    doc.save(ignore_permissions=False)
    frappe.db.commit()

    return {
        "attempt": doc.name,
        "score": doc.score,
        "total_marks": doc.total_marks,
        "accuracy_percent": doc.accuracy_percent,
        "result_status": doc.result_status,
    }


def _ensure_attempt_open(attempt, allow_expired=False):
    if attempt.status != "In Progress":
        frappe.throw(_("This test attempt is already submitted."))

    if attempt.ends_at and now_datetime() > attempt.ends_at and not allow_expired:
        frappe.throw(_("The timer has ended. Please submit the test."))


def _score_attempt(attempt):
    paper_questions = {
        row.question: row
        for row in frappe.get_all(
            "Mock Test Paper Question",
            filters={"parent": attempt.test_paper},
            fields=["question", "marks", "negative_marks"],
        )
    }

    correct = wrong = unattempted = 0
    score = 0

    for answer in attempt.answers:
        question = frappe.get_doc("Mock Question", answer.question)
        paper_row = paper_questions.get(answer.question)
        if not paper_row:
            continue

        if question.question_type != "Objective":
            answer.is_correct = 0
            continue

        if not answer.selected_option:
            unattempted += 1
            answer.marks_awarded = 0
        elif answer.selected_option == question.correct_option:
            correct += 1
            answer.is_correct = 1
            answer.marks_awarded = paper_row.marks
        else:
            wrong += 1
            answer.is_correct = 0
            answer.marks_awarded = -abs(paper_row.negative_marks or 0)

        score += answer.marks_awarded

    total_questions = len(paper_questions)
    attempted = correct + wrong
    unattempted = max(total_questions - attempted, unattempted)

    attempt.score = score
    attempt.correct_answers = correct
    attempt.wrong_answers = wrong
    attempt.unattempted = unattempted
    attempt.accuracy_percent = (correct / attempted * 100) if attempted else 0
    attempt.result_status = "Passed" if score >= (attempt.passing_marks or 0) else "Failed"
