#!/usr/bin/env python3
"""Offline release guards and the common CI/release extension archive builder."""
import argparse
import json
from pathlib import Path
import re
import stat
import subprocess
import sys
import zipfile

VERSION = re.compile(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)")
BASE_FILES = {
    "manifest.json", "popup.html", "options.html", "offscreen.html",
    "icons/icon16.png", "icons/icon48.png", "icons/icon128.png",
    "src/background.js", "src/content.js", "src/offscreen.js",
    "src/options.js", "src/paperless.js", "src/popup.js",
    *("src/plugins/" + name + ".js" for name in (
        "aliexpress", "amazon", "chatgpt", "ebay", "github", "googleads",
        "googlepay", "linkedin", "mediamarkt", "metaads", "microsoft365",
        "openaiapi", "otto", "paypal", "revolut", "zalando",
    )),
}
# PR #9's independently staged runtime additions. Their presence is atomic;
# future runtime changes must update this reviewed allowlist explicitly.
DOCFLOW_FILES = {
    "src/plugins/deutschegiganetz-inject.js",
    "src/plugins/deutschegiganetz.js",
    "src/plugins/sapfiori.js",
}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def read_manifest(root):
    manifest = json.loads(regular_file(root, "manifest.json").read_text(encoding="utf-8"))
    require(isinstance(manifest, dict) and manifest.get("manifest_version") == 3,
            "Expected MV3")
    version = manifest.get("version")
    require(isinstance(version, str) and VERSION.fullmatch(version),
            "Expected a numeric x.y.z manifest version")
    return manifest

def check_release_version(root, source):
    version = read_manifest(root)["version"]
    require(source == "release/" + version, "Manifest version must match release branch")
    return version

def require_new_tag(tag, run=subprocess.run):
    require(tag.startswith("v") and VERSION.fullmatch(tag[1:]), "Invalid release tag")
    # --exit-code returns 2 specifically when no matching refs were found.
    # A transport/authentication error is NOT evidence that a tag is available.
    result = run(["git", "ls-remote", "--exit-code", "--tags", "origin", "refs/tags/" + tag],
                 check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
    require(result.returncode == 2, "Tag already exists or could not be verified")
    require(not result.stdout.strip(), "Unexpected tag query output")

def regular_file(root, relative):
    file = root / relative
    require(all(not path.is_symlink() for path in (file, *file.parents)
                if path == root or path.is_relative_to(root)),
            "Runtime symlink is not allowed")
    require(file.is_file() and file.resolve().is_relative_to(root.resolve()),
            "Missing or unsafe runtime file: " + relative)
    return file

def runtime_paths(root):
    manifest = read_manifest(root)
    src = root / "src"
    require(src.is_dir() and not src.is_symlink(), "Invalid runtime directory")
    actual = set()
    for path in src.rglob("*"):
        require(not path.is_symlink(), "Runtime symlink is not allowed")
        if path.is_file() and path.name != ".DS_Store":
            actual.add(path.relative_to(root).as_posix())
    expected = BASE_FILES | (DOCFLOW_FILES if actual & DOCFLOW_FILES else set())
    require(actual == {p for p in expected if p.startswith("src/")},
            "Runtime source differs from the reviewed allowlist")
    # Every explicitly declared script must be included.
    declared = {p for entry in manifest.get("content_scripts", []) for p in entry.get("js", [])}
    require(declared <= expected, "Manifest references a script outside the allowlist")
    for path in expected:
        regular_file(root, path)
    return expected

def verify_archive(root, archive):
    expected = runtime_paths(root)
    with zipfile.ZipFile(archive) as z:
        entries = z.infolist()
        names = [entry.filename for entry in entries]
        require(len(names) == len(set(names)) and set(names) == expected,
                "Archive differs from the exact runtime allowlist")
        require(all(not entry.is_dir() and not stat.S_ISLNK(entry.external_attr >> 16)
                    for entry in entries), "Archive contains a non-file")
        require(z.testzip() is None, "Archive CRC verification failed")
        for path in expected:
            require(z.read(path) == regular_file(root, path).read_bytes(),
                    "Archive file bytes differ: " + path)
    return len(expected)

def build_archive(root, archive):
    paths = runtime_paths(root)
    # Exclusive creation prevents accidentally verifying or appending to stale ZIPs.
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED) as z:
        for path in sorted(paths):
            z.write(regular_file(root, path), path)
    return verify_archive(root, archive)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("version")
    match = sub.add_parser("match-version")
    match.add_argument("--source", required=True)
    tag = sub.add_parser("new-tag")
    tag.add_argument("--tag", required=True)
    for command in ("build", "verify"):
        sub.add_parser(command).add_argument("archive", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        if args.command == "version":
            print(read_manifest(root)["version"])
        elif args.command == "match-version":
            check_release_version(root, args.source)
        elif args.command == "new-tag":
            require_new_tag(args.tag)
        else:
            func = build_archive if args.command == "build" else verify_archive
            print(f"PASS: archive contains exactly {func(root, args.archive)} verified runtime files")
    except (ValueError, OSError, subprocess.SubprocessError, zipfile.BadZipFile) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
