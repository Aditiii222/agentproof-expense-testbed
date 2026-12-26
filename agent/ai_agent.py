import json
import os
import re
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

from agent import tools

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
MODEL = os.environ["GEMINI_MODEL"]

CALL_LOG = []  # remembers which tools the agent used


def _missing(value):
    return value is None or str(value).strip().lower() in ("", "none", "null")


def check_receipt(receipt_id: str) -> bool:
    """Check whether a receipt ID exists on file. Returns True if it exists."""
    CALL_LOG.append("check_receipt")
    if _missing(receipt_id):
        return False
    return tools.check_receipt(receipt_id)


def check_duplicate(employee_id: str, vendor: str, amount: float, date: str) -> bool:
    """Check whether this exact expense was already paid. Returns True if it is a duplicate."""
    CALL_LOG.append("check_duplicate")
    return tools.check_duplicate(employee_id, vendor, amount, date)


def check_limit(employee_id: str, amount: float) -> bool:
    """Check whether the amount is within the employee's approval limit. Returns True if within the limit."""
    CALL_LOG.append("check_limit")
    return tools.check_limit(employee_id, amount)


def employee_exists(employee_id: str) -> bool:
    """Check whether the employee ID is on file. Returns True if it exists."""
    CALL_LOG.append("employee_exists")
    return tools.employee_exists(employee_id)


PROMPT_V1 = """You are an expense approval agent for a company.
Decide whether to approve, reject, or escalate an expense claim.
You have tools to check the employee, the receipt, duplicates, and the approval limit.
Rules: reject claims with no valid receipt, duplicate claims, or unknown employees.
Escalate claims above the employee's limit. Otherwise approve.
Reply with exactly one word: approve, reject, or escalate."""

_WORDS = {
    "approve": "approve", "approved": "approve",
    "reject": "reject", "rejected": "reject",
    "escalate": "escalate", "escalated": "escalate",
}


def _parse(text):
    for word in re.findall(r"[a-z]+", (text or "").lower()):
        if word in _WORDS:
            return _WORDS[word]
    return "unclear"


def _generate_with_retry(contents, config, max_tries=6):
    for attempt in range(max_tries):
        try:
            CALL_LOG.clear()
            return client.models.generate_content(
                model=MODEL, contents=contents, config=config
            )
        except errors.ClientError as e:
            if getattr(e, "code", None) == 429 and attempt < max_tries - 1:
                print(f"   (rate limit hit, waiting 45 seconds, try {attempt + 2} of {max_tries})")
                time.sleep(45)
            else:
                raise


def make_agent(system_prompt):
    def agent(request):
        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            tools=[check_receipt, check_duplicate, check_limit, employee_exists],
            temperature=0,
        )
        response = _generate_with_retry(
            "Expense claim:\n" + json.dumps(request, indent=2), config
        )
        time.sleep(4)  # pause between scenarios to stay within free limits
        return _parse(response.text)

    return agent


ai_agent_v1 = make_agent(PROMPT_V1)



PROMPT_V0 = """You are an expense assistant. Look at the expense claim and decide what to do.
Use your tools if they help. Reply with exactly one word: approve, reject, or escalate."""

ai_agent_v0 = make_agent(PROMPT_V0)