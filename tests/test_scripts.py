import importlib.util
import json
import sys
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures"


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


cl = load("check_listing")
cc = load("compare_catalog")
sp = load("sales_pulse")


def issues(path):
    return cl.run(json.loads(Path(path).read_text()), cl.TRADEMARKS)


# ---------------------------------------------------------------- check_listing

def test_good_listing_has_no_errors():
    assert not [i for i in issues(FIX / "good_listing.json") if i["severity"] == "error"]


@pytest.mark.parametrize("platform,cid", [
    ("etsy", "TITLE-LONG"), ("etsy", "TAG-LONG"), ("etsy", "TAG-DUPE"), ("etsy", "TAG-CHARS"),
    ("etsy", "EM-DASH"), ("etsy", "PLACEHOLDER"), ("etsy", "CLAIM-INCOME"), ("etsy", "CLAIM-GUARANTEE"),
    ("etsy", "CLAIM-HEALTH"), ("etsy", "URGENCY"), ("etsy", "TRADEMARK"), ("etsy", "TITLE-CAPS"),
    ("etsy", "TITLE-STUFFED"), ("etsy", "TAGS-UNUSED"), ("etsy", "SOCIAL-PROOF"),
    ("gumroad", "TAGS-COUNT"), ("gumroad", "TAG-SHORT"), ("gumroad", "BUTTON-LONG"),
    ("shopify", "SEO-TITLE-LONG"), ("shopify", "DESC-EMPTY"),
])
def test_bad_listing_triggers(platform, cid):
    assert (platform, cid) in {(i["platform"], i["id"]) for i in issues(FIX / "bad_listing.json")}


def test_limits_are_exact_boundaries():
    ok = cl.check("etsy", {"title": "a" * 140, "tags": ["b" * 20]}, [])
    assert not {i["id"] for i in ok} & {"TITLE-LONG", "TAG-LONG"}
    bad = cl.check("etsy", {"title": "a" * 141, "tags": ["b" * 21]}, [])
    assert {"TITLE-LONG", "TAG-LONG"} <= {i["id"] for i in bad}


def test_honest_disclaimers_pass():
    found = cl.check("payhip", {"title": "Journal", "description": "This is not therapy. There are no guaranteed results. It does not cure anxiety. Money-back guarantee within 14 days."}, [])
    assert not [i for i in found if i["id"].startswith("CLAIM")]


def test_unknown_platform_and_cli_exit(tmp_path):
    assert cl.check("ebay", {"title": "x"}, [])[0]["id"] == "PLATFORM"
    assert cl.main([str(FIX / "bad_listing.json")]) == 2
    assert cl.main([str(FIX / "good_listing.json")]) == 0
    bad = tmp_path / "x.json"
    bad.write_text("{}")
    assert cl.main([str(bad)]) == 1


def test_extra_trademarks_file(tmp_path):
    f = tmp_path / "tm.txt"
    f.write_text("# mine\ncanva\n")
    assert "TRADEMARK" in {i["id"] for i in cl.check("etsy", {"title": "Canva planner template"}, cl.load_trademarks(str(f)))}


# ---------------------------------------------------------------- compare_catalog

CATALOG = [
    {"platform": "gumroad", "id": "g1", "name": "Moon Phase Journal (Printable PDF)", "price_cents": 900, "currency": "usd", "published": True},
    {"platform": "etsy", "id": "e1", "name": "Moon Phase Journal Printable PDF", "price_cents": 1200, "currency": "usd", "published": True},
    {"platform": "gumroad", "id": "g2", "name": "Shadow Ledger Template", "price_cents": 1900, "currency": "usd", "published": False},
    {"platform": "gumroad", "id": "g3", "name": "dbt Agent Config Bundle", "price_cents": 2900, "currency": "usd", "published": True},
    {"platform": "payhip", "id": "p3", "name": "dbt Agent Config Bundle", "price_cents": 2900, "currency": "usd", "published": True},
]


def test_matching_and_drift():
    groups = cc.group_products([dict(p) for p in CATALOG])
    sizes = sorted(len(g) for g in groups)
    assert sizes == [1, 2, 2]
    moon = next(g for g in groups if g[0]["name"].startswith("Moon"))
    f = cc.findings_for(moon, ["gumroad", "etsy"])
    assert any(x.startswith("Price differs") for x in f) and any(x.startswith("Name differs") for x in f)
    dbt = next(g for g in groups if g[0]["name"].startswith("dbt"))
    assert cc.findings_for(dbt, ["gumroad", "payhip"]) == []
    shadow = next(g for g in groups if g[0]["name"].startswith("Shadow"))
    f = cc.findings_for(shadow, ["gumroad", "payhip"])
    assert "Not listed on payhip" in f and "Unpublished on gumroad" in f


def test_different_products_do_not_merge():
    groups = cc.group_products([
        {"platform": "gumroad", "name": "dbt Artifacts Observability Package"},
        {"platform": "payhip", "name": "dbt Artifacts Observability Lite (Free)"},
        {"platform": "etsy", "name": "Supabase SSR Cursor Rules"},
    ])
    assert len(groups) == 3


def test_group_key_overrides_names():
    groups = cc.group_products([
        {"platform": "gumroad", "name": "Moon Journal", "group": "moon"},
        {"platform": "etsy", "name": "Lunar Cycle Planner Printable", "group": "moon"},
    ])
    assert [len(g) for g in groups] == [2]


# ---------------------------------------------------------------- sales_pulse

def test_weekly_windows_and_stalled():
    rows = [
        {"date": "2026-11-26", "product": "A", "platform": "gumroad", "amount_cents": 2900},
        {"date": "2026-11-21", "product": "A", "platform": "etsy", "amount_cents": 2900},
        {"date": "2026-11-20", "product": "A", "platform": "gumroad", "amount_cents": 2900},  # previous week
        {"date": "2026-11-15", "product": "B", "platform": "gumroad", "amount_cents": 1000},
        {"date": "2026-09-01", "product": "C", "platform": "payhip", "amount_cents": 500},
        {"date": "2026-12-01", "product": "A", "platform": "gumroad", "amount_cents": 9999},  # future, ignored
    ]
    res = sp.summarize(rows, date(2026, 11, 27), 7, 30)
    a = res["stats"]["A"]
    assert (a["cur_rev"], a["cur_units"], a["prev_rev"]) == (5800, 2, 2900)
    assert res["stats"]["B"]["prev_rev"] == 1000
    assert res["stalled"] == ["C"]
    md = sp.render_md(res)
    assert "Biggest gain: A" in md and "Biggest drop: B" in md


def test_pre_aggregated_rows():
    rows = [
        {"period": "current", "product": "A", "platform": "gumroad", "revenue_cents": 5800, "units": 2},
        {"period": "previous", "product": "A", "platform": "gumroad", "revenue_cents": 2900, "units": 1},
    ]
    res = sp.summarize(rows, date(2026, 11, 27), 7, 30)
    assert res["stats"]["A"]["cur_rev"] == 5800
    assert "+100%" in sp.render_md(res)


def test_no_sales_says_so():
    md = sp.render_md(sp.summarize([], date(2026, 11, 27), 7, 30))
    assert "No sales in this period" in md and "| Product |" not in md
