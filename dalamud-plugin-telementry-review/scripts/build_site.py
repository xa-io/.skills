#!/usr/bin/env python3
"""Build an offline catalog and report pages from existing telemetry captures."""
from __future__ import annotations

import argparse
import csv
from collections import Counter
from html import escape
import json
import os
from pathlib import Path
import re
from string import Template
from urllib.parse import quote, unquote

DEFAULT_ROOT = Path("telemetry-reviews")
ASSETS = Path(__file__).resolve().parents[1] / "assets"
TABLES = {
    "paths": ("outgoing-paths.csv", "Outgoing paths"),
    "fields": ("payload-fields.csv", "Payload fields"),
    "coverage": ("binary-source-coverage.csv", "Binary and source coverage"),
}
INLINE = re.compile(r'(`[^`]+`|\*\*[^*]+\*\*|\[[^\]\n]+\]\([^\n)]+\))')


def local_link(target: str, folder: Path) -> str | None:
    """Allow relative evidence files within the capture and local report anchors."""
    if re.fullmatch(r"#[\w-]+", target):
        return target
    path = Path(unquote(target.strip("<>").split("#", 1)[0]))
    if path.is_absolute() or ":" in str(path) or path.suffix.lower() not in {".md", ".txt", ".csv", ".json", ".il", ".cs", ".log", ".c", ".asm"}:
        return None
    try:
        relative = (folder / path).resolve().relative_to(folder)
    except ValueError:
        return None
    if not (folder / relative).is_file():
        return None
    return quote(relative.as_posix())


def inline(value: str, folder: Path) -> str:
    parts = []
    for index, token in enumerate(INLINE.split(value)):
        if index % 2 == 0:
            parts.append(escape(token))
        elif token.startswith("`"):
            parts.append(f"<code>{escape(token[1:-1])}</code>")
        elif token.startswith("**"):
            parts.append(f"<strong>{inline(token[2:-2], folder)}</strong>")
        else:
            label, target = token[1:-1].split("](", 1)
            href = local_link(target, folder)
            if href:
                parts.append(f'<a href="{escape(href)}">{escape(label)}</a>')
            else:
                parts.append(f"{escape(label)} <code>{escape(target)}</code>")
    return "".join(parts)


def findings(text: str, folder: Path) -> str:
    """Render the report contract's Markdown blocks with inert raw HTML."""
    blocks = re.split(r"\n(?=```)|\n\s*\n", text.strip())
    output = []
    fenced = None
    for block in blocks:
        if block.startswith("```"):
            if fenced is None:
                fenced = [block.partition("\n")[2]]
            else:
                output.append(f"<pre>{escape(chr(10).join(fenced))}</pre>")
                fenced = None
                if block.partition("\n")[2].strip():
                    output.append(findings(block.partition("\n")[2], folder))
            continue
        if fenced is not None:
            fenced.append(block)
            continue
        lines = block.splitlines()
        if lines[0].startswith("# "):
            lines = lines[1:]
            if not lines:
                continue
        if len(lines) >= 2 and lines[0].startswith("|") and re.fullmatch(r"[|:\-\s]+", lines[1]):
            def cells(line):
                return [inline(value.strip(), folder) for value in line.strip("|").split("|")]
            header = cells(lines[0])
            rows = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in cells(line)) + "</tr>" for line in lines[2:])
            output.append('<div class="table-wrap"><table><thead><tr>' + "".join(f'<th scope="col">{cell}</th>' for cell in header) + f"</tr></thead><tbody>{rows}</tbody></table></div>")
        elif all(line.startswith(("- ", "* ")) for line in lines):
            output.append("<ul>" + "".join(f"<li>{inline(line[2:], folder)}</li>" for line in lines) + "</ul>")
        elif len(lines) == 1 and (match := re.fullmatch(r"(#{2,6})\s+(.+)", lines[0])):
            level = min(6, len(match[1]) + 1)
            output.append(f"<h{level}>{inline(match[2], folder)}</h{level}>")
        else:
            output.append(f"<p>{inline(' '.join(lines), folder)}</p>")
    if fenced:
        output.append(f"<pre>{escape(chr(10).join(fenced))}</pre>")
    return "\n".join(output)


