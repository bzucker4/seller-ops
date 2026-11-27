---
name: new-listing
description: Write a ready-to-paste listing for a digital product (ebook, template, printable, course, preset, dev kit) for Etsy, Gumroad, Shopify or Payhip, then check it against each platform's limits and selling rules. Use when the user asks for a listing, product title, tags or product description for a store.
---

# New listing

Turn one digital product into checked listings for the stores the user sells on.

## Before writing

1. Read `seller-profile.md` in the working folder if it exists, and follow its voice, banned words and disclaimers. If the user has a brand voice skill installed, follow that too.
2. Gather the product facts from the conversation or the files the user points to: what it is, format and file types, page or item count, what is included, price, who it is for, and which stores. Ask once for anything missing that a buyer needs. Never invent counts, features, reviews or results.
3. Read `references/platforms.md` (in this plugin's folder) for the limits and habits of each target store.

## Steps

1. Draft one listing per store and save them together as `listing.json` in the working folder, in the format in `references/listing-format.md`. Write each store's version for that store: Etsy titles lead with the search phrase and use all 13 tags; Gumroad gets a short summary and up to 10 tags; Shopify gets an SEO title and SEO description.
2. Run the checker and fix every error, then rerun until it passes:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_listing.py" listing.json --md listing-check.md
   ```

   If `CLAUDE_PLUGIN_ROOT` is not set, the script is in the `scripts` folder at the root of this plugin. It needs only Python 3.9 or newer.
3. Show the user each store's listing in paste-ready form, plus an image brief for the main photo or cover, and three alternative titles.
4. Report the checker result in one line, the warnings you chose to keep and why, and any facts you left as `[CONFIRM: ...]`.

## Publishing

Only on request. If the user asks you to create or update the product in a connected store (for example the Gumroad connector's `create_draft_product` or `update_product`, or the Shopify connector), show exactly what will change and get a yes first. Create drafts, not published products, unless the user says to publish.

## Rules

- No em dashes anywhere.
- No income claims, guaranteed outcomes, medical or therapy claims, fake scarcity or fake reviews.
- Say what the product is not where it matters: not therapy, not a prediction, not a physical item.
- Do not copy another seller's text. Do not use trademarked names as keywords.
- The checker covers limits and wording. It cannot tell whether keywords will rank, so say that if the user asks.
