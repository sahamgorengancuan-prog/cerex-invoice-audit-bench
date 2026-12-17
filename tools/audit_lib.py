import csv, json, os
def read_lines(p):
    return [dict(line_no=int(r["line_no"]), sku=r["sku"], qty=int(r["qty"]), price=int(r["unit_price"]), tax=int(r["tax_pct"]))
            for r in csv.DictReader(open(p))]
def tax_amt(lt, pct): return (lt * pct + 50) // 100
def total(lines): return sum(l["qty"]*l["price"] + tax_amt(l["qty"]*l["price"], l["tax"]) for l in lines)
def line_exceptions(d):
    o = read_lines(os.path.join(d, "orig_lines.csv")); r = read_lines(os.path.join(d, "rev_lines.csv"))
    approved = {(int(x["line_no"]), x["field"]) for x in csv.DictReader(open(os.path.join(d, "notes.csv")))}
    om = {l["line_no"]: l for l in o}; rm = {l["line_no"]: l for l in r}; exc = []
    for ln, l in om.items():
        if ln not in rm:
            if (ln, "removed") not in approved: exc.append(("line_removed", ln))
        else:
            for f, t in (("price","price_change"),("qty","qty_change"),("tax","tax_change")):
                if l[f] != rm[ln][f] and (ln, f) not in approved: exc.append((t, ln))
    for ln, l in rm.items():
        if ln not in om and any(m["sku"]==l["sku"] and m["qty"]==l["qty"] and m["price"]==l["price"] for m in rm.values() if m["line_no"]!=ln):
            exc.append(("duplicate_line", ln))
    return sorted(exc)
def total_exceptions(d):
    r = read_lines(os.path.join(d, "rev_lines.csv")); meta = json.load(open(os.path.join(d, "rev_meta.json")))
    return [("total_mismatch", 0)] if meta["stated_total"] != total(r) else []
