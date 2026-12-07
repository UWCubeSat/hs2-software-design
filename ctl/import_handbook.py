#!/usr/bin/env python3
"""Recover the displayed handbook tables from a supplied HTML export.

This creates a presentation snapshot, not an F Prime topology dictionary.
"""

import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path


GROUPS = {
    "tc-transfer-frame": "tc_frame",
    "command-catalog": "commands",
    "tm-transfer-frame": "tm_frame",
    "channel-telemetry": "telemetry",
    "telemetry-events": "events",
}


class HandbookParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.sections = []
        self.records = {key: [] for key in GROUPS.values()}
        self.current = None
        self.capture = None
        self.row = None
        self.in_header = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "section":
            ident = attrs.get("id", "")
            self.sections.append(ident)
            if ident in ("tc-transfer-frame", "tm-transfer-frame") or "entry" in attrs.get("class", "").split():
                group = next((GROUPS[x] for x in reversed(self.sections) if x in GROUPS), None)
                if not group or self.current is not None:
                    raise ValueError(f"Unexpected handbook section: {ident}")
                self.current = {"group": group, "id": ident, "title": "", "description": "", "columns": [], "rows": []}
        if self.current is None:
            return
        if tag == "thead":
            self.in_header = True
        elif tag == "tr":
            self.row = []
        elif tag in ("th", "td") and self.row is not None:
            self.capture = (tag, [])
        elif tag == "h2" and not self.current["title"]:
            self.capture = ("title", [])
        elif tag == "div" and any(c in attrs.get("class", "").split() for c in ("entry-description", "frame-description")):
            self.capture = ("description", [])

    def handle_data(self, data):
        if self.capture is not None:
            self.capture[1].append(data)

    def handle_endtag(self, tag):
        if self.current is not None:
            if self.capture is not None:
                kind, parts = self.capture
                if tag == kind or (kind == "title" and tag == "h2") or (kind == "description" and tag == "div"):
                    value = "".join(parts).strip()
                    if kind in ("th", "td"):
                        self.row.append(value)
                    else:
                        self.current[kind] = value
                    self.capture = None
            if tag == "tr" and self.row is not None:
                if self.in_header:
                    self.current["columns"] = self.row
                else:
                    self.current["rows"].append(self.row)
                self.row = None
            elif tag == "thead":
                self.in_header = False
            elif tag == "section" and self.sections[-1] == self.current["id"]:
                item = self.current
                if not item["title"] or not item["columns"] or not item["rows"]:
                    raise ValueError(f"Incomplete handbook entry: {item['id']}")
                if any(len(row) != len(item["columns"]) for row in item["rows"]):
                    raise ValueError(f"Mismatched table columns: {item['id']}")
                self.records[item.pop("group")].append(item)
                self.current = None
        if tag == "section":
            if not self.sections:
                raise ValueError("Unexpected closing section")
            self.sections.pop()


def extract(source):
    parser = HandbookParser()
    parser.feed(source)
    parser.close()
    if parser.sections or parser.current is not None:
        raise ValueError("Unclosed handbook section")
    for group, entries in parser.records.items():
        if not entries:
            raise ValueError(f"Missing handbook group: {group}")
    for group in ("tc_frame", "tm_frame"):
        if len(parser.records[group]) != 1:
            raise ValueError(f"Expected one shared frame for {group}")
    identifiers = [item["id"] for entries in parser.records.values() for item in entries]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("Duplicate section IDs")
    return parser.records


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("html", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    raw = args.html.read_bytes()
    snapshot = {"schema_version": 1, "source": {"filename": args.html.name,
                "sha256": hashlib.sha256(raw).hexdigest(),
                "note": "Reconstructed from displayed HTML; not an F Prime topology dictionary."},
                "groups": extract(raw.decode("utf-8"))}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Recovered " + ", ".join(f"{key}: {len(items)}" for key, items in snapshot["groups"].items()))


if __name__ == "__main__":
    main()
