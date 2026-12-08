---
name: flutter-project-setup
description: Bootstrap a new Flutter app from scratch by asking a fixed set of setup questions (app name, project location, platforms, Android package name, iOS Bundle ID, build flavors, description, starter code, app icon, splash screen, languages, Flutter version pinning, editor launch configs, git) and then creating and configuring the project to match the answers. Use when the user wants to create, start, scaffold, bootstrap or set up a new Flutter project or app. Not for changing an existing project's settings one at a time.
---

# Flutter project setup

Two phases: **ask everything first**, then **build the project in one go**. Don't create files until the user has confirmed the summary.

- `references/questions.md` has every question: exact wording, options, recommended (★) answer, when to ask it, and validation rules. Read the whole file once, in a single read, before asking anything. Don't re-read it between questions.
- `references/setup-steps.md` says how to apply each answer. Read it before phase 2.
- `scripts/validate.py` checks the typed identifiers. `scripts/set_ios_bundle_id.py` sets the iOS bundle IDs, and `scripts/add_ios_flavors.py` adds the iOS flavor configurations and schemes.

`$SKILL` below means this skill's folder.

## Phase 1: ask

Ask **one question at a time**: one question per message or per AskUserQuestion call, then wait for the answer before asking the next. Never put two questions in one AskUserQuestion call or one chat message. Follow-ups (a file path, a color, language codes) are their own questions too, asked right after the answer that needs them.

Ask in this order. Earlier answers decide later questions.

| # | How | Question | Ask when |
|---|---|---|---|
| 1 | chat message, plain text | Q1 App name | always |
| — | Bash | `validate.py suggest-project "<Q1>"` gives the project name (see Notes) | |
| 2 | AskUserQuestion | Q2 Project location, then the dialog and the Q2 checks | always |
| 3 | AskUserQuestion, multi-select | Q3 Platforms: `Android · iOS · Web · Desktop` | always |
| 4 | AskUserQuestion, multi-select | Desktop OSes: `Windows · macOS · Linux` | Desktop picked |
| 5 | AskUserQuestion, or chat message | Q4 Android package name, then `validate.py android` if typed | Android picked |
| 6 | AskUserQuestion, or chat message | Q5 iOS Bundle ID, then `validate.py ios` if typed | iOS picked |
| 7 | AskUserQuestion | Q6 Build flavors, then `validate.py flavors` if typed | Android or iOS picked |
| 7a | chat message | Flavor names, then `validate.py flavors` | "Other" picked without names |
| 7b | chat message | Which flavor is production (see Q6) | typed names have no single `prod`/`production` |
| 8 | AskUserQuestion | Q7 Description | always |
| 9 | AskUserQuestion | Q8 Starter code | always |
| 10 | AskUserQuestion | Q9 App icon | always |
| 11 | chat message | Icon file path, then the 1024×1024 PNG check | they have an icon and didn't type the path |
| 12 | AskUserQuestion | Q10 Splash screen | always |
| 13 | chat message | Brand color `#RRGGBB` | splash uses a brand color |
| 14 | AskUserQuestion | Logo path: `Use the app icon file ★ · Type a path` | "Logo on brand color" |
| 15 | AskUserQuestion | Q11 Localization | always |
| 16 | chat message | Language codes and which one is the template | "Other" picked without codes |
| 17 | AskUserQuestion | Q12 Version pinning | always |
| 18 | AskUserQuestion | Q13 Editor configs | always |
| 19 | AskUserQuestion | Q14 Git: `Init + remote ★ · Init, local only · Don't init` | always |
| 20 | AskUserQuestion | Git host: `GitHub ★ · GitLab · Bitbucket` | "Init + remote" |
| 21 | AskUserQuestion | Repo visibility: `Private ★ · Public` | "Init + remote" |
| 22 | chat message | Repo owner/workspace, if not their own account | the user says it isn't theirs |

