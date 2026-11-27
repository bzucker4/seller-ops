---
name: listing-audit
description: Audit existing digital product listings for platform limit errors, weak titles and tags, thin descriptions, risky claims and trademark terms, and rank what to fix first. Use when the user asks to review, audit, score or improve a listing or a whole store on Etsy, Gumroad, Shopify or Payhip.
---

# Listing audit

## Get the listings

- **Gumroad connected:** use `list_products`, then `get_product` for each product to audit (name, summary, description, tags, receipt text). Page with `next_cursor` until done. Read only.
- **Shopify connected:** read products with the Shopify connector (title, description, tags, SEO fields).
- **Otherwise:** ask the user to paste the listing, share the product URL text, or attach a store export (Etsy and Payhip both offer CSV exports).

## Steps

1. Convert each product into the `listing.json` format in `references/listing-format.md`. For a store audit, write one file per product into a `listing-audit/` folder.
2. Run the checker on each file:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_listing.py" listing-audit/<product>.json --json listing-audit/<product>.result.json
   ```

3. Add the review the script cannot do, for each listing:
   - Does the first line of the title and description say what the product is and who it is for?
   - Are the format, file types, page or item count and delivery method stated?
   - Do the tags cover different searches, or repeat each other and the title?
   - Is there an image brief or cover that shows the actual product?
   - Is the price consistent with the user's other listings for similar products?
4. Write `listing-audit.md` with: a table of every product with its error and warning counts, then the top fixes ranked by impact (errors first, then missing facts, then search reach), each with the exact replacement text.
5. Report back the number of products checked, how many have errors, and the three fixes worth doing first.

## Making changes

Only on request, and one product at a time: show the old and new text and get a yes before calling `update_product` or any write tool. Gumroad's `tags` and `description` replace the whole field, so send the complete new value.

No em dashes in anything you write.
