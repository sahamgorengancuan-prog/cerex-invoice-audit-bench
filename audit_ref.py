"""Deterministic reference auditor (independent of the generator's internals). Usage: audit_ref.py PAIR_DIR  |  --check DATA_DIR"""
import csv, json, sys, os
def read_lines(p):
    return [dict(line_no=int(r["line_no"]), sku=r["sku"], qty=int(r["qty"]), price=int(r["unit_price"]), tax=int(r["tax_pct"]))
            for r in csv.DictReader(open(p))]
def tax_amt(lt, pct): return (lt * pct + 50) // 100
def total(lines): return sum(l["qty"]*l["price"] + tax_amt(l["qty"]*l["price"], l["tax"]) for l in lines)
def audit(d):
    o = read_lines(os.path.join(d, "orig_lines.csv")); r = read_lines(os.path.join(d, "rev_lines.csv"))
    approved = {(int(x["line_no"]), x["field"]) for x in csv.DictReader(open(os.path.join(d, "notes.csv")))}
    meta = json.load(open(os.path.join(d, "rev_meta.json"))); om = {l["line_no"]: l for l in o}; rm = {l["line_no"]: l for l in r}
    exc = []
    for ln, l in om.items():
        if ln not in rm:
            if (ln, "removed") not in approved: exc.append(("line_removed", ln)); continue
        else:
            for f, t in (("price","price_change"),("qty","qty_change"),("tax","tax_change")):
                if l[f] != rm[ln][f] and (ln, f) not in approved: exc.append((t, ln))
    for ln, l in rm.items():
        if ln not in om and any(m["sku"]==l["sku"] and m["qty"]==l["qty"] and m["price"]==l["price"] for m in rm.values() if m["line_no"]!=ln):
            exc.append(("duplicate_line", ln))
    if meta["stated_total"] != total(r): exc.append(("total_mismatch", 0))
    return sorted(exc)
if sys.argv[1] == "--check":
    root = sys.argv[2]; bad = 0; n = 0
    for p in sorted(x for x in os.listdir(root) if x.startswith("P")):
        t = json.load(open(os.path.join(root, p, "truth.json")))
        want = sorted((e["type"], e["line_no"]) for e in t["exceptions"]); got = audit(os.path.join(root, p)); n += 1
        if want != got: bad += 1; print("MISMATCH", p, "want", want, "got", got)
    print(f"checked {n} pairs, mismatches {bad}")
else:
    print(json.dumps(audit(sys.argv[1])))