def records(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def display_key(key: str) -> str:
    return key.replace("_", " ").capitalize()


def record_details(row: dict, folder: Path) -> str:
    details = []
    for key, value in row.items():
        if key is None or not value:
            continue
        href = local_link(re.sub(r":\d+$", "", value), folder)
        text = f'<a href="{escape(href)}">{escape(value)}</a>' if href else escape(value)
        details.append(f"<dt>{escape(display_key(key))}</dt><dd>{text}</dd>")
    return "<dl>" + "".join(details) + "</dl>"


def data_section(key: str, label: str, rows: list[dict], folder: Path, fields: dict) -> str:
    content = []
    for row in rows:
        title_keys = {
            "paths": ("destination", "endpoint", "path_id", "route"),
            "fields": ("wire_name", "field", "path_id"),
            "coverage": ("item", "document", "source_path", "artifact"),
        }
        title = next((row.get(name) for name in title_keys[key] if row.get(name)), "")
        route = row.get("route") if key == "paths" and row.get("route") != title else ""
        status = row.get({"paths": "category", "fields": "wire_location", "coverage": "classification"}[key], "")
        result = record_details(row, folder)
        linked = fields.get(row.get("path_id"), []) if key == "paths" else []
        if linked:
            result += f'<h4>Payload fields ({len(linked)})</h4>'
            result += "".join(f'<details class="nested"><summary>{escape(field.get("wire_name", "Field"))}</summary>{record_details(field, folder)}</details>' for field in linked)
        route_html = f"<code>{escape(route)}</code>" if route else ""
        content.append(f'<details class="record" data-record><summary><span><strong>{escape(title or "Evidence record")}</strong>{route_html}</span><span class="tag">{escape(status or "")}</span></summary>{result}</details>')
    tools = ""
    if rows:
        tools = f'<label class="search">Filter {label.lower()}<input type="search" placeholder="Search by keyword" data-filter></label><p class="filter-status" data-result aria-live="polite">{len(rows)} records</p>'
    body = "".join(content) or '<p class="empty">This capture has no records in this table. See the findings for its review scope.</p>'
    return f'<section class="panel" id="{key}" data-collection><h2>{label}</h2>{tools}{body}</section>'


def read_capture(folder: Path, results: list[dict] | None = None) -> dict:
    metadata = json.loads((folder / "evidence/capture.json").read_text(encoding="utf-8-sig"))
    release = metadata.get("release")
    release = release if isinstance(release, dict) else {}
    match = re.fullmatch(r"\d{8}T\d{6}Z-v?(\d+(?:\.\d+)+)(?:-.*)?", folder.name)
    if results is None:
        default_name = folder.parent.name
        version = release.get("version") or metadata.get("version") or (match[1] if match else "Commit snapshot")
    else:
        default_name = re.sub(r"\s+\d{8}T\d{6}Z.*$", "", folder.name.lstrip("."))
        if not re.search(r"\btelemetry\b", default_name, re.IGNORECASE):
            default_name += " telemetry"
        default_name += " review"
        version = f"{len(results)} {'build' if len(results) == 1 else 'builds'}"
    return dict(
        folder=folder,
        name=metadata.get("report_title") or metadata.get("plugin") or default_name,
        publisher=metadata.get("publisher") or ("Plugin feed" if results else folder.parent.parent.name),
        version=version,
        status=str(metadata.get("status") or "See findings").replace("_", " "),
        date=str(metadata.get("acquired_utc") or metadata.get("acquisition_started_utc") or metadata.get("captured_utc") or folder.name[:16]),
        results=results,
        tables={key: records(folder / "evidence" / file) for key, (file, _) in TABLES.items()},
    )


def page(title: str, navigation: str, body: str) -> str:
    template = Template((ASSETS / "viewer.html").read_text(encoding="utf-8"))
    return template.substitute(title=escape(title), navigation=navigation, body=body)


def write_page(path: Path, document: str) -> None:
    from tempfile import NamedTemporaryFile

    with NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as stream:
        pending = Path(stream.name)
        try:
            stream.write(document)
        except BaseException:
            stream.close()
            pending.unlink(missing_ok=True)
            raise
    try:
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)


DELIVERY = {
    "outbound": ("outbound", "Outbound flagged", "Network destination"),
    "lan": ("lan", "LAN only", "Local network destination"),
    "local": ("local", "Local flagged", "Local storage / export"),
    "local-ipc": ("local", "Local flagged", "Local IPC destination"),
    "loopback": ("local", "Local flagged", "Loopback endpoint"),
}
BADGES = {flag: label for flag, label, _ in DELIVERY.values()}
BADGES.update(pass_="Pass", unresolved="Unresolved")


def telemetry_path(finding: dict) -> bool:
    return finding["delivery"] == "outbound" and finding["kind"].casefold() in {
        "automatic telemetry", "opt-in telemetry", "telemetry"
    }


