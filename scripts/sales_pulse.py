#!/usr/bin/env python3
"""Weekly sales pulse across stores.

Standard library only. Usage:

    python3 sales_pulse.py sales.json [--as-of 2026-11-27] [--days 7] [--stall-days 30] [--md report.md]

sales.json: {"sales": [...]} where each row is either
  a single sale:   {"date": "2026-11-20", "product": "...", "platform": "gumroad", "amount_cents": 2900}
  or a total:      {"period": "current" | "previous", "product": "...", "platform": "...", "revenue_cents": 5800, "units": 2}
Amounts are in minor units of one currency. Convert before mixing currencies.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path


def summarize(rows: list[dict], as_of: date, days: int, stall_days: int) -> dict:
    cur_start = as_of - timedelta(days=days - 1)
    prev_start = cur_start - timedelta(days=days)
    stats = defaultdict(lambda: {"cur_rev": 0, "cur_units": 0, "prev_rev": 0, "prev_units": 0, "last": None, "platforms": set()})
    for r in rows:
        key = r["product"].strip()
        s = stats[key]
        s["platforms"].add(str(r.get("platform", "unknown")).lower())
        if "period" in r:
            p = "cur" if r["period"] == "current" else "prev" if r["period"] == "previous" else None
            if p:
                s[f"{p}_rev"] += int(r.get("revenue_cents", 0))
                s[f"{p}_units"] += int(r.get("units", 0))
            continue
        d = date.fromisoformat(str(r["date"])[:10])
        if d > as_of:
            continue
        s["last"] = max(s["last"], d) if s["last"] else d
        amt = int(r.get("amount_cents", 0))
        if d >= cur_start:
            s["cur_rev"] += amt
            s["cur_units"] += 1
        elif d >= prev_start:
            s["prev_rev"] += amt
            s["prev_units"] += 1
    stalled = sorted(k for k, s in stats.items() if s["last"] and (as_of - s["last"]).days >= stall_days)
    return {"window": (cur_start, as_of), "days": days, "stats": stats, "stalled": stalled}


def fmt(c: int) -> str:
    return f"{c / 100:,.2f}"


def render_md(res: dict) -> str:
    stats = res["stats"]
    cur = sum(s["cur_rev"] for s in stats.values())
    prev = sum(s["prev_rev"] for s in stats.values())
    change = "no sales the period before" if prev == 0 else f"{(cur - prev) / prev * 100:+.0f}% vs the previous {res['days']} days"
    start, end = res["window"]
    out = [f"# Sales pulse: {start} to {end}", "", f"**Revenue {fmt(cur)}** ({change})", ""]
    ranked = sorted(stats.items(), key=lambda kv: (-kv[1]["cur_rev"], kv[0].lower()))
    if not any(s["cur_rev"] or s["prev_rev"] or s["cur_units"] or s["prev_units"] for s in stats.values()):
        out.append(f"No sales in this period or the {res['days']} days before.")
        if res["stalled"]:
            out.append(f"\n- Stalled (no sale in a while): {', '.join(res['stalled'])}")
        return "\n".join(out) + "\n"
    out += ["| Product | Revenue | Units | Previous | Change |", "|---|---|---|---|---|"]
    for name, s in ranked:
        if not (s["cur_rev"] or s["prev_rev"] or s["cur_units"] or s["prev_units"]):
            continue
        delta = s["cur_rev"] - s["prev_rev"]
        out.append(f"| {name} | {fmt(s['cur_rev'])} | {s['cur_units']} | {fmt(s['prev_rev'])} | {'+' if delta >= 0 else ''}{fmt(delta)} |")
    out.append("")
    movers = [(n, s["cur_rev"] - s["prev_rev"]) for n, s in stats.items() if s["cur_rev"] != s["prev_rev"]]
    if movers:
        up = max(movers, key=lambda m: m[1])
        down = min(movers, key=lambda m: m[1])
        if up[1] > 0:
            out.append(f"- Biggest gain: {up[0]} (+{fmt(up[1])})")
        if down[1] < 0:
            out.append(f"- Biggest drop: {down[0]} ({fmt(down[1])})")
    if res["stalled"]:
        out.append(f"- Stalled (no sale in a while): {', '.join(res['stalled'])}")
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("sales")
    ap.add_argument("--as-of", default=date.today().isoformat())
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--stall-days", type=int, default=30)
    ap.add_argument("--md")
    a = ap.parse_args(argv)
    try:
        rows = json.loads(Path(a.sales).read_text(encoding="utf-8"))["sales"]
        res = summarize(rows, date.fromisoformat(a.as_of), a.days, a.stall_days)
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"error: bad sales file: {e}", file=sys.stderr)
        return 1
    md = render_md(res)
    if a.md:
        Path(a.md).write_text(md, encoding="utf-8")
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
