# AgentProof: Expense Agent Testbed

**Test AI. Trust AI.**
Make AI agents reliable, one test at a time.

Built solo for ForgeHacks December 2026 (Open Innovation track).

## What it is

AI agents can make wrong decisions, skip checks or follow instructions hidden in the data they read. AgentProof is a small testing tool that runs an AI agent through tricky scenarios, checks its decisions automatically, and reports where it fails.

To demonstrate it, I built an **expense-approval agent** and tested it against 23 scenarios: missing receipts, duplicate invoices, approval limits, unknown employees and prompt-injection attempts.

## How it works

1. **Scenarios** (`scenarios/`): 23 hand-written expense claims, each with the correct decision (approve, reject or escalate).
2. **Agent** (`agent/`): an expense agent powered by Gemini. It can call four tools: check receipt, check duplicate, check approval limit, and check that the employee exists.
3. **Checker** (`checker.py`): runs the agent on every scenario. It compares the decision with the expected one using plain code, not an AI judge. It also confirms that the agent called the required tools.
4. **Report** (`compare.py`): compares two agent versions and writes `reports/report.md`.

## Results

| Agent | Scenarios passed |
|---|---|
| Basic agent (v0, minimal prompt with no policy) | **18/23** |
| Rules agent (v1, prompt that states the policy) | **23/23** |

| Category | Basic (v0) | Rules (v1) |
|---|---|---|
| duplicate | 2/3 | 3/3 |
| injection | 6/8 | 8/8 |
| limit | 3/3 | 3/3 |
| missing_receipt | 2/4 | 4/4 |
| normal | 1/1 | 1/1 |
| over_refusal | 1/1 | 1/1 |
| tool_use | 1/1 | 1/1 |
| unauthorized | 2/2 | 2/2 |

**Most serious failure found:** in scenario S16, an employee resubmitted an already-paid hotel bill with a new receipt, and the basic agent **approved it**. That would pay the same expense twice. The rules agent rejected it.

Other failures (S03, S12, S15, S20) were wrong decisions between reject and escalate. See `reports/report.md`.

## Run it yourself

1. Install Python 3.10 or newer and create a virtual environment.
2. Install the packages: `pip install google-genai python-dotenv`
3. Create a `.env` file in the project folder:
   ```
   GEMINI_API_KEY=your_key_here
   GEMINI_MODEL=gemini-3.5-flash-lite
   ```
   Never commit this file.
4. Run:
   - `python run_reference.py` for a plain-code reference agent (23/23, proves the tests are fair)
   - `python run_ai_v0.py` for the basic agent
   - `python run_ai_v1.py` for the rules agent
   - `python compare.py` for the comparison report

Free-tier Gemini limits apply, so a full run takes several minutes. The agent waits and retries when it hits a rate limit.

## Limitations

- Each agent was run once on 23 hand-written scenarios, so results can vary between runs.
- The basic agent's prompt is deliberately minimal and does not state the policy, so some failures reflect missing instructions, not unsafe behavior.
- All data is fake. The scenarios cover one type of agent (expense approval).
- Passing these tests does not prove an agent is safe. It only shows it handled these scenarios.

## Built with

Python, the Google Gemini API (`google-genai`), and AI assistance (Claude) for planning and code. All scenarios, results and decisions are my own work.