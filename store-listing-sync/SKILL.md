---
name: store-listing-sync
description: Keep one source of truth for an app's store listing and public text (a listing file in the repo) and generate or check the Play fields, App Store fields, fastlane metadata, website copy and in-app strings from it, reporting where the copies have drifted apart, such as features described differently, stale screen names, mismatched privacy statements, or old version numbers. Use when the user edits the listing or app text, wants fastlane metadata generated, asks whether the listing, website and privacy policy agree, or after a feature moves or is renamed.
---

# Store listing sync

The same facts about the app appear in many places: the Play listing, the App Store listing, release notes, fastlane metadata, the website, the privacy policy, the support FAQ, and text inside the app (onboarding, settings, about). When a feature changes, some copies get updated and others don't. This skill picks one source, generates what can be generated, and checks the rest.

## 1. Find every copy

```bash
ls store_listing fastlane/metadata docs site 2>/dev/null
find . -path ./build -prune -o \( -name '*.md' -o -name '*.txt' -o -name '*.html' \) -print | grep -iE 'listing|store|metadata|privacy|support|release|changelog|docs/' | grep -v node_modules
grep -n '^description:' pubspec.yaml
```
List each file with what it contains and whether it's a **source** (written by hand) or **generated**. If two hand-written files cover the same field, that's the first problem to report.

## 2. Pick the source

Suggest one listing file as the source, and use the one that already exists (for example `store_listing/listing.md`). It should hold, for each locale, clearly separated sections:

```markdown
## App name (max 30)
## Short description (max 80)          ← Play
## Subtitle (max 30)                   ← App Store
## Keywords (max 100)                  ← App Store
## Promotional text (max 170)          ← App Store
## Full description (max 4000)
```
Keep the existing section headings if the file has them, and add only the missing ones, after asking the user. The privacy policy and release notes stay as separate source files. This skill checks them but doesn't merge them.

## 3. Generate (only what's generated)

If the project uses fastlane (or wants to), write a small script, for example `store_listing/tool/sync_metadata.py` (standard library only), that reads the sections and writes:
- `fastlane/metadata/android/<locale>/title.txt`, `short_description.txt`, `full_description.txt`, and `changelogs/<versionCode>.txt` from the release notes block
- `fastlane/metadata/<locale>/name.txt`, `subtitle.txt`, `keywords.txt`, `promotional_text.txt`, `description.txt`, `release_notes.txt` for the App Store

The script must fail with a clear message if any field is over its limit or missing. Mark generated files with a note in the README (not inside the .txt files, because stores would publish the note). Run it, then show `git status`.

Don't generate HTML for the website from the listing unless the user asks. Website copy is usually shorter, so check it in step 4 instead.

## 4. Check for drift

Compare **facts**, not wording. Build a table of facts from the source and the code, then look for each one in every other copy:

| Kind of fact | Example | Where to check |
|---|---|---|
| Where a feature is in the UI | "Clear all rides in Settings" | privacy policy, support FAQ, website, in-app help text |
| Counts | "Over 30 currencies" | listing, website, release notes, the real count in `lib/` |
| Privacy claims | "no internet", "no tracking", "no account" | listing, policy, data safety answers, website, `pubspec.yaml` and the manifest |
| Platforms | "Android" only vs Android and iOS | policy, website, listing |
| Names | app name, feature names, tab names | everything, plus the labels in `lib/` |
| Version | "Version 1.1" | website, support page, `pubspec.yaml` |
| Contact and URLs | support email, policy URL | listing, policy, website, the in-app settings links |

To find screen and tab names in the code, `grep -rn` for the label strings in `lib/` (or the ARB files). For each copy that disagrees, report: the file and line, what it says, what the source or code says, and the fix.

Also check the **dates**. If a copy's content changed, its "Last updated" date should be on or after that change (`git log -1 --format=%cs -- <file>`).

## 5. Fix and keep it synced

- Fix drift in the copies that are **not** the source, after showing the user the list. If the source itself is wrong (the code moved on), fix the source first, then regenerate.
- Privacy policy edits: also update its "Last updated" date and follow `flutter-privacy-policy`.
- Offer, but don't add without asking, a CI step (`flutter-ci`) that runs the sync script and fails if the generated files differ (`git diff --exit-code fastlane/metadata`).
- Suggest running this skill after any feature rename or move, and before every release (`flutter-version-bump`, `store-listing-policy-check`).
