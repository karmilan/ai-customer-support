from app.models.ticket import Ticket
from app.models.message import Message


def analysis_prompt(ticket: Ticket, messages: list[Message]) -> str:
    conversation = "\n".join(
        f"{message.sender_type}: {message.message_body}" for message in messages
    )
    return f"""
Analyse this customer support ticket and return only valid JSON.

Ticket subject: {ticket.subject}
Ticket description: {ticket.description}
Conversation:
{conversation or "No additional messages"}

Required JSON fields:
- category: exactly one of Technical Support, Billing, Account Access, Refund, Shipping, Product Information, General Inquiry, Other
- subcategory: a short specific category
- sentiment: customer emotional tone
- urgency: exactly Low, Medium, High, or Critical
- priority: exactly Low, Medium, High, or Critical
- recommended_department: the most appropriate support department
- summary: concise professional summary
- confidence: number from 0 to 1

Do not invent facts. Infer only from the supplied ticket and conversation.
"""


def response_prompt(ticket: Ticket, analysis, messages: list[Message]) -> str:
    conversation = "\n".join(
        f"{message.sender_type}: {message.message_body}" for message in messages
    )
    return f"""
Write a professional, empathetic customer support reply and return only valid JSON.

Ticket subject: {ticket.subject}
Ticket description: {ticket.description}
Category: {analysis.category}
Subcategory: {analysis.subcategory}
Sentiment: {analysis.sentiment}
Summary: {analysis.summary}
Conversation:
{conversation or "No additional messages"}

Return JSON with exactly one field:
- response: the complete reply ready for agent review

Rules:
- Do not make unsupported promises.
- Do not invent company policies or resolution dates.
- Do not claim an issue has already been fixed.
- Acknowledge the customer's concern and give safe next steps.
"""
