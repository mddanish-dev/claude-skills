---
name: flutter-privacy-policy
description: Write or update a Flutter app's privacy policy so it matches what the app and its packages really collect, check it against the code, Play data safety answers and Apple privacy labels, and add the iOS PrivacyInfo.xcprivacy manifest. Use when the user needs a privacy policy, adds an SDK or permission, changes features the policy mentions, gets a store rejection about privacy, or asks whether the policy is still accurate.
---

# Privacy policy that matches the app

A privacy policy is a statement about the app, so every claim in it must be backed by the code. This is not legal advice. For apps that handle health, financial, children's data, or users in GDPR/CCPA regions at scale, tell the user to have a lawyer review it.

## 1. Find the policy and the facts

```bash
ls store_listing/*privacy* docs/*privacy* web/*privacy* 2>/dev/null; grep -rli 'privacy policy' --include='*.html' --include='*.md' . | grep -v build/
grep -A200 '^dependencies:' pubspec.yaml | grep -E '^\s{2}[a-z_]+:'
grep -rn 'uses-permission' android/app/src/*/AndroidManifest.xml
grep -n 'UsageDescription' ios/Runner/Info.plist
grep -rnE "Uri\.parse|http|dio|WebSocket|firebase|analytics|crash|sentry|ads|location|contacts|camera|photo|microphone|share|backup|allowBackup" lib/ android/app/src/main/AndroidManifest.xml | head -50
ls ios/Runner/PrivacyInfo.xcprivacy 2>/dev/null
```

Build a table of each data type, where it comes from (a file or package), whether it leaves the device, who receives it, and why. Include what plugins do on their own. For example, Firebase collects an installation ID, Crashlytics collects crash data, and AdMob collects the advertising ID.

## 2. Check the policy against the code

Read the whole policy, then list each claim that is:
- **False**: says "no internet", but the app makes HTTP calls; says "no analytics", but an analytics SDK is present.
- **Missing**: a permission, SDK or data flow the policy doesn't mention.
- **Stale**: names screens, tabs, features or platforms that changed (for example a setting that moved to another screen, or "Android" only when the app ships on iOS too). Check feature references with `grep` in `lib/`.
- **Inconsistent** with the store listing, the Play data safety answers or the Apple App Privacy labels.

Report the list before editing, with file and line for each piece of evidence.

## 3. Write or update

Keep the existing format and style. A policy should cover:
1. A one-paragraph summary in plain words.
2. Who publishes the app (the developer or company name as the user gives it).
3. What is collected, both what the user enters and what is collected automatically, and for each item, why and where it goes.
4. Third parties and SDKs, with links to their policies.
5. Device permissions and what each is used for.
6. Sharing, exports and backups that the user starts.
7. Retention and deletion: how users delete their data, and whether account deletion is in the app. Both stores require in-app account deletion if accounts exist.
8. Children.
9. Changes, with a "Last updated" date. Set it to today when the content changes.
10. A contact email, which the user must give. Don't invent one.

Don't promise anything the code doesn't do ("we use industry-standard encryption") without evidence.

## 4. iOS privacy manifest

If the app ships on iOS, Apple requires `ios/Runner/PrivacyInfo.xcprivacy` when the app or its code uses "required reason" APIs: UserDefaults (which `shared_preferences` uses), file timestamps, system boot time, disk space. Most plugins include their own manifest. The app target still needs one for its own use and for any tracking or collected-data declarations.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>NSPrivacyTracking</key><false/>
  <key>NSPrivacyTrackingDomains</key><array/>
  <key>NSPrivacyCollectedDataTypes</key><array/>
  <key>NSPrivacyAccessedAPITypes</key><array>
    <dict>
      <key>NSPrivacyAccessedAPIType</key><string>NSPrivacyAccessedAPICategoryUserDefaults</string>
      <key>NSPrivacyAccessedAPITypeReasons</key><array><string>CA92.1</string></array>
    </dict>
  </array>
</dict></plist>
```
Fill it in from step 1. The file must be added to the Runner target in Xcode (Copy Bundle Resources) to be included, so tell the user to drag it into the project or confirm it's listed in `project.pbxproj`.

## 5. Publish

The store needs a public HTTPS URL. If the policy is an HTML file in the repository, suggest GitHub Pages or the user's existing site, and check the link opens without a login. After changing the policy, remind the user to update the Play data safety form and App Privacy labels if the facts changed (`flutter-play-release`).
