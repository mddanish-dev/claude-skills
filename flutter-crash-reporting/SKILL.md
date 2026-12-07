---
name: flutter-crash-reporting
description: Add crash and error reporting to a Flutter app with Firebase Crashlytics or Sentry, catching Flutter, Dart async and native crashes, uploading Dart symbols and Android mapping files for obfuscated builds, and keeping the privacy policy and store data forms accurate. Use when the user wants crash reports, error monitoring, to know why the app crashes for users, or to read obfuscated stack traces.
---

# Crash reporting for Flutter

Adding crash reporting changes what the app collects. It's a privacy change, not just a code change. Tell the user up front that the privacy policy, Play data safety and Apple App Privacy answers must be updated (step 5). If the policy currently says "no crash reporting", that statement becomes false.

## 1. Choose

- **Crashlytics**: free and part of Firebase. Needs a Firebase project and `flutterfire configure`. Good if the app already uses Firebase.
- **Sentry**: no Firebase, has a free tier, and can be self-hosted. Includes performance tracing.

Ask the user. Don't add both. Check first: `grep -n 'firebase\|sentry' pubspec.yaml`.

## 2. Catch everything

Both need the same three hooks. With Crashlytics:
```dart
Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform);
  FlutterError.onError = FirebaseCrashlytics.instance.recordFlutterFatalError;   // framework errors
  PlatformDispatcher.instance.onError = (e, s) {                                  // uncaught async errors
    FirebaseCrashlytics.instance.recordError(e, s, fatal: true);
    return true;
  };
  await FirebaseCrashlytics.instance.setCrashlyticsCollectionEnabled(!kDebugMode); // no debug noise
  runApp(const App());
}
```
Sentry: `await SentryFlutter.init((o) { o.dsn = const String.fromEnvironment('SENTRY_DSN'); o.environment = appFlavor ?? 'prod'; }, appRunner: () => runApp(const App()));`. It installs the hooks itself.

Native crashes are captured by the native SDKs that both plugins include. Debug builds should send nothing, or go to a separate environment.

## 3. Readable stack traces

- Dart, when building with `--obfuscate --split-debug-info=build/symbols`:
  - Crashlytics: `firebase crashlytics:symbols:upload --app=<FIREBASE_APP_ID> build/symbols`
  - Sentry: `sentry_dart_plugin` with `upload_debug_symbols: true` in `pubspec.yaml`, run after the build.
- Android R8: the Crashlytics Gradle plugin uploads `mapping.txt`. Sentry uses its Android Gradle plugin or `sentry-cli`.
- iOS dSYMs: the Crashlytics run script build phase, or `sentry-cli debug-files upload`.

Keep `build/symbols` for every released version. It's needed to decode that version's crashes later.

## 4. What not to send

- No personal data in logs, breadcrumbs, custom keys or user IDs: no names, emails, amounts, or data the user typed. A random install ID is fine if the user agrees.
- Turn off Sentry's `sendDefaultPii` (it's off by default). Don't attach screenshots or view hierarchies unless the user wants them and the privacy policy covers it.
- Consider an in-app opt-out setting that calls `setCrashlyticsCollectionEnabled(false)` or `Sentry.close()`.

## 5. Update the paperwork

- Privacy policy: name the provider, list the data (crash traces, device model, OS version, app version, install ID), say why (fixing crashes), and link the provider's policy. See `flutter-privacy-policy`.
- Play data safety: "Crash logs" and "Diagnostics", collected, not shared, for app functionality and analytics, not optional unless an opt-out exists. See `flutter-play-release`.
- Apple App Privacy: Diagnostics → Crash Data, not linked to the user, no tracking.
- Android: the app now needs `INTERNET` in the release manifest. Check that it's in `src/main/AndroidManifest.xml`, because Flutter only adds it to debug and profile builds.

## 6. Verify

Add a temporary debug-only button or `FirebaseCrashlytics.instance.crash()` in a release build on a test device, then check the console. Remove it afterwards. Show the user the test crash in the dashboard before calling it done.
