#!/usr/bin/env python3
"""Read-only, offline static consumer gate. Not a substitute for acceptance or CI."""
from pathlib import Path
import json
import os
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def confined(relative):
    path = ROOT / relative
    if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(ROOT):
        raise SystemExit(f"BLOCKED: missing or unsafe fixture: {relative}")
    return path


def read_json(relative):
    try:
        return json.loads(confined(relative).read_text(encoding="utf-8"))
    except (ValueError, UnicodeError):
        raise SystemExit(f"FAIL: invalid JSON: {relative}") from None


def node_check(relative, source=None, module=False):
    # Syntax check only. Do not execute extension scripts or print raw source.
    argv = ["node", "--check"]
    if source is None:
        argv.append(str(confined(relative)))
    else:
        if module:
            argv.append("--input-type=module")
        argv.append("-")
    # Do not let inherited Node startup flags execute preloads or write caches.
    # A trusted PATH/toolchain and isolated fixture are still required.
    env = {key: value for key, value in os.environ.items()
           if not key.startswith("NODE_")}
    try:
        result = subprocess.run(argv, input=source, text=True, cwd=ROOT, env=env,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                timeout=30, check=False)
    except (OSError, subprocess.TimeoutExpired):
        raise SystemExit("BLOCKED: Node unavailable or check timed out") from None
    if result.returncode:
        raise SystemExit(f"FAIL: JavaScript syntax: {relative}")


def main():
    manifest = read_json("manifest.json")
    if manifest.get("manifest_version") != 3 or not manifest.get("version"):
        raise SystemExit("FAIL: invalid MV3 manifest")
    files = ("manifest.json", "popup.html", "options.html", "src/background.js",
             "src/content.js", "src/paperless.js", "src/popup.js", "src/options.js",
             "src/plugins/amazon.js", "src/plugins/ebay.js", "src/plugins/zalando.js",
             "src/plugins/mediamarkt.js", "src/plugins/otto.js",
             "icons/icon16.png", "icons/icon48.png", "icons/icon128.png")
    for path in files:
        confined(path)
    scripts = sorted((ROOT / "src").rglob("*.js"))
    if not scripts:
        raise SystemExit("BLOCKED: no extension scripts")
    for path in scripts:
        node_check(str(path.relative_to(ROOT)))
    print("PASS: MV3 manifest, CI-required files and all src JS syntax")


if __name__ == "__main__":
    main()
