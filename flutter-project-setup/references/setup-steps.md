# Applying the answers

Run everything from the new project root (`<location>/<name>`) except step 2. Placeholders: `<location>` = absolute parent folder (Q16), `<name>` = project name (Q2), `<App Name>` = display name (Q1), `<android_id>` = Q4, `<ios_id>` = Q5, `<suffix>` = Q6 (empty when "No suffix").

Read each generated file before editing it. Flutter templates change between versions, so match what is really there and don't paste these snippets blindly. For example, recent Flutter generates `import 'package:material_ui/material_ui.dart';` in `main.dart` instead of `package:flutter/material.dart`. Keep whatever import the project already uses.

## 1. Tools

```bash
flutter --version
fvm --version      # only if FVM was chosen
puro --version     # only if Puro was chosen
git --version      # unless "Don't init"
gh auth status     # only for a GitHub remote; glab auth status for GitLab
```
Missing tool: give the install command (`brew install fvm`, see puro.dev for Puro, `brew install gh` / `glab`) and ask before running it. A missing `gh`/`glab` is not a blocker: fall back to a remote URL the user pastes (step 12).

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
- Description "Leave blank for now": leave out `--description`, then set `description: ""` in `pubspec.yaml` and empty the `<meta name="description">` content in `web/index.html` if web is selected. List it as a TODO at the end.

## 3. IDs

### Android (`android/app/build.gradle.kts`, or `build.gradle` in older templates)
If `<android_id>` isn't already `<org>.<name>`:
1. Set both `namespace` and `defaultConfig.applicationId` to `<android_id>`. In a brand-new project, keeping them equal costs nothing.
2. Move `MainActivity.kt` from `android/app/src/main/kotlin/<org path>/<name>/` to `android/app/src/main/kotlin/<android_id with / for .>/`, change its `package` line, and delete the empty old folders.

Debug suffix: add to `buildTypes`, next to the existing `release` block:
```kotlin
debug {
    applicationIdSuffix = "<suffix>"
}
getByName("profile") {   // the Flutter Gradle plugin creates this build type
    applicationIdSuffix = "<suffix>"
}
```
Groovy: `debug { applicationIdSuffix "<suffix>" }` and `profile { applicationIdSuffix "<suffix>" }`.

### iOS
```bash
python3 -I "$SKILL/scripts/set_ios_bundle_id.py" ios/Runner.xcodeproj/project.pbxproj <ios_id> <suffix>
```
It sets Runner Debug and Profile to `<ios_id><suffix>`, Release to `<ios_id>`, and RunnerTests to `<ios_id>.RunnerTests`, then prints each change. Check the printout shows all three Runner configs. Then check that `plutil -lint ios/Runner.xcodeproj/project.pbxproj` passes.

### macOS (if selected)
Set `PRODUCT_BUNDLE_IDENTIFIER` in `macos/Runner/Configs/AppInfo.xcconfig` to `<ios_id>`. If iOS isn't selected, use `<android_id>` with `_` replaced by `-`. Then run the script on `macos/Runner.xcodeproj/project.pbxproj` with no suffix to fix the RunnerTests IDs. The sheet's suffix question covers Android and iOS only.

## 4. Display name

| Platform | File | Set |
|---|---|---|
| Android | `android/app/src/main/AndroidManifest.xml` | `android:label="<App Name>"`. XML-escape `&` `<` `"`. If the name has an apostrophe, move it to `res/values/strings.xml` as `app_name` with `\'` and use `@string/app_name` |
| iOS | `ios/Runner/Info.plist` | `CFBundleDisplayName` string. Leave `CFBundleName` alone |
| Web | `web/index.html`, `web/manifest.json` | `<title>`, `apple-mobile-web-app-title`, manifest `name`, and `short_name` (12 chars or fewer if possible) |
| macOS | `macos/Runner/Configs/AppInfo.xcconfig` | `PRODUCT_NAME = <App Name>` |
| Windows | `windows/runner/main.cpp`, `windows/runner/Runner.rc` | window title in `window.Create(L"...")`. `FileDescription` and `ProductName` in the .rc file |
| Linux | `linux/runner/my_application.cc` (path varies by version) | both window title strings |

Find leftovers with `grep -rn '"<name>"' android/app/src/main ios/Runner web macos/Runner windows/runner linux 2>/dev/null`.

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

Do this even for "English only (ready for more)": the point is that adding a language later is just a new ARB file.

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

## 7. Force update

If "Add minimum-version check stub" was picked, follow `force-update.md`.

## 8. App icon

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

## 9. Splash screen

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

## 10. Editor launch configs

**VS Code**: `.vscode/launch.json`
```json
{
  "version": "0.2.0",
  "configurations": [
    { "name": "<App Name> (debug)",   "request": "launch", "type": "dart", "program": "lib/main.dart", "flutterMode": "debug" },
    { "name": "<App Name> (profile)", "request": "launch", "type": "dart", "program": "lib/main.dart", "flutterMode": "profile" },
    { "name": "<App Name> (release)", "request": "launch", "type": "dart", "program": "lib/main.dart", "flutterMode": "release" }
  ]
}
```

**Android Studio**: three files in `.run/`, for example `.run/main_debug.run.xml`:
```xml
<component name="ProjectRunConfigurationManager">
  <configuration default="false" name="main (debug)" type="FlutterRunConfigurationType" factoryName="Flutter">
    <option name="additionalArgs" value="--debug" />
    <option name="filePath" value="$PROJECT_DIR$/lib/main.dart" />
    <method v="2" />
  </configuration>
</component>
```
Make the same for `--profile` and `--release`. Check that `.gitignore` doesn't exclude `.vscode/` or `.run/`. Flutter's template only comments `.vscode/` out.

## 11. Verify

```bash
flutter pub get
dart format .
flutter analyze
flutter test        # only if test/ exists
```
Fix errors before going on. Info-level deprecation hints inside the generated `lib/l10n/app_localizations.dart` come from Flutter's own generator: leave them, and don't edit the generated file. If Android is selected and the user agrees to wait a few minutes, `flutter build apk --debug` confirms the Gradle edits.

## 12. Git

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
