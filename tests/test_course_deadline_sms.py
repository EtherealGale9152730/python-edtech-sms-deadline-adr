from datetime import date

from src.course_deadline_sms import ApprovedSmsTemplate, CourseDeadline, build_deadline_message


def test_approved_template_creates_a_deadline_message():
    message = build_deadline_message(
        CourseDeadline("rag-101", "+15550000000", "Liu", date(2026, 10, 26)),
        ApprovedSmsTemplate("deadline-v1", "Northstar Academy", "{learner_name}: {course_id} is due {due_on}."),
        date(2026, 10, 24),
    )

    assert message is not None
    assert message.content == "Liu: rag-101 is due 2026-10-26."
    assert message.signature == "Northstar Academy"


def test_expired_deadline_is_not_sent():
    message = build_deadline_message(
        CourseDeadline("rag-101", "+15550000000", "Liu", date(2026, 10, 23)),
        ApprovedSmsTemplate("deadline-v1", "Northstar Academy", "{learner_name}: {course_id} is due {due_on}."),
        date(2026, 10, 24),
    )

    assert message is None
