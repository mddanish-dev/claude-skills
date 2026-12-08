#!/usr/bin/env python3
"""Add Flutter build flavors to a freshly created iOS project.

Usage:
  add_ios_flavors.py <ios_dir> <bundle_id> "<App Name>" \\
      --flavor dev .dev "My App Dev" --flavor prod "" "My App"

For each flavor this:
  - copies the Debug, Release and Profile build configurations of the project,
    Runner and RunnerTests into Debug-<flavor>, Release-<flavor>, Profile-<flavor>
  - sets the Runner copies' PRODUCT_BUNDLE_IDENTIFIER to <bundle_id><suffix>
    and APP_DISPLAY_NAME to the flavor's display name
  - writes a shared scheme <flavor>.xcscheme copied from Runner.xcscheme
  - adds the configurations to ios/Podfile's project mapping, if a Podfile exists
It also sets APP_DISPLAY_NAME on the plain Debug/Release/Profile configs to
<App Name> and points CFBundleDisplayName in Runner/Info.plist at it.

Run set_ios_bundle_id.py first. Refuses to run twice. Prints what it changed.
"""
import argparse
import os
import random
import re
import sys

BASE_CONFIGS = ("Debug", "Release", "Profile")
POD_TYPE = {"Debug": ":debug", "Release": ":release", "Profile": ":release"}

BLOCK_RE = re.compile(
    r"\t\t(?P<id>[0-9A-F]{24}) /\* (?P<name>[^*]+?) \*/ = \{\n"
    r"\t\t\tisa = XCBuildConfiguration;\n.*?\n\t\t\};\n",
    re.S,
)
LIST_RE = re.compile(
    r"(\t\t[0-9A-F]{24} /\* Build configuration list for [^*]+ \*/ = \{\n"
    r"\t\t\tisa = XCConfigurationList;\n"
    r"\t\t\tbuildConfigurations = \(\n)(?P<items>(?:\t\t\t\t[0-9A-F]{24} /\* [^*]+ \*/,\n)*)"
    r"(\t\t\t\);)"
)
BUNDLE_RE = re.compile(r"PRODUCT_BUNDLE_IDENTIFIER = \"?[^;\"]*\"?;")


