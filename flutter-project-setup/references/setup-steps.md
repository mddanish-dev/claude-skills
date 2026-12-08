# Applying the answers

Run everything from the new project root (`<location>/<name>`) except step 2. Placeholders: `<location>` = absolute parent folder (Q2), `<name>` = project name (made from Q1, see SKILL.md), `<App Name>` = display name (Q1), `<android_id>` = Q4, `<ios_id>` = Q5. Flavors (Q6): `<flavor>` = each flavor name, `<prod>` = the production flavor, `<flavor_suffix>` = `.<flavor>` (empty for `<prod>`), as confirmed in the summary.

Read each generated file before editing it. Flutter templates change between versions, so match what is really there and don't paste these snippets blindly. For example, recent Flutter generates `import 'package:material_ui/material_ui.dart';` in `main.dart` instead of `package:flutter/material.dart`. Keep whatever import the project already uses.

## 1. Tools

```bash
flutter --version
fvm --version      # only if FVM was chosen
puro --version     # only if Puro was chosen
git --version      # unless "Don't init"
gh auth status     # only for a GitHub remote; glab auth status for GitLab
```
Missing tool: give the install command (`brew install fvm`, see puro.dev for Puro, `brew install gh` / `glab`) and ask before running it. A missing `gh`/`glab` is not a blocker: fall back to a remote URL the user pastes (step 11).

## 2. Create the project

Pick `--org`:
- Android selected: `<android_id>` without its last segment (`com.yourcompany.myapp` → `com.yourcompany`)
- else iOS selected: `<ios_id>` without its last segment, lowercased
- else `com.example`

```bash
flutter create --org <org> --project-name <name> \
  --platforms <android,ios,web,windows,macos,linux subset> \
  [--description "<description>"] [--empty] "<location>/<name>"
```
- Pass the absolute path (quoted, it may contain spaces), then `cd` into it for every later step.
- `--empty` for "Empty main.dart only". It creates no `test/` folder. "Keep counter demo" keeps `test/widget_test.dart`.
- Description "Use Flutter's default": leave out `--description`; Flutter writes "A new Flutter project." List it as a TODO at the end.
- Description "Leave blank for now": leave out `--description`, then set `description: ""` in `pubspec.yaml` and empty the `<meta name="description">` content in `web/index.html` if web is selected. List it as a TODO at the end.

## 3. IDs and flavors

### Android (`android/app/build.gradle.kts`, or `build.gradle` in older templates)
If `<android_id>` isn't already `<org>.<name>`:
1. Set both `namespace` and `defaultConfig.applicationId` to `<android_id>`. In a brand-new project, keeping them equal costs nothing.
2. Move `MainActivity.kt` from `android/app/src/main/kotlin/<org path>/<name>/` to `android/app/src/main/kotlin/<android_id with / for .>/`, change its `package` line, and delete the empty old folders.

**No flavors:** add a `.debug` suffix for debug and profile builds, so a dev build installs next to the store app. In `buildTypes`, next to the existing `release` block:
```kotlin
debug {
    applicationIdSuffix = ".debug"
}
getByName("profile") {   // the Flutter Gradle plugin creates this build type
    applicationIdSuffix = ".debug"
}
```
Groovy: `debug { applicationIdSuffix ".debug" }` and `profile { applicationIdSuffix ".debug" }`. If Gradle reports that `profile` doesn't exist, use `create("profile") { initWith(getByName("debug")); applicationIdSuffix = ".debug" }` instead.

**Flavors** (skip for "No flavors"). In `android { … }`, after `defaultConfig`, add one block per flavor:
```kotlin
flavorDimensions += "env"
productFlavors {
    create("dev") {
        dimension = "env"
        applicationIdSuffix = ".dev"
        manifestPlaceholders["appName"] = "My App Dev"
    }
    create("prod") {
        dimension = "env"
        manifestPlaceholders["appName"] = "My App"
    }
}
```
Groovy: `flavorDimensions "env"` and `productFlavors { dev { dimension "env"; applicationIdSuffix ".dev"; manifestPlaceholders = [appName: "My App Dev"] } … }`.
- No `applicationIdSuffix` for `<prod>`. With flavors, don't add the `.debug` suffix to `buildTypes`: debug and release of a flavor share its ID.
- Write the `appName` value as the plain name: the manifest merger escapes `&` `<` `'` `"` itself, so don't XML-escape them. Only escape for the source language: in Kotlin `"` → `\"`, `$` → `\$`, `\` → `\\`; in Groovy use double quotes the same way.
- Set `android:label="${appName}"` in `AndroidManifest.xml` (step 4).

