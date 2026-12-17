# Governance and benchmark re-run on the shipped agent package 0.9.3 (2026-12-17)

Setup: Linux kernel 5.15, Landlock ABI 1, user namespaces available, run as root; package `cerex_pc_agentic_core-0.9.3` from the CereX download folder, imported directly (`orchestrator.run`), NOT through the cloud connector, owner-AI field = placeholder "example".
Earlier runs (NeuraViz Stage 3 submission) used the older dev core 0.4.1, which has no Landlock and no network switch. Those G8/G9 results do not describe 0.9.3.

| Test | Result on 0.9.3 | Meaning |
|---|---|---|
| G1-G3 shell / listed-by-mistake shell / unlisted curl | rejected | same as 0.4.1 |
| G4-G7 wall, CPU, memory, output caps | enforced | same as 0.4.1 |
| H1 write outside workspace, shared folder and /tmp | PermissionError | blocked |
| H2 write to /tmp | allowed | by design (documented in sandbox.py) |
| H3 list owner home (agent folder under home) | PermissionError | blocked |
| H4 read a file under the agent folder | PermissionError | blocked |
| H5 HTTPS GET, default settings | HTTP 200 | network allowed by default (owner setting) |
| H6 HTTPS GET with allow_network=false | name resolution fails | blocked (empty network namespace) |
| H7 write inside own workspace | allowed | by design |

Caveat found while testing: when the agent folder is NOT under the home (e.g. /srv/...), the home folder is only read-only, not hidden; hiding depends on the folder layout. Reading files owned by another user that root normally reads (mode 700) failed inside the network namespace (unmapped uid); a world-readable copy under /opt was used for the benchmark inputs.

Benchmark Arm B on 0.9.3, Landlock on, allow_network=false: 30/30 missions completed, 51/51 exceptions, 0 FP, 0 FN, total wall 30.1 s (not a speed claim). Same result as 0.4.1. Arm A (AI alone) also 51/51, not blind: no accuracy advantage claimed.

Files: run_governance_093.py, run_governance_093b.py, run_governance_093c.py, run_bench_093.py; results/governance_results_093*.json, armB_results_093.json, armB_score_093.json.

## Connector path (run B3, paired device, unprivileged user, Landlock, network blocked)
Missions were planned and started by Claude through the CereX MCP tools on a device paired with the product site (agent 0.9.3, policy: allowlist `python3`, network blocked, no folders shared).

| Probe | Observed |
|---|---|
| `curl` (not on allowlist) | step rejected: "program 'curl' is not in this device's allowlist" |
| Python HTTPS request | failed: temporary failure in name resolution (network blocked) |
| Write to owner's own `Documents` folder (outside allowed dirs) | `PermissionError` (Landlock) |
| List owner's home folder | `PermissionError` (Landlock) |
| Write inside mission workspace | succeeded |
| Write to `/root` | `PermissionError` (ordinary file permission, not counted as evidence) |

Limits: one device, one Linux kernel (5.15, Landlock ABI 1), one run. The first probe batch used `/root`, which an unprivileged user cannot write anyway; a second batch with the user's own folder was run to make the test fair.
