---
name: flutter-app-store-release
description: Prepare a Flutter app's Apple App Store release, covering archive and upload, App Store Connect metadata and limits, App Privacy labels, export compliance, age rating, screenshots, TestFlight, and avoiding common App Review rejections (minimum functionality, login demo account, account deletion, purchases). Use when the user wants to publish or update an iOS app, fill in App Store Connect, submit for review, or fix an App Review rejection.
---

# App Store release for a Flutter app

You can't log into App Store Connect. Produce the build, the checked metadata and the answers, and let the user enter them. Base every answer on the code, and ask when the code can't say.

## 1. Before building

```bash
grep -n '^version:' pubspec.yaml                          # see flutter-version-bump
grep -n 'PRODUCT_BUNDLE_IDENTIFIER\|DEVELOPMENT_TEAM\|IPHONEOS_DEPLOYMENT_TARGET' ios/Runner.xcodeproj/project.pbxproj | sort -u
grep -n 'UsageDescription\|ITSAppUsesNonExemptEncryption\|UIRequiredDeviceCapabilities\|UISupportedInterfaceOrientations' ios/Runner/Info.plist
ls ios/Runner/PrivacyInfo.xcprivacy                        # see flutter-privacy-policy
```
- Every permission plugin needs a matching `NS…UsageDescription` that says **why**, in user terms. Generic text ("This app needs camera access") gets rejected. Check `pubspec.yaml` plugins for the permissions they need.
- `ITSAppUsesNonExemptEncryption` = `false` in Info.plist if the app only uses HTTPS or OS encryption, which skips the export compliance question on every build. Ask before setting it if the app has its own crypto.
- iPad: if `TARGETED_DEVICE_FAMILY` includes 2, App Review tests on iPad and iPad screenshots are required. If the UI isn't built for iPad, suggest iPhone only (`TARGETED_DEVICE_FAMILY = 1`).

## 2. Build and upload

```bash
flutter build ipa --release        # → build/ios/ipa/*.ipa and build/ios/archive/Runner.xcarchive
```
Upload with Transporter, Xcode Organizer (open the .xcarchive), `xcrun altool`, or `flutter-fastlane` (`upload_to_testflight`). Uploading is outward-facing, so confirm first. Signing errors: see `flutter-release-signing`.

## 3. Metadata limits

| Field | Limit |
|---|---|
| Name | 30 |
| Subtitle | 30 |
| Promotional text | 170 (changeable without review) |
| Description | 4000 |
| Keywords | 100 total, comma-separated, no spaces after commas, don't repeat words from the name |
| What's New | 4000 |

Count each and report. Support URL and privacy policy URL are required and must load publicly.

Screenshots: one 6.9" iPhone set (1320x2868 or 1290x2796) covers the phone sizes, plus a 13" iPad set if iPad is supported. See `flutter-store-screenshots`. No device frames that show other platforms, and no Android status bars.

## 4. App Privacy labels and age rating

Build the "Data Types" answers from the same evidence as the privacy policy (`flutter-privacy-policy`): for each type, whether it's linked to the user and used for tracking. Data that never leaves the device is "Data Not Collected". If any SDK tracks across apps (ad IDs), the app needs the ATT prompt (`app_tracking_transparency`) and `NSUserTrackingUsageDescription`.

Age rating questionnaire: draft answers from the content (user-generated content, web access, gambling, medical, and so on).

## 5. Common rejections to check before submitting

- **4.2 Minimum functionality**: a thin web-view wrapper, or an app that looks unfinished.
- **2.1 App completeness**: crashes, placeholder text, broken links, a login wall without a **demo account** in App Review notes. The user supplies the account; never make one up.
- **5.1.1(v) Account deletion**: if the app creates accounts, deletion must be possible in the app.
- **4.8 Sign in with Apple**: required if the app offers third-party social login (with exceptions).
- **3.1.1 In-app purchase**: digital goods must use IAP, and there can be no links to outside payment unless the storefront allows it.
- **2.3 Accurate metadata**: screenshots must show the real app, and there can be no mention of Android or other platforms.
- **5.1.2 Data use**: permission prompts must match real use.

## 6. TestFlight and release

Internal testers get builds right away. External testing needs a short beta review. When submitting: choose manual or automatic release, phased release for updates (7 days), and fill in the review notes (how to reach the main features, demo account). Finish with a checklist of what the user enters in App Store Connect and the file paths of everything ready to paste.
