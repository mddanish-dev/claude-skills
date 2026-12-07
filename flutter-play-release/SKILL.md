---
name: flutter-play-release
description: Prepare a Flutter app's Google Play release, covering building and checking the signed AAB, store listing text with character limits, graphics, the data safety form answers, content rating, target audience and the release track. Use when the user wants to publish or update an app on Google Play, fill in Play Console forms, write or check the store listing, or fix a Play Console rejection or warning.
---

# Google Play release for a Flutter app

You can't log into Play Console. Your job is to produce the build and the answers, files and text the user pastes in, and to check them against what the code actually does. Don't guess form answers that the code can't confirm; ask instead.

## 1. Build and check the bundle

Version bump and release notes come first (`flutter-version-bump`). Signing is covered by `flutter-release-signing`.

```bash
flutter build appbundle --release
AAB=build/app/outputs/bundle/release/app-release.aab
keytool -printcert -jarfile $AAB | grep -E 'Owner|SHA256'      # must not be CN=Android Debug
ls -lh $AAB
```
Then check:
- `targetSdk` meets Play's current minimum. Look up the current requirement rather than relying on memory, because it rises every year. Run `grep -rn targetSdk android/app/build.gradle*`; `flutter.targetSdkVersion` follows the Flutter SDK.
- Permissions in the merged manifest: plugins add their own. After a build, check `build/app/intermediates/merged_manifests/release/**/AndroidManifest.xml` (or `bundletool dump manifest --bundle $AAB`) for `uses-permission`. Each one must be explained in the data safety form, and some (SMS, call log, all-files access, exact alarms, background location, QUERY_ALL_PACKAGES) need a declaration form.
- With `isMinifyEnabled`, upload `build/app/outputs/mapping/release/mapping.txt` for readable crash traces (the AAB usually includes it). For Dart, `--obfuscate --split-debug-info=build/symbols` keeps symbols for `flutter symbolize`.

The `mobile-release-check` skill runs a broader rejection and security scan. Suggest it.

## 2. Store listing

Keep the text in the repository (for example `store_listing/listing.md`) and check the limits:

| Field | Limit |
|---|---|
| App name | 30 |
| Short description | 80 |
| Full description | 4000 |
| Release notes | 500 per language |

Count with `python3 -c "print(len(open(f).read().strip()))"` per field, and report the counts. Play policy rejects: keyword lists, "best/#1/top" claims without proof, other apps' names, emoji or caps used for attention in the title, and prices or promotions in the title.

Graphics: 512x512 icon (`flutter-app-icon`), 1024x500 feature graphic, and 2 to 8 phone screenshots (`flutter-store-screenshots`). Tablet screenshots are needed only to be featured on tablets.

## 3. Data safety form

Build the answers from evidence, not from the description:

```bash
grep -A200 '^dependencies:' pubspec.yaml | grep -E '^\s{2}[a-z_]+:' 
grep -rnE 'http|dio|firebase|analytics|crashlytics|sentry|admob|ads|location|contacts|camera|image_picker|file_picker|share' pubspec.yaml lib/ | head -40
```
For each SDK, find out what it collects (Firebase Analytics, Crashlytics and AdMob all collect device IDs or diagnostics, even when the app itself doesn't). Then write answers for each question:
- Does the app collect or share any of the listed data types? For each type: collected or shared, required or optional, purpose, and whether it's processed on the device only. Data that never leaves the device doesn't count as collected.
- Is data encrypted in transit? Can users request deletion?

Show the user the evidence for each answer. The privacy policy has to say the same thing (`flutter-privacy-policy`).

## 4. Other Play Console sections

Write short suggested answers, and flag anything uncertain:
- **Content rating** (IARC questionnaire): violence, user-generated content, sharing location, buying digital goods, gambling.
- **Target audience**: if under-13s are included, the Families policy applies, with strict SDK limits.
- **Ads**: yes or no, matching the SDKs found.
- **App access**: if parts need a login, provide test credentials. The user gives these; never invent them.
- **Privacy policy URL**: must be public HTTPS, not a PDF behind a login.
- **News / health / financial / government** declarations, if they apply.

## 5. Release track

A new developer account (personal) must run a closed test with enough testers for the required number of days before production. Check Play Console for the current rule. Otherwise, suggest internal testing → closed → production with a staged rollout (for example 20% → 50% → 100%), and check Android vitals between steps.

Finish with a checklist of what the user needs to do in Play Console and what is ready to paste, including file paths.
