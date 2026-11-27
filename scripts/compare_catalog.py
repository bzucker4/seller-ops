#!/usr/bin/env python3
"""Compare the same products across stores and flag drift.

Standard library only. Usage:

    python3 compare_catalog.py catalog.json [--platforms gumroad,etsy,payhip] [--md report.md]

catalog.json: {"products": [{"platform": "gumroad", "id": "...", "name": "...", "price_cents": 2900,
"currency": "usd", "published": true, "url": "...", "description": "..."}]}
Products are matched across platforms by name. A "group" key on a product overrides name matching.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from pathlib import Path

MATCH_RATIO = 0.82
NOISE = re.compile(r"\((pdf|digital download|instant download|printable|template)\)|\b(digital download|instant download|printable)\b", re.I)


def norm(name: str) -> str:
    n = NOISE.sub(" ", name.lower())
    n = re.sub(r"[^a-z0-9 ]+", " ", n)
    return re.sub(r"\s+", " ", n).strip()


# Words that mark a different edition of a product. Names that differ by one of these never merge.
EDITION = {"free", "lite", "pro", "premium", "basic", "starter", "deluxe", "bundle", "plus", "mini", "full"}


def same_edition(a: str, b: str) -> bool:
    diff = set(norm(a).split()) ^ set(norm(b).split())
    return not any(w in EDITION or w.isdigit() for w in diff)


def group_products(products: list[dict]) -> list[list[dict]]:
    groups: list[list[dict]] = []
    keyed: dict[str, list[dict]] = {}
    for p in products:
        if p.get("group"):
            keyed.setdefault(str(p["group"]), []).append(p)
            continue
        best, best_r = None, 0.0
        for g in groups:
            if any(q["platform"] == p["platform"] for q in g):
                continue  # one product per platform in a group
            if not same_edition(p["name"], g[0]["name"]):
                continue
            r = difflib.SequenceMatcher(None, norm(p["name"]), norm(g[0]["name"])).ratio()
            if r > best_r:
                best, best_r = g, r
        if best is not None and best_r >= MATCH_RATIO:
            best.append(p)
        else:
            groups.append([p])
    return list(keyed.values()) + groups


def findings_for(group: list[dict], platforms: list[str]) -> list[str]:
    out = []
    present = {p["platform"] for p in group}
    for missing in [pl for pl in platforms if pl not in present]:
        out.append(f"Not listed on {missing}")
    prices = {(p["platform"], p.get("price_cents"), (p.get("currency") or "").lower()) for p in group if p.get("price_cents") is not None}
    if len({(c, cur) for _, c, cur in prices}) > 1:
        out.append("Price differs: " + ", ".join(f"{pl} {c / 100:.2f} {cur.upper()}" for pl, c, cur in sorted(prices)))
    names = {p["name"].strip() for p in group}
    if len(names) > 1:
        out.append("Name differs: " + " / ".join(f"{p['platform']}: \"{p['name']}\"" for p in group))
    for p in group:
        if p.get("published") is False:
            out.append(f"Unpublished on {p['platform']}")
    descs = [p for p in group if p.get("description")]
    if len(descs) > 1:
        base = re.sub(r"<[^>]+>|\s+", " ", descs[0]["description"]).strip()
        for p in descs[1:]:
            other = re.sub(r"<[^>]+>|\s+", " ", p["description"]).strip()
            r = difflib.SequenceMatcher(None, base, other).ratio()
            if r < 0.6:
                out.append(f"Description on {p['platform']} differs a lot from {descs[0]['platform']} ({int(r * 100)}% similar)")
    return out


def render_md(groups: list[list[dict]], platforms: list[str]) -> str:
    rows, clean = [], 0
    for g in sorted(groups, key=lambda g: g[0]["name"].lower()):
        f = findings_for(g, platforms)
        if not f:
            clean += 1
            continue
        rows.append((g[0]["name"], ", ".join(sorted({p["platform"] for p in g})), f))
    out = ["# Catalog sync report", "", f"{len(groups)} products, {clean} in sync, {len(rows)} need attention.", ""]
    if platforms:
        out.append(f"Compared against: {', '.join(platforms)}")
        out.append("")
    for name, where, f in rows:
        out.append(f"## {name}")
        out.append(f"Listed on: {where}")
        out += [f"- {x}" for x in f]
        out.append("")
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("catalog")
    ap.add_argument("--platforms", default="", help="Platforms every product should be on, comma separated")
    ap.add_argument("--md")
    a = ap.parse_args(argv)
    try:
        products = json.loads(Path(a.catalog).read_text(encoding="utf-8"))["products"]
        for p in products:
            p["platform"] = str(p["platform"]).lower()
            p["name"] = str(p["name"])
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"error: bad catalog file: {e}", file=sys.stderr)
        return 1
    platforms = [x.strip().lower() for x in a.platforms.split(",") if x.strip()]
    md = render_md(group_products(products), platforms)
    if a.md:
        Path(a.md).write_text(md, encoding="utf-8")
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
