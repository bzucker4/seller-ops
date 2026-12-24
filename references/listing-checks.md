# Listing checks

The checks every skill in this plugin runs on listing text before showing it to the user. Apply all of them, to every text field of every listing (title, summary, description, tags, SEO fields, receipt text, alt titles, image brief), and to launch posts and emails for the wording rules.

Count characters exactly. If a calculation tool is available, count lengths with it rather than by eye; otherwise count carefully and say the counts are by hand.

Each finding has a level:

- **error:** must be fixed before the listing is published.
- **warn:** worth fixing; the user may keep it with a reason.

## Limits by platform

Sources and dates are in `references/platforms.md`.

| Check | Level | Etsy | Gumroad | Shopify | Payhip |
|---|---|---|---|---|---|
| TITLE-EMPTY: no title or product name | error | yes | yes | yes | yes |
| TITLE-LONG: title over the limit | error | 140 | 255 | 255 | none |
| TITLE-SEO: title long enough to be cut off in search | warn | over 120 | none | over 60 | none |
| TITLE-CAPS: whole title in capitals and over 10 characters | warn | yes | yes | yes | yes |
| TITLE-STUFFED: a word over 3 letters used 3 or more times in the title | warn | yes | no | no | no |
| TAGS-COUNT: more tags than allowed | error | 13 | 10 | 250 | none |
| TAG-LONG: a tag over the length limit | error | 20 | 20 | 255 | none |
| TAG-SHORT: a tag under the minimum | error | 1 | 2 | 1 | none |
| TAG-CHARS: a tag with anything but letters, numbers, spaces, `'` and `-`, or starting with `'` or `-` | error | yes | no | no | no |
| TAG-DUPE: the same tag twice, ignoring case and outer spaces | error on Etsy, warn elsewhere | yes | yes | yes | yes |
| TAGS-UNUSED: fewer than 13 tags | warn | yes | no | no | no |
| SEO-TITLE-LONG: SEO title over 70 | error | no | no | yes | no |
| SEO-DESCRIPTION-LONG: SEO description over 320 | error | no | no | yes | no |
| RECEIPT-LONG: receipt message over 500 | error | no | yes | no | no |
| BUTTON-LONG: receipt button text over 26 | error | no | yes | no | no |
| DESC-EMPTY: no description | warn | yes | yes | yes | yes |
| DESC-THIN: description under 300 characters once HTML tags are removed | warn | yes | yes | yes | yes |

Skip DESC-THIN for short launch posts and emails.

## Wording rules on every platform

| Check | Level | Flag |
|---|---|---|
| EM-DASH | error | Any em dash (the long dash). Use a comma, colon or period. |
| PLACEHOLDER | error | Any `[CONFIRM: ...]` placeholder left in. |
| CLAIM-INCOME | error | Income or earnings claims: "make $500 a week", "earn 5k a month", passive income, six-figure, 7-figure, financial freedom, get rich. |
| CLAIM-GUARANTEE | error | Guaranteed outcomes: "guarantee", "guaranteed", "guarantees". A money-back or refund guarantee is fine. |
| CLAIM-HEALTH | error | Medical or therapy claims: cures, heals, treats, reverses, clinically proven or doctor-approved, near anxiety, depression, trauma, PTSD, ADHD, insomnia, disease, illness, pain, cancer or a disorder; "is therapy"; "replaces therapy, a therapist or your doctor". |
| CLAIM-PREDICT | warn | Promises about the future: "will manifest", "will attract", "will bring you", "will change your life", "guaranteed to manifest". |
| URGENCY | warn | Scarcity a digital product cannot have: "only 3 left", "only 5 copies remaining", selling fast, almost sold out, last chance. A real end date on a real discount is fine. |
| SOCIAL-PROOF | warn | Review or ranking claims: "#1", best seller, "2,000 happy customers", "500 sales", 5-star. Keep only if true and current. |
| TRADEMARK | warn | A trademarked name used as a word on its own: disney, marvel, pokemon, harry potter, hogwarts, star wars, taylor swift, nintendo, barbie, lego, hello kitty, nfl, nba, mlb, louis vuitton, chanel, gucci, plus any watch terms in `seller-profile.md`. Remove unless the seller is licensed. |

**Honest disclaimers pass.** Do not flag a claim phrase when a negation comes shortly before it in the same sentence (not, no, never, isn't, doesn't, without, nor). "This is not therapy", "no guaranteed results" and "does not cure anxiety" are fine and often wanted.

Report one finding per rule per field, quoting the phrase that triggered it.

## The report

Write the result as Markdown:

```
# Listing check: <product>

**Ready to publish** (0 errors, 2 warnings)
or
**Fix the errors before publishing** (3 errors, 1 warning)

| Platform | Level | Check | Field | Detail |
|---|---|---|---|---|
| etsy | error | TAG-LONG | tags[4] | 'digital planner printable' is 25 characters; the limit is 20 |

Checks limits and wording only. It cannot tell whether keywords will rank.
```

Sort by platform, then errors before warnings. After fixing, check again from the top until there are no errors.
