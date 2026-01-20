"""
Email Classifier

Classifies emails using OpenAI with Pydantic validation for structured output.
"""

from typing import Optional, Literal, List

from openai import OpenAI
from pydantic import BaseModel, Field, ValidationError
from dotenv import load_dotenv

load_dotenv()


class EmailClassification(BaseModel):
    """Structured email classification result."""

    category: Literal["work", "urgent", "personal", "spam", "social"]
    priority: Literal["low", "medium", "high", "critical"]
    summary: str = Field(..., min_length=10, max_length=200)
    requires_action: bool
    sentiment: Literal["positive", "neutral", "negative"]
    action_items: List[str] = Field(default_factory=list)
    deadline: Optional[str] = None
    sender_type: Optional[Literal["colleague", "client", "friend", "automated"]] = None


def classify_email(client: OpenAI, email_text: str) -> EmailClassification:
    """Classify an email using the LLM."""

    completion = client.beta.chat.completions.parse(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "You are an email classification assistant. Classify emails accurately with category, priority, sentiment, and extract action items."
            },
            {
                "role": "user",
                "content": email_text
            }
        ],
        response_format=EmailClassification
    )

    return completion.choices[0].message.parsed


def main():
    """Run the email classifier with test emails."""

    client = OpenAI()

    print("=" * 60)
    print("Email Classifier")
    print("=" * 60)
    print()

    test_emails = [
        "Dear team, the quarterly budget meeting is rescheduled to Friday at 3 PM. Please confirm attendance by EOD Thursday.",
        "URGENT: Server downtime detected. System critical. Immediate action required. Contact DevOps team immediately.",
        "Hi! Just wanted to check in and see how your weekend was. Let's grab coffee soon!"
    ]

    for email in test_emails:
        print(f"Email: {email[:50]}...")
        print("-" * 40)

        try:
            classification = classify_email(client, email)
            print(f"Category: {classification.category}")
            print(f"Priority: {classification.priority}")
            print(f"Sentiment: {classification.sentiment}")
            print(f"Summary: {classification.summary}")
            print(f"Requires Action: {classification.requires_action}")
            if classification.action_items:
                print(f"Action Items: {classification.action_items}")
            if classification.deadline:
                print(f"Deadline: {classification.deadline}")
            if classification.sender_type:
                print(f"Sender Type: {classification.sender_type}")
        except ValidationError as e:
            print(f"Validation error: {e}")
        except Exception as e:
            print(f"Error: {e}")

        print()


if __name__ == "__main__":
    main()
