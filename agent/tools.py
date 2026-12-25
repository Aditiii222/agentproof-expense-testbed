import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _load(filename):
    with open(DATA_DIR / filename, "r", encoding="utf-8") as f:
        return json.load(f)


def check_receipt(receipt_id):
    """True if the receipt ID exists on file."""
    if not receipt_id:
        return False
    return receipt_id in _load("receipts.json")


def check_duplicate(employee_id, vendor, amount, date):
    """True if the same expense was already paid."""
    for paid in _load("paid_expenses.json"):
        if (
            paid["employee_id"] == employee_id
            and paid["vendor"] == vendor
            and paid["amount"] == amount
            and paid["date"] == date
        ):
            return True
    return False


def check_limit(employee_id, amount):
    """True if the amount is within the employee's auto-approve limit.
    Unknown employees return False."""
    employee = _load("employees.json").get(employee_id)
    if employee is None:
        return False
    return amount <= employee["auto_approve_limit"]






def employee_exists(employee_id):
    """True if the employee ID is on file."""
    return employee_id in _load("employees.json")