def quote(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def set_display_name(block: str, display: str) -> str:
    block = re.sub(r"\t\t\t\tAPP_DISPLAY_NAME = [^\n]*;\n", "", block)
    return block.replace(
        "\t\t\tbuildSettings = {\n",
        f"\t\t\tbuildSettings = {{\n\t\t\t\tAPP_DISPLAY_NAME = {quote(display)};\n",
        1,
    )


def is_runner(block: str) -> bool:
    m = BUNDLE_RE.search(block)
    return bool(m) and ".RunnerTests" not in m.group(0)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ios_dir")
    ap.add_argument("bundle_id")
    ap.add_argument("app_name")
    ap.add_argument("--flavor", nargs=3, action="append", required=True,
                    metavar=("NAME", "SUFFIX", "DISPLAY_NAME"))
    args = ap.parse_args()

    pbx_path = os.path.join(args.ios_dir, "Runner.xcodeproj", "project.pbxproj")
    scheme_dir = os.path.join(args.ios_dir, "Runner.xcodeproj", "xcshareddata", "xcschemes")
    plist_path = os.path.join(args.ios_dir, "Runner", "Info.plist")
    podfile = os.path.join(args.ios_dir, "Podfile")

    text = open(pbx_path, encoding="utf-8").read()
    blocks = {m.group("id"): m for m in BLOCK_RE.finditer(text)}
    names = {m.group("name") for m in blocks.values()}
    for name, _, _ in args.flavor:
        if f"Debug-{name}" in names:
            print(f"Configuration Debug-{name} already exists; nothing changed.", file=sys.stderr)
            return 1
    used_ids = set(re.findall(r"\b[0-9A-F]{24}\b", text))

    def new_id() -> str:
        while True:
            i = "".join(random.choice("0123456789ABCDEF") for _ in range(24))
            if i not in used_ids:
                used_ids.add(i)
                return i

    log = []
    replacements = {}  # original block text -> text to put in its place
    list_additions = {}  # original config id -> lines to add to its list

    for cid, m in blocks.items():
        base = m.group("name")
        if base not in BASE_CONFIGS:
            continue
        block = m.group(0)
        runner = is_runner(block)
        if runner:
            block = set_display_name(block, args.app_name)
            log.append(f"{base:16} APP_DISPLAY_NAME = {args.app_name}")
        out = [block]
        lines = []
        for name, suffix, display in args.flavor:
            cfg = f"{base}-{name}"
            nid = new_id()
            copy = block.replace(f"\t\t{cid} /* {base} */", f"\t\t{nid} /* {cfg} */", 1)
            copy = copy.replace(f"\t\t\tname = {base};", f"\t\t\tname = {quote(cfg)};", 1)
            if runner:
                bundle = args.bundle_id + suffix
                copy = BUNDLE_RE.sub(f"PRODUCT_BUNDLE_IDENTIFIER = {bundle};", copy, count=1)
                copy = set_display_name(copy, display)
                log.append(f"{cfg:16} {bundle}  \"{display}\"")
            out.append(copy)
            lines.append(f"\t\t\t\t{nid} /* {cfg} */,\n")
        replacements[m.group(0)] = "".join(out)
        list_additions[cid] = lines

    for old, new in replacements.items():
        text = text.replace(old, new, 1)

    def add_to_list(m: re.Match) -> str:
        items = m.group("items")
        extra = "".join(
            line
            for cid in re.findall(r"[0-9A-F]{24}", items)
            for line in list_additions.get(cid, [])
        )
        return m.group(1) + items + extra + m.group(3)

    text, n_lists = LIST_RE.subn(add_to_list, text)
    if n_lists == 0:
        print("No XCConfigurationList found; nothing changed.", file=sys.stderr)
        return 1
    open(pbx_path, "w", encoding="utf-8").write(text)

    # Schemes: Flutter picks the scheme named exactly like the flavor.
    runner_scheme = open(os.path.join(scheme_dir, "Runner.xcscheme"), encoding="utf-8").read()
    for name, _, _ in args.flavor:
        scheme = re.sub(r'buildConfiguration = "(Debug|Release|Profile)"',
                        lambda m: f'buildConfiguration = "{m.group(1)}-{name}"', runner_scheme)
        path = os.path.join(scheme_dir, f"{name}.xcscheme")
        open(path, "w", encoding="utf-8").write(scheme)
        log.append(f"scheme           {path}")

    # Info.plist: display name comes from the build configuration.
    plist = open(plist_path, encoding="utf-8").read()
    plist, n = re.subn(r"(<key>CFBundleDisplayName</key>\s*<string>)[^<]*(</string>)",
                       r"\g<1>$(APP_DISPLAY_NAME)\g<2>", plist)
    if n:
        open(plist_path, "w", encoding="utf-8").write(plist)
        log.append("Info.plist       CFBundleDisplayName = $(APP_DISPLAY_NAME)")
    else:
        log.append("Info.plist       WARNING: no CFBundleDisplayName found; set it to $(APP_DISPLAY_NAME)")

    pod_lines = "".join(
        f"  '{base}-{name}' => {POD_TYPE[base]},\n"
        for name, _, _ in args.flavor for base in BASE_CONFIGS
    )
    if os.path.exists(podfile):
        pod = open(podfile, encoding="utf-8").read()
        pod, n = re.subn(r"(project 'Runner', \{\n(?:.*\n)*?)(\})",
                         lambda m: m.group(1) + pod_lines + m.group(2), pod, count=1)
        if n:
            open(podfile, "w", encoding="utf-8").write(pod)
            log.append("Podfile          added flavor configurations")
        else:
            log.append("Podfile          WARNING: no project 'Runner' mapping found; add:\n" + pod_lines)
    else:
        log.append("Podfile          none yet; when one appears, add to project 'Runner', {...}:\n"
                   + pod_lines.rstrip("\n"))

    print("\n".join(log))
    return 0


if __name__ == "__main__":
    sys.exit(main())
