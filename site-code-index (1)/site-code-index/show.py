#!/usr/bin/env python3
"""
show.py — "where's the backend code for this site?"

Usage:
    python show.py example.com            print the file tree for example.com
    python show.py example.com --open     open the folder in VS Code / File Explorer
    python show.py --list                 list every site in the manifest
"""

import sys
import os
import subprocess
import argparse
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("Missing dependency. Run: pip install -r requirements.txt")

REPO_ROOT = Path(__file__).resolve().parent
MANIFEST_PATH = REPO_ROOT / "manifest.yaml"

IGNORE_DIRS = {".git", "__pycache__", "node_modules", "venv", ".venv"}


def load_manifest():
    if not MANIFEST_PATH.exists():
        sys.exit(f"No manifest.yaml found at {MANIFEST_PATH}")
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        try:
            data = yaml.safe_load(f) or {}
        except yaml.YAMLError as e:
            sys.exit(
                "Couldn't read manifest.yaml \u2014 the formatting looks off "
                "(mixed tabs/spaces or inconsistent indentation is the usual cause).\n\n"
                f"Details: {e}"
            )
    if not isinstance(data, dict):
        sys.exit("manifest.yaml doesn't look right \u2014 it should start with 'sites:' followed by your entries.")
    sites = data.get("sites")
    if sites is None:
        return {}
    if not isinstance(sites, dict):
        sys.exit("The 'sites:' section in manifest.yaml doesn't look right \u2014 check the indentation of your entries.")
    return sites


def print_tree(path: Path, prefix: str = ""):
    entries = [e for e in sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
               if e.name not in IGNORE_DIRS]
    for i, entry in enumerate(entries):
        connector = "`-- " if i == len(entries) - 1 else "|-- "
        print(prefix + connector + entry.name)
        if entry.is_dir():
            extension = "    " if i == len(entries) - 1 else "|   "
            print_tree(entry, prefix + extension)


def open_in_editor(path: Path):
    try:
        subprocess.run(["code", str(path)], check=True)
        return
    except (FileNotFoundError, subprocess.CalledProcessError):
        pass
    if os.name == "nt":
        os.startfile(path)  # Windows: open in File Explorer
    elif sys.platform == "darwin":
        subprocess.run(["open", str(path)])
    else:
        subprocess.run(["xdg-open", str(path)])


def main():
    parser = argparse.ArgumentParser(description="Look up where a website's backend code lives.")
    parser.add_argument("site", nargs="?", help="Website name, e.g. example.com")
    parser.add_argument("--open", action="store_true", help="Open the folder in your editor/file explorer")
    parser.add_argument("--list", action="store_true", help="List every site in the manifest")
    args = parser.parse_args()

    sites = load_manifest()

    if args.list or not args.site:
        if not sites:
            print("No sites in manifest.yaml yet \u2014 add one to get started.")
        else:
            print("Sites in manifest:")
            for name in sites:
                print(f"  - {name}")
        if not args.site:
            return

    entry = sites.get(args.site)
    if entry is None:
        available = ", ".join(sites) if sites else "(none added yet)"
        sys.exit(
            f"'{args.site}' isn't in manifest.yaml yet. Add it there first.\n"
            f"Sites currently listed: {available}"
        )

    if not isinstance(entry, dict):
        sys.exit(f"The entry for '{args.site}' in manifest.yaml doesn't look right \u2014 check its indentation.")

    entry_type = entry.get("type")

    if entry_type == "local":
        rel_path = entry.get("path")
        if not rel_path:
            sys.exit(f"'{args.site}' is type 'local' but has no 'path' set in manifest.yaml.")
        path = REPO_ROOT / rel_path
        if not path.exists():
            sys.exit(f"Expected code at {path}, but that folder doesn't exist yet.\nCreate it, or fix the 'path' in manifest.yaml.")
        print(f"Backend code for {args.site}: {path}\n")
        if args.open:
            open_in_editor(path)
        else:
            print_tree(path)

    elif entry_type == "repo":
        url = entry.get("url", "(no url set)")
        print(f"{args.site} backend code lives in a separate repo:\n  {url}")

    elif entry_type == "server":
        host = entry.get("host", "(no host set)")
        path = entry.get("path", "(no path set)")
        print(f"{args.site} backend code only lives on the server right now:\n  {host}:{path}")
        print("\nPull it into this repo so it's version-controlled, e.g.:")
        print(f"  scp -r {host}:{path} sites/{args.site}")

    else:
        sys.exit(
            f"'{args.site}' has type '{entry_type}' in manifest.yaml, but that's not recognized.\n"
            "Use one of: local, repo, server"
        )


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except KeyboardInterrupt:
        sys.exit("\nCancelled.")
    except Exception as e:
        sys.exit(f"Something went wrong: {e}")