### iOS
No flavors:
```bash
python3 -I "$SKILL/scripts/set_ios_bundle_id.py" ios/Runner.xcodeproj/project.pbxproj <ios_id> .debug
```
It sets Runner Debug and Profile to `<ios_id>.debug`, Release to `<ios_id>`, and RunnerTests to `<ios_id>.RunnerTests`, then prints each change. With flavors, run the same command without `.debug`, so every Runner config gets `<ios_id>`. Check the printout shows Debug, Release and Profile for Runner.

**Flavors** (skip for "No flavors"). Then run, with one `--flavor` per flavor and `""` as `<prod>`'s suffix:
```bash
python3 -I "$SKILL/scripts/add_ios_flavors.py" ios <ios_id> "<App Name>" \
  --flavor dev .dev "<App Name> Dev" --flavor prod "" "<App Name>"
```
It copies Debug/Release/Profile into `Debug-<flavor>`, `Release-<flavor>`, `Profile-<flavor>` (project, Runner and RunnerTests), gives the Runner copies `<ios_id><flavor_suffix>` and an `APP_DISPLAY_NAME`, writes a shared scheme per flavor, points `CFBundleDisplayName` in `Info.plist` at `$(APP_DISPLAY_NAME)`, and patches `ios/Podfile` if there is one. The plain Debug/Release/Profile configs and the Runner scheme stay, so tools that ignore flavors still build.
- If it says there is no Podfile yet (the usual case with Swift Package Manager), keep the printed lines: if CocoaPods creates a Podfile later, they go in its `project 'Runner', { … }` mapping. Put that in the Finish report.
- Check: `plutil -lint ios/Runner.xcodeproj/project.pbxproj` passes, and `xcodebuild -list -project ios/Runner.xcodeproj` shows every `<Config>-<flavor>` and a scheme per flavor.

### macOS (if selected)
Set `PRODUCT_BUNDLE_IDENTIFIER` in `macos/Runner/Configs/AppInfo.xcconfig` to `<ios_id>`. If iOS isn't selected, use `<android_id>` with `_` replaced by `-`. Then run `set_ios_bundle_id.py` on `macos/Runner.xcodeproj/project.pbxproj` with the same ID and no suffix to fix the RunnerTests IDs. Flavors cover Android and iOS only, so macOS (like web, Windows and Linux) is a single build with the prod ID and name.

## 4. Display name

| Platform | File | Set |
|---|---|---|
| Android | `android/app/src/main/AndroidManifest.xml` | With flavors: `android:label="${appName}"`; the names are set per flavor in step 3. Without flavors: `android:label="<App Name>"`. XML-escape `&` `<` `"`. If the name has an apostrophe, move it to `res/values/strings.xml` as `app_name` with `\'` and use `@string/app_name` |
| iOS | `ios/Runner/Info.plist` | Without flavors: `CFBundleDisplayName` string. With flavors, `add_ios_flavors.py` already set it to `$(APP_DISPLAY_NAME)`. Leave `CFBundleName` alone |
| Web | `web/index.html`, `web/manifest.json` | `<title>`, `apple-mobile-web-app-title`, manifest `name`, and `short_name` (12 chars or fewer if possible) |
| macOS | `macos/Runner/Configs/AppInfo.xcconfig` | `PRODUCT_NAME = <App Name>` |
| Windows | `windows/runner/main.cpp`, `windows/runner/Runner.rc` | window title in `window.Create(L"...")`. `FileDescription` and `ProductName` in the .rc file |
| Linux | `linux/runner/my_application.cc` (path varies by version) | both window title strings |

Find leftovers with `grep -rn '"<name>"' android/app/src/main ios/Runner web macos/Runner windows/runner linux 2>/dev/null`.

### Flavor in Dart (skip for "No flavors")

Create `lib/flavor.dart`, with the enum values in the order of Q6:
```dart
import 'package:flutter/services.dart' show appFlavor;

enum Flavor { dev, staging, prod }

/// Set by `flutter run/build --flavor <name>`. Builds without a flavor
/// (web, desktop) count as prod.
final Flavor flavor = Flavor.values.firstWhere(
  (f) => f.name == appFlavor,
  orElse: () => Flavor.prod,
);
```
Use `<prod>` in `orElse`. Use the project's own `services.dart` import style if it differs. Nothing else reads it yet: it's where per-flavor API URLs and settings go.

