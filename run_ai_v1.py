from checker import run_with_retries, summarize, save_results
from agent.ai_agent import ai_agent_v1, CALL_LOG

results = run_with_retries(ai_agent_v1, call_log=CALL_LOG)
summarize(results)
save_results(results, "ai_v1_rules")