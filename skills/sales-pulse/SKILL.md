---
name: sales-pulse
description: Weekly sales summary for a digital product seller across Gumroad, Shopify, Etsy and Payhip, showing revenue against the previous period, what is selling, what stalled and which listing to work on next. Use when the user asks how sales are going, for a weekly sales report, or which products are or are not selling.
---

# Sales pulse

## Get the numbers

Default window: the last 7 days against the 7 days before, ending today. Use the user's window if they give one.

- **Gumroad:** use `get_sales_totals`, broken down by product, once for the current window and once for the previous one. Each product becomes a pre-totaled row marked current or previous. For the "stalled" check, use `list_sales` for paid sales from the last 90 days, and add each sale as a dated row. These revenue totals are before fees, and the summary should say that.
- **Shopify:** sales by product for the same windows from the Shopify connector's analytics.
- **Etsy and Payhip:** ask for a CSV export of orders for the period.

Save the rows in the sales file described in `references/listing-format.md`. Use one currency.

## Steps

1. Work out the summary as described under "Working out the pulse" in `references/listing-format.md` and save it as `sales-pulse.md`. Pre-totaled rows feed the revenue table; dated rows feed the stalled list. If you only have one kind, say which part of the report is missing.
2. Add a short "What to do this week" section to `sales-pulse.md`: one action for the biggest drop or a stalled product (usually a listing audit), and one for the best seller (a bundle, an upsell or a launch post).
3. Reply with the headline revenue and change, the top product, anything stalled, and the one action you would take first.

This skill only reads. It never changes prices, products or discounts.

No em dashes in anything you write.
