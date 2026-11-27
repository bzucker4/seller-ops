---
name: sales-pulse
description: Weekly sales summary for a digital product seller across Gumroad, Shopify, Etsy and Payhip, showing revenue against the previous period, what is selling, what stalled and which listing to work on next. Use when the user asks how sales are going, for a weekly sales report, or which products are or are not selling.
---

# Sales pulse

## Get the numbers

Default window: the last 7 days against the 7 days before, ending today. Use the user's window if they give one.

- **Gumroad:** `get_sales_totals` with `breakdown: "product"` twice, once for the current window and once for the previous one. Each product row becomes a pre-totaled row with `period` set to `current` or `previous`. For the "stalled" check, call `list_sales` with `payment: "paid"` and an `after` date 90 days back, and add each sale as a dated row. Revenue from `get_sales_totals` is before fees; say so.
- **Shopify:** sales by product for the same windows from the Shopify connector's analytics.
- **Etsy and Payhip:** ask for a CSV export of orders for the period.

Write everything into `sales.json` (format in `references/listing-format.md`). Use one currency.

## Steps

1. Run the summary:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sales_pulse.py" sales.json --days 7 --md sales-pulse.md
   ```

   Pre-totaled rows feed the revenue table; dated rows feed the stalled list. If you only have one kind, say which part of the report is missing.
2. Add a short "What to do this week" section to `sales-pulse.md`: one action for the biggest drop or a stalled product (usually run the listing-audit skill on it), and one for the best seller (a bundle, an upsell or a launch post).
3. Reply with the headline revenue and change, the top product, anything stalled, and the one action you would take first.

This skill only reads. It never changes prices, products or discounts.

No em dashes in anything you write.
