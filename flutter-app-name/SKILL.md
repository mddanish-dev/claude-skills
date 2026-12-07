---
name: flutter-app-name
description: Show or change the name a Flutter app shows under its icon on Android and iOS, with a different name for debug and release (for example "MyApp Dev" for debug builds). Use when the user asks where the app name / display name / launcher label is set, wants to rename the app, or wants debug and release builds to be told apart on the home screen.
---

# Flutter app display name per build type

The launcher name is not in `pubspec.yaml` (its `name:` is the Dart package name and must not change). It lives in the Android manifest and the iOS Info.plist. Change both unless the user names one platform.

## 1. Show the current setup

From the Flutter project root:

```bash
G=$(ls android/app/build.gradle.kts android/app/build.gradle 2>/dev/null | head -1)
grep -n 'android:label' android/app/src/main/AndroidManifest.xml
grep -n 'manifestPlaceholders\|resValue' "$G"
ls android/app/src/*/res/values/strings.xml 2>/dev/null
grep -nA1 'CFBundleDisplayName\|CFBundleName' ios/Runner/Info.plist
awk '/APP_DISPLAY_NAME|INFOPLIST_KEY_CFBundleDisplayName/{v=$0; ln=NR} /^\t\t\tname = (Debug|Release|Profile);/ && v {print ln": "$3" -> "v; v=""}' ios/Runner.xcodeproj/project.pbxproj | tr -s '\t '
```

Report what each platform and config shows now. Confirm the release and debug names if the user didn't give both.

## 2. Android

Use a manifest placeholder. This avoids per-build-type `strings.xml` files.

`AndroidManifest.xml`:
```xml
<application android:label="${appName}" ...>
```

`build.gradle.kts`:
```kotlin
defaultConfig {
    manifestPlaceholders["appName"] = "MyApp"          // release and profile
}
buildTypes {
    debug {
        manifestPlaceholders["appName"] = "MyApp Dev"
    }
}
```
In Groovy use `manifestPlaceholders = [appName: "MyApp"]` in `defaultConfig` and `manifestPlaceholders += [appName: "MyApp Dev"]` in `debug`, because `=` there would wipe the other placeholders.

If the label is already `@string/app_name` and the project has localized `strings.xml` files, keep that approach instead: add `src/debug/res/values/strings.xml` with the debug name.

## 3. iOS

1. In `ios/Runner/Info.plist`, set
   ```xml
   <key>CFBundleDisplayName</key>
   <string>$(APP_DISPLAY_NAME)</string>
   ```
2. In `ios/Runner.xcodeproj/project.pbxproj`, add `APP_DISPLAY_NAME = "MyApp Dev";` to the Runner target's **Debug** buildSettings, and `APP_DISPLAY_NAME = MyApp;` to **Release** and **Profile**. Use the Edit tool with surrounding text so the RunnerTests target and project-level configs aren't touched. Quote values that contain spaces.

Leave `CFBundleName` alone unless the user wants it changed. It's the short name that shows in a few system places and has a 15-character limit.

The home screen truncates names around 12 characters on both platforms, so warn the user if a name is longer.

## 4. Things to check

- Text inside the app: `MaterialApp(title:)`, about screens, and `package_info_plus` `appName` show the same name. Search for the old name with `grep -rn "<old name>" lib/` and ask before changing it.
- Store listing names are set in Play Console and App Store Connect, not in code.
- Localized names: Android uses `values-xx/strings.xml`, iOS uses `InfoPlist.strings` per `.lproj`. Only change them if they exist.

## 5. Verify

Re-run step 1. If the user agrees to a build:
```bash
flutter build apk --debug
"$ANDROID_HOME"/build-tools/*/aapt dump badging build/app/outputs/flutter-apk/app-debug.apk | grep application-label
flutter build ios --debug --no-codesign
/usr/libexec/PlistBuddy -c 'Print CFBundleDisplayName' build/ios/iphoneos/Runner.app/Info.plist
```
