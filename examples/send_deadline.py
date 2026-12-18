from datetime import date, timedelta
import os

from src.course_deadline_sms import ApprovedSmsTemplate, CourseDeadline, send_deadline_reminder
from src.infrai_sms import InfraiClient


template = ApprovedSmsTemplate(
    name="course-deadline-v1",
    signature="Northstar Academy",
    body="Hi {learner_name}, your {course_id} work is due on {due_on}.",
)
deadline = CourseDeadline(
    course_id="python-agents",
    learner_phone=os.environ["INFRAI_SMS_RECIPIENT"],
    learner_name="Mina",
    due_on=date.today() + timedelta(days=2),
)
result = send_deadline_reminder(deadline, template, date.today(), InfraiClient())
print(result)
