SUPPORT_START_TEXT = (
    "Describe your problem in one message.\n"
    "A manager will reply here in this chat.\n\n"
    "/start — cancel"
)

SUPPORT_CREATED_TEXT = "Request #{id} sent. Wait for a manager's reply."

SUPPORT_REPLY_RECEIVED_TEXT = "Manager reply (request #{id}):\n\n{text}"

MANAGER_NEW_TICKET_TEXT = (
    "New request #{id}\n"
    "From: {name} (id: {client_id})\n\n"
    "{text}\n\n"
    "Reply: /reply {id} your message"
)

MANAGER_REPLY_SENT_TEXT = "Reply sent to client (request #{id})."

MANAGER_REPLY_USAGE_TEXT = "Usage: /reply <id> <message>"

MANAGER_TICKET_NOT_FOUND_TEXT = "Request #{id} not found."

MANAGER_ACCESS_DENIED_TEXT = "This command is for managers only."
