#!/usr/bin/env python3
"""Render the FlightComputer F Prime dictionary as a browsable CTL handbook."""

import argparse
import csv
import html
import json
from pathlib import Path
import shutil


def esc(value):
    return html.escape(str(value), quote=True)


def display(value):
    if value is None or value == "":
        return "—"
    if isinstance(value, (dict, list)):
        value = json.dumps(value, sort_keys=True, ensure_ascii=False)
    return esc(value)


def type_details(type_info, definitions, seen=None):
    """Return the declared type name and a fixed bit size when the dictionary gives one."""
    name = type_info.get("name", type_info.get("kind", ""))
    kind = type_info.get("kind")
    if kind in {"integer", "float", "bool"}:
        return name, type_info.get("size")
    if kind == "qualifiedIdentifier":
        seen = set() if seen is None else seen
        if name in seen or name not in definitions:
            return name, None
        definition = definitions[name]
        if definition.get("kind") == "enum":
            return name, definition.get("representationType", {}).get("size")
        if definition.get("kind") == "alias":
            underlying = definition.get("underlyingType") or definition.get("type")
            if isinstance(underlying, dict):
                return name, type_details(underlying, definitions, seen | {name})[1]
    return name, None


def row(name, description="", minimum=None, maximum=None, default=None,
        bit_size=None, data_type=None, units=None):
    # Packet offsets and operational limits are not generally in the dictionary.
    values = (name, description, minimum, maximum, default, None, bit_size, data_type, units)
    return '<tr>' + ''.join('<td>' + display(value) + '</td>' for value in values) + '</tr>'


def field_row(field, definitions):
    name, size = type_details(field.get("type", {}), definitions)
    return row(field["name"], field.get("annotation", ""), default=field.get("default"),
               bit_size=size, data_type=name, units=field.get("units"))


def render_entry(entry, kind, entry_id, definitions):
    name = entry["name"]
    ident_key = "opcode" if kind == "commands" else "id"
    ident = entry[ident_key]
    description = entry.get("annotation", "")
    if kind == "commands":
        category = entry.get("commandKind", "") + " command"
        rows = [row("OPCODE", f"F Prime command opcode: {ident} (0x{ident:X})")]
        rows.extend(field_row(arg, definitions) for arg in entry.get("formalParams", []))
    elif kind == "telemetryChannels":
        category = "telemetry channel"
        type_name, size = type_details(entry.get("type", {}), definitions)
        details = [description]
        if entry.get("telemetryUpdate"):
            details.append("Update: " + entry["telemetryUpdate"])
        if "limits" in entry:
            details.append("Limits: " + json.dumps(entry["limits"], sort_keys=True, ensure_ascii=False))
        if entry.get("format"):
            details.append("Format: " + entry["format"])
        rows = [row("CHANNEL ID", f"F Prime channel ID: {ident} (0x{ident:X})"),
                row(name.rsplit(".", 1)[-1], "; ".join(filter(None, details)),
                    bit_size=size, data_type=type_name, units=entry.get("units"))]
    else:
        category = entry.get("severity", "") + " event"
        rows = [row("EVENT ID", f"F Prime event ID: {ident} (0x{ident:X})")]
        if entry.get("format"):
            rows.append(row("FORMAT", entry["format"]))
        rows.extend(field_row(arg, definitions) for arg in entry.get("formalParams", []))
    headings = ("Item Name", "Description", "Min", "Max", "Default", "Bit Offset", "Bit Size", "Data Type", "Units")
    return (f'<section class="entry" id="{entry_id}"><div class="entry-heading">'
            f'<h3>{esc(name)}</h3><div class="entry-description">{esc(description)} '
            f'<span>[{esc(category)}; {esc(name)}]</span></div></div>'
            '<div class="table-wrap"><table class="table table-striped"><thead><tr>'
            + ''.join(f'<th scope="col">{esc(heading)}</th>' for heading in headings)
            + '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div></section><hr>')