## 5. Flutter version pinning

Pin the exact version `flutter --version` reports (e.g. `3.50.1`), not a channel.

**FVM**
```bash
fvm use <version> --force
```
This writes `.fvmrc` and the `.fvm/` link. Make sure `.gitignore` has `.fvm/` and that `.fvmrc` is committed. If VS Code configs are being added, set `"dart.flutterSdkPath": ".fvm/versions/<version>"` in `.vscode/settings.json` if FVM didn't do it.

**Puro**
```bash
puro create <name> <version>
puro use <name>
```
This writes `.puro.json` (commit it) and points VS Code / IntelliJ at the environment.

From here on run `fvm flutter …` / `fvm dart …` or `puro flutter …` / `puro dart …`.

## 6. Localization

Do this even for "English only": the point is that adding a language later is just a new ARB file.

```bash
flutter pub add flutter_localizations --sdk=flutter
flutter pub add intl:any
```
- In `pubspec.yaml`, under `flutter:`, add `generate: true`.
- `l10n.yaml`:
  ```yaml
  arb-dir: lib/l10n
  template-arb-file: app_en.arb
  output-localization-file: app_localizations.dart
  ```
- `lib/l10n/app_en.arb`:
  ```json
  {
    "@@locale": "en",
    "appTitle": "<App Name>",
    "@appTitle": { "description": "App name shown in the window/task switcher" }
  }
  ```
- One more ARB per extra language (`app_ar.arb`, …) with the same keys. Ask for the translated app name. If they don't have it, use the English value and list the file as untranslated.
- Run `flutter gen-l10n`, then find the output: `find . -name app_localizations.dart -not -path './.dart_tool/*'`. Current Flutter writes it next to the ARB files, so import `package:<name>/l10n/app_localizations.dart`. Older versions put it in `.dart_tool/flutter_gen`, so import `package:flutter_gen/gen_l10n/app_localizations.dart`.
- Wire it into the app's `MaterialApp` (drop `const` if needed):
  ```dart
  onGenerateTitle: (context) => AppLocalizations.of(context)!.appTitle,
  localizationsDelegates: AppLocalizations.localizationsDelegates,
  supportedLocales: AppLocalizations.supportedLocales,
  ```
- iOS: add `CFBundleLocalizations` (array of the language codes) to `ios/Runner/Info.plist`.
- Arabic (RTL): Flutter mirrors layouts automatically for `ar`. Tell the user to prefer `EdgeInsetsDirectional`, `AlignmentDirectional` and `start`/`end` over left/right from now on.

## 7. App icon

**Placeholder:** keep Flutter's default icons. List "replace app icon" as a TODO.

**Icon file:**
```bash
mkdir -p assets/icon && cp "<file>" assets/icon/app_icon.png
flutter pub add dev:flutter_launcher_icons
```
`flutter_launcher_icons.yaml` (include only the selected platforms):
```yaml
flutter_launcher_icons:
  image_path: "assets/icon/app_icon.png"
  android: true
  ios: true
  remove_alpha_ios: true
  adaptive_icon_background: "<brand color, or #FFFFFF>"
  adaptive_icon_foreground: "assets/icon/app_icon.png"
  web: { generate: true, image_path: "assets/icon/app_icon.png" }
  windows: { generate: true, image_path: "assets/icon/app_icon.png", icon_size: 48 }
  macos: { generate: true, image_path: "assets/icon/app_icon.png" }
```
Run `dart run flutter_launcher_icons`. Warn that Android adaptive icons crop to the middle ~66%, so a full-bleed artwork used as the foreground gets its edges cut. Suggest a padded foreground version if the logo touches the edges.

## 8. Splash screen

