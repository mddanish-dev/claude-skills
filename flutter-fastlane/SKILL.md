---
name: flutter-fastlane
description: Set up fastlane for a Flutter app to upload builds, store listings, screenshots and release notes to Google Play (supply) and TestFlight/App Store (pilot/deliver) from the command line or CI, using API keys instead of passwords. Use when the user wants to automate store uploads, push to TestFlight or a Play track from the terminal, sync store metadata from the repo, or set up fastlane match for iOS signing.
---

# fastlane for Flutter

fastlane runs per platform, from `android/` and `ios/`. Flutter builds the artifact, and fastlane uploads it. Keep the metadata in the repository so store text is reviewed like code.

## 1. Check the current state

```bash
ls android/fastlane ios/fastlane fastlane 2>/dev/null; cat android/fastlane/Fastfile ios/fastlane/Fastfile 2>/dev/null
which fastlane bundle ruby; ruby -v
ls store_listing fastlane/metadata 2>/dev/null
grep -n 'PRODUCT_BUNDLE_IDENTIFIER\|DEVELOPMENT_TEAM' ios/Runner.xcodeproj/project.pbxproj | head
```

Install with a `Gemfile` (`source "https://rubygems.org"; gem "fastlane"`) and `bundle install`, run per platform folder or once at the root. Don't use `sudo gem install`. On macOS, Homebrew's `fastlane` also works.

## 2. Credentials: the user creates them, and they never go in git

- **Play**: a Google Cloud service account with a JSON key, invited in Play Console → Users and permissions with release rights. Save it outside the repository or in a gitignored path such as `android/fastlane/play-key.json`, and point to it with `json_key_file`.
- **App Store Connect**: an API key (.p8) from Users and Access → Integrations, plus its key ID and issuer ID. Use `app_store_connect_api_key(...)` from environment variables.

Add the paths to `.gitignore` before the files exist. Never read or print key contents.

## 3. Android: `android/fastlane/`

`Appfile`:
```ruby
json_key_file(ENV["PLAY_JSON_KEY"] || "fastlane/play-key.json")
package_name("com.example.app")
```
`Fastfile`:
```ruby
default_platform(:android)
platform :android do
  lane :internal do
    sh("cd ../.. && flutter build appbundle --release")
    upload_to_play_store(track: "internal",
      aab: "../build/app/outputs/bundle/release/app-release.aab",
      skip_upload_metadata: true, skip_upload_images: true, skip_upload_screenshots: true)
  end
  lane :promote do |o|
    upload_to_play_store(track: o[:from] || "internal", track_promote_to: o[:to] || "production",
      rollout: o[:rollout] || "0.2", skip_upload_changelogs: true)
  end
  lane :metadata do
    upload_to_play_store(skip_upload_aab: true, skip_upload_apk: true)
  end
end
```
Metadata layout (`fastlane supply init` downloads the current listing): `fastlane/metadata/android/en-US/{title,short_description,full_description}.txt`, `changelogs/<versionCode>.txt`, and `images/phoneScreenshots/*.png`, `featureGraphic.png`, `icon.png`. If the project keeps its listing elsewhere (for example `store_listing/listing.md`), add a small lane step or script that copies it into this layout. Don't keep two hand-edited copies.

## 4. iOS: `ios/fastlane/`

```ruby
default_platform(:ios)
platform :ios do
  before_all do
    app_store_connect_api_key(key_id: ENV["ASC_KEY_ID"], issuer_id: ENV["ASC_ISSUER_ID"],
                              key_filepath: ENV["ASC_KEY_PATH"])
  end
  lane :beta do
    sh("cd ../.. && flutter build ipa --release")
    upload_to_testflight(ipa: Dir["../../build/ios/ipa/*.ipa"].first, skip_waiting_for_build_processing: true)
  end
  lane :metadata do
    deliver(skip_binary_upload: true, skip_screenshots: false, force: true, submit_for_review: false)
  end
end
```
Signing on CI: `match` stores certificates and profiles encrypted in a private git repository (`match(type: "appstore", readonly: true)`). Locally, Xcode automatic signing is usually enough. Set up match only if CI needs to sign.

Never set `submit_for_review: true` or promote to production without the user asking for that release.

## 5. Run

```bash
cd android && bundle exec fastlane internal
cd ios && bundle exec fastlane beta
```
Do a first run with the user watching. Uploads are outward-facing and the build number gets used up, so confirm before each upload.
