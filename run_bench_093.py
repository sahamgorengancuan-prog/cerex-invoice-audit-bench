"""Arm B on shipped agent 0.9.3 (Landlock on, network off): one CereX mission (3 sandboxed agents) per invoice pair, then score against ground truth."""
import asyncio, json, os, shutil, sys, time
sys.path.insert(0, "/root/qnx-work/w093/x")
from cerex_core.orchestrator import run
B = os.path.dirname(os.path.abspath(__file__)); T = "/opt/cerex-bench-093/tools"
def mission(pair, root):
    sh = root + "/shared"; d = f"/opt/cerex-bench-093/data/{pair}"
    def ag(i, role, cmd, deps=None):
        a = {"id": i, "role": role, "steps": [{"label": i, "command": ["python3"] + cmd, "timeout": 30}]}
        if deps: a["depends_on"] = deps
        return a
    return {"id": f"inv_{pair}", "owner_llm": "example", "max_workers": 2, "agent_timeout_seconds": 60,
            "goal": "Audit one supplier invoice revision and list only unresolved exceptions for a person.",
            "sandbox": {"allowlist": {"python3": "/usr/bin/python3"}, "cpu_seconds": 30, "wall_seconds": 30, "memory_mb": 512, "output_bytes": 20000, "allow_network": False},
            "agents": [ag("diff", "Compare original and revised invoice lines.", [T+"/step_diff.py", d, sh+"/diff.json"]),
                       ag("totals", "Recompute the revised invoice total.", [T+"/step_totals.py", d, sh+"/totals.json"]),
                       ag("merge", "Merge findings for human review.", [T+"/step_merge.py", sh+"/diff.json", sh+"/totals.json", sh+"/merged.json"], ["diff", "totals"])]}
man = {p["pair"]: p["split"] for p in json.load(open(B + "/data/manifest.json"))["pairs"]}
out = []; t_all = time.time()
for pair in sorted(man):
    root = f"/root/qnx-work/w093/home/.cerex/agent/inv_{pair}"; shutil.rmtree(root, ignore_errors=True)
    t0 = time.time()
    try: res = asyncio.run(run(mission(pair, root), root)); status = res["status"]; err = None
    except Exception as e: res = None; status = "error"; err = repr(e)[:300]
    wall = round(time.time() - t0, 2)
    got = None
    try: got = sorted(map(tuple, json.load(open(root + "/shared/merged.json"))))
    except Exception: pass
    truth = sorted((e["type"], e["line_no"]) for e in json.load(open(f"{B}/data/{pair}/truth.json"))["exceptions"])
    out.append(dict(pair=pair, split=man[pair], status=status, error=err, wall_s=wall, got=got, truth=truth, exact=(got == truth)))
    print(pair, status, wall, "exact" if got == truth else "DIFF", flush=True)
json.dump(out, open(B + "/results/armB_results_093.json", "w"), indent=1)
def score(rows):
    tp = fp = fn = 0
    for r in rows:
        g = set(map(tuple, r["got"] or [])); t = set(map(tuple, r["truth"])); tp += len(g & t); fp += len(g - t); fn += len(t - g)
    return dict(pairs=len(rows), tp=tp, fp=fp, fn=fn, completed=sum(r["status"] == "completed" for r in rows), exact_pairs=sum(r["exact"] for r in rows))
s = {k: score([r for r in out if k == "all" or r["split"] == k]) for k in ("dev", "held_out", "all")}
s["total_wall_s"] = round(time.time() - t_all, 1); json.dump(s, open(B + "/results/armB_score_093.json", "w"), indent=1); print(json.dumps(s))
