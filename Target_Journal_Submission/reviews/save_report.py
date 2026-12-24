"""Save a subagent's final report (last assistant text in its JSONL transcript) to a file. Usage: save_report.py transcript.jsonl out.md"""
import json, sys
last = None
for line in open(sys.argv[1]):
    try: ev = json.loads(line)
    except Exception: continue
    msg = ev.get("message") or {}
    if msg.get("role") == "assistant":
        parts = [c.get("text", "") for c in msg.get("content", []) if isinstance(c, dict) and c.get("type") == "text"]
        if any(p.strip() for p in parts): last = "\n".join(parts)
        for c in msg.get("content", []):
            if isinstance(c, dict) and c.get("type") == "tool_use" and "Handback" in c.get("name", ""):
                last = c["input"].get("message", "")
assert last, "no report found"
open(sys.argv[2], "w").write(last.strip() + "\n")
print(sys.argv[2], len(last.split()), "words;", last.count("\n### "), "issues")
