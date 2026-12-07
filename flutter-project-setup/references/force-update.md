# Minimum-version (force update) stub

The goal is a working gate with no backend yet. The app compares its own version with a "minimum version" from a source. The stub source returns `null`, which means "no minimum", so nothing is blocked until a real source is plugged in. The gate fails open: errors and timeouts never lock users out.

```bash
flutter pub add package_info_plus url_launcher
```

In the Dart files below, use the same Material import that the project's `main.dart` uses (`package:flutter/material.dart` or `package:material_ui/material_ui.dart`).

## `lib/core/force_update/app_version.dart`
```dart
/// Compares dotted versions such as `1.4.2`. Ignores any `+build` part.
/// Returns <0 if [a] is older than [b], 0 if equal, >0 if newer.
int compareVersions(String a, String b) {
  List<int> parse(String v) => v
      .split('+')
      .first
      .split('.')
      .map((p) => int.tryParse(RegExp(r'^\d+').stringMatch(p) ?? '') ?? 0)
      .toList();
  final pa = parse(a), pb = parse(b);
  final len = pa.length > pb.length ? pa.length : pb.length;
  for (var i = 0; i < len; i++) {
    final x = i < pa.length ? pa[i] : 0;
    final y = i < pb.length ? pb[i] : 0;
    if (x != y) return x.compareTo(y);
  }
  return 0;
}
```

## `lib/core/force_update/min_version_source.dart`
```dart
/// Where the lowest allowed app version comes from.
abstract interface class MinVersionSource {
  /// The minimum version (e.g. `1.2.0`), or null when there is none.
  Future<String?> fetchMinimumVersion();
}

/// Placeholder until a real source exists.
/// TODO: read from Firebase Remote Config or a JSON file on your server,
/// optionally per platform (min_version_android / min_version_ios).
class StubMinVersionSource implements MinVersionSource {
  const StubMinVersionSource();

  @override
  Future<String?> fetchMinimumVersion() async => null;
}
```

## `lib/core/force_update/store_links.dart`
```dart
import 'package:flutter/foundation.dart';

/// Store page to open from the update screen.
Uri? storeUrl() {
  if (kIsWeb) return null; // web always serves the latest build
  switch (defaultTargetPlatform) {
    case TargetPlatform.android:
      return Uri.parse(
          'https://play.google.com/store/apps/details?id=<android_id>');
    case TargetPlatform.iOS:
      // TODO: replace with the numeric Apple ID from App Store Connect.
      return Uri.parse('https://apps.apple.com/app/id0000000000');
    default:
      return null;
  }
}
```
Use the **release** Android ID, without the debug suffix. Keep only the platforms that were selected.

## `lib/core/force_update/force_update_gate.dart`
```dart
import 'dart:async';

import 'package:flutter/material.dart'; // or the project's Material import
import 'package:package_info_plus/package_info_plus.dart';
import 'package:url_launcher/url_launcher.dart';

import 'app_version.dart';
import 'min_version_source.dart';
import 'store_links.dart';

/// Shows [child], or a blocking update screen when this build is older
/// than the minimum version. Fails open on any error.
class ForceUpdateGate extends StatefulWidget {
  const ForceUpdateGate({super.key, required this.source, required this.child});

  final MinVersionSource source;
  final Widget child;

  @override
  State<ForceUpdateGate> createState() => _ForceUpdateGateState();
}

class _ForceUpdateGateState extends State<ForceUpdateGate> {
  bool _mustUpdate = false;

  @override
  void initState() {
    super.initState();
    _check();
  }

  Future<void> _check() async {
    try {
      final min = await widget.source
          .fetchMinimumVersion()
          .timeout(const Duration(seconds: 5));
      if (min == null) return;
      final info = await PackageInfo.fromPlatform();
      if (compareVersions(info.version, min) < 0 && mounted) {
        setState(() => _mustUpdate = true);
      }
    } catch (_) {
      // Fail open: never block the app because the check itself failed.
    }
  }

  @override
  Widget build(BuildContext context) {
    if (!_mustUpdate) return widget.child;
    final url = storeUrl();
    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const Text('Update required', // l10n: forceUpdateTitle
                  style: TextStyle(fontSize: 22, fontWeight: FontWeight.w600)),
              const SizedBox(height: 12),
              const Text(
                'This version is no longer supported. Please update to continue.', // l10n: forceUpdateMessage
                textAlign: TextAlign.center,
              ),
              if (url != null) ...[
                const SizedBox(height: 24),
                FilledButton(
                  onPressed: () =>
                      launchUrl(url, mode: LaunchMode.externalApplication),
                  child: const Text('Update'), // l10n: forceUpdateButton
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}
```
If localization was set up (step 6), add `forceUpdateTitle`, `forceUpdateMessage` and `forceUpdateButton` to every ARB file and use `AppLocalizations.of(context)!` instead of the literal strings. Drop the `const` on those widgets.

## Wire it in `main.dart`
Gate the whole app through `MaterialApp.builder`, so it also covers routes pushed later:
```dart
builder: (context, child) => ForceUpdateGate(
  source: const StubMinVersionSource(),
  child: child!,
),
```

## Test: `test/core/force_update/app_version_test.dart`
```dart
import 'package:flutter_test/flutter_test.dart';
import 'package:<name>/core/force_update/app_version.dart';

void main() {
  test('compareVersions', () {
    expect(compareVersions('1.2.3', '1.2.3'), 0);
    expect(compareVersions('1.2.3', '1.10.0'), lessThan(0));
    expect(compareVersions('2.0', '1.9.9'), greaterThan(0));
    expect(compareVersions('1.2.3+45', '1.2.3'), 0);
    expect(compareVersions('1.2', '1.2.0'), 0);
  });
}
```

For the finish report: the stub never blocks until `StubMinVersionSource` is replaced, and the iOS store link needs the real App Store ID.
