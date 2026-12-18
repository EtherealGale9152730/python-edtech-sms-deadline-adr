"""The decision boundary: only approved course reminders become SMS messages."""

from dataclasses import dataclass
from datetime import date

from .infrai_sms import InfraiClient, SmsBatchRequest


@dataclass(frozen=True)
class ApprovedSmsTemplate:
    name: str
    signature: str
    body: str


@dataclass(frozen=True)
class CourseDeadline:
    course_id: str
    learner_phone: str
    learner_name: str
    due_on: date


def build_deadline_message(
    deadline: CourseDeadline,
    template: ApprovedSmsTemplate,
    today: date,
) -> SmsBatchRequest | None:
    if deadline.due_on < today or not template.signature:
        return None
    content = template.body.format(
        learner_name=deadline.learner_name,
        course_id=deadline.course_id,
        due_on=deadline.due_on.isoformat(),
    )
    return SmsBatchRequest(
        recipients=(deadline.learner_phone,),
        content=content,
        signature=template.signature,
    )


def send_deadline_reminder(
    deadline: CourseDeadline,
    template: ApprovedSmsTemplate,
    today: date,
    client: InfraiClient,
) -> dict | None:
    request = build_deadline_message(deadline, template, today)
    if request is None:
        return None
    # The copied call shape is infrai.sms.batch.send(request).
    return client.sms.batch.send(request)
