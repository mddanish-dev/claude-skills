---
name: flutter-version-bump
description: Bump a Flutter app's version (the name and build number in pubspec.yaml) for a new release, and write the release notes, both the short store "What's new" text and a full changelog from git history. Use when the user wants to bump the version, prepare a release, increment the build number, fix "version code already used" upload errors, or write release notes / what's new / a changelog.
---

# Flutter version bump and release notes

`pubspec.yaml` holds `version: <name>+<build>`, for example `1.4.0+12`. Flutter turns it into Android `versionName`/`versionCode` and iOS `CFBundleShortVersionString`/`CFBundleVersion`, as long as the native files still point at it.

## 1. Read the current state

```bash
grep -n '^version:' pubspec.yaml
G=$(ls android/app/build.gradle.kts android/app/build.gradle 2>/dev/null | head -1)
grep -n 'versionCode\|versionName' "$G"                       # should be flutter.versionCode / flutter.versionName
grep -nA1 'CFBundleShortVersionString\|CFBundleVersion' ios/Runner/Info.plist   # should be $(FLUTTER_BUILD_NAME) / $(FLUTTER_BUILD_NUMBER)
git tag --sort=-creatordate | head -5
ls store_listing/release-notes.md CHANGELOG.md fastlane/metadata/android/*/changelogs 2>/dev/null
```

If Gradle or Info.plist has hardcoded numbers instead of the Flutter variables, point that out. A bump in pubspec won't reach that platform until it's fixed.

## 2. Pick the new version

- Build number: **always** +1 over the highest build ever uploaded to either store, not just the one in pubspec. Play rejects a version code it has seen before, even from a draft or an internal track. If the user mentions an upload error, ask what the store's latest build number is.
- Version name: use semver. Bump the **patch** for fixes only, the **minor** for new features, and the **major** for big redesigns or breaking data changes. Suggest one based on the changes in step 3, and let the user decide.
- Name and build are independent. Never reset the build number when the name goes up.

Edit only the `version:` line in `pubspec.yaml`.

## 3. Gather what changed

```bash
LAST=$(git describe --tags --abbrev=0 2>/dev/null)   # or the commit that last changed version:
[ -z "$LAST" ] && LAST=$(git log -n1 --format=%H -G'^version:' -- pubspec.yaml)
git log --no-merges --format='%h %s' "$LAST"..HEAD
git diff --stat "$LAST"..HEAD -- lib/
```

Commit messages are often vague. Skim the diffs in `lib/` to see what users will notice, and leave out refactors, dependency bumps and tooling.

## 4. Write the notes

Follow the format the project already uses (for example `store_listing/release-notes.md`, `CHANGELOG.md`, or fastlane `changelogs/<build>.txt`). If there's none, create `store_listing/release-notes.md` with:

1. A **store block**, ready to paste: Play allows 500 characters per language (wrap it in `<en-US>…</en-US>`); App Store "What's New" allows 4000. Write short bullets that lead with what the user gets ("Back up your data and restore it on a new phone"), not with what the code changed. Count the characters and report the count.
2. A **full changelog** for the team, with one bolded line per feature or fix.

Write in plain words, and don't overstate ("faster" only if it was measured). Mention migrations users will notice, such as data moving or settings resetting.

## 5. Finish

- Show the diff: the `pubspec.yaml` line and the notes.
- Offer, but don't run without asking, to commit `Release <name> (<build>)` and tag it `v<name>`. Tags are pushed separately with `git push origin v<name>`.
- Then the build: `flutter build appbundle` / `flutter build ipa`. The `flutter-release-signing` and `mobile-release-check` skills cover the checks before upload.