**Placeholder:** change nothing (Flutter's default plain launch screen). List it as a TODO.

**Brand color / logo on brand color:**
```bash
flutter pub add flutter_native_splash
```
`flutter_native_splash.yaml`:
```yaml
flutter_native_splash:
  color: "<#RRGGBB>"
  image: assets/splash/logo.png          # logo option only
  android_12:
    color: "<#RRGGBB>"
    image: assets/splash/logo.png        # logo option only
  android: true                          # set per selected platform
  ios: true
  web: false
```
Copy the logo to `assets/splash/logo.png` first, then run `dart run flutter_native_splash:create`. Tell the user that Android 12+ always shows an icon in the middle of the splash. With "Brand color only" that icon is the launcher icon, which is a system rule.

## 9. Editor launch configs

Which configs to make:
- **No flavors:** `debug`, `profile`, `release`.
- **Flavors:** one `debug` config per flavor, plus `profile` and `release` for `<prod>` only (check performance and behaviour on the build you ship). Other flavors' release builds run from the terminal (`flutter run --flavor staging --release`). Order: the non-prod flavors in Q6's order, then `<prod>` last as debug → profile → release. The first config is VS Code's F5 default, so it is the first non-prod flavor.

For dev + staging + prod that is 5 configs: `dev · debug`, `staging · debug`, `prod · debug`, `prod · profile`, `prod · release`.

**VS Code**: `.vscode/launch.json`, every config on `lib/main.dart`. With flavors, name each `<flavor> · <mode>` and pass the flavor in `args`:
```json
{
  "version": "0.2.0",
  "configurations": [
    { "name": "dev · debug",     "request": "launch", "type": "dart", "program": "lib/main.dart", "flutterMode": "debug",   "args": ["--flavor", "dev"] },
    { "name": "staging · debug", "request": "launch", "type": "dart", "program": "lib/main.dart", "flutterMode": "debug",   "args": ["--flavor", "staging"] },
    { "name": "prod · debug",    "request": "launch", "type": "dart", "program": "lib/main.dart", "flutterMode": "debug",   "args": ["--flavor", "prod"] },
    { "name": "prod · profile",  "request": "launch", "type": "dart", "program": "lib/main.dart", "flutterMode": "profile", "args": ["--flavor", "prod"] },
    { "name": "prod · release",  "request": "launch", "type": "dart", "program": "lib/main.dart", "flutterMode": "release", "args": ["--flavor", "prod"] }
  ]
}
```
Without flavors, name them `<App Name> · debug` / `· profile` / `· release` and leave out `args`.

**Android Studio**: one file per config in `.run/`, same set and names as VS Code, named `.run/<flavor>_<mode>.run.xml` (`.run/<mode>.run.xml` without flavors). For example `.run/dev_debug.run.xml`:
```xml
<component name="ProjectRunConfigurationManager">
  <configuration default="false" name="dev · debug" type="FlutterRunConfigurationType" factoryName="Flutter">
    <option name="additionalArgs" value="--debug" />
    <option name="buildFlavor" value="dev" />
    <option name="filePath" value="$PROJECT_DIR$/lib/main.dart" />
    <method v="2" />
  </configuration>
</component>
```
`additionalArgs` is `--debug`, `--profile` or `--release` to match the mode. Without flavors, leave out the `buildFlavor` line.

Check that `.gitignore` doesn't exclude `.vscode/` or `.run/`. Flutter's template only comments `.vscode/` out.

## 10. Verify

```bash
flutter pub get
dart format .
flutter analyze
flutter test        # only if test/ exists
```
Fix errors before going on. Info-level deprecation hints inside the generated `lib/l10n/app_localizations.dart` come from Flutter's own generator: leave them, and don't edit the generated file. If Android is selected and the user agrees to wait a few minutes, `flutter build apk --debug` (without flavors, check the APK's ID ends in `.debug`; with flavors: `flutter build apk --debug --flavor <flavor>`, one flavor is enough) confirms the Gradle edits.

## 11. Git

Skip for "Don't init".

1. Check `git config user.name` and `user.email`. If either is empty, ask the user; never make them up.
2. Check `.gitignore` covers `build/`, `.dart_tool/`, `.fvm/` (FVM) and `*.jks`/`key.properties`, and that nothing secret is staged.
3. Run:
   ```bash
   git init -b main
   git add -A
   git commit -m "Initial Flutter project setup"
   ```
4. Remote: get a clear yes and the visibility (private ★ / public) first.
   - **GitHub** with `gh` signed in: `gh repo create <repo> --private --source=. --remote=origin --push`
   - **GitLab** with `glab` signed in: `glab repo create <repo> --private`, then `git remote add origin <url it prints>` and `git push -u origin main`
   - **Bitbucket**, or no CLI: ask the user to create an empty repository (no README) and paste its URL, then `git remote add origin <url>` and `git push -u origin main`

   If the push fails (auth, repo not empty), report the error and leave the local commit as is.
