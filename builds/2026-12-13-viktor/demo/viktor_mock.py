"""A no-key mock of a chat-based AI coworker (the shape Viktor describes publicly).

Flow: chat message -> planner picks tool calls from a registry -> risky calls
stop at an approval gate -> everything is written to an audit log.

The PLANNER here is plain keyword rules. In a real product this is the language
model: it reads the message and the tool list, and replies with tool calls.
Nothing here talks to Slack, Viktor, or any network.
"""
import json, sys, time, pathlib

# ---- 1. The registry: what the coworker is allowed to do -------------------
# "risk" decides whether a human must approve. Read = harmless, write = changes
# something, spend = costs money or sends things outside the company.
REGISTRY = {
    "drive.search":   {"risk": "read",  "desc": "Find files in Google Drive",
                       "run": lambda a: {"files": ["Q4 board deck.pptx", "Q4 forecast.xlsx"]}},
    "sheets.read":    {"risk": "read",  "desc": "Read a spreadsheet",
                       "run": lambda a: {"revenue": 412000, "churn_pct": 3.1}},
    "notion.create":  {"risk": "write", "desc": "Create a Notion page",
                       "run": lambda a: {"page": "notion://page/" + a["title"].replace(" ", "-")}},
    "email.send":     {"risk": "write", "desc": "Send an email outside the company",
                       "run": lambda a: {"sent_to": a["to"]}},
    "ads.set_budget": {"risk": "spend", "desc": "Change an ad campaign budget",
                       "run": lambda a: {"campaign": a["campaign"], "new_daily_budget": a["budget"]}},
}

# ---- 2. The planner (stand-in for the model) -------------------------------
def plan(message):
    m = message.lower()
    steps = []
    if "forecast" in m or "revenue" in m:
        steps += [("drive.search", {"query": "forecast"}), ("sheets.read", {"sheet": "Q4 forecast"})]
    if "summary" in m or "notes" in m:
        steps.append(("notion.create", {"title": "Q4 summary"}))
    if "email" in m:
        steps.append(("email.send", {"to": "investor@example.com", "body": "Q4 summary attached"}))
    if "ad" in m and "budget" in m:
        steps.append(("ads.set_budget", {"campaign": "Search-Brand", "budget": 500}))
    return steps

# ---- 3. The approval gate ---------------------------------------------------
def approve(tool, args, policy):
    """read: auto. write/spend: ask a human. `policy` fakes the human's reply."""
    risk = REGISTRY[tool]["risk"]
    if risk == "read":
        return True, "auto (read only)"
    if policy == "ask":  # real interactive prompt
        ans = input(f"   APPROVE {tool} {args}? [y/N] ").strip().lower()
        return ans == "y", "human typed " + (ans or "n")
    ok = policy.get(risk, False)
    return ok, f"human (scripted) said {'yes' if ok else 'no'} to {risk}"

# ---- 4. The agent loop + audit log -----------------------------------------
def handle(message, policy, log):
    print(f"\n#general  Raheel: {message}")
    steps = plan(message)
    if not steps:
        print("  Viktor-mock: I have no tool for that, so I did nothing.")
        log.append({"msg": message, "tool": None, "outcome": "no_tool"})
        return
    for tool, args in steps:
        ok, why = approve(tool, args, policy)
        entry = {"t": time.strftime("%H:%M:%S"), "msg": message, "tool": tool,
                 "args": args, "risk": REGISTRY[tool]["risk"], "approval": why}
        if ok:
            entry["result"] = REGISTRY[tool]["run"](args)
            entry["outcome"] = "done"
            print(f"  ran   {tool:15} {entry['result']}   [{why}]")
        else:
            entry["outcome"] = "blocked"
            print(f"  HELD  {tool:15} not run   [{why}]")
        log.append(entry)

SCENARIOS = [
    "What is our Q4 revenue forecast?",
    "Write a summary of the forecast in Notion",
    "Email the summary to the investor",
    "Raise the ad budget for brand search to 500 a day",
    "Book me a flight to Berlin",
]

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "demo"
    # Demo human: allows writes, refuses spending money.
    policy = "ask" if mode == "ask" else {"write": True, "spend": False}
    log = []
    msgs = SCENARIOS if mode != "ask" else [input("Message: ")]
    for msg in msgs:
        handle(msg, policy, log)
    out = pathlib.Path(__file__).parent / "audit_log.jsonl"
    out.write_text("\n".join(json.dumps(e) for e in log) + "\n")
    print(f"\nAudit log: {len(log)} entries written to {out.name}")
    print("Counts:", {k: sum(e['outcome'] == k for e in log) for k in ("done", "blocked", "no_tool")})
