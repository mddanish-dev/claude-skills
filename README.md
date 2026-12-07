# Claude Code skills

Skills for [Claude Code](https://claude.com/claude-code).

### Project setup

| Skill | What it does |
|---|---|
| [flutter-project-setup](flutter-project-setup/SKILL.md) | New Flutter app from a fixed question list: IDs and debug suffix, name, icon, splash, l10n, force update, FVM/Puro, launch configs and git |

### App identity

| Skill | What it does |
|---|---|
| [flutter-bundle-id](flutter-bundle-id/SKILL.md) | Android applicationId and iOS bundle ID, separately for debug and release |
| [flutter-app-name](flutter-app-name/SKILL.md) | Home-screen name on Android and iOS, with a different name for debug |
| [flutter-app-icon](flutter-app-icon/SKILL.md) | Launcher icons (adaptive, themed, iOS dark/tinted), a debug icon and the Play Store icon |
| [flutter-flavors](flutter-flavors/SKILL.md) | dev/staging/prod flavors with their own IDs, names, icons and Firebase configs |

### Release

| Skill | What it does |
|---|---|
| [flutter-version-bump](flutter-version-bump/SKILL.md) | Version and build number, store release notes and a changelog from git |
| [flutter-release-signing](flutter-release-signing/SKILL.md) | Android upload key and iOS signing, without leaking secrets |
| [flutter-play-release](flutter-play-release/SKILL.md) | AAB checks, listing limits, data safety answers, content rating, rollout |
| [flutter-app-store-release](flutter-app-store-release/SKILL.md) | App Store Connect metadata, privacy labels, export compliance, common rejections |
| [flutter-store-screenshots](flutter-store-screenshots/SKILL.md) | Store screenshots and the feature graphic from the real UI with flutter_test |
| [flutter-privacy-policy](flutter-privacy-policy/SKILL.md) | Privacy policy checked against the code, and the iOS privacy manifest |
| [flutter-fastlane](flutter-fastlane/SKILL.md) | Upload to Play and TestFlight, and sync store metadata from the repo |
| [flutter-ci](flutter-ci/SKILL.md) | GitHub Actions: analyze and test on PRs, signed builds on tags |
| [flutter-store-aso](flutter-store-aso/SKILL.md) | Store title, keywords, description and screenshot captions for search and installs, plus listing experiments |
| [store-listing-policy-check](store-listing-policy-check/SKILL.md) | Check listing text and images for rejection reasons and claims the code doesn't support |
| [store-listing-sync](store-listing-sync/SKILL.md) | One listing source: generate fastlane metadata and find drift across listing, website, policy and app text |
| [store-reviews-reply](store-reviews-reply/SKILL.md) | Draft review replies checked against the code, sort feedback into issues, and follow up when fixes ship |
| [flutter-web-landing](flutter-web-landing/SKILL.md) | App website on GitHub Pages: landing, privacy and support pages, and deep link files |

### Quality

| Skill | What it does |
|---|---|
| [flutter-golden-tests](flutter-golden-tests/SKILL.md) | Screenshot regression tests that stay stable across machines |
| [flutter-accessibility](flutter-accessibility/SKILL.md) | Screen reader labels, tap targets, contrast and large text, with automated checks |
| [flutter-backup-migration](flutter-backup-migration/SKILL.md) | Versioned data and backup formats, migrations and tests, so no data is lost |
| [flutter-crash-reporting](flutter-crash-reporting/SKILL.md) | Crashlytics or Sentry with symbol upload, and the privacy updates it needs |
| [flutter-upgrade](flutter-upgrade/SKILL.md) | Flutter, package and Gradle/AGP/Kotlin/CocoaPods upgrades, one step at a time |

### Features

| Skill | What it does |
|---|---|
| [flutter-l10n](flutter-l10n/SKILL.md) | gen-l10n, ARB strings, new languages and RTL |
| [flutter-deep-links](flutter-deep-links/SKILL.md) | Android App Links, iOS Universal Links and custom schemes, routed to screens |
| [flutter-in-app-review](flutter-in-app-review/SKILL.md) | A rating prompt at the right moment, within store rules |
| [flutter-home-widget](flutter-home-widget/SKILL.md) | Android and iOS home screen widgets fed from Dart with home_widget |
| [flutter-feature-flags](flutter-feature-flags/SKILL.md) | Compile-time, local and remote flags for hiding work, gradual rollouts and kill switches |

## Install

Copy a skill folder into `~/.claude/skills/` (all projects) or `<project>/.claude/skills/` (one project):

```bash
git clone <this repo> /tmp/claude-skills
cp -R /tmp/claude-skills/flutter-bundle-id ~/.claude/skills/   # or any other skill folder
```

Claude Code picks it up automatically. Run one with `/<skill-name>`, or just ask about the task it covers.