def build_flags(row: dict) -> list[str]:
    seen = {DELIVERY[entry["delivery"]][0] for entry in row["findings"]}
    return [flag for flag in ("outbound", "lan", "local") if flag in seen]


def finding_card(finding: dict, folder: Path) -> str:
    delivery = finding["delivery"]
    flag, label, destination_label = DELIVERY[delivery]
    destinations = "".join(
        f"<li><code>{escape(item.strip())}</code></li>"
        for item in finding["destination"].split(";") if item.strip()
    )
    fields = "".join(
        f"<li><strong>{escape(name)}</strong> <span>{escape(value)}</span></li>"
        for name, value in finding["fields"]
    )
    details_label = "Stored data details" if flag == "local" else "Payload details"
    details = [
        (destination_label, f'<ul class="servers">{destinations}</ul>'),
        ("Data fields", f'<ul class="fields">{fields}</ul>'),
        ("IP exposure", escape(finding["ip"])),
        (details_label, escape(finding.get("payload", ""))),
        ("Trigger and control", escape(finding["control"])),
        ("Privacy assessment", escape(finding.get("assessment", ""))),
    ]
    body = "".join(f"<dt>{heading}</dt><dd>{value}</dd>" for heading, value in details if value)
    evidence = []
    for target in finding["evidence"]:
        if href := local_link(target, folder):
            evidence.append(f'<a href="{escape(href)}">{escape(Path(target).name)}</a>')
        else:
            evidence.append(f"<span>{escape(target)}</span>")
    kind = escape(finding["kind"])
    telemetry = str(telemetry_path(finding)).lower()
    return (
        f'<section class="finding" data-flag="{flag}" data-telemetry="{telemetry}">'
        f'<h3>{escape(finding["title"])} <span>{kind}</span> <span class="badge {flag}">{label}</span></h3>'
        f'<dl>{body}</dl><p class="evidence">{" ".join(evidence)}</p></section>'
    )


def build_card(row: dict, folder: Path) -> str:
    paths = row["findings"]
    flags = build_flags(row)
    gap = row.get("gap", "")
    passed = row["status"] == "pass" and not flags and not gap
    has_gap = str(bool(gap) or (not flags and not passed)).lower()
    badges = [*flags, *(["unresolved"] if has_gap == "true" else []), *(["pass_"] if passed else [])]
    badge_html = "".join(f'<span class="badge {key.rstrip("_")}">{BADGES[key]}</span>' for key in badges)
    name = escape(row.get("display_name") or row["plugin"])
    version = escape(f'{row["publisher"]} · {row["version"]} · {row["channel"].title()}')
    kinds = " · ".join(dict.fromkeys(item["kind"] for item in paths))
    if passed:
        kinds = "No scoped collection or sharing found"
    line = (f'<span class="name">{name}</span><span class="version">{version}</span>'
            f'<span class="kind">{escape(kinds)}</span><span class="badges">{badge_html}</span>')
    attr = (f'data-plugin data-gap="{has_gap}" data-status="{"pass" if passed else "review"}" '
            f'data-flags="{" ".join(flags)}" data-telemetry="{str(any(map(telemetry_path, paths))).lower()}"')
    if passed:
        return f'<article class="row" {attr}><div class="line">{line}</div></article>'
    body = "".join(finding_card(item, folder) for item in paths)
    if gap:
        body += f'<p class="gap">{escape(gap)}</p>'
    return f'<details class="row" {attr}><summary class="line">{line}</summary>{body}</details>'


def structured_report(capture: dict, root: Path) -> None:
    folder = capture["folder"]
    rows = capture["results"]
    flags = Counter(flag for row in rows for flag in build_flags(row))
    passes = sum(row["status"] == "pass" and not row["findings"] and not row.get("gap") for row in rows)
    gaps = sum(bool(row.get("gap")) or (not row["findings"] and row["status"] != "pass") for row in rows)
    plugins = len({row["plugin"] for row in rows})
    home = quote(Path(os.path.relpath(root / "index.html", folder)).as_posix())
    evidence = [("Review scope", "capture.json"), ("Outbound paths CSV", "outgoing-paths.csv"),
                ("Data fields CSV", "payload-fields.csv")]
    links = [f'<a href="{home}">Review library</a>']
    links.extend(f'<a href="{href}">{label}</a>' for label, file in evidence
                 if (href := local_link("evidence/" + file, folder)))
    template = Template((ASSETS / "telemetry.html").read_text(encoding="utf-8"))
    document = template.substitute(
        title=escape(capture["name"]), plugins=plugins, plugin_label="plugin" if plugins == 1 else "plugins",
        total=len(rows), build_label="build" if len(rows) == 1 else "builds",
        outbound=flags["outbound"], lan=flags["lan"], local=flags["local"], passes=passes, gaps=gaps,
        telemetry=sum(any(map(telemetry_path, row["findings"])) for row in rows),
        rows="\n".join(build_card(row, folder) for row in rows), links="".join(links),
    )
    write_page(folder / "viewer.html", document)


