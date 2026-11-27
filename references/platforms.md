# Platform limits and habits

`scripts/check_listing.py` enforces the hard limits below. Re-check them when a platform changes its rules; the date each was last confirmed is noted.

## Etsy (confirmed November 2026)

- Title: up to 140 characters. Put the main search phrase in the first 40 or so characters; shorter, readable titles are what Etsy currently recommends.
- Tags: up to 13, each up to 20 characters. Letters, numbers and spaces only; `'` and `-` are allowed inside words but not at the start. Use all 13, make each one distinct, prefer 2 to 4 word phrases, and do not just repeat the title.
- Digital listings: say clearly that nothing ships, list the file formats and sizes, and say how the buyer gets the files.
- Source: Etsy Help, "How to Use Tags to Get Found in Search"; Etsy Seller Handbook, "Keywords 101".

## Gumroad (confirmed November 2026)

- Product name: up to 255 characters.
- Tags (Discover): up to 10, each 2 to 20 characters.
- Summary: one short plain-text line shown under the buy button.
- Receipt message: up to 500 characters. Receipt button text: up to 26 characters.
- Additional details: name and value rows shown with the summary, for example "Pages: 40".
- Source: Gumroad's product docs and the Gumroad connector's update_product field rules.

## Shopify (confirmed November 2026)

- Product title: up to 255 characters; under 60 shows in full in search results.
- SEO title: up to 70 characters. SEO description: up to 320 characters.
- Tags: up to 250 per product, each up to 255 characters.
- Source: Shopify import limits as documented by Matrixify and others.

## Payhip

No published hard limits that the checker enforces. The checker still applies the wording rules (claims, em dashes, placeholders, trademarks) and the thin-description warning.

## Rules on every platform

- No income or earnings claims, guaranteed outcomes, or medical and therapy claims. Honest disclaimers ("not therapy", "no guaranteed results", "money-back guarantee") are fine.
- No fake scarcity on digital downloads ("only 3 left") and no review or ranking claims that are not true and current.
- No trademarked names as keywords (characters, franchises, celebrities, designer brands) unless the seller holds a license. Add your own watch terms in a text file and pass it with `--trademarks`.
- No em dashes.
- Never ship a listing with a `[CONFIRM: ...]` placeholder still in it.
