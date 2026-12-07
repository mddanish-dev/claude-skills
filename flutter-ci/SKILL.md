---
name: flutter-ci
description: Set up GitHub Actions CI for a Flutter app, covering analyze, format check and tests on every pull request, plus signed Android AAB and iOS IPA builds on version tags, using keystore and App Store Connect secrets. Use when the user wants CI, a GitHub workflow, automated tests on PRs, release builds from tags, or is fixing a failing Flutter workflow.
---

# Flutter CI with GitHub Actions

Two workflows: `ci.yml` checks each push and PR, and `release.yml` builds signed artifacts from a tag. Start with `ci.yml`. Add `release.yml` only if the user wants builds in CI, because it needs secrets.

## 1. Check the current state

```bash
ls .github/workflows 2>/dev/null && cat .github/workflows/*.yml
flutter --version | head -1                 # pin CI to this version
grep -n '^environment:' -A2 pubspec.yaml
ls test integration_test 2>/dev/null
git remote -v | head -1
```

## 2. `.github/workflows/ci.yml`

```yaml
name: CI
on:
  push: { branches: [main] }
  pull_request:
concurrency: { group: ci-${{ github.ref }}, cancel-in-progress: true }
jobs:
  check:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    steps:
      - uses: actions/checkout@v4
      - uses: subosito/flutter-action@v2
        with: { flutter-version: "X.Y.Z", channel: stable, cache: true }
      - run: flutter pub get
      - run: dart format --output=none --set-exit-if-changed lib test
      - run: flutter analyze
      - run: flutter test
```
Set `flutter-version` to the local version so CI and local results match. Look up the current major versions of the actions rather than trusting the ones above.

Before committing, run the same commands locally. If `dart format` or `analyze` fails on existing code, ask whether to fix the code or leave that step out for now. Don't silently drop the step.

## 3. `.github/workflows/release.yml` (optional)

Triggered by `v*` tags. Android runs on `ubuntu-latest` and iOS on `macos-latest`.

```yaml
on: { push: { tags: ['v*'] } }
jobs:
  android:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with: { distribution: temurin, java-version: '17' }
      - uses: subosito/flutter-action@v2
        with: { flutter-version: "X.Y.Z", cache: true }
      - name: Signing files
        env:
          KEYSTORE_BASE64: ${{ secrets.ANDROID_KEYSTORE_BASE64 }}
          KEY_PROPERTIES: ${{ secrets.ANDROID_KEY_PROPERTIES }}
        run: |
          echo "$KEYSTORE_BASE64" | base64 -d > android/app/upload-keystore.jks
          printf '%s' "$KEY_PROPERTIES" > android/key.properties
      - run: flutter build appbundle --release
      - uses: actions/upload-artifact@v4
        with: { name: aab, path: build/app/outputs/bundle/release/*.aab }
```
iOS: `flutter build ipa --export-options-plist=ios/ExportOptions.plist` needs a distribution certificate and profile in the runner keychain. The simplest options are fastlane `match`, or Xcode automatic signing with an App Store Connect API key (`-allowProvisioningUpdates` with `-authenticationKeyPath`). Point to `flutter-fastlane` rather than writing keychain scripts from memory.

## 4. Secrets: the user adds them

Tell the user what to create in GitHub → Settings → Secrets and variables → Actions, and how to make each value locally. **Don't read or print the values yourself.**
- `ANDROID_KEYSTORE_BASE64`: `base64 -i android/app/upload-keystore.jks | pbcopy` (macOS)
- `ANDROID_KEY_PROPERTIES`: the contents of `android/key.properties`, with `storeFile=upload-keystore.jks`
- iOS: `APP_STORE_CONNECT_API_KEY` (.p8 contents), `ASC_KEY_ID`, `ASC_ISSUER_ID`, plus match secrets if used.

If `gh` is available and the user agrees, `gh secret set NAME < file` avoids pasting.

Workflows from forks don't get secrets, which is why `ci.yml` uses none.

## 5. Verify

Commit on a branch and push only when the user asks. Then `gh run watch` or check the Actions tab. Common failures: a different Flutter version (lints differ), golden tests that differ between macOS and Linux (run goldens on one OS only), and `pub get` failing on private git dependencies (needs a deploy key).