STYLE = '''
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;color:#333;background:#fff;font:14px/1.42857143 "Helvetica Neue",Helvetica,Arial,sans-serif}
.container{width:min(1170px,calc(100% - 30px));margin:0 auto}.navbar{position:sticky;top:0;z-index:30;min-height:50px;margin:0 0 20px;border:1px solid #e7e7e7;border-radius:0 0 4px 4px;background:#f8f8f8;display:flex;flex-wrap:wrap;align-items:center}.navbar a{display:inline-block;padding:15px;color:#555;text-decoration:none}.navbar .brand{font-size:18px}.navbar a:hover{background:#eee;color:#222}.nav-dropdown{position:relative}.dropdown-menu{position:absolute;left:0;top:49px;display:none;min-width:200px;padding:5px 0;border:1px solid #ddd;background:#fff;box-shadow:0 6px 12px rgba(0,0,0,.18)}.dropdown-menu a{display:block;padding:8px 14px;white-space:nowrap}.nav-dropdown:hover .dropdown-menu,.nav-dropdown:focus-within .dropdown-menu{display:block}
h1{font-size:36px;font-weight:500;line-height:1.1;margin:20px 0 10px}h2{font-weight:500}h3{font-size:26px;font-weight:500;line-height:1.1;margin:0 0 7px}a{color:#337ab7}.toc{columns:3;column-gap:30px;padding-left:20px}.toc li{break-inside:avoid;padding:2px 0}
.section-title{scroll-margin-top:60px;margin:24px 0 12px;padding:10px;background:#555;color:#fff;font-size:36px}.subsection-title{scroll-margin-top:60px;margin:22px 0 10px;padding:7px 10px;background:#eee;border-left:5px solid #777;font-size:28px}.subsection-links{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px}.subsection-links a{padding:7px 10px;border:1px solid #ccc;border-radius:3px;background:#f8f8f8;text-decoration:none}.subsection-links a:hover{background:#eee}details{margin:0 0 18px}summary{cursor:pointer;font-size:18px;color:#337ab7}.catalog-section,.entry{scroll-margin-top:60px}
.entry-heading{position:sticky;top:50px;z-index:20;min-height:75px;padding:10px 0 7px;background:#fff;border-bottom:1px solid #ddd}.entry-description{max-width:100%;overflow-wrap:anywhere}.table-wrap{overflow:visible}.table{width:100%;max-width:100%;margin:0 0 20px;border-spacing:0;border-collapse:collapse}.table th,.table td{padding:8px;line-height:1.42857143;vertical-align:top;border-top:1px solid #ddd}.table thead th{vertical-align:bottom;border-bottom:2px solid #ddd;background:#fff;text-align:left}.table th:nth-child(n+3),.table td:nth-child(n+3){text-align:center;white-space:nowrap}.table-striped tbody tr:nth-of-type(odd){background:#f9f9f9}hr{margin:20px 0;border:0;border-top:1px solid #eee}.filter{margin:20px 0}.filter input{width:min(32rem,100%);padding:8px;border:1px solid #ccc;border-radius:3px}.note{color:#555}
@media(max-width:760px){.toc{columns:1}.table-wrap{overflow-x:auto}.table{min-width:850px}.entry-heading{position:static;min-height:0}.dropdown-menu{position:fixed;left:15px;right:15px;top:50px}.section-title{font-size:30px}}
@media print{.navbar,.toc-block,.filter{display:none}.entry-heading{position:static;min-height:0}.entry{break-inside:avoid}}
'''


