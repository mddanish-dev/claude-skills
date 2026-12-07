---
name: flutter-bundle-id
description: Show or change the Android applicationId and iOS bundle identifier of a Flutter app, separately for debug and release (and profile), so a dev build can sit next to the store build. Use when the user asks where the bundle ID / package name / application ID is set, wants a ".debug" or ".dev" suffix, wants different IDs per build type, or wants to rename the app's ID on Android, iOS or both.
---

# Flutter bundle identifier per build type

Android and iOS store the app ID in different places. Change both unless the user names only one platform.

## 1. Show the current setup first

Run from the Flutter project root:

```bash
# Android (Kotlin DSL or Groovy)
G=$(ls android/app/build.gradle.kts android/app/build.gradle 2>/dev/null | head -1)
grep -nE 'namespace|applicationId|applicationIdSuffix|buildTypes|productFlavors|(debug|release|profile) *\{' "$G"

# iOS: each PRODUCT_BUNDLE_IDENTIFIER line is followed (a few lines later) by "name = <Config>;"
awk '/PRODUCT_BUNDLE_IDENTIFIER/{id=$0; ln=NR} /^\t\t\tname = (Debug|Release|Profile);/ && id {print ln": "$3" -> "id; id=""}' ios/Runner.xcodeproj/project.pbxproj | tr -s '\t '
grep -n PRODUCT_BUNDLE_IDENTIFIER ios/Flutter/*.xcconfig 2>/dev/null
```

Ignore the `RunnerTests` IDs: they belong to the test target. Report a table of platform, config and ID to the user before editing, and confirm the target IDs if they did not give them.

If the project uses `productFlavors` (Android) or custom schemes/configs like `Debug-dev` (iOS), it uses flavors: apply the same steps per flavor and per config, and don't add a second mechanism on top.

## 2. Android: `android/app/build.gradle(.kts)`

- Release ID = `defaultConfig.applicationId`.
- Debug ID = that plus `applicationIdSuffix` in `buildTypes.debug`.
- Leave `namespace` alone. It is the Kotlin/Java package and doesn't have to match the app ID. Changing it means moving `MainActivity`.

Kotlin DSL:
```kotlin
defaultConfig {
    applicationId = "com.example.app"
}
buildTypes {
    debug {
        applicationIdSuffix = ".debug"
        manifestPlaceholders["appName"] = "App Dev"   // optional, only if the manifest uses ${appName}
    }
    release { /* keep the existing signingConfig */ }
}
```
In Groovy, use `applicationIdSuffix ".debug"` with no `=`. If you add `manifestPlaceholders`, set the key in **both** build types (or in `defaultConfig`), otherwise the build fails on the missing placeholder.

## 3. iOS: `ios/Runner.xcodeproj/project.pbxproj`

The Runner target has one `PRODUCT_BUNDLE_IDENTIFIER` per configuration (Debug, Release, Profile). Edit only the Runner lines that step 1 mapped to each config. Use the Edit tool with enough surrounding text to be unique. Don't run a blind sed, because the RunnerTests lines share the prefix.

- Debug → `com.example.app.debug`
- Release and Profile → `com.example.app` (Profile is a release-mode build, so keep it on the store ID unless asked)
- If the RunnerTests IDs were derived from the old base ID, update them to `<new base>.RunnerTests`.

Optional: to show a different home-screen name for debug, set `INFOPLIST_KEY_CFBundleDisplayName`, or point `CFBundleDisplayName` in `Info.plist` at a build setting that differs per config.

Hardcoded pbxproj values override `ios/Flutter/*.xcconfig`. If the user wants the ID in xcconfig files, add `PRODUCT_BUNDLE_IDENTIFIER=...` to `Debug.xcconfig` / `Release.xcconfig` **and** delete the Runner lines from the pbxproj.

Extensions (widgets, notification service, share): their IDs must be prefixed by the app's ID, so give their Debug configs the same suffix.

## 4. Things that are keyed to the ID

Check for these and tell the user what they need to do. Don't invent config files.

- Firebase: `android/app/google-services.json` must contain a client whose `package_name` matches each Android ID. iOS needs a `GoogleService-Info.plist` per ID, chosen at build time. Look for `firebase_options.dart` / `flutterfire configure`.
- iOS signing: the new ID needs its own App ID/provisioning profile. Automatic signing handles this for debug.
- Google/Apple sign-in, deep links (`assetlinks.json`, `apple-app-site-association`), push certificates, Play/App Store listings. **Never change the release ID of an app that is already published.** The stores treat it as a new app, so warn the user if they ask to.

## 5. Verify

Re-run the step 1 commands and show the result. If the user agrees to a build:
```bash
flutter build apk --debug
"$ANDROID_HOME"/build-tools/*/aapt dump badging build/app/outputs/flutter-apk/app-debug.apk | grep package
flutter build ios --debug --no-codesign
/usr/libexec/PlistBuddy -c 'Print CFBundleIdentifier' build/ios/iphoneos/Runner.app/Info.plist
```
