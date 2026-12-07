---
name: flutter-accessibility
description: Audit and fix accessibility in a Flutter app, covering screen reader labels (TalkBack/VoiceOver semantics), tap target size, colour contrast, large font scaling without overflow, focus order, and not relying on colour alone, with flutter_test accessibility guidelines as automated checks. Use when the user asks about accessibility, a11y, screen readers, TalkBack, VoiceOver, contrast, large text or font scaling, or an accessibility store warning.
---

# Flutter accessibility

## 1. Automated checks first

flutter_test ships accessibility guidelines. Add one test per main screen, using the app's real setup with demo data:

```dart
testWidgets('home meets a11y guidelines', (tester) async {
  final handle = tester.ensureSemantics();
  await tester.pumpWidget(/* app with demo data */);
  await tester.pumpAndSettle();
  await expectLater(tester, meetsGuideline(androidTapTargetGuideline));   // 48x48
  await expectLater(tester, meetsGuideline(iOSTapTargetGuideline));       // 44x44
  await expectLater(tester, meetsGuideline(labeledTapTargetGuideline));   // tappables have labels
  await expectLater(tester, meetsGuideline(textContrastGuideline));       // WCAG AA
  handle.dispose();
});
```
Run them in both light and dark theme if the app has both. If the project already has a screenshot or demo-data harness, reuse it. Run with `flutter test`, then list the failures by screen.

## 2. Large text

Test with `MediaQuery(data: MediaQuery.of(context).copyWith(textScaler: const TextScaler.linear(2.0)), ...)`, or with `tester.platformDispatcher.textScaleFactorTestValue = 2.0`. Then:
- Fix overflows (the yellow and black stripes): use `Flexible`/`Expanded`, `Wrap` instead of `Row` for pills and chips, a scrollable layout, and no fixed heights on text containers.
- Don't clamp text scale app-wide to hide problems. If a numeric display truly can't grow, clamp just that widget, with a comment explaining why.

## 3. Screen reader review

Read each screen's widgets and check:
- `IconButton`s have a `tooltip`, which becomes the label. Custom `GestureDetector`/`InkWell` buttons need `Semantics(button: true, label: ...)`.
- Images: decorative ones use `excludeFromSemantics: true`, and meaningful ones get `semanticLabel`.
- Things read as one item: wrap with `MergeSemantics` (for example a balance row: "Omar, owes ₹150", not three separate stops).
- Values that change: a `Semantics(liveRegion: true)` for totals or a snackbar-like message.
- Charts: give a summary label ("Daily spend, last 7 days, highest Tuesday ₹480") or a list fallback.
- Currency symbols from custom fonts may be read wrongly or skipped. Give the label the currency code or name.
- Custom toggles and pills: `Semantics(selected: ..., button: true)` or `toggled:`.
- Order: if the visual order differs from the tree order, use `OrdinalSortKey`, and only where needed.

Check with `debugDumpSemanticsTree()` in a test, or turn on TalkBack or VoiceOver on a device. Tell the user what to listen for on the main flow.

## 4. Colour and motion

- Don't use colour as the only signal (owes vs gets back, error states). Add a sign, icon or word.
- Contrast: 4.5:1 for body text and 3:1 for large text and icons. Check theme colours directly with a small contrast calculation, in both themes.
- Respect `MediaQuery.disableAnimationsOf(context)` for big animations.

## 5. Report

Group the findings by impact: blocking (can't complete the main flow with a screen reader), serious (missing labels, unreadable contrast) and minor. Fix in small diffs per screen, and keep the guideline tests so regressions fail CI (`flutter-ci`).
