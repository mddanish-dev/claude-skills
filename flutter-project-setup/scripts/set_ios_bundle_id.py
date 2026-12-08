#!/usr/bin/env python3
"""Set PRODUCT_BUNDLE_IDENTIFIER per build configuration of an Xcode project.

Usage:
  set_ios_bundle_id.py <project.pbxproj> <bundle_id> [debug_suffix]

Runner target:   Debug and Profile -> <bundle_id><debug_suffix>, Release -> <bundle_id>
RunnerTests:     every config       -> <bundle_id>.RunnerTests
Leave out debug_suffix to give every Runner config <bundle_id>.
Works for ios/Runner.xcodeproj and macos/Runner.xcodeproj. Prints what it changed.
With flavors, run it without a suffix before add_ios_flavors.py, which copies
these configs per flavor.
"""
import re
import sys


def main() -> int:
    if len(sys.argv) not in (3, 4):
        print(__doc__)
        return 2
    path, bundle_id = sys.argv[1], sys.argv[2]
    suffix = sys.argv[3] if len(sys.argv) == 4 else ""

    text = open(path, encoding="utf-8").read()

    # One XCBuildConfiguration block: "<ID> /* Name */ = { isa = XCBuildConfiguration; ... };"
    block_re = re.compile(
        r"(\t\t[0-9A-F]{24} /\* (?P<name>[^*]+) \*/ = \{\n"
        r"\t\t\tisa = XCBuildConfiguration;\n.*?\n\t\t\};)",
        re.S,
    )
    id_re = re.compile(r"(PRODUCT_BUNDLE_IDENTIFIER = )(\"?)([^;\"]*)(\"?);")

    changes = []

    def fix_block(m: re.Match) -> str:
        block, name = m.group(1), m.group("name").strip()
        idm = id_re.search(block)
        if not idm:
            return block  # project-level config, no bundle id
        old = idm.group(3)
        if old.endswith(".RunnerTests"):
            new = f"{bundle_id}.RunnerTests"
        elif name in ("Debug", "Profile"):
            new = bundle_id + suffix
        else:
            new = bundle_id
        changes.append((name, old, new))
        return block[: idm.start()] + f"{idm.group(1)}{new};" + block[idm.end():]

    new_text = block_re.sub(fix_block, text)
    if not changes:
        print("No PRODUCT_BUNDLE_IDENTIFIER found; nothing changed.", file=sys.stderr)
        return 1
    open(path, "w", encoding="utf-8").write(new_text)
    for name, old, new in changes:
        print(f"{name:8} {old} -> {new}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
