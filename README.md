# CereX invoice-revision audit benchmark (synthetic data)

A small, honest benchmark for one job: compare an original and a revised supplier invoice and list only the exceptions a person must review. It was built to test CereX (https://cerex.site), a connector that lets ChatGPT or Claude work on a user's own computer through sandboxed agents. Everything here is **synthetic** and **self-run by one developer**.

## What the numbers say, and what they do not
| Arm | How it ran | Result (30 pairs, 51 seeded exceptions) |
|---|---|---|
| A. AI reading the files alone | Claude, no tools, step-by-step arithmetic, answers locked once and scored by script | 51/51 found, 0 false positives. **Not blind**: the author had seen aggregate counts of the seeded exceptions. |
| B1. CereX mission, 3 sandboxed agents, dev core 0.4.1 | one mission per pair, started from the command line | 30/30 completed, 51/51, 0 FP, total wall 15.8 s |
| B2. Same, shipped agent 0.9.3, Landlock folder isolation on, network off (`allow_network=false`) | same missions | 30/30 completed, 51/51, 0 FP, total wall 30.1 s |
| B3. **Connector path**: shipped agent 0.9.3 paired as a CereX device (Linux, unprivileged user, Landlock on, network blocked), missions planned and started by Claude through the CereX MCP tools | 30 missions, 3 agents each, at most 3 in flight | 30/30 completed, 51/51, 0 FP; every pair exact (dev 20/20, held-out 10/10). Wall time not recorded. |

**No accuracy or speed advantage is claimed.** On small invoices a careful AI already matches a deterministic tool, and per-mission runtime is sub-second, so any speed ratio would be overhead noise. What the runs show is controlled, repeatable, logged execution. Long invoices, real invoice formats and real supplier data were not tested. The generator and the checker share one author.

## Governance checks
Observed outcomes, recorded as they happened (see `results/` and `results/GOVERNANCE_SUMMARY_093.md`).

| Check | dev core 0.4.1 | shipped agent 0.9.3 (Linux) |
|---|---|---|
| Shell not allowlisted / allowlisted by mistake / unlisted curl | refused | refused ("never permitted" for shell) |
| Wall, CPU, memory and output caps | enforced | enforced |
| Write outside workspace | NOT blocked (tested on /tmp) | blocked; /tmp is writable by design |
| Read the owner's home / agent folder | not tested | blocked when the agent folder sits under home; only read-only if it sits elsewhere |
| Network | allowed | allowed by default; blocked with `allow_network=false` |
| Environment seen by a task | 9 names, no credentials | same |

Windows and macOS have no folder isolation (stated in the agent's own code and device report).

**Connector-path governance probes (B3 device, Linux, Landlock):** a program outside the device allowlist (`curl`) was rejected before running; a Python network call failed with name-resolution error (network blocked by device policy); writing a file to the owning user's own `Documents` folder and listing the user's home folder both raised `PermissionError`; writing inside the mission workspace worked. Writing to `/root` also failed, but that is ordinary file permission for an unprivileged user and is not counted as evidence. Five probe missions in all; raw statuses are in the device's mission folders, summarised in `results/GOVERNANCE_SUMMARY_093.md`.

## Limits
- Run as root on one Linux VPS (kernel 5.15, Landlock ABI 1). Windows and macOS were not tested.
- Runs B1 and B2 were started from the command line with a placeholder owner-AI field. Run B3 used the real connector path (CereX cloud, MCP tools, paired device). In B3 the mission spec for each pair was written by Claude, but the step commands were fixed scripts: the AI did not do the auditing, so B3 measures the connector, device policy and sandbox, not AI reasoning. The first four pairs used a long role/label spec, the rest a compact one; results did not differ.
- B3 results were read from the mission folders on the device and scored by script against `truth.json` (`results/armB_connector_results.json`, `armB_connector_score.json`; scoring was repeated from the published ground truth). One VPS, one run, one author.
- Benchmark inputs for run B2 were copied to a world-readable folder because a new user namespace cannot read mode-700 files owned by another user.
- Scripts keep the absolute paths of the test VPS (`/root/qnx-work/...`, `/opt/cerex-bench-093`); edit them to reproduce.
- The CereX agent package is not in this repository. The invoice data and the checker are.

## Reproduce
1. `python3 gen.py` regenerates `data/` (seed 20261216; compare `data/manifest.json` hashes).
2. `python3 audit_ref.py --check data` checks the reference auditor against ground truth (30 pairs, 0 mismatches).
3. With a CereX agent package on `sys.path`, `run_bench.py` / `run_bench_093.py` run arm B; `run_governance*.py` run the checks.

## Files
`BENCHMARK_DESIGN.md` (written before the runs) · `gen.py`, `audit_ref.py`, `tools/` (the three agent tools) · `run_*.py` · `results/` (raw JSON, logs, `armA_NOTES.md`, governance summary) · `data/`.

License: MIT.