Rules for asking:
- Skip a question when its condition isn't met or the user already answered it in their request. Record that answer and say so in the summary.
- Put the ★ option first and add " (Recommended)" to its label. The tool adds "Other" itself, where the user can type their own value. Map every "type it" option (description, custom flavor names, typed path) to Other, so the typed value comes back with the answer. If a question would be left with fewer than 2 options, keep the "type it" option as a real option with the description "You'll type it next". When it is picked, the very next question is a plain chat message asking for the value (Q5: "**Type your iOS Bundle ID.**"), so the user's reply box is the text field. Do the same whenever a "type it" option comes back without any text.
- Ask every question word for word as its **Ask** line in `references/questions.md` gives it, with the main sentence in bold and any helper text kept as-is. Don't rephrase it or add extra words.
- Write nothing between questions: no recap of the answer and no comment on it. Go straight to the next question. The summary comes once, at Confirm.
- Validate each typed answer as soon as it comes in, before asking the next question. If it fails, ask the same question again with the printed reason. Identifiers use `python3 -I "$SKILL/scripts/validate.py" <kind> "<value>"`. The icon must be a 1024×1024 PNG (`sips -g pixelWidth -g pixelHeight <file>` on macOS, or Python). Colors must be `#RRGGBB`.
- Without AskUserQuestion, ask each question as its own chat message with lettered options and ★ on the recommended one.

Notes:
- **Project name** (the Dart package name and folder name) isn't asked. Make it from the app name the way Flutter expects it, in snake_case: `validate.py suggest-project "<Q1>"` (e.g. `My App` → `my_app`). Show it in the summary, where the user can still change it. If they do, check the new name with `validate.py project`.
- **Platforms** has 6 options, more than AskUserQuestion allows, so Desktop is one option there and the desktop OSes are asked next.
- **Git** has 5 options, so it is split into Q14, the host and the visibility.
- **Android package name and iOS Bundle ID** offer Flutter's default `com.example.…` ID as an option (`validate.py suggest-ids <project_name>`), never marked ★, because Google Play rejects it. The iOS question offers it only if the user also picked it for Android, or Android wasn't selected (see Q5 in `references/questions.md`). If the user picks it and later changes the project name in the summary, make the default IDs again from the new name.
- **Build flavors** only apply to Android and iOS. If neither is selected, skip Q6 and record "n/a". Each flavor's ID suffix and display name aren't asked: they are derived (see Q6) and shown in the summary.
- **Project location** offers exactly two options, "Pick a folder in a dialog" and "Type a path", with no ★. Never add an option holding a path (current folder, this session's working directory, workspace, home). "Pick a folder in a dialog" opens the OS folder picker right away (see Q2 in `references/questions.md`); if the dialog can't open or is cancelled, ask for a typed path. Run the Q2 checks on whatever path comes back.

## Confirm

Show one summary table (topic → answer) with the derived values filled in:
- the project name made from Q1
- the project folder: the full absolute path `<location>/<project_name>` from Q2. Stop if it already exists and ask for another location.
- per flavor: Android ID, iOS ID and display name, with the production flavor marked (for "No flavors": the Android and iOS release IDs, and the debug/profile IDs with `.debug`)
- the Flutter version that will be pinned (`flutter --version`)

Ask "Create the project with these settings?" and wait for yes. Let them change any answer here.

## Phase 2: build

Follow `references/setup-steps.md` in this order. Each step is skipped when its answer says so.

1. Check tools: `flutter`, plus `fvm`/`puro` if chosen, plus `git`. If a tool is missing, tell the user how to install it and ask before installing anything.
2. `flutter create` at `<location>/<project_name>` with the platforms, org, project name, description and `--empty` if chosen.
3. Android package name, iOS Bundle ID and flavors.
4. App display name on every selected platform, and `lib/flavor.dart`.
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
- the final IDs and names per flavor (for "No flavors": release ID, and debug/profile ID with `.debug`)
- with flavors: every Android build now needs `--flavor` (plain `flutter run` fails on Android), e.g. `flutter run --flavor dev`, `flutter build appbundle --flavor <prod>`, `flutter build ipa --flavor <prod>`; and the Podfile lines from `add_ios_flavors.py` if it printed them
- what's still a placeholder and needs action later: icon, splash, description, translations, and a `com.example` ID (Google Play rejects it; use `flutter-bundle-id` to change it before publishing)
- anything skipped or that failed, with the reason

If related skills are installed (`flutter-app-icon`, `flutter-l10n`, `flutter-flavors`, `flutter-release-signing`, `flutter-ci`), mention the next one that fits, for example release signing before the first store build, or `flutter-flavors` for a separate Firebase project or icon per flavor.
