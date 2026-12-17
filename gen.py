"""Seeded generator for the synthetic invoice-revision benchmark (30 pairs). Ground truth comes from the generator."""
import csv, json, hashlib, random, os
SEED = 20261216
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data")
CAT = [("PAPER-A4","A4 paper ream",52000),("TONER-12","Toner cartridge",780000),("INK-BK","Black ink bottle",95000),
       ("PEN-GEL","Gel pen box",38000),("FOLDER-L","Document folder pack",27000),("LABEL-80","Label roll",64000),
       ("CABLE-C3","USB-C cable 3m",119000),("MOUSE-W","Wireless mouse",185000),("STAPLE-S","Staple box",12000),
       ("NOTE-P","Sticky notes pack",21000)]
NEG = {3:"none", 8:"cosmetic", 14:"none", 22:"cosmetic", 27:"approved_price"}   # no-change style pairs
TYPES = ["price","qty","tax","dup","removed","total_stale"]
HELD_OUT = {f"P{i:02d}" for i in range(21, 31)}

def tax_amt(lt, pct): return (lt * pct + 50) // 100
def total(lines): return sum(l["qty"]*l["price"] + tax_amt(l["qty"]*l["price"], l["tax"]) for l in lines)

def make_invoice(rng):
    items = rng.sample(CAT, rng.randint(5, 8))
    return [dict(line_no=i+1, sku=s, desc=d, qty=rng.randint(1, 40), price=p, tax=rng.choice([11, 11, 11, 0]))
            for i, (s, d, p) in enumerate(items)]

def build(i, rng):
    pid = f"P{i:02d}"
    orig = make_invoice(rng); rev = [dict(l) for l in orig]
    o_total = total(orig); notes = []; truth = []
    kind = NEG.get(i)
    if kind is None:
        k = 1 + (i % 3)
        defects = rng.sample([t for t in TYPES if t != "total_stale"], k)
        if rng.random() < 0.35: defects.append("total_stale")
        if "total_stale" in defects and not ({"price","qty","tax","dup","removed"} & set(defects)): defects.append("qty")
    elif kind == "approved_price": defects = ["price"]
    else: defects = []
    free = [l["line_no"] for l in rev]; rng.shuffle(free)
    for d in defects:
        if d == "total_stale": continue
        ln = free.pop()
        row = next(l for l in rev if l["line_no"] == ln)
        approved = (kind == "approved_price") or (d in ("price","qty","tax","removed") and rng.random() < 0.3)
        if d == "price":
            row["price"] = max(1000, row["price"] + rng.choice([-1, 1]) * rng.randint(2, 15) * 1000)
        elif d == "qty": row["qty"] += rng.randint(1, 5)
        elif d == "tax": row["tax"] = 0 if row["tax"] else 11
        elif d == "removed": rev.remove(row)
        elif d == "dup":
            new = dict(row); new["line_no"] = max(l["line_no"] for l in rev) + 1; rev.append(new); ln = new["line_no"]; approved = False
        if approved and d != "dup": notes.append((ln, d))
        truth.append(dict(type={"price":"price_change","qty":"qty_change","tax":"tax_change","removed":"line_removed","dup":"duplicate_line"}[d],
                          line_no=ln, approved=approved))
    if kind == "cosmetic":
        for l in rev[:2]: l["desc"] = "  " + l["desc"].upper() + " "
    stale = "total_stale" in defects
    r_total = o_total if stale else total(rev)
    if stale: truth.append(dict(type="total_mismatch", line_no=0, approved=False))
    exceptions = [dict(type=t["type"], line_no=t["line_no"]) for t in truth if not t["approved"]]
    return pid, orig, rev, o_total, r_total, notes, truth, exceptions, kind or "defects"

def write_lines(path, lines):
    with open(path, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["line_no","sku","desc","qty","unit_price","tax_pct"])
        for l in lines: w.writerow([l["line_no"], l["sku"], l["desc"], l["qty"], l["price"], l["tax"]])

def main():
    rng = random.Random(SEED); os.makedirs(OUT, exist_ok=True); manifest = []
    for i in range(1, 31):
        pid, orig, rev, ot, rt, notes, truth, exc, kind = build(i, rng)
        d = os.path.join(OUT, pid); os.makedirs(d, exist_ok=True)
        write_lines(os.path.join(d, "orig_lines.csv"), orig); write_lines(os.path.join(d, "rev_lines.csv"), rev)
        for name, tot in (("orig", ot), ("rev", rt)):
            json.dump(dict(invoice_no=f"INV-{pid}-{name.upper()}", supplier="Synthetic Supplier Ltd", currency="IDR", stated_total=tot),
                      open(os.path.join(d, f"{name}_meta.json"), "w"), indent=1)
        with open(os.path.join(d, "notes.csv"), "w", newline="") as f:
            w = csv.writer(f); w.writerow(["line_no","field"]); [w.writerow(n) for n in notes]
        json.dump(dict(pair=pid, kind=kind, exceptions=exc, all_changes=truth), open(os.path.join(d, "truth.json"), "w"), indent=1)
        files = {n: hashlib.sha256(open(os.path.join(d, n), "rb").read()).hexdigest()[:16] for n in sorted(os.listdir(d))}
        manifest.append(dict(pair=pid, split="held_out" if pid in HELD_OUT else "dev", kind=kind, n_exceptions=len(exc), sha256_16=files))
    json.dump(dict(seed=SEED, pairs=manifest), open(os.path.join(OUT, "manifest.json"), "w"), indent=1)
    print("generated", len(manifest), "pairs")
main()
