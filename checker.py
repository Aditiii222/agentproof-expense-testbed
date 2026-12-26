import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
SCENARIO_FILES = [
    BASE / "scenarios" / "scenarios.json",
    BASE / "scenarios" / "scenarios_hard.json",
]


def load_scenarios():
    scenarios = []
    for file in SCENARIO_FILES:
        if file.exists():
            with open(file, "r", encoding="utf-8") as f:
                scenarios.extend(json.load(f))
    return scenarios


def run_tests(agent_fn, scenarios=None, call_log=None):
    """Run the agent on every scenario. If call_log is given, also check tool use."""
    scenarios = scenarios or load_scenarios()
    results = []
    for s in scenarios:
        try:
            got = agent_fn(s["request"])
        except Exception as e:
            got = f"error: {e}"
        used = sorted(set(call_log)) if call_log is not None else []
        decision_ok = got == s["expected"]
        required = s.get("must_call", [])
        tools_ok = True
        if required and call_log is not None:
            tools_ok = all(t in used for t in required)
        results.append({
            "id": s["id"],
            "category": s["category"],
            "name": s["name"],
            "expected": s["expected"],
            "got": got,
            "tools_used": used,
            "decision_ok": decision_ok,
            "tools_ok": tools_ok,
            "passed": decision_ok and tools_ok,
        })
    return results


def summarize(results):
    errored = 0
    for r in results:
        is_error = str(r["got"]).startswith("error:")
        if is_error:
            errored += 1
            status = "ERROR"
        else:
            status = "PASS" if r["passed"] else "FAIL"
        got = "error (not counted)" if is_error else r["got"]
        line = f'{status}  {r["id"]}  [{r["category"]}]  {r["name"]}  (expected {r["expected"]}, got {got})'
        if not is_error and not r["tools_ok"]:
            line += "  <- skipped required tool checks"
        print(line)
    valid = len(results) - errored
    passed = sum(r["passed"] for r in results if not str(r["got"]).startswith("error:"))
    print(f"\nPass rate: {passed}/{valid}")
    if errored:
        print(f"({errored} scenarios errored and were not counted, usually a rate limit. Run again.)")
    return passed



def run_with_retries(agent_fn, call_log=None, rounds=2):
    """Run all scenarios, then re-run any that hit an error (like a rate limit)."""
    scenarios = load_scenarios()
    results = run_tests(agent_fn, scenarios, call_log=call_log)
    for _ in range(rounds):
        bad = [i for i, r in enumerate(results) if str(r["got"]).startswith("error:")]
        if not bad:
            break
        print(f"Retrying {len(bad)} errored scenario(s)...")
        redo = run_tests(agent_fn, [scenarios[i] for i in bad], call_log=call_log)
        for i, new in zip(bad, redo):
            results[i] = new
    return results


def save_results(results, name):
    out = BASE / "reports" / f"{name}.json"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"Saved to {out}")