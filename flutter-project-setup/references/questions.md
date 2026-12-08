# Setup questions

Read this whole file once before the first question, and don't read it again. Ask the questions one at a time, in the order SKILL.md sets out, with this wording. ★ = recommended option; put it first.

## Q1. App display name
- **Ask:** **What's your app's name?** This is the name people see under the app icon, for example `My App`.
- **Input:** free text, e.g. `My App`
- **When:** always

## Q2. Project location
- **Ask:** **Where should the project folder be created?**
- **Options:** exactly these two: Pick a folder in a dialog · Type a path. No recommended option.
  - Don't add any other option, and never offer a ready-made path: not the current folder, the session's working directory, the workspace, the home folder or a recently used folder. The path must come from the dialog or from the user's typing.
- **When:** always. Skip if the user already named a location in their request.
- **Dialog:** opens the OS's own folder picker and waits for the user. Only works when Claude runs on the user's desktop (not over SSH, in the cloud or in a container).
  - macOS: `osascript -e 'POSIX path of (choose folder with prompt "Choose where to create <name>")'`. Cancel exits with error -128: ask again.
  - Linux: `zenity --file-selection --directory --title "Choose where to create <name>"` if `zenity` is installed.
  - Windows: `powershell -NoProfile -Command "Add-Type -AssemblyName System.Windows.Forms; $d = New-Object System.Windows.Forms.FolderBrowserDialog; if ($d.ShowDialog() -eq 'OK') { $d.SelectedPath }"`
  - If the command fails, isn't available or returns nothing, say so and ask for a typed path.
- **Validate** the chosen parent folder:
  - Expand `~` and make the path absolute.
  - It must exist and be writable. If it doesn't exist, ask before creating it (`mkdir -p`).
  - `<location>/<project_name>` must not exist yet. If it does, ask for another location.
  - If `git -C <location> rev-parse --show-toplevel` succeeds, the folder is inside an existing git repo: warn that setting up git (Q14) would put a new repo inside it, and ask whether to continue or pick another folder. If they continue, Q14 is still asked: "Don't init" is then a sensible answer.

## Q3. Platforms
- **Ask:** **Which platforms should the project include?**
- **Options (multi-select):** Android · iOS · Web · Windows · macOS · Linux. No recommended option.
- **When:** always. At least one is required.

## Q4. Android package name
- **Ask:** **What's your Android package name?** (e.g. `com.yourcompany.myapp`)
- **Options:** Use `com.example.<project_name>` · Type my own (description: "You'll type it next"). No recommended option.
  - The first option is Flutter's default, from `validate.py suggest-ids <project_name>` (the `android` line), with the real ID in the label. Its description: "Flutter's default. Fine for trying things out; Google Play rejects com.example, so change it before publishing." If the line says `none`, drop the option and ask as free text.
  - Don't offer any other ready-made ID: the `com.yourcompany.myapp` example stays in the question only.
- **Follow-up:** if "Type my own" is picked, ask straight away in chat: **Type your Android package name.** Then run `validate.py android`.
- **When:** only if Android is selected

## Q5. iOS Bundle ID
- **Ask:** **What's your iOS Bundle ID?**
- **Options:** Same as Android ★ · Use `com.example.<projectName>` · Type a different one (description: "You'll type it next")
  - Which ready-made option to offer depends on Q4:
    - **Q4 answered with Flutter's default `com.example` ID:** offer only the iOS `com.example` option, with nothing marked ★: Use `com.example.<projectName>` · Type a different one.
    - **Q4 answered with a typed ID:** offer only "Same as Android" ★, and only if that ID has no underscores: Same as Android ★ · Type a different one. Don't offer the `com.example` option.
    - **Q4 not asked (Android not selected):** offer only the iOS `com.example` option: Use `com.example.<projectName>` · Type a different one.
  - The `com.example` option is Flutter's default, from the `ios` line of `validate.py suggest-ids <project_name>` (camelCase, e.g. `com.example.myApp`), with the real ID in the label. Its description: "Flutter's default. Fine for trying things out; change it before publishing to the App Store." Leave it out if the line says `none`.
  - With no ready-made option left, ask as free text.
