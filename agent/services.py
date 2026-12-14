
import json
from openai import OpenAI
from django.conf import settings


client = OpenAI(
    api_key=settings.GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1"
)


def analyze_ticket(ticket):
    prompt = f"""
    Analyze this customer support ticket.

    Customer: {ticket.customer_name}
    Subject: {ticket.subject}
    Description: {ticket.description}

    Return valid JSON with exactly these fields:
    {{
        "category": "hardware, software, network, billing, or other",
        "sentiment": "positive, neutral, or negative",
        "priority": "low, medium, high, or urgent",
        "reply": "A professional response to the customer"
    }}

    Guidelines:
    - Choose the most appropriate category.
    - Determine sentiment from the customer's message.
    - Urgent means a critical issue requiring immediate attention.
    - Be polite and helpful.
    - Do not invent facts.
    - Return only valid JSON, without Markdown.
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
    )

    result = json.loads(response.choices[0].message.content)

    return result
