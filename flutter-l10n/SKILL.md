---
name: flutter-l10n
description: Add localization to a Flutter app with gen-l10n and ARB files, move hardcoded UI strings into ARB, add a new language, and handle plurals, placeholders, dates, numbers, currency and right-to-left layouts. Use when the user wants to translate the app, add a language, extract hardcoded strings, fix untranslated text, or support Arabic/Urdu/Hebrew RTL.
---

# Flutter localization with gen-l10n

## 1. Check the current state

```bash
cat l10n.yaml 2>/dev/null; grep -n 'flutter_localizations\|generate: true\|intl:' pubspec.yaml
ls lib/l10n 2>/dev/null
grep -rn 'AppLocalizations\|localizationsDelegates\|supportedLocales' lib/ | head
grep -rnE "Text\(\s*'|Text\(\s*\"|title: '|label: '|hintText: '|tooltip: '" lib/ | wc -l    # rough count of hardcoded strings
```

## 2. Set up (only if missing)

`pubspec.yaml`:
```yaml
dependencies:
  flutter_localizations:
    sdk: flutter
  intl: any          # keep the version already there
flutter:
  generate: true
```
`l10n.yaml`:
```yaml
arb-dir: lib/l10n
template-arb-file: app_en.arb
output-localization-file: app_localizations.dart
nullable-getter: false
```
On recent Flutter, the generated code goes in the `arb-dir` (or set `output-dir`) and is imported as `package:<app>/l10n/app_localizations.dart`. Check what `flutter gen-l10n` produces in this SDK, and don't rely on `synthetic-package`.

`MaterialApp`:
```dart
localizationsDelegates: AppLocalizations.localizationsDelegates,
supportedLocales: AppLocalizations.supportedLocales,
```
iOS: add `CFBundleLocalizations` (an array of language codes) to `Info.plist`, or the App Store and system won't list the languages.

## 3. Extract strings

Work one file or screen at a time, so the diffs are reviewable.
- Keys use camelCase and describe meaning, not wording: `ridesEmptyTitle`, not `noRidesYet`.
- Add an `@key` entry with a `description` for anything ambiguous, so translators have context.
- Don't extract: debug logs, keys and IDs, test strings, brand names (unless they're translated), and data the user entered.
- Strings outside a `BuildContext` (models, services) need restructuring. Pass the localized text in, or return an enum that the UI turns into text. Don't use a global context.

Placeholders and plurals in ARB:
```json
"ridesCount": "{count, plural, =0{No rides} =1{1 ride} other{{count} rides}}",
"@ridesCount": { "placeholders": { "count": { "type": "int" } } },
"owes": "{name} owes {amount}",
"@owes": { "placeholders": { "name": { "type": "String" }, "amount": { "type": "String" } } }
```
Never build sentences by joining strings (`'$name ' + l.owes`). Word order differs between languages.

Use the `intl` locale for numbers, dates and money (`NumberFormat.currency(locale: ...)`, `DateFormat.yMMMd(locale)`). If the app has its own date-format setting, keep it, but take month names from the locale.

## 4. Add a language

Copy `app_en.arb` to `app_<code>.arb` and translate. If you translate it yourself, say so and recommend a native-speaker review before release. Missing keys fall back with a warning. Run `flutter gen-l10n` and look for "untranslated message(s)" in the output.

RTL (ar, ur, fa, he): use `EdgeInsetsDirectional`, `AlignmentDirectional`, and `start`/`end` instead of `left`/`right`. Flip direction icons (arrows, back), but keep numbers, media controls and charts left to right. Grep for `EdgeInsets.only(left`, `Alignment.centerLeft`, `Positioned(left` and `TextAlign.left`.

## 5. Verify

```bash
flutter gen-l10n && flutter analyze
flutter test
```
Run the app with a new locale (`locale: const Locale('ar')` temporarily, or change the device language) and check for overflow. German and Finnish are about 30% longer than English. If the project has a store screenshots script, offer localized screenshots.