def report(capture: dict, root: Path) -> None:
    if capture["results"] is not None:
        structured_report(capture, root)
        return
    folder = capture["folder"]
    home = quote(Path(os.path.relpath(root / "index.html", folder)).as_posix())
    tables = capture["tables"]
    field_index = {}
    for row in tables["fields"]:
        if row.get("path_id"):
            field_index.setdefault(row["path_id"], []).append(row)
    links = "".join(f'<a href="#{key}">{label}<span>{len(tables[key])}</span></a>' for key, (_, label) in TABLES.items())
    navigation = f'<a class="back" href="{home}">← All reviews</a><a href="#findings">Findings</a>{links}<a href="#evidence">Evidence files</a>'
    name, publisher, version, status = [escape(str(capture[key])) for key in ("name", "publisher", "version", "status")]
    title = f'{capture["name"]} {capture["version"]}'
    header = f'<header><span class="eyebrow">{publisher}</span><h1>{name}</h1><p class="metadata"><span>{version}</span><span>{status}</span><time>{escape(capture["date"][:10])}</time></p></header>'
    raw = folder / "00 Findings.md"
    summary = f'<section id="findings" class="panel prose"><h2>Findings</h2>{findings(raw.read_text(encoding="utf-8-sig"), folder)}</section>'
    sections = "".join(data_section(key, label, tables[key], folder, field_index) for key, (_, label) in TABLES.items())
    files = [("Findings Markdown", "00 Findings.md"), ("Capture manifest", "evidence/capture.json")]
    files += [(label + " CSV", f"evidence/{file}") for file, label in TABLES.values()]
    evidence = "".join(f'<a class="file" href="{href}">{escape(label)} <span aria-hidden="true">↗</span></a>' for label, file in files if (href := local_link(file, folder)))
    write_page(folder / "viewer.html", page(title, navigation, header + summary + sections + f'<section class="panel" id="evidence"><h2>Evidence files</h2><div class="files">{evidence}</div></section>'))


def catalog(captures: list[dict], root: Path) -> None:
    cards = []
    for capture in captures:
        values = {k: escape(str(capture[k])) for k in ("name", "publisher", "version", "status", "date")}
        href = quote((capture["folder"] / "viewer.html").relative_to(root).as_posix())
        cards.append(f'<a class="card" data-record href="{href}"><span class="eyebrow">{values["publisher"]}</span><strong>{values["name"]}</strong><span class="metadata"><span>{values["version"]}</span><span>{values["status"]}</span></span><span class="card-link">Open report <span aria-hidden="true">↗</span></span></a>')
    header = '<header><h1>Plugin telemetry reviews</h1><p>Browse saved reviews of Dalamud plugin traffic, upload controls, and shipped code.</p></header>'
    body = f'<section id="reports" data-collection><label class="search">Search reviews<input type="search" placeholder="Plugin, publisher, version, or status" data-filter></label><p class="filter-status" data-result aria-live="polite">{len(cards)} reviews</p><div class="cards">{"".join(cards)}</div></section>'
    write_page(root / "index.html", page("Plugin telemetry reviews", '<a href="#reports" aria-current="page">Review library</a>', header + body))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="Telemetry Reviews folder")
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    captures = []
    manifests = [*root.glob("*/evidence/capture.json"), *root.glob("*/*/*/evidence/capture.json")]
    for manifest in manifests:
        folder = manifest.parent.parent.resolve()
        if not folder.is_relative_to(root):
            continue
        review_rows = folder / "evidence/results.json"
        if review_rows.is_file():
            results = json.loads(review_rows.read_text(encoding="utf-8-sig"))
            if not isinstance(results, list) or not results:
                raise ValueError(f"Expected one or more plugin build records in {review_rows}")
            captures.append(read_capture(folder, results))
        elif (folder / "00 Findings.md").is_file():
            captures.append(read_capture(folder))
    captures.sort(key=lambda item: (item["date"], item["folder"].as_posix()), reverse=True)
    for capture in captures:
        report(capture, root)
    catalog(captures, root)
    print(f"Rendered {len(captures)} reports and {root / 'index.html'}")


if __name__ == "__main__":
    main()
