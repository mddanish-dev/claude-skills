---
name: flutter-deep-links
description: Set up deep links in a Flutter app, including Android App Links (verified https links with assetlinks.json), iOS Universal Links (associated domains with apple-app-site-association), custom URL schemes, and routing the link to a screen with go_router or Navigator. Use when the user wants links to open the app, share links to content, invite/referral links, OAuth redirect URIs, or is debugging links that open the browser instead of the app.
---

# Flutter deep links

There are two kinds of link:
- **Verified https links** (App Links / Universal Links): `https://example.com/ride/42` opens the app if it's installed and the website otherwise. They need a domain the user controls. Prefer these.
- **Custom schemes**: `myapp://ride/42`. They're easy, but any app can claim a scheme and browsers often block them. Use them for OAuth redirects or app-to-app links only.

Ask for the domain, the paths that should open the app, and the screens they map to.

## 1. Check the current state

```bash
grep -n 'intent-filter\|android:autoVerify\|android:scheme\|android:host\|flutter_deeplinking_enabled' android/app/src/main/AndroidManifest.xml
grep -n 'applinks:\|CFBundleURLSchemes\|FlutterDeepLinkingEnabled' ios/Runner/*.entitlements ios/Runner/Info.plist 2>/dev/null
grep -rn 'go_router\|GoRouter\|onGenerateRoute\|app_links\|uni_links' pubspec.yaml lib/ | head
```

## 2. Android App Links

In `AndroidManifest.xml`, inside the main `<activity>`:
```xml
<intent-filter android:autoVerify="true">
  <action android:name="android.intent.action.VIEW" />
  <category android:name="android.intent.category.DEFAULT" />
  <category android:name="android.intent.category.BROWSABLE" />
  <data android:scheme="https" android:host="example.com" android:pathPrefix="/ride" />
</intent-filter>
```
Host `https://example.com/.well-known/assetlinks.json` (`Content-Type: application/json`, no redirects):
```json
[{ "relation": ["delegate_permission/common.handle_all_urls"],
   "target": { "namespace": "android_app", "package_name": "com.example.app",
               "sha256_cert_fingerprints": ["AA:BB:..."] } }]
```
Fingerprints: the **Play App Signing** key from Play Console → App integrity (not just the upload key), plus the debug key for local testing (`keytool -list -v -keystore ~/.android/debug.keystore -storepass android -alias androiddebugkey`). Add one entry per package name, so debug `.debug` IDs need their own.

## 3. iOS Universal Links

- `ios/Runner/Runner.entitlements`: `com.apple.developer.associated-domains` → `applinks:example.com`. Enable "Associated Domains" in Xcode → Signing & Capabilities, so the entitlement is linked to the target and the App ID.
- Host `https://example.com/.well-known/apple-app-site-association` (no extension, JSON, no redirects):
```json
{ "applinks": { "details": [ { "appIDs": ["TEAMID.com.example.app"],
  "components": [ { "/": "/ride/*" } ] } ] } }
```
`TEAMID` is the `DEVELOPMENT_TEAM` that signs the build. Apple caches this file through its CDN, so changes can take a while to apply.

## 4. Custom scheme (if needed)

Android: an intent filter with `<data android:scheme="myapp" />`, without `autoVerify`. iOS: add `CFBundleURLTypes` → `CFBundleURLSchemes` → `myapp` to `Info.plist`.

## 5. Routing in Dart

Flutter's own deep linking hands the URL to the router. With **go_router**, define routes that match the paths (`/ride/:id`), and it works on cold and warm starts. Validate parameters, and show a not-found screen for unknown IDs instead of crashing. Flutter 3.27+ enables deep linking by default. If the app uses a plugin like `app_links` to handle links itself, set `flutter_deeplinking_enabled` to `false` (Android meta-data) and `FlutterDeepLinkingEnabled` to `NO` (Info.plist), so the links aren't handled twice.

If the app has no router, suggest go_router rather than parsing URLs by hand in `onGenerateRoute`.

Treat link parameters as untrusted input: never run actions such as payments or deletes straight from a link without confirmation.

## 6. Test

```bash
adb shell am start -a android.intent.action.VIEW -d "https://example.com/ride/42" <package>
adb shell pm get-app-links <package>                      # "verified" per domain
xcrun simctl openurl booted "https://example.com/ride/42"
curl -sI https://example.com/.well-known/assetlinks.json   # 200, application/json, no redirect
```
Also check the files with Google's Statement List tester and Apple's AASA validator. Links typed into the address bar don't trigger app links, so test from Notes or a message.
