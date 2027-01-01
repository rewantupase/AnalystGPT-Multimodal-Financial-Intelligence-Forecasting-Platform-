"""An agent loop you can defend in an interview: budgets, validation, errors as data."""
import json
from plot import record
# region agent
class ToolError(Exception): pass

def run_agent(call_model, tools, question, max_steps=8, max_tokens=20_000):
    """call_model(messages, tool_specs) -> {"text", "tool_calls": [{id,name,args}], "tokens"}"""
    messages, used, seen = [{"role": "user", "content": question}], 0, {}
    specs = [{"name": n, "description": t["doc"], "params": t["params"]} for n, t in tools.items()]
    for step in range(max_steps):
        reply = call_model(messages, specs)
        used += reply["tokens"]
        messages.append({"role": "assistant", "content": reply["text"], "tool_calls": reply["tool_calls"]})
        if not reply["tool_calls"]:
            return {"answer": reply["text"], "steps": step + 1, "tokens": used, "stop": "done", "trace": messages}
        if used > max_tokens: break
        for call in reply["tool_calls"]:
            key = (call["name"], json.dumps(call["args"], sort_keys=True))
            seen[key] = seen.get(key, 0) + 1
            try:
                if seen[key] > 2: raise ToolError("Same call repeated. Try something different.")
                tool = tools.get(call["name"])
                if not tool: raise ToolError(f"No such tool. Available: {list(tools)}")
                missing = set(tool["params"]) - set(call["args"])
                if missing: raise ToolError(f"Missing arguments: {sorted(missing)}")
                result = tool["fn"](**call["args"])
            except Exception as e:                     # errors go BACK to the model, as data
                result = {"error": f"{type(e).__name__}: {e}"}
            messages.append({"role": "tool", "id": call["id"], "content": json.dumps(result)[:4000]})
    return {"answer": None, "steps": step + 1, "tokens": used, "stop": "budget", "trace": messages}
# endregion
# region agenttest
FACTS = {("ACME", 2024): 120.0, ("ACME", 2025): 150.0}         # made-up company

def get_revenue(ticker, year):
    if (ticker, year) not in FACTS: raise ToolError(f"No data for {ticker} {year}")
    return {"revenue_musd": FACTS[(ticker, year)]}

TOOLS = {"get_revenue": {"fn": get_revenue, "doc": "Revenue in USD millions.", "params": ["ticker", "year"]},
         "growth": {"fn": lambda old, new: {"pct": round(100 * (new / old - 1), 1)}, "doc": "Percent growth.", "params": ["old", "new"]}}

def scripted(*replies):
    """A fake model: lets you test the LOOP without paying for, or trusting, an LLM."""
    it = iter(replies)
    return lambda messages, specs: next(it)

call = lambda i, name, **args: {"id": i, "name": name, "args": args}
turn = lambda text="", *calls: {"text": text, "tool_calls": list(calls), "tokens": 100}

def test_recovers_from_bad_tool_call():
    model = scripted(turn("", call("1", "get_revenue", ticker="ACME")),            # forgot year
                     turn("", call("2", "get_revenue", ticker="ACME", year=2024),
                              call("3", "get_revenue", ticker="ACME", year=2025)), # parallel
                     turn("", call("4", "growth", old=120.0, new=150.0)),
                     turn("ACME revenue grew 25.0%."))
    out = run_agent(model, TOOLS, "How fast did ACME grow in 2025?")
    assert out["stop"] == "done" and "25.0" in out["answer"]
    assert "Missing arguments" in out["trace"][2]["content"]

def test_loop_is_bounded():
    stuck = lambda m, s: turn("", call("x", "get_revenue", ticker="NOPE", year=1))
    assert run_agent(stuck, TOOLS, "?")["stop"] == "budget"
# endregion
if __name__ == "__main__": test_recovers_from_bad_tool_call(); test_loop_is_bounded(); record("agent", ok=True, compound={str(n): [round(p ** n, 3) for p in (.99, .95, .9)] for n in (1, 5, 10, 20)})
