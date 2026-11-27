# Seller Ops

A Claude plugin for people who sell digital products (templates, printables, ebooks, courses, presets, dev kits) on Etsy, Gumroad, Shopify and Payhip.

| Command | What it does |
|---|---|
| `/new-listing` | Writes a listing for each store you sell on, checks it against each store's limits and rules, and gives you paste-ready text, an image brief and alternative titles. |
| `/listing-audit` | Reviews your existing listings, flags errors and risky wording, and ranks the fixes with replacement text. |
| `/sync-listings` | Compares the same products across stores and flags price differences, name drift, unpublished copies and products missing from a store. |
| `/sales-pulse` | A weekly sales summary: revenue against the previous week, top products, stalled products and one action for the week. |
| `/launch-kit` | Hook lines, posts for each channel, a launch email, an optional discount code and a launch day checklist. |

You can also just ask, for example "write an Etsy and Gumroad listing for this planner" or "how did sales go this week?"

## What the listing checker catches

- Etsy: titles over 140 characters, more than 13 tags, tags over 20 characters, tags with characters Etsy rejects, duplicate tags, unused tag slots, keyword-stuffed or all-caps titles.
- Gumroad: more than 10 tags, tags outside 2 to 20 characters, receipt message over 500 characters, receipt button over 26.
- Shopify: titles over 255 characters, SEO title over 70, SEO description over 320.
- Every store: income claims, guaranteed outcomes, medical or therapy claims, fake scarcity on downloads, unverifiable review claims, trademarked names, em dashes, thin descriptions and unfilled `[CONFIRM: ...]` placeholders. Honest disclaimers like "not therapy" or "money-back guarantee" pass.

Limits and their sources are in `references/platforms.md`.

## Connecting your stores

- **Gumroad** and **Shopify**: connect their connectors in Claude. The plugin reads products and sales through them, and only changes anything (product text, a discount code) after you confirm the exact change.
- **Etsy** and **Payhip**: no connector needed. Attach the store's CSV export or paste the listing, and the plugin gives you exact values to paste back.

Optional: put a `seller-profile.md` in your working folder with your brand voice, words to avoid, standard disclaimers and the stores you sell on. Every skill reads it before writing.

## Privacy

The scripts run locally, use only the Python standard library and make no network requests. Store data comes only through connectors you have connected, and it stays in your working folder.

## Run the scripts yourself

```bash
python3 scripts/check_listing.py listing.json --md listing-check.md   # exit 2 if any error
python3 scripts/compare_catalog.py catalog.json --platforms gumroad,etsy
python3 scripts/sales_pulse.py sales.json --days 7
```

File formats: `references/listing-format.md`.

## Install

```
/plugin marketplace add bzucker4/seller-ops
/plugin install seller-ops@atlas-creative-seller
```

## Development

```bash
pip install pytest
pytest tests/
```

## License

MIT
