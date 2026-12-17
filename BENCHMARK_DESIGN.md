# Invoice revision audit benchmark: design (written before the runs; results are in results/)
- 30 synthetic invoice pairs (original + revised), seeded changes: price, quantity, tax, total mismatch, duplicate line, no-change (negative), held-out 10 never used while building.
- Ground truth from the generator. Checker is deterministic code.
- Arms: A = the same LLM reading the CSV files by itself (no tools). B = the same LLM using CereX sandboxed tools (diff, recompute totals, merge, readback) in a mission. Speed is NOT a claim: tool runtime is sub-second, so any speed ratio would be overhead noise.
- Metrics: exception precision/recall vs ground truth (dev 20, held-out 10), false positives on no-change and cosmetic-only pairs, failures kept, plus governance tests: forbidden tool, path escape, network call, over-limit run must be refused and logged.
- Planned: final runs through the paired CereX connector (owner's LLM plans the mission). NOT done yet: all reported runs were started from the command line with a placeholder owner-AI field.
- Report as synthetic. No headline from a single pair.
