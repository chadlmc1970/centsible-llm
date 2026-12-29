"""Benchmark: each question runs through CentsibleLLM's routing and through stock Claude Code on the same model."""
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import centsible_llm as lc

for key in [k for k in os.environ if k.startswith("ANTHROPIC_") or k.startswith("CENTSIBLE_")]:
    del os.environ[key]
lc.CONTEXT = ""
os.makedirs(lc.HERE, exist_ok=True)


def call(args, prompt, cwd):
    start = time.time()
    done = subprocess.run([lc.CLAUDE, "-p", "--output-format", "json", "--no-session-persistence"] + args,
                          input=prompt, capture_output=True, text=True, timeout=300, cwd=cwd)
    d = json.loads(done.stdout)
    u = d["usage"]
    return {"answer": d.get("result", "").strip(), "error": bool(d.get("is_error")), "seconds": time.time() - start,
            "cost": d.get("total_cost_usd", 0),
            "tokens": u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)}


def one(q):
    model = lc.pick(q)
    full = call(["--model", model, "--setting-sources", "", "--strict-mcp-config", "--permission-mode", "default"], q, ROOT)
    row = {"question": q, "model": model, "full": full, "path": "straight to full", "first": None}
    if not lc.real_work(q):
        first = call(["--model", model, "--system-prompt", lc.SYSTEM] + lc.LEAN, f"Question: {q}", lc.HERE)
        row["first"] = first
        row["path"] = "passed to full" if lc.PASS in first["answer"] else "lean"
    return row


def routed(row, key):
    if row["path"] == "lean":
        return row["first"][key]
    return row["full"][key] + (row["first"][key] if row["first"] else 0)


with open(os.path.join(ROOT, "bench", "questions.txt")) as f:
    questions = [line.strip() for line in f if line.strip()][:int(sys.argv[1]) if len(sys.argv) > 1 else None]
with ThreadPoolExecutor(4) as pool:
    rows = list(pool.map(one, questions))
with open(os.path.join(ROOT, "bench", "results.json"), "w") as f:
    json.dump(rows, f, indent=1)

n = len(rows)
print("questions", n, {p: sum(r["path"] == p for r in rows) for p in ("lean", "passed to full", "straight to full")})
print("errors", sum(r["full"]["error"] or bool(r["first"] and r["first"]["error"]) for r in rows))
for key in ("tokens", "cost", "seconds"):
    a, b = sum(routed(r, key) for r in rows), sum(r["full"][key] for r in rows)
    print(f"{key}: routed {a:,.3f} full {b:,.3f} saved {1 - a / b:.0%}")
