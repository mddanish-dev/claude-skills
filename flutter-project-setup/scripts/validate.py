#!/usr/bin/env python3
"""Validate or suggest the identifiers asked for during Flutter project setup.

Usage:
  validate.py suggest-project "<App display name>"   -> prints a snake_case Dart package name
  validate.py suggest-ids my_app                    -> prints Flutter's default com.example IDs
  validate.py project my_app
  validate.py android com.yourcompany.myapp
  validate.py ios com.yourcompany.myapp
  validate.py flavors "dev, staging, prod"

Exit code 0 = valid (prints OK), 1 = invalid (prints the reason).
"""
import re
import sys
import unicodedata

DART_RESERVED = {
    "abstract", "as", "assert", "async", "await", "base", "break", "case", "catch",
    "class", "const", "continue", "covariant", "default", "deferred", "do", "dynamic",
    "else", "enum", "export", "extends", "extension", "external", "factory", "false",
    "final", "finally", "for", "function", "get", "hide", "if", "implements", "import",
    "in", "interface", "is", "late", "library", "mixin", "new", "null", "of", "on",
    "operator", "part", "required", "rethrow", "return", "sealed", "set", "show",
    "static", "super", "switch", "sync", "this", "throw", "true", "try", "type",
    "typedef", "var", "void", "when", "while", "with", "yield",
    # names that clash with Flutter itself
    "flutter", "flutter_test", "test",
}

# Java/Kotlin keywords cannot be Android package segments.
JAVA_RESERVED = {
    "abstract", "assert", "boolean", "break", "byte", "case", "catch", "char", "class",
    "const", "continue", "default", "do", "double", "else", "enum", "extends", "final",
    "finally", "float", "for", "goto", "if", "implements", "import", "instanceof", "int",
    "interface", "long", "native", "new", "package", "private", "protected", "public",
    "return", "short", "static", "strictfp", "super", "switch", "synchronized", "this",
    "throw", "throws", "transient", "try", "void", "volatile", "while", "true", "false",
    "null", "fun", "object", "typealias", "val", "var", "when", "is", "in", "as",
}


def suggest_project(name: str) -> str:
    # Turn accented letters into plain ones (é -> e, ü -> u) before dropping the rest.
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    s = re.sub(r"[^a-z0-9]+", "_", plain.lower()).strip("_")
    s = re.sub(r"_+", "_", s)
    if not s:
        s = "app"
    if s[0].isdigit():
        s = "app_" + s
    if s in DART_RESERVED:
        s += "_app"
    return s


def suggest_ids(project: str) -> str:
    """Flutter's own defaults: com.example.<project> on Android, camelCase on iOS."""
    words = project.split("_")
    camel = words[0] + "".join(w[:1].upper() + w[1:] for w in words[1:])
    android, ios = f"com.example.{project}", f"com.example.{camel}"
    return "\n".join([
        f"android {'none' if check_android(android) else android}",
        f"ios {'none' if check_ios(ios) else ios}",
    ])


def check_project(v: str):
    if not re.fullmatch(r"[a-z][a-z0-9_]*", v):
        return "Use snake_case: lowercase letters, digits and _, starting with a letter."
    if v in DART_RESERVED:
        return f"'{v}' is a Dart keyword or clashes with Flutter; pick another name."
    return None


def check_android(v: str):
    parts = v.split(".")
    if len(parts) < 2:
        return "Needs 2 or more segments separated by dots, e.g. com.yourcompany.myapp."
    for p in parts:
        if not re.fullmatch(r"[a-z][a-z0-9_]*", p):
            return (f"Segment '{p}' is invalid: each segment starts with a letter and "
                    "uses only a-z 0-9 _.")
        if p in JAVA_RESERVED:
            return f"Segment '{p}' is a Java/Kotlin keyword and can't be used."
    return None


def check_ios(v: str):
    if "_" in v:
        return "Underscores aren't allowed in an iOS Bundle ID; use - or remove them."
    if not re.fullmatch(r"[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+", v):
        return ("Use only A-Z a-z 0-9 - and dots, with 2+ segments and no empty "
                "segments, e.g. com.yourcompany.myapp.")
    return None


# Gradle forbids flavors named like a source set or build type; iOS needs
# Debug-<flavor> etc. next to the Runner scheme.
FLAVOR_RESERVED = {"main", "debug", "release", "profile", "runner"}


def check_flavors(v: str):
    names = [n.strip() for n in v.split(",") if n.strip()]
    if not 2 <= len(names) <= 5:
        return "Give 2 to 5 flavor names separated by commas, e.g. dev, staging, prod."
    for n in names:
        if not re.fullmatch(r"[a-z][a-z0-9]*", n):
            return (f"Flavor '{n}' is invalid: start with a lowercase letter and use "
                    "only a-z 0-9.")
        if n in FLAVOR_RESERVED or n.startswith(("test", "androidtest")):
            return f"Flavor '{n}' clashes with a Gradle or Xcode name; pick another."
        if n in DART_RESERVED:
            return f"Flavor '{n}' is a Dart keyword and can't be an enum value; pick another."
    if len(set(names)) != len(names):
        return "Each flavor name must be different."
    return None


CHECKS = {"project": check_project, "android": check_android,
          "ios": check_ios, "flavors": check_flavors}


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    kind, value = sys.argv[1], sys.argv[2]
    if kind == "suggest-project":
        print(suggest_project(value))
        return 0
    if kind == "suggest-ids":
        print(suggest_ids(value.strip()))
        return 0
    if kind not in CHECKS:
        print(__doc__)
        return 2
    err = CHECKS[kind](value.strip())
    print(err or "OK")
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
