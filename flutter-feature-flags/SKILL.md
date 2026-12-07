---
name: flutter-feature-flags
description: Add feature flags to a Flutter app, from simple compile-time and local flags to remote flags (Firebase Remote Config or a static JSON file) for gradual rollouts, kill switches and A/B tests, with safe defaults when offline, a debug override screen, and cleanup of old flags. Use when the user wants to hide unfinished features, roll a feature out slowly, turn something off without a release, run an experiment, or remove stale flags.
---

# Feature flags

Use the smallest kind of flag that does the job, because remote flags add a network call, a dependency and privacy disclosures.

| Need | Kind |
|---|---|
| Hide unfinished work in release builds | **Compile-time**: `kDebugMode`, `--dart-define`, or `appFlavor` |
| Let the user turn a feature on (beta, labs) | **Local**: a setting in existing storage |
| Turn off a broken feature without a release, gradual rollout, A/B test | **Remote**: Remote Config, or a JSON file the app fetches |

Ask what the user needs before adding a remote dependency. If the app is offline-only and its privacy policy says it makes no network calls, a remote flag changes that. Point this out (see step 5).

## 1. Check the current state

```bash
grep -rnE 'kDebugMode|kReleaseMode|String.fromEnvironment|bool.fromEnvironment|appFlavor|RemoteConfig|featureFlag|isEnabled\(' lib/ | head -30
grep -n 'firebase_remote_config\|firebase_core\|http:\|dio:' pubspec.yaml
```

## 2. One place for all flags

Whatever the source, the code reads flags through one typed class. Never scatter string keys:

```dart
enum Flag {
  newStats(defaultValue: false, description: 'Redesigned stats tab'),
  pdfV2(defaultValue: true, description: 'New PDF layout');

  const Flag({required this.defaultValue, required this.description});
  final bool defaultValue;
  final String description;
}

class Flags extends ChangeNotifier {
  final Map<Flag, bool> _remote = {}, _override = {};
  bool isOn(Flag f) => _override[f] ?? _remote[f] ?? f.defaultValue;
  void setOverride(Flag f, bool? v) { v == null ? _override.remove(f) : _override[f] = v; notifyListeners(); }
  void applyRemote(Map<String, Object?> json) { /* parse known keys only, ignore the rest */ notifyListeners(); }
}
```
Provide it the way the app already provides state (InheritedWidget, Provider, Riverpod, or its existing store). Add a new state library only if the app has none.

Defaults must be **safe offline**. For a kill switch, the default is "feature on" only if the feature is known to be stable. A new feature defaults to off.

## 3. Remote sources

**Firebase Remote Config** (if the app already uses Firebase):
```dart
final rc = FirebaseRemoteConfig.instance;
await rc.setConfigSettings(RemoteConfigSettings(
  fetchTimeout: const Duration(seconds: 5),
  minimumFetchInterval: kDebugMode ? Duration.zero : const Duration(hours: 12)));
await rc.setDefaults({for (final f in Flag.values) f.name: f.defaultValue});
await rc.activate();                  // last fetched values, right away
unawaited(rc.fetchAndActivate());     // refresh in the background; don't block startup
```
Percentage rollouts and audiences are set in the Firebase console with conditions (for example "user in random percentile <= 10").

**Static JSON** (no Firebase): host `flags.json` on the app's website (`flutter-web-landing`), fetch it with a short timeout, cache the last good copy locally, and fall back to defaults. For a rollout, store a random 0–99 bucket on the device once, and compare it to the `rollout` percentage in the JSON. Don't send any ID.

Never block app start on a flag fetch. Apply new values on the next launch or next screen, not in the middle of a flow, so the UI doesn't flip under the user.

## 4. Debug override screen

In debug builds (or a hidden gesture in a beta build), list every `Flag` with its description, current value and source (default, remote or override), and a three-way switch (default, on, off). Store overrides locally. This lets the user test both paths without changing the console.

## 5. Privacy and stores

- Remote flags mean network access. Android release builds need the `INTERNET` permission in `src/main/AndroidManifest.xml`. Remote Config also collects a Firebase installation ID, which has to be in the privacy policy, Play data safety (app info and performance, device or other IDs) and App Privacy. See `flutter-privacy-policy`.
- App Store rule 2.3.1: don't use flags to hide features from App Review, or to turn on features review didn't see. Kill switches and gradual rollouts of reviewed features are fine.

## 6. Tests and cleanup

- Test both paths of each flag by giving the widget a `Flags` with an override.
- Each flag gets an owner and a removal date in its description. When a feature is fully rolled out, delete the flag, the dead branch and the remote key. Search for leftovers with `grep -rn 'Flag\.<name>' lib/ test/`.
- Offer to list flags that have been at 100% (or default-on with no remote value) for over a release. They're candidates for removal.
