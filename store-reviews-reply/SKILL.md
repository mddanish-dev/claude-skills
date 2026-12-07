---
name: store-reviews-reply
description: Draft replies to Google Play and App Store user reviews that are checked against the app's code and release notes, sort the reviews into bugs, how-to questions, feature requests and praise, turn them into issues, and write follow-up replies when a later release fixes what a reviewer reported. Works from reviews pasted into the chat or a Play Console reviews CSV. Use when the user wants to reply to reviews, go through recent reviews, find out what users complain about, or tell reviewers that a fix has shipped.
---

# Replying to store reviews

You can't log into the consoles, and **you never post replies**. The user brings the reviews in, you draft and sort, and the user reviews and posts each reply. Replies are public and attached to the developer's name.

## 1. Get the reviews

Ask for whichever is easiest:
- **Pasted text** from Play Console (Ratings and reviews → Reviews) or App Store Connect (Ratings and Reviews). This works best for a handful of reviews.
- **Play CSV**: Play Console → Download reports → Reviews, one file per month. These files are **UTF-16** encoded, so read them with Python: `csv.DictReader(open(p, encoding='utf-16'))`. Useful columns: `Star Rating`, `Review Text`, `Review Title`, `Reviewer Language`, `App Version Name`, `Device`, `Review Submit Date and Time`, `Developer Reply Text`, `Review Link`. Skip reviews that already have a reply, unless the user wants follow-ups (step 6).
- **App Store**: there's no CSV, so use pasted text. If the user has an App Store Connect API key (see `flutter-fastlane`), a script can fetch `customerReviews`. Write it only if asked, and never read or print the key.

Suggest a place to keep the files, such as `store_listing/reviews/<yyyy-mm>.csv`. Reviews contain other people's names and words, so ask whether the folder should be gitignored, especially if the repository is public.

## 2. Learn the current app before replying

```bash
grep -n '^version:' pubspec.yaml
ls store_listing/release-notes.md CHANGELOG.md 2>/dev/null
git log --oneline -20
```
Skim the screens in `lib/` so you know where each feature is and what each one is called in the UI. A reply that says "go to Settings" must be right for the **current** release.

## 3. Sort each review

For each review, decide:
- **Type**: bug, how-to question (the feature exists), feature request, or praise. Also flag spam or abuse.
- **Evidence**: look up the claim in the code.
  - Bug: find the likely code path (grep the screen, action or error message). Check whether a later version or unreleased commit already fixed it (`git log -S`, release notes). Note the review's app version and device.
  - How-to: find the real path in the UI, with the exact labels.
  - Request: check whether it already exists. If it does, the problem is that people can't find it, not that it's missing.
- **Priority**: crashes and data loss first, then bugs that block the main use, then confusion that comes up again and again, then requests.

## 4. Draft replies

Rules for every reply:
- **Length**: Play allows **350 characters**, and the App Store allows much more but keep it short. Count each reply and show the count.
- **Language**: reply in the reviewer's language.
- **Voice**: thank them, address the specific point, and keep it short and human. Use the app's name. No copy-pasted templates that ignore what the reviewer said, and no arguing or blaming the user.
- **Accuracy**: give only steps that exist in the current build. Don't promise dates or features ("coming next week"). Say "it's on our list" only if it is.
- **Privacy**: never repeat personal data from the review, and never ask for any in public. Point to a support email (the user provides it; don't invent one) for details.
- **Rules**: don't offer rewards or anything else for changing a rating, and don't ask for 5 stars. You may invite them to update the review once a fix ships.
- **Bugs**: apologise, say whether it's fixed (and in which version) or being looked at, and give a workaround if there is one.

Present the results as a table: stars, a short quote from the review, type, draft reply, character count, and notes (evidence, file:line, duplicates). Group reviews that need the user's decision (for example "should we promise this feature?") at the top.

## 5. Turn feedback into work

After the replies, summarise:
- **Bugs**, each with steps from the review, the version and device, the suspected code location and a count of reports. Offer to write them to `store_listing/reviews/issues.md`, or as GitHub issues if `gh` is installed and the user agrees, or to start a fix.
- **Hard-to-find features**, with how many people asked. Suggest a UI change, or a listing or screenshot change (`flutter-store-aso`, `store-listing-sync`).
- **Requests**, ranked by how many people asked.
- **Trends**: compare with the previous month's file if there is one, for example ratings by app version, or a new complaint after a release.

## 6. Follow-ups after a release

When the user ships a version, or asks "which reviews does 1.2.0 fix?":
1. Read the release notes and the commits since the previous release (`flutter-version-bump`).
2. Match them to earlier bug and request reviews (from the saved files or `issues.md`).
3. Draft follow-up replies: "Thanks for reporting this. It's fixed in 1.2.0. Please update, and let us know how it works." Updating a reply notifies the reviewer on Play.

## 7. Posting

The user posts each reply in the console. Remind them that Play replies can be edited later, and that the reviewer can see them right away.

If the user later wants this automated: the Google Play Developer API (`reviews.list` and `reviews.reply`) can use the fastlane service account. Write a script that **only posts replies the user has approved** in a file, never directly from a draft, and confirm before each run.
