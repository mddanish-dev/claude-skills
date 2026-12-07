---
name: flutter-app-icon
description: Create or update a Flutter app's launcher icons for Android (legacy, adaptive and Android 13 themed/monochrome) and iOS (including the 1024 App Store icon and dark/tinted variants) using flutter_launcher_icons, and optionally a separate icon for debug builds. Use when the user wants to change the app icon, fix a cropped or white-bordered adaptive icon, add a themed icon, make debug builds look different, or make the 512px Play Store icon.
---

# Flutter launcher icons

Use `flutter_launcher_icons`, which generates every size from one or two source PNGs. Don't hand-edit the generated `mipmap-*`, `drawable-*` or `AppIcon.appiconset` files; regenerate them instead.

## 1. Check the current state

```bash
grep -n 'flutter_launcher_icons' pubspec.yaml; sed -n '/^flutter_launcher_icons:/,/^[^ ]/p' pubspec.yaml
ls flutter_launcher_icons*.yaml 2>/dev/null
ls assets/icon* assets/icons 2>/dev/null
cat android/app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml 2>/dev/null
file <each source png>        # size and whether it has alpha
```

Open the source PNGs with the Read tool to look at them before changing anything.

## 2. Source images

| File | Size | Rules |
|---|---|---|
| `icon.png` (full icon) | 1024x1024 | Square, **no transparency** (iOS rejects alpha in the App Store icon), and no rounded corners because each OS applies its own mask |
| `icon_foreground.png` (adaptive foreground) | 1024x1024 | Transparent background. Keep the artwork inside the **central 66%** (about 676px), because launchers crop to circles or squircles |
| `icon_monochrome.png` (optional, themed) | 1024x1024 | Single-colour silhouette on transparent. Android tints it |

If the user only has one image, offer to make the others with ImageMagick or Python/Pillow: pad the artwork into the safe zone for the foreground, and flatten onto a background colour for the full icon. Don't make up artwork.

## 3. Config

In `pubspec.yaml` (or `flutter_launcher_icons.yaml`):

```yaml
flutter_launcher_icons:
  android: true
  ios: true
  image_path: assets/icon/icon.png
  adaptive_icon_background: "#16181D"              # colour or image path
  adaptive_icon_foreground: assets/icon/icon_foreground.png
  adaptive_icon_monochrome: assets/icon/icon_monochrome.png   # Android 13+ themed icons
  remove_alpha_ios: true
  min_sdk_android: 21
  # iOS 18 variants (package 0.14+):
  # image_path_ios_dark_transparent: assets/icon/icon_dark.png
  # image_path_ios_tinted_grayscale: assets/icon/icon_tinted.png
```

Run it: `dart run flutter_launcher_icons`.

## 4. Separate debug icon (optional)

Android: generate into a debug source set, which overrides `main` for debug builds only:
```yaml
# flutter_launcher_icons-debug.yaml
flutter_launcher_icons:
  android: true
  ios: false
  image_path: assets/icon/icon_debug.png
  adaptive_icon_background: "#B00020"
  adaptive_icon_foreground: assets/icon/icon_foreground.png
```
Run `dart run flutter_launcher_icons -f flutter_launcher_icons-debug.yaml`. The package writes into `src/main/res`, so move the generated `mipmap-*` and `drawable-*` files into `android/app/src/debug/res/` and then regenerate `main` with the normal config. Check with `git status` that `main` is back to the release icon.

iOS: add a second icon set (for example `AppIcon-Debug`) to `Assets.xcassets`, and set `ASSETCATALOG_COMPILER_APPICON_NAME = AppIcon-Debug;` in the Runner target's Debug buildSettings only.

A different background colour or a corner "DEV" band is enough. Ask which the user wants.

## 5. Store icons

- Play Store: 512x512 PNG, 32-bit, full square with no rounding (Play rounds it). Make it from the 1024 source: `sips -z 512 512 icon.png --out store_listing/icon-512.png` on macOS.
- App Store: uses the 1024 icon from the asset catalog.

## 6. Verify

- Read a few generated files (`mipmap-xxxhdpi/ic_launcher.png`, the iOS 1024 icon) to check them visually.
- `cat android/app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml` should list the background, foreground and monochrome layers.
- Run `sips -g hasAlpha ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-1024x1024@1x.png`; it must say `no`.
- Show the user `git status`, so they can see every generated file before committing.
