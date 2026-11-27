---
name: sync-listings
description: Compare the same digital products across Gumroad, Etsy, Shopify and Payhip and flag price differences, name drift, unpublished copies, description drift and products missing from a store. Use when the user asks whether their stores match, to sync listings, or to find products they forgot to list somewhere.
---

# Sync listings

## Build the catalog

Collect every product from each store the user sells on into `catalog.json` (format in `references/listing-format.md`):

- **Gumroad:** `list_products` (page with `next_cursor`). It returns id, name, price_cents, currency, published and url. Call `get_product` too if the user wants descriptions compared.
- **Shopify:** read products, prices and status with the Shopify connector.
- **Etsy and Payhip:** ask for the store's CSV export, or a pasted list of name and price. Do not scrape the stores.

Skip bundles unless the user asks for them. Ask which stores every product should be on; if they do not say, compare only.

## Steps

1. Match products across stores and flag drift, following "Matching products across stores" and "Drift to flag" in `references/listing-format.md`. Save the result as `sync-report.md`: the number of products and how many are in sync, then one section per product that needs attention, listing where it is sold and each problem.
2. Check the matches. If two different products were paired, or one product was not paired because its names differ a lot, set the same `"group"` value on the right entries and redo the comparison.
3. Report: how many products are in sync, then each problem with the fix. For a price difference, ask which price is right rather than picking one; a different price on Etsy can be deliberate because of its fees.

## Making changes

Only on request, one store and one product at a time, with the change shown and confirmed first. Write only through a connected store tool (Gumroad `update_product`, the Shopify connector). For Etsy and Payhip, give the user the exact values to paste.

No em dashes in anything you write.
