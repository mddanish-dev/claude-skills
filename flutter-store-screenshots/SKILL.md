---
name: flutter-store-screenshots
description: Generate Play Store / App Store screenshots and the Play feature graphic from a Flutter app's real UI, using a flutter_test script that renders screens with demo data and writes framed PNGs. No emulator is needed. Use when the user wants store screenshots, marketing images, a feature graphic, wants to regenerate screenshots after a UI change, or add a new screenshot.
---

# Store screenshots from flutter_test

The approach: a widget test pumps the real app with demo data at phone size, captures it through a `RepaintBoundary`, places it in a store frame (headline, subtitle, background) and writes PNGs. It's fast, repeatable and needs no device. It renders the Flutter UI only, so platform views (maps, web views, native ads) and system UI show up blank or missing.

## 1. Look for an existing script

```bash
grep -rlE 'toImage\(|RepaintBoundary' --include='*_test.dart' . | grep -v '/build/'
ls store_listing fastlane/metadata 2>/dev/null
```

If one exists, read it and work inside it: add or edit a shot, change demo data, then regenerate (step 5). Only build a new one if none exists.

## 2. Where it lives

Put it **outside `test/`** (for example `store_listing/tool/screenshots_test.dart`) so a plain `flutter test` doesn't regenerate images. Run it by path. Write output under `store_listing/` and commit the PNGs, so changes show up in review.

## 3. The pieces the script needs

Read the app first: its root widget, how it gets state (a store, Riverpod, Bloc), and how state can be seeded (backup/restore, a fake repository, `SharedPreferences.setMockInitialValues`, provider overrides).

```dart
// ignore_for_file: invalid_use_of_visible_for_testing_member
import 'dart:io';
import 'dart:ui' as ui;
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';

const _screen = Size(390, 844);   // phone, logical px
const _dpr = 2.0;
const _canvas = Size(540, 960);   // x2 = 1080x1920, a valid Play phone screenshot

// 1. Real fonts: flutter_test uses a box font (Ahem) unless fonts are loaded.
Future<void> _loadFonts() async {
  // One FontLoader per family in pubspec.yaml; add every weight file.
  await (FontLoader('Inter')..addFont(rootBundle.load('assets/fonts/Inter-Regular.ttf'))).load();
  await (FontLoader('MaterialIcons')..addFont(rootBundle.load('fonts/MaterialIcons-Regular.otf'))).load();
}

// 2. Capture: GPU work must run in runAsync.
Future<ui.Image> _capture(WidgetTester t, GlobalKey key, double pr) async {
  final b = key.currentContext!.findRenderObject()! as RenderRepaintBoundary;
  return (await t.runAsync(() => b.toImage(pixelRatio: pr)))!;
}
Future<void> _writePng(WidgetTester t, ui.Image img, String path) async {
  final bytes = await t.runAsync(() => img.toByteData(format: ui.ImageByteFormat.png));
  File(path).writeAsBytesSync(bytes!.buffer.asUint8List());
}

// 3. Render the app at phone size, run the shot's taps, and capture.
Future<ui.Image> _renderApp(WidgetTester t, Shot shot) async {
  t.view
    ..physicalSize = _screen * _dpr
    ..devicePixelRatio = _dpr
    ..padding = const FakeViewPadding(top: 40 * _dpr);   // room for a status bar
  final key = GlobalKey();
  await t.pumpWidget(RepaintBoundary(key: key, child: MyApp(/* seeded state */)));
  await t.pumpAndSettle();
  await shot.setUp(t);          // taps, text entry, navigation
  await t.pumpAndSettle();
  return _capture(t, key, _dpr);
}

// 4. Frame: put the screen image (RawImage) in a device-shaped ClipRRect with a headline, then pump that at _canvas size and _writePng it.

void main() {
  setUpAll(_loadFonts);
  testWidgets('store screenshots', (t) async {
    addTearDown(t.view.reset);
    debugDisableShadows = false;   // otherwise shadows render unblurred
    // delete old PNGs, loop over shots, then render the feature graphic at Size(1024, 500), dpr 1
    debugDisableShadows = true;
  });
}
```

Each shot holds a file name such as `01-home_dark` (the number sets store order), a two-line headline, a subtitle, a setUp callback and a theme. The headline should sell the benefit, not name the screen.

Gotchas:
- Dates: build demo data relative to `DateTime.now()` so screenshots never look stale. Call `initializeDateFormatting()` and set `Intl.defaultLocale` if the app formats dates.
- Plugins have no platform side in tests. Mock them with `SharedPreferences.setMockInitialValues`, `PackageInfo.setMockInitialValues`, or a provider override. Read the version from `pubspec.yaml` so the about screen is right.
- Network images don't load in tests. Use asset images in demo data.
- Animations that never settle (spinners, looping Lottie) hang `pumpAndSettle`. Use `pump(Duration)` for those shots.
- Text fields keep a blinking cursor. Call `FocusManager.instance.primaryFocus?.unfocus()` before capturing.
- Use names and numbers that look real but belong to nobody, and avoid real brands.

## 4. Store sizes

| Asset | Size |
|---|---|
| Play phone screenshot | 1080x1920 (9:16), 2 to 8 images, max side 3840 |
| Play feature graphic | 1024x500, no transparency |
| App Store 6.9" iPhone | 1320x2868 (or 1290x2796), at least one set required |
| App Store 13" iPad | 2064x2752, only if the app supports iPad |

For App Store images, add a second canvas (for example `Size(660, 1434)` at dpr 2) and output directory, because the aspect ratio differs. Don't stretch the Play images.

## 5. Run and check

```bash
flutter test store_listing/tool/screenshots_test.dart
```
Then open a few of the PNGs with the Read tool and look at them. Check for box glyphs (a missing font), clipped text, overflow stripes, an empty state that should have data, and the wrong theme. Report what changed with `git status store_listing/`. Don't commit unless the user asks.
