---
name: flutter-backup-migration
description: Change a Flutter app's saved data format or backup/export file safely, covering schema versioning, migrations from every older version, never losing data on a bad read, rejecting backups from newer app versions, and tests built from real old samples. Use when the user changes a model that is persisted (shared_preferences JSON, Hive, Isar, sqflite/drift, files), adds or renames fields, changes the backup file format, or reports data lost after an update or restore.
---

# Safe data format changes and migrations

User data that disappears after an update is the worst bug an offline app can have: there's no server copy. Handle every change to what's persisted as a migration, even if it's "just a new field".

## 1. Map the storage

```bash
grep -rnE 'SharedPreferences|getString|setString|Hive|Isar|sqflite|drift|openDatabase|path_provider|File\(' lib/ | grep -v '^lib/.*_test' | head -30
grep -rnE "version|schema|migrat|legacy|fromJson|toJson" lib/ | head -40
```
For each store, write down: the key or file, the format, whether a version field exists, the code that reads and writes it, and the export/import (backup) path. Then list every format version that has ever shipped. Check `git log -p` on the model files and tags to find them.

## 2. Check for these problems first

Report any of these before making changes:
- **A failed read that resets to empty.** Code like `catch (_) { items = []; }` on load means one bad parse, and the next save **overwrites** the user's data. Instead: keep the raw string, copy it to a `<key>.corrupt.<timestamp>` key or file, start empty in memory, and don't overwrite the original until the user acts (or keep the corrupt copy permanently).
- **No version field.** Add `"version": N` now, and treat a missing field as the oldest format.
- **A newer backup restored into an older app.** The restore must reject `version > current` with a clear message ("This backup was made by a newer version. Update the app first."), instead of silently dropping unknown fields.
- **Restoring a backup doesn't validate the whole file before replacing data.** Parse and migrate the backup completely first, and replace the live data only after that succeeds.
- **Writes that aren't atomic.** For files, write to `name.tmp` and then `rename`. For multi-key prefs, keep one JSON blob.

## 3. Make the change

- Bump the version constant. Add one migration step per version: `v1 → v2`, `v2 → v3`, and so on. Chain them, so any old format reaches the current one.
  ```dart
  Map<String, dynamic> migrate(Map<String, dynamic> j) {
    var v = (j['version'] as int?) ?? 1;
    if (v > currentVersion) throw const FormatException('newer');
    while (v < currentVersion) { j = _steps[v]!(j); v++; }
    return j;
  }
  ```
- Use the same `migrate` for both saved data and backup files.
- New fields: give them a default in `fromJson`. Renamed fields: read the old name as a fallback for at least one version. Removed fields: ignore them, never fail on them.
- Write the new version only after migrating. Keep the old key or file until the new one is saved, and delete it later or never.
- Never change the meaning of an existing field in place (for example cents vs units, or the date format). Add a new field and migrate.

## 4. Tests from real samples

Put real JSON from every shipped version under `test/fixtures/` (export a backup from an old build, or rebuild it from the old `toJson` in git history). Use made-up names and amounts. Tests:
- each fixture migrates to current and keeps every record (count people, items, totals),
- current → export → restore gives identical data,
- `version > current` is rejected and the existing data is unchanged,
- a truncated or garbage file is rejected and the existing data is unchanged,
- a corrupt stored value doesn't get overwritten on the next save.

```bash
flutter test test/migration_test.dart
```

## 5. Before release

Install the **previous store build**, add data, back it up, then install the new build over it (`flutter install` or `adb install -r`). Check that everything is still there and that the old backup restores. Mention the migration in the release notes if users will see it (`flutter-version-bump`).