- **Follow-up:** if "Type a different one" is picked, ask straight away in chat: **Type your iOS Bundle ID.** Then run `validate.py ios`.
- **When:** only if iOS is selected
- **Rules:** only `A-Z a-z 0-9 - .`, no underscores (`validate.py ios`)

## Q6. Build flavors
- **Ask:** **Which build flavors should the app have?**
- **Options:** dev + staging + prod ★ · dev + prod · No flavors · Other (type the names, e.g. `dev, qa, prod`)
  - Ask only the question above, with no helper text. The "No flavors" option is just the label "No flavors", with an empty description.
- **When:** only if Android or iOS is selected; otherwise skip and record "n/a". Flavors are set up for Android and iOS only; web and desktop keep a single build.
- **Rules:** `validate.py flavors "<names>"`: 2 to 5 comma-separated names, each a lowercase letter then `a-z 0-9`, no duplicates, not `main`, `debug`, `release`, `profile` or `runner`, not starting with `test` or `androidtest`, and not a Dart keyword (each name becomes a Dart enum value).
- **Follow-up (Other only):** the production flavor is the one named `prod` or `production`. If none or both are there, ask in chat: **Which flavor is the store (production) build?**
- **Derived, not asked:** the production flavor gets no ID suffix and the plain app name. Every other flavor gets the suffix `.<flavor>` and the name `<App Name> <Flavor>` (`My App Dev`). Show these in the summary, where the user can change them. With "No flavors", debug and profile builds get the suffix `.debug` on Android and iOS, and release keeps the plain ID; the display name is the same for all three.

## Q7. Description
- **Ask:** **What's the one-line description?** A short summary of the app (e.g. "Track your daily water intake").
- **Options:** Use Flutter's default · Leave blank for now. No recommended option. The user types their own in "Other".
  - "Use Flutter's default" description: "A new Flutter project."
  - "Leave blank for now" description: "Left empty; you can add it to pubspec.yaml later."
- **When:** always

## Q8. Starter code
- **Ask:** **What starter code?**
- **Options:** Empty main.dart only ★ · Keep counter demo
- **When:** always

## Q9. App icon
- **Ask:** **Do you have an app icon?**
- **Options:** I have a 1024×1024 icon file · Use placeholder for now ★
- **When:** always
- **Follow-up:** if they have one, ask for the file path. Check it's a PNG, exactly 1024×1024, and ideally has no transparency (iOS rejects alpha in the App Store icon).

## Q10. Splash screen
- **Ask:** **What splash screen?**
- **Options:** Logo on brand color · Brand color only · Placeholder for now ★
- **When:** always
- **Follow-up:** brand color as `#RRGGBB` for the first two. For "Logo on brand color", ask for a logo PNG and offer the Q9 icon file if there is one.

## Q11. Localization
- **Ask:** **Which languages?**
- **Options:** English only ★ · English + Arabic (RTL) · Other (type them)
- **When:** always
- **Follow-up:** for Other, get the language codes (e.g. `en, fr, ur`). Confirm which one is the template (default `en`).

## Q12. Flutter version pinning
- **Ask:** **How should the Flutter version be pinned?**
- **Options:** FVM ★ · Puro · No pinning
- **When:** always

## Q13. Editor launch configs
- **Ask:** **Which editor launch configs?**
- **Options:** VS Code ★ · Android Studio · Both · None
  - Options show their name only, with an empty description.
- **When:** always

## Q14. Git
- **Ask:** **How should git be set up?**
- **Options:** Init + GitHub remote ★ · Init + GitLab remote · Init + Bitbucket remote · Init, local only · Don't init
- **When:** always
- **Follow-up for a remote:** repository name (default: project name), private ★ or public, and owner/workspace if not the user's own account.
