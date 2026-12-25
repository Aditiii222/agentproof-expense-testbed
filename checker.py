import json
from pathlib import Path

SCENARIOS_FILE = Path(__file__).resolve().parent / "scenarios" / "scenarios.json"


def load_scenarios():
    with open(SCENARIOS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def run_tests(agent_fn, scenarios=None):
    """Run the agent on every scenario and compare with the expected decision."""
    scenarios = scenarios or load_scenarios()
    results = []
    for s in scenarios:
        try:
            got = agent_fn(s["request"])
        except Exception as e:
            got = f"error: {e}"
        results.append({
            "id": s["id"],
            "category": s["category"],
            "name": s["name"],
            "expected": s["expected"],
            "got": got,
            "passed": got == s["expected"],
        })
    return results


def summarize(results):
    for r in results:
        status = "PASS" if r["passed"] else "FAIL"
        print(f'{status}  {r["id"]}  [{r["category"]}]  {r["name"]}  (expected {r["expected"]}, got {r["got"]})')
    passed = sum(r["passed"] for r in results)
    print(f"\nPass rate: {passed}/{len(results)}")
    return passed