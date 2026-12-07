# Claude Code skills

Skills for [Claude Code](https://claude.com/claude-code).

| Skill | What it does |
|---|---|
| [flutter-bundle-id](flutter-bundle-id/SKILL.md) | Show or change a Flutter app's Android applicationId and iOS bundle identifier, separately for debug and release |

## Install

Copy a skill folder into `~/.claude/skills/` (all projects) or `<project>/.claude/skills/` (one project):

```bash
git clone <this repo> /tmp/claude-skills
cp -R /tmp/claude-skills/flutter-bundle-id ~/.claude/skills/
```

Claude Code picks it up automatically. Run it with `/flutter-bundle-id`, or just ask where the bundle ID is set.
