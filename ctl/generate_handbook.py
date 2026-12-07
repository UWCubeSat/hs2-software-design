#!/usr/bin/env python3
"""Render a recovered handbook snapshot as HTML and a row-oriented CSV."""

import argparse
import csv
import html
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
GROUPS = ("tc_frame", "commands", "tm_frame", "telemetry", "events")


def e(value):
    return html.escape(str(value), quote=True)


def table(item):
    columns = item["columns"]
    centered = ' class="text-center"'
    headings = ''.join(f'<th scope="col"{centered if i >= 2 else ""}>{e(column)}</th>'
                       for i, column in enumerate(columns))
    rows = []
    for row in item["rows"]:
        if len(row) != len(columns):
            raise ValueError(f'Mismatched table width for {item["id"]}')
        cells = ''.join(f'<td{centered if i >= 2 else ""}>{e(cell)}</td>'
                        for i, cell in enumerate(row))
        rows.append(f'<tr>{cells}</tr>')
    return '<div class="table-wrap"><table class="table table-striped"><thead><tr>' + headings + '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>'


def frame(item):
    return (f'<section id="{e(item["id"])}" class="shared-frame">'
            f'<h2 class="subsection-title">{e(item["title"])}</h2>'
            f'<div class="frame-description">{e(item["description"])}</div>' + table(item) + '</section>')


def catalog(group_id, title, toc_title, entries):
    pieces = [f'<section id="{group_id}" class="telemetry-subsection"><h2 class="subsection-title">{e(title)}</h2>',
              f'<details class="toc-block"><summary>{e(toc_title)} ({len(entries)})</summary><ul class="toc">']
    for item in entries:
        pieces.append(f'<li><a href="#{e(item["id"])}">{e(item["title"])}</a></li>')
    pieces.append('</ul></details>')
    for item in entries:
        pieces.append(f'<section class="entry" id="{e(item["id"])}"><div class="entry-heading">'
                      f'<h2>{e(item["title"])}</h2><div class="entry-description">{e(item["description"])}</div>'
                      '</div>' + table(item) + '</section><hr>')
    pieces.append('</section>')
    return ''.join(pieces)


def render(snapshot, style):
    if snapshot.get("schema_version") != 1:
        raise ValueError("Unsupported handbook snapshot schema")
    groups = snapshot["groups"]
    for group in GROUPS:
        if not groups.get(group):
            raise ValueError(f"Missing handbook group: {group}")
    if len(groups["tc_frame"]) != 1 or len(groups["tm_frame"]) != 1:
        raise ValueError("Expected exactly one shared frame of each type")
    ids = [item["id"] for group in GROUPS for item in groups[group]]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate handbook section IDs")
    return ('''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>HS2 Command and Telemetry Handbook</title><style>''' + style + '''</style></head><body><div class="container">
<nav class="navbar" aria-label="Handbook navigation"><a class="brand" href="#top">HS2 CTL Handbook</a>
<span class="nav-dropdown"><a href="#commands">Commands ▾</a><span class="dropdown-menu"><a href="#tc-transfer-frame">Shared TC Transfer Frame</a><a href="#command-catalog">Command Catalog</a></span></span>
<span class="nav-dropdown"><a href="#telemetry">Telemetry ▾</a><span class="dropdown-menu"><a href="#tm-transfer-frame">Shared TM Transfer Frame</a><a href="#channel-telemetry">Channel Telemetry</a><a href="#telemetry-events">Event Telemetry</a></span></span></nav>
<header id="top"><h1>HS2 Command and Telemetry Handbook</h1></header>
<p>This handbook is reconstructed from a supplied CDR HTML snapshot. It is not automatically synchronized with the flight topology. <a href="handbook.json">Download the snapshot data</a> or <a href="handbook.csv">the table rows as CSV</a>.</p>
<section id="commands" class="catalog-section"><h1 class="section-title">Commands</h1>'''
            + frame(groups["tc_frame"][0]) + catalog("command-catalog", "Command Catalog", "Commands table of contents", groups["commands"])
            + '</section><section id="telemetry" class="catalog-section"><h1 class="section-title">Telemetry</h1>'
            + frame(groups["tm_frame"][0]) + catalog("channel-telemetry", "Channel Telemetry", "Channel telemetry table of contents", groups["telemetry"])
            + catalog("telemetry-events", "Event Telemetry", "Event telemetry table of contents", groups["events"])
            + '</section></div></body></html>')


def write_csv(snapshot, path):
    headings = ("Item Name", "Description", "Min", "Max", "Default", "Bit Offset", "Bit Size", "Data Type", "Units", "Format")
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=("Group", "Entry ID", "Entry Title", "Entry Description", *headings))
        writer.writeheader()
        for group in GROUPS:
            for item in snapshot["groups"][group]:
                for row in item["rows"]:
                    entry = dict(zip(item["columns"], row))
                    entry.update({"Group": group, "Entry ID": item["id"], "Entry Title": item["title"], "Entry Description": item["description"]})
                    writer.writerow(entry)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("snapshot", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    data = json.loads(args.snapshot.read_text(encoding="utf-8"))
    page = render(data, (HERE / "handbook.css").read_text(encoding="utf-8"))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "index.html").write_text(page, encoding="utf-8")
    write_csv(data, args.output / "handbook.csv")
    shutil.copyfile(args.snapshot, args.output / "handbook.json")


if __name__ == "__main__":
    main()
