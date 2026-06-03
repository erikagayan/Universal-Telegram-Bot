VACATION_START_TEXT = (
    "Enter leave dates (e.g. 10–15 June).\n\n"
    "/start — cancel"
)

VACATION_SENT_TEXT = "Request #{id} sent for approval."

EMPLOYEE_APPROVED_TEXT = "Your leave request #{id} ({text}) was approved."

EMPLOYEE_REJECTED_TEXT = "Your leave request #{id} ({text}) was rejected."

BOSS_REQUEST_TEXT = "{name} requests leave: {text}\n\nRequest #{id}"

BOSS_DECIDED_TEXT = (
    "{name} requests leave: {text}\n\n"
    "Request #{id}\n"
    "Decision: {decision} — {boss_name}, {decided_at}"
)

BOSS_ACCESS_DENIED_TEXT = "Only approvers can use these buttons."

ALREADY_DECIDED_TEXT = "Request #{id} is already closed."

VACATION_ERROR_TEXT = "Could not save the request. Check that Redis is running."

DECISION_ERROR_TEXT = "Something went wrong. Check Redis and try again."