def render(dictionary):
    sections = (
        ("commands", "Command Catalog", "Commands table of contents", "command-catalog"),
        ("telemetryChannels", "Channel Telemetry", "Channel telemetry table of contents", "channel-telemetry"),
        ("events", "Event Telemetry", "Event telemetry table of contents", "telemetry-events"),
    )
    definitions = {item.get("qualifiedName", item.get("name")): item
                   for item in dictionary.get("typeDefinitions", [])}
    pieces = ['<!doctype html><html lang="en"><head><meta charset="utf-8">',
              '<meta name="viewport" content="width=device-width, initial-scale=1">',
              '<title>HS2 Command and Telemetry Handbook</title><style>', STYLE,
              '</style></head><body><div class="container">',
              '<nav class="navbar" aria-label="Handbook navigation"><a class="brand" href="#top">HS2 CTL Handbook</a>',
              '<span class="nav-dropdown"><a href="#commands">Commands ▾</a><span class="dropdown-menu">'
              '<a href="#command-catalog">Command Catalog</a></span></span>',
              '<span class="nav-dropdown"><a href="#telemetry">Telemetry ▾</a><span class="dropdown-menu">'
              '<a href="#channel-telemetry">Channel Telemetry</a><a href="#telemetry-events">Event Telemetry</a>'
              '</span></span></nav>',
              '<header id="top"><h1>HS2 Command and Telemetry Handbook</h1></header>',
              '<p>FlightComputer deployment interfaces generated from the F Prime topology dictionary, '
              'including instantiated framework services. <a href="FlightComputerTopologyDictionary.json">'
              'Download the source dictionary</a> or <a href="catalog.csv">the catalog as CSV</a>.</p>',
              '<p class="note">Bit offsets and operational limits are shown only when available from the dictionary; '
              'a dash means the value is not specified here. Type sizes do not establish a packet layout.</p>',
              '<div class="filter"><label for="filter">Filter entries: </label>'
              '<input id="filter" type="search" placeholder="Search names, descriptions, IDs or fields"></div>']
    for index, (key, title, toc_label, section_id) in enumerate(sections):
        entries = dictionary[key]
        if not isinstance(entries, list):
            raise ValueError(f"{key} must be a list")
        entries = sorted(entries, key=lambda item: item["name"])
        if index == 0:
            pieces.append('<section id="commands" class="catalog-section"><h2 class="section-title">Commands</h2>'
                          '<nav class="subsection-links" aria-label="Command subsections">'
                          '<a href="#command-catalog">Command Catalog</a></nav>')
        elif index == 1:
            pieces.append('</section><section id="telemetry" class="catalog-section">'
                          '<h2 class="section-title">Telemetry</h2><nav class="subsection-links" '
                          'aria-label="Telemetry subsections"><a href="#channel-telemetry">Channel Telemetry</a>'
                          '<a href="#telemetry-events">Event Telemetry</a></nav>')
        pieces.append(f'<section id="{section_id}"><h2 class="subsection-title">{title}</h2>'
                      f'<details class="toc-block"><summary>{toc_label} ({len(entries)})</summary><ul class="toc">')
        for number, entry in enumerate(entries):
            entry_id = f'{section_id}-{number}'
            pieces.append(f'<li data-entry="{entry_id}"><a href="#{entry_id}">{esc(entry["name"])}</a></li>')
        pieces.append('</ul></details>')
        for number, entry in enumerate(entries):
            pieces.append(render_entry(entry, key, f'{section_id}-{number}', definitions))
        pieces.append('</section>')
    pieces.append('</section><script>const filter=document.querySelector("#filter");'
                  'filter.addEventListener("input",()=>{const q=filter.value.trim().toLowerCase();'
                  'document.querySelectorAll(".entry").forEach(entry=>{'
                  'const match=entry.textContent.toLowerCase().includes(q);entry.hidden=!match;'
                  'const link=document.querySelector(`[data-entry="${entry.id}"]`);if(link)link.hidden=!match;'
                  'if(entry.nextElementSibling?.tagName==="HR")entry.nextElementSibling.hidden=!match;});});'
                  '</script></div></body></html>')
    return ''.join(pieces)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dictionary", type=Path)
    parser.add_argument("output", type=Path, help="Output directory")
    args = parser.parse_args()
    dictionary = json.loads(args.dictionary.read_text(encoding="utf-8"))
    page = render(dictionary)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "index.html").write_text(page, encoding="utf-8")
    with (args.output / "catalog.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=("kind", "name", "id", "description", "details"))
        writer.writeheader()
        for key, kind in (("commands", "command"), ("telemetryChannels", "telemetry"), ("events", "event")):
            for entry in sorted(dictionary[key], key=lambda item: item["name"]):
                writer.writerow({"kind": kind, "name": entry["name"],
                                 "id": entry.get("opcode" if kind == "command" else "id"),
                                 "description": entry.get("annotation", ""),
                                 "details": json.dumps(entry, ensure_ascii=False, sort_keys=True)})
    shutil.copyfile(args.dictionary, args.output / "FlightComputerTopologyDictionary.json")


if __name__ == "__main__":
    main()
