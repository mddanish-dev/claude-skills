---
name: flutter-flavors
description: Add build flavors (such as dev, staging and prod) to a Flutter app, each with its own app ID, display name, icon, API config and Firebase project, on Android (productFlavors) and iOS (schemes and build configurations). Use when the user wants dev/staging/prod builds, separate environments, multiple app variants or white-label builds, or wants more than the debug/release split.
---

# Flutter flavors

Flavors are a step up from the debug/release split covered by `flutter-bundle-id` and `flutter-app-name`. Use them only when the user needs more than two variants, or needs a release-mode build that isn't prod (for example a staging build for testers). Otherwise, suggest the simpler split.

Confirm the flavor names and, for each one, its app ID suffix, display name, and whether it has its own Firebase project or backend URL.

## 1. Check the current state

```bash
G=$(ls android/app/build.gradle.kts android/app/build.gradle 2>/dev/null | head -1)
grep -n 'flavorDimensions\|productFlavors\|applicationIdSuffix\|manifestPlaceholders' "$G"
ls ios/Runner.xcodeproj/xcshareddata/xcschemes/
grep -n '^\s*name = ' ios/Runner.xcodeproj/project.pbxproj | sort | uniq -c
ls lib/main*.dart; grep -rn 'flavor\|appFlavor\|String.fromEnvironment' lib/ | head
ls android/app/src/*/google-services.json ios/*/GoogleService-Info.plist ios/config 2>/dev/null
```

## 2. Android

```kotlin
android {
    flavorDimensions += "env"
    productFlavors {
        create("dev")     { dimension = "env"; applicationIdSuffix = ".dev";     manifestPlaceholders["appName"] = "MyApp Dev" }
        create("staging") { dimension = "env"; applicationIdSuffix = ".staging"; manifestPlaceholders["appName"] = "MyApp Staging" }
        create("prod")    { dimension = "env";                                   manifestPlaceholders["appName"] = "MyApp" }
    }
}
```
Groovy: `flavorDimensions "env"` and `productFlavors { dev { dimension "env"; applicationIdSuffix ".dev" } ... }`.

If there's already a debug `applicationIdSuffix`, decide with the user whether to keep it (giving `.dev.debug`) or drop it.

Each flavor can have its own files under `android/app/src/<flavor>/`: `res/` for icons and strings, and `google-services.json` for Firebase.

## 3. iOS

iOS has no flavors. A flavor is a set of build configurations plus a scheme with the **exact** flavor name. Flutter looks for configurations named `Debug-<flavor>`, `Release-<flavor>` and `Profile-<flavor>`, and a scheme `<flavor>`.

Do this in Xcode, not by hand-editing the pbxproj. Write out the steps for the user:
1. Project Runner → Info → Configurations: duplicate Debug, Release and Profile into `Debug-dev`, `Release-dev`, `Profile-dev`, and do the same for each flavor.
2. Product → Scheme → Manage Schemes: duplicate Runner and name it `dev`. Set Run to `Debug-dev`, and Archive and Profile to `Release-dev`/`Profile-dev`. Tick **Shared**.
3. In the Runner target's Build Settings, give each configuration its own `PRODUCT_BUNDLE_IDENTIFIER`, `APP_DISPLAY_NAME`, and `ASSETCATALOG_COMPILER_APPICON_NAME` (for a per-flavor icon).
4. Add the new configurations to the `Podfile`'s `project 'Runner', {...}` mapping (`'Debug-dev' => :debug`, and so on), then run `cd ios && pod install`.

Once the user has done this, check it with the commands in step 1.

Firebase on iOS: keep `ios/config/<flavor>/GoogleService-Info.plist`, and add a Run Script build phase that copies the right one into the app bundle based on `${CONFIGURATION}`. Or run `flutterfire configure` once per flavor with `--ios-build-config` / `--android-app-id`, which writes the script for you.

## 4. Dart side

Prefer one `main.dart` that reads the flavor:
```dart
import 'package:flutter/services.dart' show appFlavor;   // set by --flavor (Flutter 3.16+)
final env = switch (appFlavor) { 'prod' => Env.prod, 'staging' => Env.staging, _ => Env.dev };
```
For secrets or URLs, use `--dart-define-from-file=config/<flavor>.json` and `String.fromEnvironment`. Keep secret files out of git. Separate `main_dev.dart` files also work, but they get out of sync.

## 5. Run configs and verify

```bash
flutter run --flavor dev
flutter build appbundle --flavor prod
flutter build ipa --flavor prod
```
Update `.vscode/launch.json` (add `"args": ["--flavor", "dev"]`) and any CI scripts. Once flavors exist, **every** build command needs `--flavor`. Plain `flutter run` fails, so tell the user.

Check by building each flavor and reading its ID (see `flutter-bundle-id` step 5).
