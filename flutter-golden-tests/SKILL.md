---
name: flutter-golden-tests
description: Add golden (screenshot regression) tests to a Flutter app with matchesGoldenFile, covering real fonts, fixed sizes and dates, light/dark themes and text scales, updating goldens deliberately, and avoiding cross-platform pixel differences in CI. Use when the user wants visual regression tests, snapshot tests, golden files, to catch UI changes in review, or is fixing flaky or failing golden tests.
---

# Golden tests

A golden test renders a widget and compares it pixel by pixel with a committed PNG. It catches unintended UI changes, and the PNG diff in a PR shows intended ones.

## 1. Check the current state

```bash
grep -rln 'matchesGoldenFile\|golden' test/ 2>/dev/null; find . -path ./build -prune -o -name '*.png' -path '*goldens*' -print | head
ls test/flutter_test_config.dart 2>/dev/null
grep -n 'golden_toolkit\|alchemist' pubspec.yaml
grep -rlE 'FontLoader|toImage\(' --include='*_test.dart' .    # an existing render harness to reuse
```
Plain `matchesGoldenFile` is enough. `alchemist` adds CI-friendly fonts and grids if the user wants it. `golden_toolkit` is no longer maintained, so don't add it.

## 2. Make rendering deterministic

Put the shared setup in `test/flutter_test_config.dart`, which runs for every test file:
```dart
Future<void> testExecutable(FutureOr<void> Function() testMain) async {
  TestWidgetsFlutterBinding.ensureInitialized();
  await loadAppFonts();   // FontLoader for each family in pubspec.yaml + MaterialIcons, see flutter-store-screenshots
  return testMain();
}
```
- **Fonts**: without loading them, text renders as Ahem boxes. That's stable but useless for review.
- **Size**: `tester.view.physicalSize = const Size(390, 844) * 3; tester.view.devicePixelRatio = 3;` and `addTearDown(tester.view.reset)`.
- **Time and data**: use a fixed `DateTime` (inject a clock) and fixed demo data. "Today" in a golden breaks tomorrow.
- **Animations**: `pumpAndSettle`, or `pump(duration)` for endless animations. Turn off blinking cursors by unfocusing.
- **Shadows**: flutter_test draws them unblurred unless `debugDisableShadows = false`. Pick one and keep it.

## 3. Write tests

Test widgets and screens at a few variants, rather than many near-duplicate goldens:
```dart
for (final theme in ['light', 'dark']) {
  for (final scale in [1.0, 2.0]) {
    testWidgets('balances $theme x$scale', (tester) async {
      await pumpScreen(tester, const BalancesView(), theme: theme, textScale: scale);
      await expectLater(find.byType(BalancesView), matchesGoldenFile('goldens/balances_${theme}_x$scale.png'));
    });
  }
}
```
Tag them so they can run on their own: `@Tags(['golden'])` at the top of the file, and add `tags: { golden: {} }` to `dart_test.yaml`.

## 4. Update deliberately

```bash
flutter test --update-goldens --tags golden    # regenerate
git diff --stat -- '*.png'                      # what changed
```
Open the changed PNGs with the Read tool and confirm each change is intended **before** committing. Never run `--update-goldens` just to make a failing test pass without looking.

On failure, Flutter writes `test/failures/*_masterImage.png`, `*_testImage.png` and `*_isolatedDiff.png`. Read the diff image to see what moved. Add `failures/` to `.gitignore`.

## 5. CI

Text anti-aliasing differs between macOS and Linux, so goldens made on a Mac fail on an Ubuntu runner. Choose one:
- run golden tests in CI on `macos-latest` only, or
- generate goldens in CI or Docker on Linux and accept that local runs differ, or
- allow a small tolerance with a custom `GoldenFileComparator` (for example 0.5% of pixels). Use this sparingly.

Then exclude them from the cross-platform job with `flutter test --exclude-tags golden` (`flutter-ci`).
