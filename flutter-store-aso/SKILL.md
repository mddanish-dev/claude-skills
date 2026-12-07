---
name: flutter-store-aso
description: Improve a mobile app's store listing for search and conversion (ASO) on Google Play and the App Store, covering the title, short description/subtitle, keyword field, full description, screenshot captions, category and localized listings, within each store's limits and policies, and planning Play store listing experiments. Use when the user wants more installs or impressions, better store search ranking, keywords, a rewritten title or description, screenshot headline ideas, or to set up a listing A/B test.
---

# Store listing optimisation (ASO)

ASO has two parts: being **found** (search ranking from the title, keywords and description) and being **chosen** (icon, screenshots, first lines, rating). You can't see store search volumes or the app's console data. Ask the user for what they have (top search terms from Play Console → Store performance, App Store Connect → App Analytics, current install conversion rate) and say when a suggestion is a judgment rather than data.

## 1. Read the current listing and the app

```bash
ls store_listing fastlane/metadata 2>/dev/null; cat store_listing/listing.md 2>/dev/null
grep -n '^description:' pubspec.yaml
ls store_listing/screenshots 2>/dev/null
```
Also skim the main screens in `lib/` so every claim matches a real feature. Ask: target countries and languages, the main competitors the user knows, and what makes the app different.

## 2. Keyword research, without tools

1. List what a user would type: the problem ("split cab fare"), the activity ("carpool", "shared ride"), the outcome ("who owes who"), and synonyms or regional words ("cab", "taxi", "auto", "rideshare", "commute").
2. Group them into a **primary** phrase (in the title), **secondary** phrases (short description or subtitle and keywords), and **long-tail** phrases (description).
3. Check intent against the app. Don't target terms for features the app lacks ("Uber", "GPS tracking"), or other brands' names. Both are policy violations.

Mark these as candidates to check in the store's own search suggestions, which the user can type on a phone, and in console search-term reports.

## 3. Write the fields

| | Google Play | App Store |
|---|---|---|
| Title | 30. Indexed | Name 30. Indexed |
| Second line | Short description 80. Indexed | Subtitle 30. Indexed |
| Keywords | none (uses the description) | Keyword field 100. Hidden, comma-separated, no spaces |
| Description | 4000. **Indexed**: use the main phrases naturally 2–4 times | 4000. **Not indexed**: write only for conversion |

Rules:
- Title: `Brand: primary phrase` (for example "MeterSplit: Cab Fare Splitter"). No "best", "#1", "free", emoji, caps for emphasis, or prices. Play rejects these.
- App Store keywords: don't repeat words already in the name or subtitle, use singular forms (Apple matches plurals), and leave out "app" and the category name.
- First 1–3 lines of the description: they show before "more", so put the benefit there, not a welcome line.
- Description body: short sections with plain bullets, the real feature names, and privacy or offline selling points if true. Don't repeat keywords unnaturally, because Play penalises keyword stuffing.
- Count every field and report the counts (`python3 -c "print(len('''...'''))"`).

Give 2–3 options for the title and second line with the reasoning, and let the user choose.

## 4. Visuals and conversion

- Screenshot captions: the first two screenshots carry most of the weight. Lead with the main benefit in a few large words ("Split a fare in seconds"), and show one idea per screenshot. If the project generates screenshots, edit the captions there (`flutter-store-screenshots`).
- The icon must read at small sizes and stand out next to competitors' colours (`flutter-app-icon`).
- Ratings: suggest `flutter-in-app-review` if there are few ratings.
- Category and tags: pick where the user's competitors rank and where intent fits. Suggest alternatives.

## 5. Localize where it pays

Translate the listing (not just the app) for the target countries. Even English varies ("cab" vs "taxi"). Play supports custom listings per country. Keep each locale's limits and check that translated keywords are what locals actually search for. Recommend native review.

## 6. Test and measure

- Play **Store listing experiments**: test one thing at a time (icon, first screenshot, or short description), at 50/50, for at least 7 days, until Play reports a result. Write the variant and a hypothesis.
- App Store **Product Page Optimization**: up to 3 variants of icon or screenshots. Text can't be tested there.
- Change one thing per release, and note the date and change in the repository (for example `store_listing/aso-log.md`) so later changes in installs can be traced.

Save the final text in the repository's listing file (or fastlane metadata), not only in chat.
