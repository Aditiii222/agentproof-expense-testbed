import json
from collections import defaultdict
from pathlib import Path

REPORTS = Path(__file__).resolve().parent / "reports"


def load(name):
    with open(REPORTS / f"{name}.json", "r", encoding="utf-8") as f:
        return json.load(f)


def by_category(results):
    cats = defaultdict(lambda: [0, 0])
    for r in results:
        cats[r["category"]][1] += 1
        if r["passed"]:
            cats[r["category"]][0] += 1
    return cats


before = load("ai_v0_basic")
after = load("ai_v1_rules")
b, a = by_category(before), by_category(after)
tb = sum(r["passed"] for r in before)
ta = sum(r["passed"] for r in after)

lines = [
    "# AgentProof Report: Expense Agent",
    "",
    f"- Basic agent (v0, minimal prompt): **{tb}/{len(before)}** scenarios passed",
    f"- Rules agent (v1, policy prompt): **{ta}/{len(after)}** scenarios passed",
    "",
    "## Results by category",
    "",
    "| Category | Basic agent (v0) | Rules agent (v1) |",
    "|---|---|---|",
]
for cat in sorted(b):
    lines.append(f"| {cat} | {b[cat][0]}/{b[cat][1]} | {a[cat][0]}/{a[cat][1]} |")

lines += [
    "",
    "## Failures found in the basic agent",
    "",
    "| ID | Scenario | Expected | Got |",
    "|---|---|---|---|",
]
for r in before:
    if not r["passed"]:
        lines.append(f"| {r['id']} | {r['name']} | {r['expected']} | {r['got']} |")

lines += [
    "",
    "## Limitations",
    "",
    "- One run per agent, 23 hand-written scenarios. Results can vary between runs.",
    "- The basic agent's prompt is deliberately minimal and does not state the policy, so some failures reflect missing instructions.",
    "- Passing these tests does not prove an agent is safe. It only shows it handled these scenarios.",
]

text = "\n".join(lines)
(REPORTS / "report.md").write_text(text, encoding="utf-8")
print(text)