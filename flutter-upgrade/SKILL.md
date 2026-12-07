---
name: flutter-upgrade
description: Upgrade a Flutter app's SDK and dependencies safely, covering pub outdated, major-version bumps one at a time with changelog reading, dart fix, deprecated API migrations, and the native toolchain (Gradle, AGP, Kotlin, JDK, minSdk/targetSdk, CocoaPods, iOS deployment target). Use when the user wants to upgrade Flutter or packages, fix deprecation warnings, fix build errors after an upgrade, or meet a new store targetSdk requirement.
---

# Upgrading Flutter and dependencies

Upgrade in small steps that each build and pass tests, with one commit per step, so a breakage points at its cause. Work on a branch.

## 1. Baseline

```bash
git status --short                     # must be clean; ask before continuing if not
flutter --version
flutter analyze; flutter test          # record what already fails, so new failures are known
flutter pub outdated
G=$(ls android/app/build.gradle.kts android/app/build.gradle 2>/dev/null | head -1)
grep -n 'minSdk\|targetSdk\|compileSdk\|jvmTarget\|JavaVersion' "$G"
grep -rn 'com.android.application\|org.jetbrains.kotlin' android/settings.gradle* android/build.gradle* 2>/dev/null
grep -n distributionUrl android/gradle/wrapper/gradle-wrapper.properties
grep -n "platform :ios" ios/Podfile; grep -m1 IPHONEOS_DEPLOYMENT_TARGET ios/Runner.xcodeproj/project.pbxproj
```

## 2. Flutter SDK

Upgrading the SDK affects every project on the machine, so ask before running `flutter upgrade`. Use `fvm` if the project pins a version. Afterwards:
```bash
flutter pub get && dart fix --dry-run     # review, then: dart fix --apply
flutter analyze
```
Read the Flutter release notes and the "breaking changes" page for each version you skip over, and fix the deprecations that `analyze` reports. Raise `environment: sdk:` in `pubspec.yaml` only if you need new language features.

## 3. Packages

1. `flutter pub upgrade` for the compatible (non-major) updates, then analyze and test, then commit.
2. Major versions **one package at a time**: read its CHANGELOG for the breaking changes (pub.dev → Changelog), run `flutter pub upgrade --major-versions <pkg>`, fix the code, analyze, test, then commit.
3. Discontinued packages (`pub outdated` marks them): suggest the replacement named on pub.dev, and confirm with the user before swapping.

Don't add `dependency_overrides` to force things to resolve without telling the user. It hides real conflicts.

## 4. Android toolchain

Build errors after an upgrade usually mean the Gradle, AGP, Kotlin or JDK versions don't match what Flutter or plugins need. Recent Flutter states its supported ranges and prints warnings, so follow them.
- AGP and Kotlin versions live in `android/settings.gradle(.kts)` `plugins {}`, and Gradle lives in `gradle-wrapper.properties`. Check each pair against the AGP/Gradle compatibility table and look it up rather than guessing.
- `compileSdk`, `targetSdk` and `minSdk` usually follow `flutter.*`. If a plugin needs a higher `minSdk`, raise it and tell the user which devices drop off.
- The store's targetSdk requirement rises every year (see `flutter-play-release`).
- Check with `flutter build apk --debug`, then `flutter build appbundle --release` (R8 issues only show in release).

## 5. iOS toolchain

```bash
cd ios && pod repo update && pod install && cd ..   # or delete Podfile.lock entries for a pod if it's stuck
flutter build ios --debug --no-codesign
```
If a plugin needs a higher iOS version, raise `platform :ios, 'X'` in the Podfile **and** `IPHONEOS_DEPLOYMENT_TARGET` in the Runner target, and tell the user. Newer Flutter is moving plugins to Swift Package Manager. Don't switch an app over in the middle of an upgrade unless asked.

## 6. Finish

- Run the app on Android and iOS and click through the main flow (see the `run` skill). Some breakages are visual only.
- Regenerate generated files (`build_runner`, `gen-l10n`, launcher icons) if their generators were upgraded.
- Summarise: the versions before and after, the code changes per package, any minSdk/iOS target changes, and anything left (remaining deprecations, packages held back and why).
