# Claude Code skills

Skills for [Claude Code](https://claude.com/claude-code).

| Skill | What it does |
|---|---|
| [flutter-bundle-id](flutter-bundle-id/SKILL.md) | Show or change a Flutter app's Android applicationId and iOS bundle identifier, separately for debug and release |
| [flutter-app-name](flutter-app-name/SKILL.md) | Set the home-screen app name on Android and iOS, with a different name for debug builds |
| [flutter-release-signing](flutter-release-signing/SKILL.md) | Set up or check Android upload-key signing and iOS release signing, without leaking secrets |
| [flutter-store-screenshots](flutter-store-screenshots/SKILL.md) | Generate Play Store / App Store screenshots and the feature graphic from the real UI with flutter_test |

## Install

Copy a skill folder into `~/.claude/skills/` (all projects) or `<project>/.claude/skills/` (one project):

```bash
git clone <this repo> /tmp/claude-skills
cp -R /tmp/claude-skills/flutter-bundle-id ~/.claude/skills/   # or any other skill folder
```

Claude Code picks it up automatically. Run one with `/<skill-name>`, or just ask about the task it covers.
