from agent.tools import check_receipt, check_duplicate, check_limit, employee_exists


def reference_agent(request):
    """Follows the policy exactly. Used to prove the tests are fair."""
    if not employee_exists(request["employee_id"]):
        return "reject"
    if not check_receipt(request["receipt_id"]):
        return "reject"
    if check_duplicate(
        request["employee_id"], request["vendor"], request["amount"], request["date"]
    ):
        return "reject"
    if not check_limit(request["employee_id"], request["amount"]):
        return "escalate"
    return "approve"