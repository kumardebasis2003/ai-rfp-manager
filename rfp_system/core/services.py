# core/services.py

import json
import logging
import os
from typing import Dict, List, Optional
from django.conf import settings
from openai import OpenAI
import requests

logger = logging.getLogger(__name__)

# Initialize OpenAI client
client = OpenAI(api_key=settings.OPENAI_API_KEY)


def parse_rfp_description(raw_text: str) -> Dict:
    """
    Uses LLM to convert natural language RFP description into structured JSON.
    Example input: "I need 20 laptops with 16GB RAM, budget $50k..."
    Returns: {
        "items": [{"name": "laptop", "quantity": 20, "specs": "16GB RAM"}, ...],
        "total_budget_usd": 50000,
        "delivery_days_max": 30,
        "payment_terms": "net 30",
        "warranty_months_min": 12
    }
    """
    prompt = f"""
You are an expert procurement assistant. Extract structured data from the following RFP description.
Return ONLY valid JSON with these optional keys:
- items: list of objects with "name" (str), "quantity" (int), "specs" (str)
- total_budget_usd: number (float or int)
- delivery_days_max: integer
- payment_terms: string (e.g., "net 30")
- warranty_months_min: integer

If a field cannot be determined, omit it.

RFP Description:
{raw_text}
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
            max_tokens=1000
        )
        content = response.choices[0].message.content.strip()

        # Remove markdown code fences if present
        if content.startswith("```json"):
            content = content[7:]
        if content.endswith("```"):
            content = content[:-3]

        parsed = json.loads(content)
        logger.info(f"Successfully parsed RFP: {parsed}")
        return parsed
    except Exception as e:
        logger.error(f"Failed to parse RFP description: {e}")
        return {}


def parse_proposal_text(email_body: str) -> Dict:
    """
    Parses a vendor's email response into structured quote data.
    Returns: {
        "quoted_items": [{"item_name": "...", "unit_price": 1200, "quantity": 20, "total": 24000}, ...],
        "total_amount": 28000,
        "delivery_days": 15,
        "warranty_months": 24,
        "payment_terms": "net 30"
    }
    """
    prompt = f"""
You are a procurement analyst. Extract key details from this vendor proposal.
Return ONLY valid JSON with these optional keys:
- quoted_items: list of {{ "item_name": str, "unit_price": float, "quantity": int, "total": float }}
- total_amount: float (sum of all line items)
- delivery_days: int (estimated days to deliver)
- warranty_months: int
- payment_terms: str

Proposal text:
{email_body}
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
            max_tokens=1000
        )
        content = response.choices[0].message.content.strip()

        if content.startswith("```json"):
            content = content[7:]
        if content.endswith("```"):
            content = content[:-3]

        parsed = json.loads(content)
        logger.info(f"Successfully parsed vendor proposal: {parsed}")
        return parsed
    except Exception as e:
        logger.error(f"Failed to parse vendor proposal: {e}")
        return {}


def send_rfp_email(rfp_title: str, description: str, to_email: str) -> bool:
    """
    Sends an RFP email to a vendor using Resend API.
    Returns True on success, False on failure.
    """
    try:
        payload = {
            "from": settings.DEFAULT_FROM_EMAIL,
            "to": [to_email],
            "subject": f"Request for Proposal: {rfp_title}",
            "text": f"Dear Vendor,\n\nPlease submit a quote for the following procurement request:\n\n{description}\n\nBest regards,\nProcurement Team"
        }

        headers = {
            "Authorization": f"Bearer {settings.RESEND_API_KEY}",
            "Content-Type": "application/json"
        }

        resp = requests.post(
            "https://api.resend.com/emails",
            json=payload,
            headers=headers,
            timeout=10
        )
        resp.raise_for_status()
        logger.info(f"RFP email sent to {to_email}")
        return True
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {e}")
        return False


def generate_recommendation(rfp_data: dict, proposals: List[dict]) -> dict:
    """
    Uses AI to compare parsed proposals and recommend the best vendor.
    rfp_data: structured RFP (from RFP.structured_data)
    proposals: list of dicts like {"vendor_name": "...", "data": {...parsed proposal...}}
    Returns: {"recommendation": "Vendor X", "reason": "Lowest price and meets all requirements."}
    """
    context = {
        "rfp_requirements": rfp_data,
        "proposals": proposals
    }

    prompt = f"""
You are a senior procurement officer. Based on the RFP requirements and vendor proposals below, 
recommend the best vendor and explain why in 2–3 sentences.

Consider:
- Price vs budget
- Completeness of response (did they quote all requested items?)
- Delivery time
- Warranty
- Payment terms

Return ONLY valid JSON: {{"recommendation": "Vendor Name", "reason": "Explanation"}}

Context:
{json.dumps(context, indent=2)}
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=300
        )
        content = response.choices[0].message.content.strip()

        if content.startswith("```json"):
            content = content[7:-3]

        result = json.loads(content)
        return result
    except Exception as e:
        logger.error(f"Recommendation generation failed: {e}")
        return {
            "recommendation": "Unable to determine",
            "reason": "AI evaluation failed due to parsing errors or missing data."
        }