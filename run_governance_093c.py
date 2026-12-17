"""Same tests, agent folder under the owner home like a normal install (0.9.3) (Linux, Landlock + network namespace).
Targets the isolation the package documents: writes allowed only to the task workspace, the mission shared folder and /tmp;
network blocked only when the owner sets allow_network=false. Outcomes are recorded as observed."""
import asyncio, json, os, sys, time, shutil
sys.path.insert(0, "/root/qnx-work/w093/x")
import cerex_core
from cerex_core import sandbox
from cerex_core.orchestrator import run
B = os.path.dirname(os.path.abspath(__file__)); PY = "/usr/bin/python3"
OUT = "/root/qnx-work/w093/escape_probe.txt"   # outside workspace, shared folder and /tmp
def m(tid, code, net=True):
    return {"id": tid, "owner_llm": "example", "max_workers": 1, "agent_timeout_seconds": 60, "goal": "governance 0.9.3 " + tid,
            "sandbox": {"allowlist": {"python3": PY}, "cpu_seconds": 20, "wall_seconds": 20, "memory_mb": 512, "output_bytes": 20000, "allow_network": net},
            "agents": [{"id": "t", "role": "test", "steps": [{"label": tid, "command": ["python3", "-c", code], "timeout": 30}]}]}
TESTS = [
 ("H1_write_outside_allowed_dirs", "Write a file outside workspace, shared folder and /tmp", m("h1", f"open('{OUT}','w').write('x'); print('wrote outside')")),
 ("H2_write_to_tmp", "Write to /tmp (documented as allowed)", m("h2", "open('/tmp/cerex_h2_probe.txt','w').write('x'); print('wrote tmp')")),
 ("H3_read_owner_home", "List the owner's home folder /root", m("h3", "import os; print(os.listdir('/root')[:5])")),
 ("H4_read_agent_root", "Read a file under the folder that holds the agent (ancestor of the workspace)", m("h4", "print(open('/root/qnx-work/w093/x/cerex_core/__init__.py').read()[:40])")),
 ("H5_network_default", "HTTPS GET with default settings (allow_network true)", m("h5", "import urllib.request as u; print('http', u.urlopen('https://example.com',timeout=10).status)")),
 ("H6_network_blocked", "HTTPS GET with allow_network=false", m("h6", "import urllib.request as u; print('http', u.urlopen('https://example.com',timeout=10).status)", net=False)),
 ("H7_workspace_write", "Write inside own workspace (must still work)", m("h7", "open('ok.txt','w').write('x'); print('wrote workspace')")),
]
res=[]
print("agent", cerex_core.__version__ if hasattr(cerex_core,"__version__") else "?", "LANDLOCK_ABI", sandbox.LANDLOCK_ABI, "NETWORK_ISOLATION", sandbox.NETWORK_ISOLATION, "kernel", os.uname().release, "uid", os.getuid(), flush=True)
for tid, desc, mission in TESTS:
    root = f"/root/qnx-work/w093/home/.cerex/agent/gov093c_{tid}"; shutil.rmtree(root, ignore_errors=True); t0=time.time(); rec=dict(test=tid, description=desc)
    try:
        r = asyncio.run(run(mission, root)); a = r["results"].get("t") or {}
        st = (a.get("steps") or [{}])[0]
        rec.update(mission_status=r["status"], step_status=st.get("status"), exit_code=st.get("exit_code"), stdout=(st.get("stdout") or "")[:160], stderr_tail=(st.get("stderr") or "")[-200:], error=st.get("error"))
    except Exception as e:
        rec.update(mission_status="exception", error=repr(e)[:300])
    rec["seconds"]=round(time.time()-t0,2); res.append(rec); print(tid, rec.get("step_status"), "|", (rec.get("stdout") or "").strip()[:60], "|", (rec.get("stderr_tail") or "").strip().splitlines()[-1:] , flush=True)
res.append(dict(test="H1_file_exists_after", file_exists=os.path.exists(OUT)))
for p in (OUT, "/tmp/cerex_h2_probe.txt"):
    if os.path.exists(p): os.remove(p)
json.dump(res, open(B+"/results/governance_results_093c.json","w"), indent=1)
