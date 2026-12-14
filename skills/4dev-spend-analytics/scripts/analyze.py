#!/usr/bin/env python3
"""Spend analytics for 4dev.com tasks: totals, breakdowns, insights, forecast,
plan vs actual, and an optional Excel report.

Input: a CSV or JSON file of tasks the assistant loaded from 4dev.com, one row per task.
Columns (names are configurable with --map):
  id, subcontractor, project, service, status, currency, amount, total, date
  - amount: task amount («Стоимость задачи»)
  - total:  task total («Итого по задаче»), optional; used when present
  - date:   the date the period is based on (default: end of the service period)

Usage:
  python analyze.py tasks.csv --from 2026-11-01 --to 2026-11-30 [--compare previous|none]
         [--budget budget.csv --budget-by project|subcontractor|service]
         [--history-months 6] [--xlsx report.xlsx] [--map amount=price,date=periodTo]
         [--accepted paid] [--committed payment_processing,on_approval,progress,pending,dispute]

Prints one JSON object to stdout. Amounts are never converted or added across currencies.
"""
import argparse
import csv
import json
import statistics
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

FIELDS = ["id", "subcontractor", "project", "service", "status", "currency", "amount", "total", "date"]


def d(s):
    s = (s or "").strip()
    for fmt in ("%Y-%m-%d", "%d.%m.%Y", "%Y-%m-%dT%H:%M:%S", "%Y/%m/%d"):
        try:
            return datetime.strptime(s[:19] if "T" in s else s[:10], fmt).date()
        except ValueError:
            pass
    raise ValueError(f"date {s!r}")


def money(s):
    if s is None or str(s).strip() == "":
        return None
    t = str(s).strip().replace(" ", "").replace(" ", "")
    if "," in t and "." in t:
        t = t.replace(".", "").replace(",", ".") if t.rfind(",") > t.rfind(".") else t.replace(",", "")
    elif "," in t:
        t = t.replace(",", ".")
    try:
        return Decimal(t)
    except InvalidOperation:
        raise ValueError(f"amount {s!r}")


