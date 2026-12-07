# Claude Code skills

Skills for [Claude Code](https://claude.com/claude-code).

| Skill | What it does |
|---|---|
| [flutter-bundle-id](flutter-bundle-id/SKILL.md) | Show or change a Flutter app's Android applicationId and iOS bundle identifier, separately for debug and release |
| [flutter-app-name](flutter-app-name/SKILL.md) | Set the home-screen app name on Android and iOS, with a different name for debug builds |
| [flutter-release-signing](flutter-release-signing/SKILL.md) | Set up or check Android upload-key signing and iOS release signing, without leaking secrets |
| [flutter-store-screenshots](flutter-store-screenshots/SKILL.md) | Generate Play Store / App Store screenshots and the feature graphic from the real UI with flutter_test |
| [flutter-version-bump](flutter-version-bump/SKILL.md) | Bump the version and build number, and write store release notes and a changelog from git history |
| [flutter-app-icon](flutter-app-icon/SKILL.md) | Generate launcher icons (adaptive, themed, iOS dark/tinted), a debug icon and the Play Store icon |
| [flutter-flavors](flutter-flavors/SKILL.md) | Add dev/staging/prod flavors with their own IDs, names, icons and Firebase configs |
| [flutter-play-release](flutter-play-release/SKILL.md) | Build and check the AAB, the store listing limits, data safety answers, content rating and the rollout |
| [flutter-privacy-policy](flutter-privacy-policy/SKILL.md) | Write or check the privacy policy against the code, and add the iOS privacy manifest |
| [flutter-l10n](flutter-l10n/SKILL.md) | Set up gen-l10n, move hardcoded strings to ARB, add languages and RTL support |
| [flutter-deep-links](flutter-deep-links/SKILL.md) | Set up Android App Links, iOS Universal Links and custom schemes, and route them to screens |

## Install

Copy a skill folder into `~/.claude/skills/` (all projects) or `<project>/.claude/skills/` (one project):

```bash
git clone <this repo> /tmp/claude-skills
cp -R /tmp/claude-skills/flutter-bundle-id ~/.claude/skills/   # or any other skill folder
```

Claude Code picks it up automatically. Run one with `/<skill-name>`, or just ask about the task it covers.
