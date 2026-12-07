---
name: flutter-project-setup
description: Bootstrap a new Flutter app from scratch by asking a fixed set of setup questions (app name, Dart package name, platforms, Android package name, iOS Bundle ID, debug suffix, description, starter code, app icon, splash screen, languages, force update, Flutter version pinning, editor launch configs, git, project location) and then creating and configuring the project to match the answers. Use when the user wants to create, start, scaffold, bootstrap or set up a new Flutter project or app. Not for changing an existing project's settings one at a time.
---

# Flutter project setup

Two phases: **ask everything first**, then **build the project in one go**. Don't create files until the user has confirmed the summary.

- `references/questions.md` has every question: exact wording, options, recommended (★) answer, when to ask it, and validation rules. Read it before asking anything.
- `references/setup-steps.md` says how to apply each answer. Read it before phase 2.
- `references/force-update.md` has the Dart code for the minimum-version stub.
- `scripts/validate.py` checks the typed identifiers. `scripts/set_ios_bundle_id.py` sets the iOS bundle IDs per build configuration.

`$SKILL` below means this skill's folder.

## Phase 1: ask

Ask the questions in the rounds below, in this order. Earlier answers decide later questions, so don't reorder.

Rules for asking:
- Use AskUserQuestion when it's available. It takes at most 4 questions per call and 2–4 options per question. Put the ★ option first and add " (Recommended)" to its label. The tool adds "Other" itself, so options marked "type it" in the sheet map to "Other".
- Questions with no options (pure free text) are asked in a normal chat message. Ask them together when they come in the same round.
- Without AskUserQuestion, ask each round as one chat message with numbered options and ★ on the recommended one.
- Skip a question whose condition isn't met. Never ask a question the user already answered in their request: record that answer and say so in the summary.
- Validate every typed identifier with `python3 -I "$SKILL/scripts/validate.py" <kind> "<value>"` and re-ask with the printed reason until it passes.

| Round | How | Questions (see `references/questions.md`) |
|---|---|---|
| 1 | chat | Q1 App display name |
| 2 | AskUserQuestion | Q2 Project name (suggest with `validate.py suggest-project`), Q3 Platforms (multi-select, see note), Q7 Description, Q8 Starter code |
| 3 | chat | Q4 Android package name (only if Android). If iOS is selected and the "Same as Android" option won't be offered, ask Q5 here too as free text |
| 4 | AskUserQuestion | Q5 iOS Bundle ID (when "Same as Android" applies), Q6 Debug suffix, Q9 App icon, Q10 Splash screen |
| 5 | AskUserQuestion | Q11 Localization, Q12 Force update, Q13 Flutter version pinning, Q14 Editor launch configs |
| 6 | AskUserQuestion | Q15 Git (two steps, see note), Q16 Project location |
| 7 | chat | Follow-ups that the answers need: icon file path, logo file path, brand color, extra languages, custom suffix, description text, typed project location |

Notes:
- **Platforms** has 6 options, more than AskUserQuestion allows. Ask multi-select `Android · iOS · Web · Desktop`. If Desktop is picked, follow up with multi-select `Windows · macOS · Linux`.
- **Git** has 5 options. First ask `Init + remote ★ · Init, local only · Don't init`. If "Init + remote", follow up with `GitHub ★ · GitLab · Bitbucket`.
- **Debug suffix** only affects Android and iOS. If neither is selected, skip it and record "n/a".
- **Project location** shows the real current directory in the ★ label. "Pick a folder in a dialog" opens the OS folder picker (see Q16 in `references/questions.md`); if the dialog can't open or is cancelled, ask for a typed path instead. Run the Q16 checks on whatever path comes back.
- Check follow-up files exist before moving on: the icon must be a 1024×1024 PNG (`sips -g pixelWidth -g pixelHeight <file>` on macOS, or Python). Colors must be `#RRGGBB`.

## Confirm

Show one summary table (topic → answer) with the derived values filled in:
- the project folder: the full absolute path `<location>/<project_name>` from Q16. Stop if it already exists and ask for another location.
- Android release / debug IDs, iOS release / debug IDs
- the Flutter version that will be pinned (`flutter --version`)

Ask "Create the project with these settings?" and wait for yes. Let them change any answer here.

## Phase 2: build

Follow `references/setup-steps.md` in this order. Each step is skipped when its answer says so.

1. Check tools: `flutter`, plus `fvm`/`puro` if chosen, plus `git`. If a tool is missing, tell the user how to install it and ask before installing anything.
2. `flutter create` at `<location>/<project_name>` with the platforms, org, project name, description and `--empty` if chosen.
3. Android package name, iOS Bundle ID and debug suffix.
4. App display name on every selected platform.
5. Flutter version pinning (FVM or Puro).
6. Localization.
7. Force-update stub.
8. App icon.
9. Splash screen.
10. Editor launch configs.
11. Verify: `flutter pub get`, `dart format .`, `flutter analyze` with no errors, and `flutter test` if a `test/` folder exists. Fix what fails before going on.
12. Git: init, first commit, then the remote. Creating a remote repository and pushing publish code, so get a clear yes first and ask whether it should be private or public.

Use the pinned SDK for every command after step 5 (`fvm flutter …` / `fvm dart …`, or `puro flutter …`).

## Finish

Report:
- where the project is and how to run it (`cd <location>/<project_name> && flutter run` with the full path, or the `fvm`/`puro` form)
- the final IDs per build type
- what's still a placeholder and needs action later: icon, splash, description, store URLs in the force-update stub, remote-version source, translations
- anything skipped or that failed, with the reason

If related skills are installed (`flutter-app-icon`, `flutter-l10n`, `flutter-flavors`, `flutter-release-signing`, `flutter-ci`), mention the next one that fits, for example release signing before the first store build.
