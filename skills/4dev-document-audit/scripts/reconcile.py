#!/usr/bin/env python3
"""Reconcile 4dev.com documents (file A) with another system's records (file B).

Matching order:
  1. A's document number appears in B's reference text (and currency matches).
  2. Same currency and amount, dates within --date-window days.
A pair matched by number but with a different amount or date is reported as
"amount_differs" / "date_differs". Unmatched rows are "only_in_a" / "only_in_b".

Usage:
  python reconcile.py a.csv b.csv --out report.csv [--date-window 5]
         [--a-cols date,amount,currency,number] [--b-cols date,amount,currency,reference]
"""
import argparse
import csv
import json
import re
import sys
from datetime import date, datetime
from decimal import Decimal, InvalidOperation


def parse_date(s):
    s = (s or "").strip()
    for fmt in ("%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y", "%Y/%m/%d", "%d.%m.%y"):
        try:
            return datetime.strptime(s[:10] if fmt != "%d.%m.%y" else s[:8], fmt).date()
        except ValueError:
            continue
    raise ValueError(f"unrecognised date: {s!r}")


def parse_amount(s):
    s = (s or "").strip().replace(" ", "").replace(" ", "")
    if "," in s and "." in s:
        # the last separator is the decimal one
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        return abs(Decimal(s))
    except InvalidOperation:
        raise ValueError(f"unrecognised amount: {s!r}")


def load(path, cols):
    d, a, c, ref = cols
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        sample = f.read(4096)
        f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        except csv.Error:
            dialect = csv.excel
        reader = csv.DictReader(f, dialect=dialect)
        missing = [x for x in cols if x not in (reader.fieldnames or [])]
        if missing:
            sys.exit(f"{path}: columns not found: {missing}; available: {reader.fieldnames}")
        for i, r in enumerate(reader, start=2):
            try:
                rows.append({
                    "line": i,
                    "date": parse_date(r[d]),
                    "amount": parse_amount(r[a]),
                    "currency": (r[c] or "").strip().upper(),
                    "ref": (r[ref] or "").strip(),
                    "raw": r,
                })
            except ValueError as e:
                rows.append({"line": i, "error": str(e), "raw": r})
    return rows


def norm(s):
    return re.sub(r"[^0-9a-z]", "", s.lower())


def reconcile(a_rows, b_rows, window):
    results = []
    used_b = set()
    good_a = [r for r in a_rows if "error" not in r]
    good_b = [r for r in b_rows if "error" not in r]

    # 1. by document number in the reference
    pending = []
    for ra in good_a:
        key = norm(ra["ref"])
        hit = None
        if len(key) >= 4:
            for j, rb in enumerate(good_b):
                if j in used_b or rb["currency"] != ra["currency"]:
                    continue
                if key in norm(rb["ref"]):
                    hit = j
                    break
        if hit is None:
            pending.append(ra)
            continue
        used_b.add(hit)
        rb = good_b[hit]
        status = "matched"
        if rb["amount"] != ra["amount"]:
            status = "amount_differs"
        elif abs((rb["date"] - ra["date"]).days) > window:
            status = "date_differs"
        results.append((status, "number", ra, rb))

    # 2. by amount + currency + date window, closest date first
    for ra in pending:
        best, best_gap = None, None
        for j, rb in enumerate(good_b):
            if j in used_b or rb["currency"] != ra["currency"] or rb["amount"] != ra["amount"]:
                continue
            gap = abs((rb["date"] - ra["date"]).days)
            if gap <= window and (best_gap is None or gap < best_gap):
                best, best_gap = j, gap
        if best is None:
            results.append(("only_in_a", "", ra, None))
        else:
            used_b.add(best)
            results.append(("matched", "amount_date", ra, good_b[best]))

    for j, rb in enumerate(good_b):
        if j not in used_b:
            results.append(("only_in_b", "", None, rb))
    for r in a_rows:
        if "error" in r:
            results.append(("unreadable_a", r["error"], r, None))
    for r in b_rows:
        if "error" in r:
            results.append(("unreadable_b", r["error"], None, r))
    return results


def cell(r, k):
    if r is None or k not in r:
        return ""
    v = r[k]
    return v.isoformat() if isinstance(v, date) else str(v)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("a")
    p.add_argument("b")
    p.add_argument("--out", required=True)
    p.add_argument("--date-window", type=int, default=5)
    p.add_argument("--a-cols", default="date,amount,currency,number")
    p.add_argument("--b-cols", default="date,amount,currency,reference")
    args = p.parse_args()

    a_cols = [x.strip() for x in args.a_cols.split(",")]
    b_cols = [x.strip() for x in args.b_cols.split(",")]
    if len(a_cols) != 4 or len(b_cols) != 4:
        sys.exit("--a-cols and --b-cols need exactly 4 names: date,amount,currency,number/reference")

    res = reconcile(load(args.a, a_cols), load(args.b, b_cols), args.date_window)

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["status", "matched_by", "a_line", "a_date", "a_amount", "a_currency", "a_number",
                    "b_line", "b_date", "b_amount", "b_currency", "b_reference"])
        for status, how, ra, rb in res:
            w.writerow([status, how, cell(ra, "line"), cell(ra, "date"), cell(ra, "amount"), cell(ra, "currency"),
                        cell(ra, "ref"), cell(rb, "line"), cell(rb, "date"), cell(rb, "amount"),
                        cell(rb, "currency"), cell(rb, "ref")])

    summary = {}
    for status, *_ in res:
        summary[status] = summary.get(status, 0) + 1
    print(json.dumps({"summary": summary, "report": args.out}, ensure_ascii=False))


if __name__ == "__main__":
    main()
