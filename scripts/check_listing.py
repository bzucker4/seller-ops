#!/usr/bin/env python3
"""Check a digital product listing against platform limits and selling rules.

Standard library only. Usage:

    python3 check_listing.py listing.json [--md report.md] [--json report.json] [--trademarks extra.txt]

listing.json is either one listing with a "platform" key, or
{"product": "...", "listings": {"etsy": {...}, "gumroad": {...}, ...}}.
See references/listing-format.md.

Exit code: 0 if no errors, 2 if any ERROR, 1 on bad input.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# Hard limits. Sources are listed in references/platforms.md.
LIMITS = {
    "etsy": {"title": 140, "tags_max": 13, "tag_len": 20},
    "gumroad": {"title": 255, "tags_max": 10, "tag_len": 20, "tag_min": 2, "receipt": 500, "button": 26},
    "shopify": {"title": 255, "tag_len": 255, "tags_max": 250, "seo_title": 70, "seo_description": 320},
    "payhip": {},
}
TITLE_KEYS = ("title", "name")
ETSY_TAG_CHARS = re.compile(r"^[A-Za-z0-9 '\-]+$")

TRADEMARKS = [
    "disney", "marvel", "pokemon", "pokémon", "harry potter", "hogwarts", "star wars", "taylor swift",
    "nintendo", "barbie", "lego", "hello kitty", "nfl", "nba", "mlb", "louis vuitton", "chanel", "gucci",
]

# (id, severity, message, pattern). Matches preceded by a negation ("not", "no", "isn't") are skipped,
# so honest disclaimers like "not therapy" or "no guaranteed results" pass.
CLAIM_RULES = [
    ("CLAIM-INCOME", "error", "Income or earnings claim",
     r"\b(make|earn|making|earning)\s+(\$|£|€)?\d[\d,.]*\s*(k|k\+)?\s*(a|per|/)?\s*(day|week|month|year|mo|yr)?\b|\b(passive income|six[- ]figure|7[- ]figure|financial freedom|get rich)\b"),
    ("CLAIM-GUARANTEE", "error", "Guaranteed outcome", r"(?<!money-back )(?<!money back )(?<!refund )\bguarantee[sd]?\b(?![^.\n]{0,20}\b(money[- ]back|refund)\b)"),
    ("CLAIM-HEALTH", "error", "Medical or therapy claim",
     r"\b(cures?|heals?|treats?|reverses?|clinically proven|doctor[- ]approved)\b[^.\n]{0,30}\b(anxiety|depression|trauma|ptsd|adhd|insomnia|disease|illness|pain|cancer|disorder)s?\b|\bis therapy\b|\breplaces? (therapy|a therapist|your doctor)\b"),
    ("CLAIM-PREDICT", "warn", "Reads as a promise about the future", r"\b(will|guaranteed to) (manifest|attract|bring you|change your life)\b"),
    ("URGENCY", "warn", "Scarcity or urgency that a digital download cannot have", r"\bonly \d+ (left|remaining|copies)\b|\bselling fast\b|\balmost sold out\b|\blast chance\b"),
    ("SOCIAL-PROOF", "warn", "Review or ranking claim; keep it only if it is true and current", r"#\s?1\b|\bbest[- ]?seller\b|\b\d[\d,]*\+? (happy )?(customers|buyers|sales)\b|\b5[- ]star\b"),
]
NEGATION = re.compile(r"\b(not|no|never|isn't|is not|doesn't|does not|without|nor)\b[^.\n]{0,25}$", re.I)


def text_fields(listing: dict) -> list[tuple[str, str]]:
    out = []
    for k, v in listing.items():
        if isinstance(v, str):
            out.append((k, v))
        elif isinstance(v, list):
            out += [(f"{k}[{i}]", x) for i, x in enumerate(v) if isinstance(x, str)]
    return out


def check(platform: str, listing: dict, trademarks: list[str]) -> list[dict]:
    issues: list[dict] = []

    def add(sev, cid, field, msg):
        issues.append({"platform": platform, "severity": sev, "id": cid, "field": field, "message": msg})

    lim = LIMITS.get(platform)
    if lim is None:
        add("error", "PLATFORM", "platform", f"Unknown platform '{platform}'. Use one of: {', '.join(LIMITS)}")
        return issues

    title_key = next((k for k in TITLE_KEYS if listing.get(k)), None)
    title = listing.get(title_key, "") if title_key else ""
    tags = [t for t in listing.get("tags", []) if isinstance(t, str)]
    desc = listing.get("description", "") or ""

    if not title:
        add("error", "TITLE-EMPTY", "title", "Title is missing")
    if "title" in lim and len(title) > lim["title"]:
        add("error", "TITLE-LONG", title_key, f"Title is {len(title)} characters; the limit is {lim['title']}")
    if title and title.isupper() and len(title) > 10:
        add("warn", "TITLE-CAPS", title_key, "All-caps titles read as ads; use normal case")
    if platform == "etsy":
        if len(title) > 120:
            add("warn", "TITLE-SEO", "title", "Over 120 characters; Etsy search shows less, so put the key phrase first")
        words = re.findall(r"[a-z']+", title.lower())
        repeats = sorted({w for w in words if len(w) > 3 and words.count(w) >= 3})
        if repeats:
            add("warn", "TITLE-STUFFED", "title", f"Words repeated 3+ times: {', '.join(repeats)}")
    if platform == "shopify" and len(title) > 60:
        add("warn", "TITLE-SEO", "title", "Over 60 characters; search results may cut it off")

    if "tags_max" in lim and len(tags) > lim["tags_max"]:
        add("error", "TAGS-COUNT", "tags", f"{len(tags)} tags; the limit is {lim['tags_max']}")
    seen = set()
    for i, t in enumerate(tags):
        if "tag_len" in lim and len(t) > lim["tag_len"]:
            add("error", "TAG-LONG", f"tags[{i}]", f"'{t}' is {len(t)} characters; the limit is {lim['tag_len']}")
        if len(t) < lim.get("tag_min", 1):
            add("error", "TAG-SHORT", f"tags[{i}]", f"'{t}' is shorter than {lim['tag_min']} characters")
        if platform == "etsy" and (not ETSY_TAG_CHARS.match(t) or t[:1] in "'-"):
            add("error", "TAG-CHARS", f"tags[{i}]", f"'{t}': Etsy tags allow letters, numbers and spaces, with ' or - only inside words")
        key = t.strip().lower()
        if key in seen:
            add("error" if platform == "etsy" else "warn", "TAG-DUPE", f"tags[{i}]", f"Duplicate tag '{t}'")
        seen.add(key)
    if platform == "etsy" and len(tags) < 13:
        add("warn", "TAGS-UNUSED", "tags", f"{13 - len(tags)} of 13 tag slots unused")

    for k in ("seo_title", "seo_description"):
        if k in lim and len(listing.get(k, "") or "") > lim[k]:
            add("error", k.upper().replace("_", "-") + "-LONG", k, f"{len(listing[k])} characters; the limit is {lim[k]}")
    if platform == "gumroad":
        if len(listing.get("receipt_message", "") or "") > lim["receipt"]:
            add("error", "RECEIPT-LONG", "receipt_message", f"Over {lim['receipt']} characters")
        if len(listing.get("receipt_button", "") or "") > lim["button"]:
            add("error", "BUTTON-LONG", "receipt_button", f"Over {lim['button']} characters")

    if desc and len(re.sub(r"<[^>]+>", "", desc)) < 300:
        add("warn", "DESC-THIN", "description", "Under 300 characters; say what is included, the format and who it is for")
    if not desc:
        add("warn", "DESC-EMPTY", "description", "No description")

    for field, value in text_fields(listing):
        if "\u2014" in value:
            add("error", "EM-DASH", field, "Contains an em dash; use a comma, colon or period")
        if re.search(r"\[CONFIRM:[^\]]*\]", value):
            add("error", "PLACEHOLDER", field, "Unfilled [CONFIRM: ...] placeholder")
        low = value.lower()
        for cid, sev, msg, pat in CLAIM_RULES:
            for m in re.finditer(pat, value, re.I):
                if NEGATION.search(value[max(0, m.start() - 40):m.start()]):
                    continue
                add(sev, cid, field, f"{msg}: '{m.group(0).strip()}'")
                break
        for tm in trademarks:
            if re.search(r"(?<![a-z])" + re.escape(tm) + r"(?![a-z])", low):
                add("warn", "TRADEMARK", field, f"Mentions '{tm}', a trademark; remove it unless you are licensed")
    return issues


def load_trademarks(path: str | None) -> list[str]:
    extra = []
    if path and Path(path).is_file():
        extra = [l.strip().lower() for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
    return TRADEMARKS + extra


def run(data: dict, trademarks: list[str]) -> list[dict]:
    if "listings" in data and isinstance(data["listings"], dict):
        pairs = data["listings"].items()
    elif "platform" in data:
        pairs = [(data["platform"], data)]
    else:
        raise ValueError('Expected a "platform" key or a "listings" object')
    issues = []
    for platform, listing in pairs:
        issues += check(str(platform).lower(), {k: v for k, v in listing.items() if k != "platform"}, trademarks)
    order = {"error": 0, "warn": 1}
    issues.sort(key=lambda i: (i["platform"], order[i["severity"]], i["id"]))
    return issues


def render_md(name: str, issues: list[dict]) -> str:
    errors = sum(i["severity"] == "error" for i in issues)
    warns = len(issues) - errors
    verdict = "Ready to publish" if errors == 0 else "Fix the errors before publishing"
    out = [f"# Listing check: {name}", "", f"**{verdict}** ({errors} errors, {warns} warnings)", ""]
    if issues:
        out += ["| Platform | Level | Check | Field | Detail |", "|---|---|---|---|---|"]
        out += [f"| {i['platform']} | {i['severity']} | {i['id']} | {i['field']} | {i['message'].replace('|', '/')} |" for i in issues]
        out.append("")
    out.append("Checks limits and wording only. It cannot tell whether keywords will rank.")
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("listing")
    ap.add_argument("--md")
    ap.add_argument("--json")
    ap.add_argument("--trademarks", help="Extra trademark terms, one per line")
    a = ap.parse_args(argv)
    try:
        data = json.loads(Path(a.listing).read_text(encoding="utf-8"))
        issues = run(data, load_trademarks(a.trademarks))
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    md = render_md(data.get("product") or data.get("title") or data.get("name") or Path(a.listing).stem, issues)
    if a.md:
        Path(a.md).write_text(md, encoding="utf-8")
    if a.json:
        Path(a.json).write_text(json.dumps({"issues": issues}, indent=2), encoding="utf-8")
    print(md)
    return 2 if any(i["severity"] == "error" for i in issues) else 0


if __name__ == "__main__":
    sys.exit(main())
