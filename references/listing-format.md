# File formats the scripts read

## listing.json (check_listing.py)

One product, one or more platforms:

```json
{
  "product": "Moon Phase Journal",
  "listings": {
    "etsy":    {"title": "...", "tags": ["..."], "description": "..."},
    "gumroad": {"name": "...", "summary": "...", "tags": ["..."], "description": "...",
                "receipt_message": "...", "receipt_button": "..."},
    "shopify": {"title": "...", "description": "...", "tags": ["..."],
                "seo_title": "...", "seo_description": "..."},
    "payhip":  {"title": "...", "description": "..."}
  }
}
```

A single listing can also be `{"platform": "etsy", "title": "...", ...}`. Include only the platforms you sell on. Extra keys (price, image_brief, alt titles) are allowed and their text is checked for wording too.

## catalog.json (compare_catalog.py)

```json
{"products": [
  {"platform": "gumroad", "id": "M6Ea...", "name": "...", "price_cents": 2900, "currency": "usd",
   "published": true, "url": "...", "description": "optional"}
]}
```

Products are matched across platforms by name. Names that differ by an edition word (free, lite, pro, bundle, a number) never merge. To force a match, give both products the same `"group"` value.

## sales.json (sales_pulse.py)

Either one row per sale:

```json
{"sales": [{"date": "2026-11-20", "product": "...", "platform": "gumroad", "amount_cents": 2900}]}
```

or pre-totaled rows for the current and previous period:

```json
{"sales": [{"period": "current", "product": "...", "platform": "gumroad", "revenue_cents": 5800, "units": 2}]}
```

Use one currency. Convert before mixing stores that pay out in different currencies.

## seller-profile.md (optional, in the working folder)

Plain notes the skills read before writing: brand voice, words to avoid, standard disclaimers, default file formats, refund policy, which stores you sell on. If it is missing, the skills ask once and offer to save the answers there.
