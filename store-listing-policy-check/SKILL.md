---
name: store-listing-policy-check
description: Check a mobile app's Google Play and App Store listing text and images for problems that get them rejected before submitting, such as over-limit fields, other brands' names, ranking or "#1/best/free" claims, prices or emoji in the title, mentions of other platforms, claims the app's code doesn't support, keyword stuffing, and screenshots that don't show the real app. Use when the user is about to submit or update a listing, got a metadata rejection or policy warning, or asks whether the listing is OK.
---

# Store listing policy check

This is a review, not a rewrite. Report findings with the field, the exact text, the rule it breaks and a suggested fix. Change the files only if the user asks. For ranking and wording improvements, see `flutter-store-aso`.

Store policies change. The rules below are the stable core. If a finding depends on a detail (a limit, a newly banned phrase), say that the user should confirm it on the store's current policy page.

## 1. Collect the listing

```bash
ls store_listing fastlane/metadata/android/*/ fastlane/metadata/*/ 2>/dev/null
```
Read every text field for every locale (title/name, short description/subtitle, full description, keywords, promotional text, release notes) and look at every screenshot and graphic with the Read tool. If the listing only exists in the console, ask the user to paste it.

## 2. Limits

Count each field with `python3 -c "import sys; print(len(sys.stdin.read().strip()))" < file`. For text kept inside a markdown file, extract the section first.

| Field | Play | App Store |
|---|---|---|
| Title / Name | 30 | 30 |
| Short description / Subtitle | 80 | 30 |
| Full description | 4000 | 4000 |
| Keywords | n/a | 100 bytes |
| Promotional text | n/a | 170 |
| Release notes | 500 per language | 4000 |

## 3. Text rules: flag any match

Search case-insensitively across all fields and locales:
- **Rankings and superlatives without proof**: `best`, `#1`, `number one`, `top`, `leading`, `most popular`, `award` (unless a real award is named).
- **Price or promotion in the title, icon or short description**: `free`, `sale`, `% off`, `discount`, `no ads` in the title. Play bans these in title, icon and developer name. A factual "no ads" is fine in the description.
- **Calls to action or store mentions in the title**: `download now`, `install`, `new`, `update`, `Play Store`, `App Store`.
- **Emoji, emoticons, ALL CAPS words used for attention, or repeated punctuation** in the title and short description. Emoji in descriptions should be sparing.
- **Other brands and apps**: competitor names, `Uber`, `WhatsApp`, `Excel` and so on. Naming a real integration factually is fine ("Share to any chat app" rather than "Share to WhatsApp" unless there's a real integration). Platform owner trademarks: no "Android" in App Store text and no "iPhone" in Play text.
- **Keyword stuffing**: the same keyword 5+ times, keyword lists, lists of cities or currencies without context, or unrelated keywords. Count repeats of the top phrases.
- **Testimonials** that aren't attributed or can't be checked ("Users love it!").
- **App Store keyword field**: words repeated from the name or subtitle (wasted), spaces after commas, competitor names, and the word "app".
- **Release notes**: they should describe the changes, not advertise or ask for ratings.
- **Kids or Families claims** ("for kids") unless the app is in the Families programme.
- **Financial, medical or legal claims** ("saves you money", "accurate tax") without a basis.

## 4. Claims against the code

Every feature the listing names must exist in the current build. Check each one:
- Extract claims (features, "offline", "no account", "no ads", "no tracking", "X currencies", "export PDF", languages, platforms) into a list.
- Confirm each one in the code with `grep -rn` in `lib/` and `pubspec.yaml` (for example, count the currencies, and check there's no ad or analytics SDK, no `http` calls if it says offline, and that the export exists).
- Check the listing's data and privacy statements against the privacy policy and data safety answers (`flutter-privacy-policy`).

Report each claim as confirmed, false, or unclear, with the evidence.

## 5. Images

- Screenshots must show the **actual app UI**, with no mock features, no other platforms' status bars or device frames (no Android navigation bar in App Store images), and the right sizes (`flutter-store-screenshots`).
- No text that makes the price or ranking claims from step 3.
- Play feature graphic: no important text near the edges, because it gets cropped. Icon: no badges like "NEW" or "FREE".
- Check images for personal data: real names, phone numbers or emails in demo data.

## 6. Report

Group the findings:
1. **Will be rejected**: over-limit fields, banned terms in the title, other brands, false claims.
2. **Likely flagged**: superlatives, stuffing, unclear claims.
3. **Suggestions**: wasted keywords, weak first lines (pass these to `flutter-store-aso`).

End with "OK to submit" only if group 1 is empty, and remind the user that the stores' own review is the final word.
