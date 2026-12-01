"""Snapshot each mod's name, texts, settings, released versions and upcoming changes into src/tf3/mods/<slug>.json.

The site's settings tables, feature fallbacks, version and Changes section come from these
snapshots, so the build needs only this repo. Run it after a mod's options, texts or
changelog change:

    python src/tf3/sync_mods.py [--mods DIR] [--workspace DIR] [--releases-only]

A full sync copies the mod folder's settings, which may include features not released
yet: run it when the page is updated for a release. --releases-only refreshes only the
changelog parts (version, Changes and Upcoming): run it after mod changes add Unreleased lines.

--workspace defaults to the tf3-mods repo cloned beside this one, --mods to its mods/ folder
(the game loads the mods from there through junctions). Each content file
(content/mods/<slug>.toml) names its mod with `modid`. Released versions and Upcoming (the
changelog's Unreleased lines players see) come from the mod's changelog in that repo
(knowledge/mods/changelogs/<modid>.md), read by its knowledge/tools/scripts/changelog.py;
never write them in the content file.
"""
import argparse
import importlib.util
import json
import pathlib
import sys
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_WORKSPACE = HERE.parents[2] / "tf3-mods"   # ShawnTuatara/tf3-mods beside ShawnTuatara/tuatara.ca


def load_changelog_tool(workspace: pathlib.Path):
    path = workspace / "knowledge" / "tools" / "scripts" / "changelog.py"
    if not path.exists():
        sys.exit(f"no changelog tool at {path}")
    spec = importlib.util.spec_from_file_location("tf3_changelog", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--mods", type=pathlib.Path, default=None,
                    help="folder holding the mod folders (default: the workspace's mods/)")
    ap.add_argument("--workspace", type=pathlib.Path, default=DEFAULT_WORKSPACE,
                    help="the tf3-mods repo holding knowledge/mods/changelogs (default: %(default)s)")
    ap.add_argument("--releases-only", action="store_true",
                    help="update only each snapshot's released versions and Upcoming; settings and texts stay as last synced "
                         "(the mod folder may hold settings not released yet)")
    args = ap.parse_args()
    if args.mods is None:
        args.mods = args.workspace / "mods"
    changelog = load_changelog_tool(args.workspace)

    out_dir = HERE / "mods"
    out_dir.mkdir(exist_ok=True)
    failed = 0
    for content in sorted((HERE / "content" / "mods").glob("*.toml")):
        slug = content.stem
        modid = tomllib.loads(content.read_text(encoding="utf-8"))["modid"]
        path = out_dir / f"{slug}.json"
        if args.releases_only:
            log = changelog.parse(modid)
            if log.errors or not path.exists():
                print(f"{slug}: " + ("; ".join(log.errors) or "no snapshot yet: run a full sync"), file=sys.stderr)
                failed += 1
                continue
            snap = json.loads(path.read_text(encoding="utf-8"))
            new = {"releases": changelog.site_releases(modid), "upcoming": changelog.site_upcoming(modid)}
            changed = any(snap.get(k) != v for k, v in new.items())
            snap.update(new)
            path.write_text(json.dumps(snap, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            latest = snap["releases"][0]["version"] if snap["releases"] else "unreleased"
            upcoming = f", {len(snap['upcoming'])} upcoming" if snap["upcoming"] else ""
            print(f"{slug}: {latest}{upcoming}{' (changed)' if changed else ''}")
            continue
        folder = args.mods / modid
        try:
            mod = json.loads((folder / "mod.json").read_text(encoding="utf-8"))
            info = json.loads((folder / "_metadata" / "modinfo.json").read_text(encoding="utf-8"))
        except OSError as e:
            print(f"{slug}: {e}", file=sys.stderr)
            failed += 1
            continue
        params = []
        for p in mod.get("params") or []:
            values = list(p.get("values") or [])
            params.append({
                "key": p["key"],
                "name": p.get("name", p["key"]),
                "tooltip": p.get("tooltip", ""),
                "values": values,
                "default": values[p.get("defaultIndex", 0)] if values else "",
            })
        log = changelog.parse(modid)
        if log.errors:
            print(f"{slug}: changelog: " + "; ".join(log.errors), file=sys.stderr)
            failed += 1
            continue
        snap = {
            "modid": modid,
            "name": info.get("name", ""),
            "summary": info.get("summary", ""),
            "description": info.get("description", ""),
            "params": params,
            "releases": changelog.site_releases(modid),
            "upcoming": changelog.site_upcoming(modid),
        }
        text = json.dumps(snap, ensure_ascii=False, indent=2) + "\n"
        changed = not path.exists() or path.read_text(encoding="utf-8") != text
        path.write_text(text, encoding="utf-8", newline="\n")
        latest = snap["releases"][0]["version"] if snap["releases"] else "unreleased"
        upcoming = f", {len(snap['upcoming'])} upcoming" if snap["upcoming"] else ""
        print(f"{slug}: {len(params)} settings, {latest}{upcoming}{' (changed)' if changed else ''}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