def r2(x):
    return float(Decimal(x).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def pct(new, old):
    if not old:
        return None
    return round(float((Decimal(new) - Decimal(old)) / Decimal(old) * 100))


def month_key(x):
    return f"{x.year:04d}-{x.month:02d}"


def add_months(x, n):
    y, m = divmod(x.month - 1 + n, 12)
    return date(x.year + y, m + 1, 1)


def load(path, mapping):
    if path.endswith(".json"):
        with open(path, encoding="utf-8") as f:
            raw = json.load(f)
        if isinstance(raw, dict):
            raw = raw.get("tasks") or raw.get("items") or raw.get("data") or []
    else:
        with open(path, newline="", encoding="utf-8-sig") as f:
            sample = f.read(4096)
            f.seek(0)
            try:
                dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
            except csv.Error:
                dialect = csv.excel
            raw = list(csv.DictReader(f, dialect=dialect))
    rows, errors = [], []
    for i, r in enumerate(raw, start=1):
        g = lambda k: r.get(mapping.get(k, k))
        try:
            amount = money(g("amount"))
            if amount is None:
                raise ValueError("amount missing")
            total = money(g("total"))
            rows.append({
                "id": str(g("id") or i),
                "subcontractor": (g("subcontractor") or "—").strip() if isinstance(g("subcontractor"), str) else str(g("subcontractor") or "—"),
                "project": (str(g("project")).strip() if g("project") not in (None, "") else "Без проекта"),
                "service": (str(g("service")).strip() if g("service") not in (None, "") else "—"),
                "status": str(g("status") or "").strip().lower(),
                "currency": str(g("currency") or "").strip().upper(),
                "amount": amount,
                "value": total if total is not None else amount,
                "has_total": total is not None,
                "date": d(g("date")),
            })
        except (ValueError, TypeError) as e:
            errors.append({"row": i, "error": str(e)})
    return rows, errors


def in_range(rows, a, b):
    return [r for r in rows if a <= r["date"] <= b]


def by(rows, *keys):
    out = defaultdict(lambda: {"tasks": 0, "value": Decimal(0)})
    for r in rows:
        k = tuple(r[x] for x in keys)
        out[k]["tasks"] += 1
        out[k]["value"] += r["value"]
    return out


def table(rows, key, totals):
    res = []
    for (cur, name), v in by(rows, "currency", key).items():
        res.append({"currency": cur, key: name, "tasks": v["tasks"], "spend": r2(v["value"]),
                    "share_pct": round(float(v["value"] / totals[cur] * 100)) if totals.get(cur) else None})
    res.sort(key=lambda x: (x["currency"], -x["spend"]))
    return res


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tasks")
    p.add_argument("--from", dest="start", required=True)
    p.add_argument("--to", dest="end", required=True)
    p.add_argument("--compare", default="previous", choices=["previous", "none"])
    p.add_argument("--budget")
    p.add_argument("--budget-by", default="project", choices=["project", "subcontractor", "service"])
    p.add_argument("--history-months", type=int, default=6)
    p.add_argument("--xlsx")
    p.add_argument("--map", default="", help="field=column pairs, comma separated")
    p.add_argument("--accepted", default="paid")
    p.add_argument("--committed", default="payment_processing,on_approval,progress,pending,dispute")
    a = p.parse_args()

    mapping = dict(x.split("=", 1) for x in a.map.split(",") if "=" in x)
    rows, errors = load(a.tasks, mapping)
    accepted = {s.strip().lower() for s in a.accepted.split(",")}
    committed_set = {s.strip().lower() for s in a.committed.split(",")}
    start, end = d(a.start), d(a.end)

    spend_rows = [r for r in rows if r["status"] in accepted]
    unknown_status = sorted({r["status"] for r in rows if r["status"] not in accepted | committed_set})
    cur = in_range(spend_rows, start, end)
    committed = in_range([r for r in rows if r["status"] in committed_set], start, end)

    totals = defaultdict(Decimal)
    for r in cur:
        totals[r["currency"]] += r["value"]

    out = {
        "period": {"from": start.isoformat(), "to": end.isoformat()},
        "basis": {
            "spend_statuses": sorted(accepted), "committed_statuses": sorted(committed_set),
            "amount": "task total" if cur and all(r["has_total"] for r in cur) else
                      ("mixed: task total where present, else task amount" if any(r["has_total"] for r in cur) else "task amount"),
            "other_statuses_excluded": unknown_status, "rows_loaded": len(rows), "rows_unreadable": errors,
        },
        "totals": [{"currency": c, "spend": r2(v), "tasks": sum(1 for r in cur if r["currency"] == c)} for c, v in sorted(totals.items())],
        "committed": [{"currency": c, "amount": r2(v["value"]), "tasks": v["tasks"]} for (c,), v in sorted(by(committed, "currency").items())],
        "by_subcontractor": table(cur, "subcontractor", totals),
        "by_project": table(cur, "project", totals),
        "by_service": table(cur, "service", totals),
    }

    # unit metrics
    units = []
    for c in sorted(totals):
        vals = [r["value"] for r in cur if r["currency"] == c]
        subs = {r["subcontractor"] for r in cur if r["currency"] == c}
        units.append({"currency": c, "avg_task": r2(sum(vals) / len(vals)), "median_task": r2(statistics.median(vals)),
                      "tasks_per_subcontractor": round(len(vals) / len(subs), 1)})
    out["unit_metrics"] = units

    # monthly history and forecast (full months up to the end of the period)
    first_month = add_months(date(end.year, end.month, 1), -(a.history_months - 1))
    hist = defaultdict(lambda: defaultdict(Decimal))
    for r in spend_rows:
        if first_month <= r["date"] <= end:
            hist[r["currency"]][month_key(r["date"])] += r["value"]
    months = [month_key(add_months(first_month, i)) for i in range(a.history_months)]
    out["monthly"] = [{"month": m, **{c: r2(hist[c][m]) for c in sorted(hist)}} for m in months]
    fc = []
    for c in sorted(hist):
        series = [hist[c][m] for m in months]
        last3 = [float(x) for x in series[-3:]]
        base = sum(last3) / 3
        trend = None
        nz = [float(x) for x in series]
        if len(nz) >= 4:
            n = len(nz)
            xs = list(range(n))
            mx, my = sum(xs) / n, sum(nz) / n
            den = sum((x - mx) ** 2 for x in xs)
            slope = sum((x - mx) * (y - my) for x, y in zip(xs, nz)) / den if den else 0
            trend = max(0.0, my + slope * (n - mx))
        cands = [base] + ([trend] if trend is not None else [])
        fc.append({"currency": c, "next_month": month_key(add_months(date(end.year, end.month, 1), 1)),
                   "base": round(base, 2), "trend": round(trend, 2) if trend is not None else None,
                   "low": round(min(min(last3), *cands), 2), "high": round(max(max(last3), *cands), 2),
                   "note": "estimate from history; add planned tasks separately"})
    out["forecast"] = fc

    # comparison with the previous period of the same length
    insights = []
    if a.compare == "previous":
        last_day = add_months(date(end.year, end.month, 1), 1) - timedelta(days=1)
        if start.day == 1 and end == last_day:
            # whole calendar months: compare with the same number of months right before
            n = (end.year - start.year) * 12 + end.month - start.month + 1
            pstart, pend = add_months(start, -n), start - timedelta(days=1)
        else:
            length = (end - start).days + 1
            pstart, pend = start - timedelta(days=length), start - timedelta(days=1)
        prev = in_range(spend_rows, pstart, pend)
        ptot = defaultdict(Decimal)
        for r in prev:
            ptot[r["currency"]] += r["value"]
        out["previous_period"] = {"from": pstart.isoformat(), "to": pend.isoformat(),
                                  "totals": [{"currency": c, "spend": r2(v)} for c, v in sorted(ptot.items())]}
        for c in sorted(set(totals) | set(ptot)):
            ch = pct(totals.get(c, 0), ptot.get(c, 0))
            if ch is not None and abs(ch) >= 20:
                insights.append({"type": "change", "currency": c, "change_pct": ch,
                                 "now": r2(totals.get(c, 0)), "before": r2(ptot[c])})
        now_s = {(r["currency"], r["subcontractor"]) for r in cur}
        prev_s = {(r["currency"], r["subcontractor"]) for r in prev}
        for c, s in sorted(now_s - prev_s):
            if prev:
                insights.append({"type": "new_subcontractor", "currency": c, "subcontractor": s})
        for c, s in sorted(prev_s - now_s):
            insights.append({"type": "no_spend_now", "currency": c, "subcontractor": s})
        # rate change: same subcontractor and service, average task value
        nowr, prevr = by(cur, "currency", "subcontractor", "service"), by(prev, "currency", "subcontractor", "service")
        for k in sorted(set(nowr) & set(prevr)):
            an, ap = nowr[k]["value"] / nowr[k]["tasks"], prevr[k]["value"] / prevr[k]["tasks"]
            ch = pct(an, ap)
            if ch is not None and abs(ch) >= 20:
                insights.append({"type": "rate_change", "currency": k[0], "subcontractor": k[1], "service": k[2],
                                 "avg_now": r2(an), "avg_before": r2(ap), "change_pct": ch})
    # concentration
    for row in out["by_subcontractor"]:
        if row["share_pct"] is not None and row["share_pct"] >= 40 and len([x for x in out["by_subcontractor"] if x["currency"] == row["currency"]]) > 1:
            insights.append({"type": "concentration", "currency": row["currency"], "subcontractor": row["subcontractor"], "share_pct": row["share_pct"]})
    # unusually large tasks
    for c in sorted(totals):
        vals = [r["value"] for r in cur if r["currency"] == c]
        if len(vals) >= 5:
            med = statistics.median(vals)
            for r in cur:
                if r["currency"] == c and med > 0 and r["value"] > 3 * med:
                    insights.append({"type": "large_task", "currency": c, "task": r["id"], "subcontractor": r["subcontractor"],
                                     "value": r2(r["value"]), "median": r2(med)})
    out["insights"] = insights

    # plan vs actual
    if a.budget:
        key = a.budget_by
        with open(a.budget, newline="", encoding="utf-8-sig") as f:
            sample = f.read(4096)
            f.seek(0)
            try:
                dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
            except csv.Error:
                dialect = csv.excel
            brows = list(csv.DictReader(f, dialect=dialect))
        actual = {(x["currency"], x[key]): Decimal(str(x["spend"])) for x in out["by_" + key]}
        pva, seen = [], set()
        for b in brows:
            k = (b["currency"].strip().upper(), b[key].strip())
            plan = money(b["budget"]) or Decimal(0)
            fact = actual.get(k, Decimal(0))
            seen.add(k)
            pva.append({"currency": k[0], key: k[1], "budget": r2(plan), "actual": r2(fact),
                        "difference": r2(fact - plan), "used_pct": round(float(fact / plan * 100)) if plan else None})
        for k, v in actual.items():
            if k not in seen:
                pva.append({"currency": k[0], key: k[1], "budget": None, "actual": r2(v), "difference": None, "used_pct": None})
        pva.sort(key=lambda x: (x["currency"], -(x["difference"] or 0)))
        out["plan_vs_actual"] = pva

    if a.xlsx:
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font
        except ImportError:
            out["xlsx"] = "openpyxl not available; report not written"
        else:
            wb = Workbook()
            wb.remove(wb.active)
            def sheet(title, items):
                ws = wb.create_sheet(title[:31])
                if not items:
                    ws.append(["Нет данных"])
                    return
                cols = list(items[0].keys())
                for it in items:
                    for k in it:
                        if k not in cols:
                            cols.append(k)
                ws.append(cols)
                for c in ws[1]:
                    c.font = Font(bold=True)
                for it in items:
                    ws.append([it.get(k) if not isinstance(it.get(k), (list, dict)) else json.dumps(it.get(k), ensure_ascii=False) for k in cols])
                for col in ws.columns:
                    ws.column_dimensions[col[0].column_letter].width = min(40, max(10, max(len(str(c.value or "")) for c in col) + 2))
            sheet("Итоги", out["totals"])
            sheet("Субподрядчики", out["by_subcontractor"])
            sheet("Проекты", out["by_project"])
            sheet("Услуги", out["by_service"])
            sheet("По месяцам", out["monthly"])
            sheet("Прогноз", out["forecast"])
            sheet("Выводы", out["insights"])
            if "plan_vs_actual" in out:
                sheet("План и факт", out["plan_vs_actual"])
            sheet("Задачи", [{"id": r["id"], "subcontractor": r["subcontractor"], "project": r["project"], "service": r["service"],
                              "status": r["status"], "currency": r["currency"], "amount": r2(r["amount"]), "total": r2(r["value"]),
                              "date": r["date"].isoformat()} for r in cur])
            wb.save(a.xlsx)
            out["xlsx"] = a.xlsx

    json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == "__main__":
    main()
