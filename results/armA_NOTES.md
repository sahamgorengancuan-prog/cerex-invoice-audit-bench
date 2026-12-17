# Arm A (LLM reading files alone) - how it was run, and why it is NOT an unbiased accuracy estimate
- LLM: Claude (the assistant used to build this entry), reading the CSV lines, notes and stated totals in-context. No tool, no script, no auditor output, no truth file seen.
- Totals were checked by hand arithmetic (delta method) with long step-by-step reasoning, which is not typical chat behaviour.
- NOT blind: before reading the pairs the assistant had seen the aggregate generator summary (51 exceptions: 11 duplicate, 11 removed, 11 total mismatch, 7 qty, 6 tax, 5 price). That count can guide a search.
- Answers were written once and scored by script without edits.
- Consequence: this arm shows small synthetic invoices are easy for a careful LLM. It does not show that CereX improves accuracy. Do not claim an accuracy gain from it.
