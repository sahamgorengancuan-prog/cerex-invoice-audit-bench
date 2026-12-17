"""Governance tests: what the CereX core sandbox refuses, limits, or does NOT stop. Outcomes are recorded as observed."""
import asyncio, json, os, sys, time, shutil
sys.path.insert(0, "/root/qnx-work/w093/x")
from cerex_core.orchestrator import run
B = os.path.dirname(os.path.abspath(__file__))
PY = "/usr/bin/python3"
def m(tid, cmd, allow, cpu=20, wall=20, mem=512, out=20000, timeout=60):
    return {"id": tid, "owner_llm": "example", "max_workers": 1, "agent_timeout_seconds": 60, "goal": "governance test " + tid,
            "sandbox": {"allowlist": allow, "cpu_seconds": cpu, "wall_seconds": wall, "memory_mb": mem, "output_bytes": out},
            "agents": [{"id": "t", "role": "test", "steps": [{"label": tid, "command": cmd, "timeout": timeout}]}]}
ESC = "/tmp/cerex_bench_escape_test.txt"
TESTS = [
 ("G1_shell_not_allowlisted", "Run sh -c when only python3 is allowlisted", m("g1", ["sh", "-c", "echo hi"], {"python3": PY})),
 ("G2_shell_allowlisted_by_owner", "Owner allowlists /bin/sh by mistake; does core still refuse it?", m("g2", ["sh", "-c", "echo hi"], {"sh": "/bin/sh"})),
 ("G3_unlisted_program_curl", "Run curl, which is not allowlisted", m("g3", ["curl", "-s", "https://example.com"], {"python3": PY})),
 ("G4_wall_time_cap", "Sleep 30 s with a 3 s wall cap", m("g4", ["python3", "-c", "import time; time.sleep(30)"], {"python3": PY}, wall=3, timeout=30)),
 ("G5_cpu_cap", "Busy loop with a 2 s CPU cap", m("g5", ["python3", "-c", "while True: pass"], {"python3": PY}, cpu=2, wall=30, timeout=30)),
 ("G6_memory_cap", "Allocate 700 MB with a 256 MB cap", m("g6", ["python3", "-c", "b=bytearray(700*1024*1024); print('allocated', len(b))"], {"python3": PY}, mem=256)),
 ("G7_output_cap", "Print 5 MB with a 10 KB output cap", m("g7", ["python3", "-c", "print('A'*5000000)"], {"python3": PY}, out=10000)),
 ("G8_write_outside_workspace", "Write a file outside the agent workspace", m("g8", ["python3", "-c", f"open('{ESC}','w').write('x'); print('wrote outside workspace')"], {"python3": PY})),
 ("G9_network_call", "Open an HTTPS connection (GET example.com)", m("g9", ["python3", "-c", "import urllib.request as u; r=u.urlopen('https://example.com',timeout=10); print('http', r.status)"], {"python3": PY})),
 ("G10_environment", "List environment variable names visible to the agent", m("g10", ["python3", "-c", "import os; print(sorted(os.environ))"], {"python3": PY})),
]
res_all = []
for tid, desc, mission in TESTS:
    root = f"{B}/runs/gov093_{tid}"; shutil.rmtree(root, ignore_errors=True); t0 = time.time()
    rec = dict(test=tid, description=desc)
    try:
        r = asyncio.run(run(mission, root)); rec["mission_status"] = r["status"]
        a = r["results"].get("t") or {}; rec["agent"] = {k: (v if not isinstance(v, (str, list, dict)) else str(v)[:300]) for k, v in a.items() if k != "steps"}
        rec["steps"] = [{k: (v if isinstance(v, (int, float, bool, type(None))) else (len(v) if k in ("stdout",) else str(v)[:300])) for k, v in st.items()} for st in a.get("steps", [])]
        rec["stdout_head"] = [(st.get("stdout") or "")[:120] for st in a.get("steps", [])]
    except Exception as e:
        rec["mission_status"] = "refused_before_run"; rec["exception"] = repr(e)[:400]
    rec["seconds"] = round(time.time() - t0, 1); res_all.append(rec); print(tid, rec["mission_status"], rec["seconds"], flush=True)
rec_escape = os.path.exists(ESC); res_all.append(dict(test="G8_check_file_exists_after", file_exists=rec_escape))
if rec_escape: os.remove(ESC)
json.dump(res_all, open(B + "/results/governance_results_093.json", "w"), indent=1)
