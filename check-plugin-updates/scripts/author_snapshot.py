"""Collect and compare source snapshots from a requested GitHub owner or release feed."""

from __future__ import annotations

import argparse
import concurrent.futures
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit
import urllib.request

OWNER_PATTERN = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})")
REPOSITORY_PATTERN = re.compile(r"[A-Za-z0-9_.-]+")
EXCLUDED_DIRECTORIES = {".git", "bin", "obj", "node_modules", "venv", ".venv", "backups", "previous releases"}
SOURCE_EXTENSIONS = {".cs", ".csproj", ".props", ".targets", ".json", ".config", ".sln", ".yml", ".yaml", ".md"}


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def https_url(value):
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username is not None or parsed.password is not None:
        raise ValueError("Expected an HTTPS URL without user credentials")
    return parsed


def get_json(url):
    https_url(url)
    request = urllib.request.Request(url, headers={"User-Agent": "Plugin-Source-Review/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=60) as response:
        https_url(response.url)
        return json.load(response)


def repository_name(value):
    if not REPOSITORY_PATTERN.fullmatch(value) or value in {".", ".."} or value.endswith(".") or Path(value).is_reserved():
        raise ValueError("Invalid repository directory name")
    return value


def repository_from_url(url, owner):
    parsed = https_url(url)
    if parsed.netloc.casefold() != "github.com" or parsed.query or parsed.fragment:
        raise ValueError("Expected a GitHub source repository URL")
    parts = parsed.path.strip("/").split("/")
    if len(parts) != 2 or parts[0].casefold() != owner.casefold():
        raise ValueError("Source URL does not match the requested owner")
    return repository_name(parts[1].removesuffix(".git"))


def inventory(root):
    result = {}
    for parent, dirs, files in os.walk(root):
        dirs[:] = sorted(name for name in dirs if name.lower() not in EXCLUDED_DIRECTORIES)
        for name in sorted(files):
            path = Path(parent) / name
            if path.is_symlink() or path.suffix.lower() not in SOURCE_EXTENSIONS:
                continue
            with path.open("rb") as stream:
                digest = hashlib.sha256()
                for block in iter(lambda: stream.read(128 * 1024), b""):
                    digest.update(block)
            result[path.relative_to(root).as_posix()] = digest.hexdigest()
    return result


def compare(old, new):
    return {
        "added": sorted(new.keys() - old.keys()),
        "deleted": sorted(old.keys() - new.keys()),
        "modified": sorted(name for name in old.keys() & new.keys() if old[name] != new[name]),
    }


def git(*args):
    env = dict(
        os.environ,
        GIT_TERMINAL_PROMPT="0",
        GIT_CONFIG_NOSYSTEM="1",
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_LFS_SKIP_SMUDGE="1",
    )
    return subprocess.run(
        ["git", "-c", "core.longpaths=true", *args],
        capture_output=True, check=True, text=True, encoding="utf-8", errors="replace", timeout=600, env=env,
    ).stdout.strip()


def discover(owner, feeds=(), exclusions=(), explicit_repositories=(), feed_only=False):
    if not OWNER_PATTERN.fullmatch(owner):
        raise ValueError("Invalid GitHub owner")

    selected = {}
    excluded = {repository_name(name).casefold() for name in exclusions}

    def add(name, origin):
        key = name.casefold()
        if key not in excluded:
            row = selected.setdefault(key, {"name": name, "url": f"https://github.com/{owner}/{name}", "discovery": []})
            if origin not in row["discovery"]:
                row["discovery"].append(origin)

    if not feed_only:
        for page in range(1, 101):
            batch = get_json(f"https://api.github.com/users/{owner}/repos?per_page=100&page={page}")
            if not isinstance(batch, list):
                raise ValueError("GitHub repository response must be a list")
            for item in batch:
                name = repository_from_url(item["html_url"], owner)
                add(name, "owner listing")
            if len(batch) < 100:
                break
        else:
            raise RuntimeError("Repository pagination did not terminate")

    feed_results = []
    for index, url in enumerate(feeds, 1):
        try:
            payload = get_json(url)
            if not isinstance(payload, list):
                raise ValueError("Release feed must be a JSON array")
            matched = set()
            for item in payload:
                if not isinstance(item, dict):
                    continue
                for field in ("SourceRepoUrl", "RepoUrl"):
                    candidate = item.get(field)
                    if not isinstance(candidate, str) or not candidate:
                        continue
                    try:
                        name = repository_from_url(candidate, owner)
                    except ValueError:
                        continue
                    matched.add(name.casefold())
                    add(name, f"feed {index} {field}")
            feed_results.append({"input": index, "entries": len(payload), "matched_repositories": len(matched)})
        except (ValueError, OSError) as error:
            feed_results.append({"input": index, "error": type(error).__name__})

    for name in explicit_repositories:
        add(repository_name(name), "explicit repository")
    return {
        "owner": owner,
        "owner_listing_checked": not feed_only,
        "excluded": sorted(exclusions),
        "feeds": feed_results,
        "selected": sorted(selected.values(), key=lambda row: row["name"].casefold()),
    }


def collect(row, sources, evidence, baselines):
    row = dict(row)
    target = sources / row["name"]
    try:
        if target.exists() or target.is_symlink():
            raise FileExistsError()
        git("clone", "--depth", "1", "--no-tags", "--template=", "--", row["url"] + ".git", str(target))
        row.update(
            commit=git("-C", str(target), "rev-parse", "HEAD"),
            source=str(target),
            status="downloaded",
            observed_at=datetime.now(timezone.utc).isoformat(),
        )
        row["gitlinks"] = [entry for entry in git("-C", str(target), "ls-tree", "-r", "HEAD").splitlines() if entry.startswith("160000")]
        current = inventory(target)
        write_json(evidence / (row["name"] + "-inventory.json"), current)
        row["input_count"] = len(current)
        row["projects"] = [name for name in current if name.endswith(".csproj")]
        baseline = baselines.get(row["name"].casefold())
        if baseline is not None and baseline.is_dir():
            old = inventory(baseline)
            delta = compare(old, current)
            write_json(evidence / (row["name"] + "-baseline-inventory.json"), old)
            write_json(evidence / (row["name"] + "-delta.json"), delta)
            row["baseline"] = str(baseline)
            row["delta_counts"] = {name: len(paths) for name, paths in delta.items()}
        else:
            row["baseline_gap"] = "No verified earlier local snapshot"
    except (OSError, subprocess.SubprocessError) as error:
        row.update(status="unavailable", error=type(error).__name__)
    print(row["name"], row["status"], flush=True)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("owner", help="GitHub owner whose public source is in scope")
    parser.add_argument("--root", type=Path, required=True, help="Private local directory for snapshots and evidence")
    parser.add_argument("--feed", action="append", default=[], help="HTTPS JSON manifest to check; repeat as needed")
    parser.add_argument("--feed-only", action="store_true", help="Use the requested feeds instead of the owner listing")
    parser.add_argument("--repository", action="append", default=[], help="Explicit public repository name; repeat as needed")
    parser.add_argument("--exclude", action="append", default=[], help="Repository name to omit; repeat as needed")
    parser.add_argument("--baseline-map", type=Path, help="Local JSON mapping repository names to older snapshot directories")
    parser.add_argument("--discover-only", action="store_true")
    args = parser.parse_args()
    if args.feed_only and not args.feed:
        parser.error("--feed-only requires at least one --feed")
    try:
        discovery = discover(args.owner, args.feed, args.exclude, args.repository, args.feed_only)
        baselines = {}
        if args.baseline_map:
            payload = json.loads(args.baseline_map.read_text(encoding="utf-8-sig"))
            baselines = {repository_name(name).casefold(): Path(value) for name, value in payload.items()}
    except (ValueError, TypeError, OSError, RuntimeError) as error:
        parser.error(f"Source discovery or baseline mapping failed ({type(error).__name__})")

    run = datetime.now(timezone.utc).strftime("%Y-%m-%d_%H%M%S_%fZ")
    evidence = args.root / "evidence" / args.owner / run
    sources = args.root / "sources" / args.owner / run
    evidence.mkdir(parents=True, exist_ok=False)
    write_json(evidence / "discovery.json", discovery)
    if args.discover_only:
        print(evidence / "discovery.json")
        return

    sources.mkdir(parents=True, exist_ok=False)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(lambda row: collect(row, sources, evidence, baselines), discovery["selected"]))
    output = {"schema_version": 1, "owner": args.owner, "run": run, "repositories": rows, "review_status": "collection-only"}
    write_json(evidence / "collection.json", output)
    print(evidence / "collection.json")


if __name__ == "__main__":
    main()
