---
name: flutter-in-app-review
description: Add an in-app rating prompt to a Flutter app with the in_app_review package, shown at a good moment (after the user succeeds at something, not on launch) with local counters and cooldowns, following Google Play and Apple rules, plus a "Rate this app" link in settings. Use when the user wants more ratings or reviews, a rate-the-app prompt, or a "rate us" button.
---

# In-app review prompt

Use the official in-app review APIs through `in_app_review`: Play In-App Review on Android and `SKStoreReviewController` on iOS. The OS decides whether the dialog actually appears, and both platforms limit how often. You can't tell whether it was shown or what the user rated.

## Rules

- **Never** ask "Do you like the app?" first and send only happy users to the store. Both stores forbid that gating.
- No rewards for reviews, and no blocking the UI until the user rates.
- Don't prompt on first launch, during a task, or after an error.
- Don't call `requestReview()` from a button. For a button, use `openStoreListing()`, which always works.

## 1. Check the current state

```bash
grep -n 'in_app_review\|rate' pubspec.yaml; grep -rni 'requestReview\|openStoreListing\|rate' lib/ | head
grep -n 'shared_preferences\|hive\|isar\|drift' pubspec.yaml     # where to store counters
```

## 2. Pick the moment

Find the app's "success" action, the thing users come back for, by reading the main screens. Examples: a ride saved, a report shared, a task completed. Suggest it to the user along with thresholds, for example:
- at least **5** success actions,
- at least **3 days** since first launch,
- at least **90 days** since the last prompt (iOS allows up to 3 prompts a year in any case),
- not in debug builds.

## 3. Implement

A small service that keeps counters in whatever storage the app already uses:

```dart
class ReviewPrompt {
  ReviewPrompt(this._prefs);
  final SharedPreferences _prefs;
  static const _count = 'review.successCount', _first = 'review.firstSeen', _last = 'review.lastAsked';

  Future<void> recordSuccess() async {
    final now = DateTime.now().millisecondsSinceEpoch;
    await _prefs.setInt(_first, _prefs.getInt(_first) ?? now);
    final n = (_prefs.getInt(_count) ?? 0) + 1;
    await _prefs.setInt(_count, n);
    if (kDebugMode || n < 5) return;
    final days = (int? t) => t == null ? 1 << 30 : (now - t) ~/ Duration.millisecondsPerDay;
    if (days(_prefs.getInt(_first)) < 3 || days(_prefs.getInt(_last)) < 90) return;
    final review = InAppReview.instance;
    if (!await review.isAvailable()) return;
    await _prefs.setInt(_last, now);
    await review.requestReview();
  }
}
```
Call `recordSuccess()` **after** the success UI has settled (for example after the sheet closes), not inside a build method. If the app has a central store or state class, put the counter there instead of a new service, to follow the app's structure.

Settings row: "Rate <App>" → `InAppReview.instance.openStoreListing(appStoreId: '<numeric App Store ID>')`. iOS needs the numeric ID from App Store Connect, so ask the user for it. Android uses the package name automatically.

## 4. Test

- Android: the dialog only appears for apps installed from Play. Use an internal testing track or internal app sharing. A sideloaded build does nothing, which is expected.
- iOS: in debug or TestFlight the dialog always shows but can't submit. In TestFlight it never shows.
- Unit-test the threshold logic with `SharedPreferences.setMockInitialValues` and a fake clock (inject `DateTime Function() now`).

Store the counters locally only. They're not personal data, and nothing about this changes the privacy policy.
