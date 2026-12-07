# Setup questions

Ask with this wording. ★ = recommended option; put it first.

## Q1. App display name
- **Ask:** What's your app's name? (what users see under the icon)
- **Input:** free text, e.g. `My App`
- **When:** always

## Q2. Project name
- **Ask:** What's the project (Dart package) name?
- **Options:** Suggested from app name ★ (e.g. `my_app`; show the actual suggestion from `validate.py suggest-project "<Q1>"` in the label) · Type my own (snake_case)
- **When:** always
- **Validate:** `validate.py project` (snake_case, starts with a letter, not a Dart keyword)

## Q3. Platforms
- **Ask:** Which platforms should the project include?
- **Options (multi-select):** Android · iOS · Web · Windows · macOS · Linux. No recommended option.
- **When:** always. At least one is required.

## Q4. Android package name
- **Ask:** What's your Android package name?
- **Input:** free text, e.g. `com.yourcompany.myapp`
- **When:** only if Android is selected
- **Rules:** 2+ segments, each starts with a letter, only `a-z 0-9 _`. `validate.py android` also rejects Java/Kotlin keywords.

## Q5. iOS Bundle ID
- **Ask:** What's your iOS Bundle ID?
- **Options:** Same as Android ★ · Type a different one
  - Offer "Same as Android" only if Q4 was asked and its answer has no underscores. Otherwise ask as free text.
- **When:** only if iOS is selected
- **Rules:** only `A-Z a-z 0-9 - .`, no underscores (`validate.py ios`)

## Q6. Debug suffix (debug + profile)
- **Ask:** Add a .debug suffix to the Android package name and iOS Bundle ID for debug and profile builds?
- **Options:** Yes, use .debug ★ · Use a different suffix (type it, e.g. `.dev`) · No suffix
- **Helper text:** e.g. `com.yourcompany.myapp.debug`, using their real ID
- **When:** always per the sheet; skip with "n/a" if neither Android nor iOS is selected
- **Rules:** starts with a dot, then a letter, then only `a-z 0-9` (`validate.py suffix`)

## Q7. Description
- **Ask:** What's the one-line description?
- **Options:** Type a description · Leave blank for now
- **When:** always

## Q8. Starter code
- **Ask:** What starter code?
- **Options:** Empty main.dart only ★ · Keep counter demo
- **When:** always

## Q9. App icon
- **Ask:** Do you have an app icon?
- **Options:** I have a 1024×1024 icon file · Use placeholder for now ★
- **When:** always
- **Follow-up:** if they have one, ask for the file path. Check it's a PNG, exactly 1024×1024, and ideally has no transparency (iOS rejects alpha in the App Store icon).

## Q10. Splash screen
- **Ask:** What splash screen?
- **Options:** Logo on brand color · Brand color only · Placeholder for now ★
- **When:** always
- **Follow-up:** brand color as `#RRGGBB` for the first two. For "Logo on brand color", ask for a logo PNG and offer the Q9 icon file if there is one.

## Q11. Localization
- **Ask:** Which languages?
- **Options:** English only (ready for more) ★ · English + Arabic (RTL) · Other (type them)
- **When:** always
- **Follow-up:** for Other, get the language codes (e.g. `en, fr, ur`). Confirm which one is the template (default `en`).

## Q12. Force update
- **Ask:** Add a force-update mechanism?
- **Options:** Add minimum-version check stub ★ · Later
- **When:** always

## Q13. Flutter version pinning
- **Ask:** How should the Flutter version be pinned?
- **Options:** FVM ★ · Puro · No pinning
- **When:** always

## Q14. Editor launch configs
- **Ask:** Which editor launch configs?
- **Options:** VS Code (debug, profile, release) ★ · Android Studio run configs · Both · None
- **When:** always

## Q15. Git
- **Ask:** How should git be set up?
- **Options:** Init + GitHub remote ★ · Init + GitLab remote · Init + Bitbucket remote · Init, local only · Don't init
- **When:** always
- **Follow-up for a remote:** repository name (default: project name), private ★ or public, and owner/workspace if not the user's own account.

## Q16. Project location
- **Ask:** Where should the project folder be created?
- **Options:** Current folder ★ (show the real path in the label, e.g. `/Users/you/workspace/my_app`) · Pick a folder in a dialog · Type a path (maps to "Other")
- **When:** always. Skip if the user already named a location in their request.
- **Dialog:** opens the OS's own folder picker and waits for the user. Only works when Claude runs on the user's desktop (not over SSH, in the cloud or in a container).
  - macOS: `osascript -e 'POSIX path of (choose folder with prompt "Choose where to create <name>")'`. Cancel exits with error -128: ask again.
  - Linux: `zenity --file-selection --directory --title "Choose where to create <name>"` if `zenity` is installed.
  - Windows: `powershell -NoProfile -Command "Add-Type -AssemblyName System.Windows.Forms; $d = New-Object System.Windows.Forms.FolderBrowserDialog; if ($d.ShowDialog() -eq 'OK') { $d.SelectedPath }"`
  - If the command fails, isn't available or returns nothing, say so and ask for a typed path.
- **Validate** the chosen parent folder:
  - Expand `~` and make the path absolute.
  - It must exist and be writable. If it doesn't exist, ask before creating it (`mkdir -p`).
  - `<location>/<Q2>` must not exist yet. If it does, ask for another location or project name.
  - If `git -C <location> rev-parse --show-toplevel` succeeds, the folder is inside an existing git repo: warn that Q15 would nest a repo inside it, and ask whether to continue or pick another folder.
