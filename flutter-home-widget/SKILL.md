---
name: flutter-home-widget
description: Add a home screen widget to a Flutter app on Android (AppWidgetProvider, or Jetpack Glance) and iOS (WidgetKit extension with an App Group), using the home_widget package to share data from Dart, update it when data changes, and open the app at the right screen when tapped. Use when the user wants a home screen widget, a glanceable summary outside the app, or a lock screen widget.
---

# Home screen widget

The widget UI is **native**: XML or Glance on Android, SwiftUI on iOS. Flutter can't draw it live. The Dart app writes a small set of values through `home_widget`, and the native widget reads and displays them. Keep the data small and pre-formatted, such as strings ready to show, not raw models.

Agree on the content with the user first: one or two numbers and a label usually work best (for example "You owe ₹320 · 3 rides this week"). Choose the sizes: small, plus medium if needed.

## 1. Dart side

```yaml
dependencies:
  home_widget: ^<current>     # check pub.dev for the version
```
```dart
const appGroupId = 'group.com.example.app';      // iOS App Group, must match the entitlements
const iOSWidget = 'SummaryWidget';               // the iOS widget's `kind`
const androidWidget = 'SummaryWidgetProvider';   // the Android receiver class name

Future<void> updateHomeWidget(Summary s) async {
  await HomeWidget.saveWidgetData<String>('title', s.title);
  await HomeWidget.saveWidgetData<String>('value', s.formattedValue);
  await HomeWidget.saveWidgetData<String>('updated', s.formattedTime);
  await HomeWidget.updateWidget(iOSName: iOSWidget, androidName: androidWidget);
}
```
Call `HomeWidget.setAppGroupId(appGroupId)` once at startup. Call `updateHomeWidget` wherever the app saves the data the widget shows: one place, in the store or repository after commit, not in each screen. Also call it on launch.

## 2. Android

- `android/app/src/main/res/layout/summary_widget.xml`: a `LinearLayout` with `TextView`s (RemoteViews only supports basic views). Use the app's colours, with `@android:color/system_*` dynamic colours optional on 12+.
- `res/xml/summary_widget_info.xml`: `<appwidget-provider android:minWidth="110dp" android:minHeight="40dp" android:targetCellWidth="2" android:targetCellHeight="1" android:updatePeriodMillis="0" android:initialLayout="@layout/summary_widget" android:resizeMode="horizontal|vertical" android:widgetCategory="home_screen" android:previewLayout="@layout/summary_widget"/>`
- `SummaryWidgetProvider.kt`, next to `MainActivity` in the app's namespace package:
  ```kotlin
  class SummaryWidgetProvider : HomeWidgetProvider() {
      override fun onUpdate(context: Context, manager: AppWidgetManager, ids: IntArray, prefs: SharedPreferences) {
          ids.forEach { id ->
              val views = RemoteViews(context.packageName, R.layout.summary_widget).apply {
                  setTextViewText(R.id.value, prefs.getString("value", "–"))
                  setOnClickPendingIntent(R.id.root, HomeWidgetLaunchIntent.getActivity(context, MainActivity::class.java, Uri.parse("app://summary")))
              }
              manager.updateAppWidget(id, views)
          }
      }
  }
  ```
- Register it in `AndroidManifest.xml` inside `<application>`: a `<receiver android:name=".SummaryWidgetProvider" android:exported="true">` with the `APPWIDGET_UPDATE` intent filter and `<meta-data android:name="android.appwidget.provider" android:resource="@xml/summary_widget_info"/>`.
- Add a label string for the widget picker.

## 3. iOS: steps for the user in Xcode, then the code

1. File → New → Target → **Widget Extension**, name `SummaryWidget`. Uncheck Live Activity and Configuration Intent unless needed.
2. Add the **App Groups** capability to **both** Runner and the extension, with the same `group.<bundle id>`. Each configuration's bundle ID (debug `.debug`, flavors) needs its own group and an extension ID prefixed by it. See `flutter-bundle-id`.
3. Set the extension's deployment target to at least the WidgetKit minimum, and keep it no higher than the app's needs.

Then write `SummaryWidget.swift`: a `TimelineProvider` that reads `UserDefaults(suiteName: appGroupId)?.string(forKey: "value")`, returns a single entry with `.never` reload policy (the app pushes updates), and a SwiftUI view with `.widgetURL(URL(string: "app://summary"))` plus `containerBackground` for iOS 17+.

## 4. Tapping the widget

Handle the launch URI in Dart: check `HomeWidget.initiallyLaunchedFromHomeWidget()` on start and listen to `HomeWidget.widgetClicked`, then route to the right screen. If the app uses go_router, the URI can map to a route (`flutter-deep-links`).

## 5. Verify and paperwork

- Android: `flutter run`, long-press the home screen → Widgets → add it. Change data in the app and check the widget updates.
- iOS: run the **Runner** scheme, add the widget, and change data. To debug the extension, choose the widget scheme.
- The widget shows app data on the home or lock screen, where others can see it. Mention this to the user for anything sensitive, and consider a privacy-safe option (for example hiding amounts).
- Nothing leaves the device, so the privacy policy doesn't change. Mention the widget in the release notes and store listing.
