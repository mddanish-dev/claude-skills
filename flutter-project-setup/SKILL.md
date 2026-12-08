---
name: flutter-project-setup
description: Bootstrap a new Flutter app from scratch by asking a fixed set of setup questions (app name, platforms, Android package name, iOS Bundle ID, debug suffix, description, starter code, app icon, splash screen, languages, Flutter version pinning, editor launch configs, git, project location) and then creating and configuring the project to match the answers. Use when the user wants to create, start, scaffold, bootstrap or set up a new Flutter project or app. Not for changing an existing project's settings one at a time.
---

# Flutter project setup

Two phases: **ask everything first**, then **build the project in one go**. Don't create files until the user has confirmed the summary.

- `references/questions.md` has every question: exact wording, options, recommended (★) answer, when to ask it, and validation rules. Read the whole file once, in a single read, before asking anything. Don't re-read it between rounds.
- `references/setup-steps.md` says how to apply each answer. Read it before phase 2.
- `scripts/validate.py` checks the typed identifiers. `scripts/set_ios_bundle_id.py` sets the iOS bundle IDs per build configuration.

`$SKILL` below means this skill's folder.

## Phase 1: ask

Every answer you get back costs a full turn, so collect answers in batches, not one at a time. AskUserQuestion takes up to 4 questions in one call and shows them to the user **one by one**. All the answers come back together in a single turn. Use that: the user still sees one question at a time, but you only run once per round.

Ask in these rounds. Earlier answers decide later questions, so keep this order.

| Round | How | Questions |
|---|---|---|
| 1 | chat message, plain text | Q1 App name only. No options and no AskUserQuestion |
| — | one Bash call | `validate.py suggest-project "<Q1>"` gives the project name (see Notes) |
| 2 | AskUserQuestion | Q2 Platforms, Q6 Description, Q7 Starter code |
| 3 | one chat message, only if needed | Q3 Android package name (if Android). Q4 as free text too, if iOS is selected and "Same as Android" won't apply |
| — | one Bash call | `validate.py android/ios` for the round 3 answers, chained with `;` |
| 4 | AskUserQuestion | Q4 iOS Bundle ID (if "Same as Android" applies), Q5 Debug suffix (if Android or iOS), Desktop OSes (if Desktop was picked), Q8 App icon |
| 5 | AskUserQuestion | Q9 Splash screen, Q10 Localization, Q11 Version pinning, Q12 Editor configs |
| 6 | AskUserQuestion | Q13 Git, Q14 Project location |
| 7 | AskUserQuestion, only if needed | Git host (GitHub ★ · GitLab · Bitbucket), repo visibility (Private ★ · Public) |
| 8 | one chat message, only if needed | every remaining free-text detail together: icon path, logo path, brand color, language codes and template, repo owner if not their own account |
| — | one Bash call | every remaining check: suffix, icon size, color format, Q14 location checks |

Rules for asking:
- Drop a question from its round when its condition isn't met or the user already answered it in their request. Record that answer and say so in the summary. Don't move later questions up to fill the space.
- Put the ★ option first and add " (Recommended)" to its label. The tool adds "Other" itself, where the user can type their own value. Map every "type it" option (description, custom suffix, typed path) to Other, so the typed value comes back in the same round with no follow-up turn. If a question would be left with fewer than 2 options, keep the "type it" option with the description "or type it under Other". Ask for the text in round 8 only when it was picked without any text.
- If Q14 is "Pick a folder in a dialog", open the dialog right after round 6, before round 7.
- Ask every question word for word as its **Ask** line in `references/questions.md` gives it, with the main sentence in bold and any helper text kept as-is. Don't rephrase it or add extra words. This applies to chat messages and to each question in an AskUserQuestion call.
- Write nothing between rounds: no recap of the answers and no comment on them. Go straight to the next tool call. The summary comes once, at Confirm.
- Validate answers in batches (the Bash rows above), not after each answer. If something fails, re-ask only the failing items, all in one message or one AskUserQuestion call, with the printed reason. Identifiers use `python3 -I "$SKILL/scripts/validate.py" <kind> "<value>"`. The icon must be a 1024×1024 PNG (`sips -g pixelWidth -g pixelHeight <file>` on macOS, or Python). Colors must be `#RRGGBB`.
- Without AskUserQuestion, ask each round as one chat message with the questions numbered, lettered options, and ★ on the recommended one. The user answers the whole round in one reply.

Notes:
- **Project name** (the Dart package name and folder name) isn't asked. Make it from the app name the way Flutter expects it, in snake_case: `validate.py suggest-project "<Q1>"` (e.g. `My App` → `my_app`). Show it in the summary, where the user can still change it. If they do, check the new name with `validate.py project`.
- **Platforms** has 6 options, more than AskUserQuestion allows. In round 2 ask multi-select `Android · iOS · Web · Desktop`. If Desktop is picked, ask multi-select `Windows · macOS · Linux` in round 4.
- **Git** has 5 options. In round 6 ask `Init + remote ★ · Init, local only · Don't init`. If "Init + remote", ask the host in round 7.
- **Debug suffix** only affects Android and iOS. If neither is selected, skip it and record "n/a".
- **Project location** offers exactly two options, "Pick a folder in a dialog" and "Type a path", with no ★. Never add an option holding a path (current folder, this session's working directory, workspace, home). "Pick a folder in a dialog" opens the OS folder picker (see Q14 in `references/questions.md`); if the dialog can't open or is cancelled, ask for a typed path in round 8. Run the Q14 checks on whatever path comes back.

## Confirm

Show one summary table (topic → answer) with the derived values filled in:
- the project name made from Q1
- the project folder: the full absolute path `<location>/<project_name>` from Q14. Stop if it already exists and ask for another location.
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
7. App icon.
8. Splash screen.
9. Editor launch configs.
10. Verify: `flutter pub get`, `dart format .`, `flutter analyze` with no errors, and `flutter test` if a `test/` folder exists. Fix what fails before going on.
11. Git: init, first commit, then the remote. Creating a remote repository and pushing publish code, so get a clear yes first and ask whether it should be private or public.

Use the pinned SDK for every command after step 5 (`fvm flutter …` / `fvm dart …`, or `puro flutter …`).

## Finish

Report:
- where the project is and how to run it (`cd <location>/<project_name> && flutter run` with the full path, or the `fvm`/`puro` form)
- the final IDs per build type
- what's still a placeholder and needs action later: icon, splash, description, translations
- anything skipped or that failed, with the reason

If related skills are installed (`flutter-app-icon`, `flutter-l10n`, `flutter-flavors`, `flutter-release-signing`, `flutter-ci`), mention the next one that fits, for example release signing before the first store build.
