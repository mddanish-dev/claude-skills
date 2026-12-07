---
name: flutter-release-signing
description: Set up or check release signing for a Flutter app, covering the Android upload keystore with key.properties and Gradle signingConfig, and iOS team/signing settings for App Store builds. Use when the user wants to sign a release build, create an upload key, fix "app signed in debug mode" or "wrong key" Play Console errors, set up iOS signing for distribution, or check that signing secrets aren't committed.
---

# Flutter release signing

Signing keys are secrets. **Never print, commit or send passwords or key files anywhere.** Don't `cat` `key.properties`; check for keys with `grep -c` or by listing names only. Let the user type passwords themselves.

## 1. Check the current state

From the Flutter project root:

```bash
G=$(ls android/app/build.gradle.kts android/app/build.gradle 2>/dev/null | head -1)
grep -n 'keystoreProperties\|signingConfig\|storeFile\|isMinifyEnabled\|minifyEnabled' "$G"
ls android/key.properties 2>/dev/null && grep -o '^[a-zA-Z]*' android/key.properties   # key names only
git check-ignore -v android/key.properties android/app/*.jks android/app/*.keystore 2>&1
git ls-files | grep -iE '\.jks$|\.keystore$|key\.properties$|\.p12$|\.mobileprovision$'
git log --all --oneline -- '*.jks' '*.keystore' '*key.properties' | head
grep -n 'DEVELOPMENT_TEAM\|CODE_SIGN_STYLE\|PROVISIONING_PROFILE' ios/Runner.xcodeproj/project.pbxproj
```

Report findings. These are problems to call out:
- A keystore or `key.properties` that git tracks, or that appears in history. It's leaked: tell the user. If the app already uses Play App Signing, they can request an upload key reset in Play Console. Removing the file from history alone doesn't make the key safe.
- A release build type that falls back to the debug signing config without saying so. Play Console rejects that build.
- Different `DEVELOPMENT_TEAM` values across the Runner target's Debug, Release and Profile configs. Ask whether that's intentional.

## 2. Android: create an upload key (only if there is none)

Ask first. If the app is already published, a new key won't be accepted unless it's an upload key reset through Play Console. Never overwrite an existing `.jks`.

Give the user this command to run themselves, so the passwords never pass through you:
```bash
keytool -genkeypair -v -keystore android/app/upload-keystore.jks \
  -storetype JKS -keyalg RSA -keysize 2048 -validity 10000 -alias upload
```
Tell them to back up the `.jks` and its passwords outside the repository (in a password manager). Losing it means an upload key reset.

`android/key.properties` (the user fills in the values; `storeFile` is relative to `android/app/`):
```properties
storePassword=...
keyPassword=...
keyAlias=upload
storeFile=upload-keystore.jks
```

## 3. Android: Gradle

Kotlin DSL (`android/app/build.gradle.kts`):
```kotlin
import java.util.Properties
import java.io.FileInputStream

val keystoreProperties = Properties()
val keystorePropertiesFile = rootProject.file("key.properties")
if (keystorePropertiesFile.exists()) {
    keystoreProperties.load(FileInputStream(keystorePropertiesFile))
}

android {
    signingConfigs {
        create("release") {
            if (keystorePropertiesFile.exists()) {
                keyAlias = keystoreProperties["keyAlias"] as String
                keyPassword = keystoreProperties["keyPassword"] as String
                storeFile = file(keystoreProperties["storeFile"] as String)
                storePassword = keystoreProperties["storePassword"] as String
            }
        }
    }
    buildTypes {
        release {
            signingConfig = signingConfigs.getByName("release")
        }
    }
}
```
Groovy follows the same shape: `def keystoreProperties = new Properties()`, `signingConfigs { release { keyAlias keystoreProperties['keyAlias'] ... } }`, and `signingConfig signingConfigs.release`.

Falling back to the debug key when `key.properties` is missing keeps `flutter run --release` working on other machines, but only add that fallback if the user wants it, and leave a comment that Play Console rejects such builds.

Make sure `android/.gitignore` contains:
```
key.properties
**/*.keystore
**/*.jks
```

For CI, have the pipeline write `key.properties` and decode the keystore from base64-encoded secrets. Don't commit them.

## 4. iOS

Flutter doesn't hold iOS keys; Xcode and the Apple account do.

- In `ios/Runner.xcworkspace`, go to Runner target → Signing & Capabilities. For Release, choose the team that owns the App Store app. Automatic signing is the simplest option. Every Runner config should normally use the same `DEVELOPMENT_TEAM`.
- The bundle ID must exist as an App ID in that team, and on App Store Connect for distribution.
- Build: `flutter build ipa` (archive plus export). For a custom export, use `--export-options-plist=ios/ExportOptions.plist`.
- Don't commit `.p12` certificates, `.mobileprovision` files, or App Store Connect API keys (`AuthKey_*.p8`).

## 5. Verify

If the user agrees to a build:
```bash
flutter build appbundle --release
keytool -printcert -jarfile build/app/outputs/bundle/release/app-release.aab | grep -E 'Owner|SHA256'
```
The owner must not be `CN=Android Debug`. Compare the SHA-256 with the upload key certificate in Play Console → App integrity.

iOS: `flutter build ipa`, then check `build/ios/ipa/` exists. Signing errors name the missing profile or team.
