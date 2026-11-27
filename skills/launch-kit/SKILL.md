---
name: launch-kit
description: Launch content for one digital product, with short social posts, a launch email, an optional discount code and a simple launch day checklist. Use when the user is launching or relaunching a product and asks for launch posts, an announcement email, a promo or a launch plan.
---

# Launch kit

## Before writing

1. Read `seller-profile.md` in the working folder if it exists, and any brand voice skill the user has installed.
2. Get the product facts: name, what it is, who it is for, price, store link, launch date, and whether there is an offer. Use the live product if a store is connected (Gumroad `get_product`). Never invent reviews, buyer counts or results.
3. Ask which channels the user posts on if you do not know. Default to Threads, Instagram, TikTok and one email.

## Write

Save everything in `launch-kit.md`:

1. **Hook lines:** five short opening lines that name the problem or the result, without hype.
2. **Posts:** one per channel, sized for it. Threads and Instagram captions under 500 characters with the link or "link in bio"; a TikTok script of 20 to 40 seconds with on-screen text and a shot list; an X or Bluesky post under 280 characters if asked.
3. **Launch email:** subject line, preview text and a body of under 200 words with one link.
4. **Offer (optional):** if the user wants a launch discount, propose a code, the amount, an end date and which product it covers.
5. **Checklist:** the listing passes the listing checker, the cover and preview images are uploaded, the link works in a private window, posts are scheduled, and a follow-up post is planned for day 3.

Run the listing checker on the posts and email to catch claims, em dashes and placeholders. Save them as a payhip-style listing (`{"platform": "payhip", "title": ..., "description": ...}`), which applies only the wording rules:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_listing.py" launch-copy.json
```

Ignore the thin-description warning for short posts.

## Discount codes

Create a code only when the user confirms the exact code, amount, end date and product. Then call the Gumroad connector's `create_discount_code` once. Never create a code without an end date unless the user asks for that.

## Rules

- No em dashes, income claims, guaranteed results, fake scarcity ("only 3 left" on a download) or invented social proof.
- A real deadline on a real discount is fine; say the date.
