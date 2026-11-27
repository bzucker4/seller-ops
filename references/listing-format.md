# Working files

The skills keep their working data in the user's folder in these shapes, so a later run can pick it up.

## listing.json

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

Include only the platforms the user sells on. Extra keys (price, image_brief, alt titles) are allowed, and their text is checked for wording too. The checks are in `references/listing-checks.md`.

## catalog.json

```json
{"products": [
  {"platform": "gumroad", "id": "M6Ea...", "name": "...", "price_cents": 2900, "currency": "usd",
   "published": true, "url": "...", "description": "optional"}
]}
```

### Matching products across stores

- Compare names in lower case, ignoring punctuation and the words "digital download", "instant download", "printable", and "(pdf)" or "(template)".
- Two products match when their names are close after that (the same product with small wording changes).
- At most one product per store in a match.
- Names that differ by an edition word never match: free, lite, pro, premium, basic, starter, deluxe, bundle, plus, mini, full, or a number.
- A `"group"` value on products forces them together, whatever their names.

### Drift to flag for each matched product

- **Not listed on** a store the user said every product should be on.
- **Price differs:** different price or currency between stores. List each store's price.
- **Name differs:** names that are not exactly the same. List each.
- **Unpublished on** a store where `published` is false.
- **Description differs a lot:** with HTML tags removed, the descriptions share well under two thirds of their wording.

## sales.json

Either one row per sale:

```json
{"sales": [{"date": "2026-11-20", "product": "...", "platform": "gumroad", "amount_cents": 2900}]}
```

or pre-totaled rows for the current and previous period:

```json
{"sales": [{"period": "current", "product": "...", "platform": "gumroad", "revenue_cents": 5800, "units": 2}]}
```

Use one currency. Convert before mixing stores that pay out in different currencies.

### Working out the pulse

- Current window: the last 7 days ending today, unless the user names one. Previous window: the same number of days just before it.
- Dated sales count toward whichever window their date falls in, one unit per sale. Ignore sales after today.
- Pre-totaled rows add their revenue and units straight to their period.
- Total revenue for each window, and the change as a percentage of the previous window ("no sales the period before" if it was zero).
- Table of products by current revenue, highest first: revenue, units, previous revenue, change. Leave out products with no sales in either window.
- Biggest gain and biggest drop by change in revenue.
- **Stalled:** products whose last dated sale was 30 or more days ago.

If you can run code in this session, do the sums with it. Show amounts with two decimals.

## seller-profile.md (optional, in the working folder)

Plain notes the skills read before writing: brand voice, words to avoid, standard disclaimers, trademark watch terms, default file formats, refund policy, which stores you sell on. If it is missing, the skills ask once and offer to save the answers there.
