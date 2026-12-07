"""Check dictionary rendering and preservation of operator-visible fields."""

import importlib.util
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


spec = importlib.util.spec_from_file_location("build_ctl", Path(__file__).resolve().parents[1] / "ctl/build_ctl.py")
build_ctl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_ctl)


class CtlTests(unittest.TestCase):
    def test_renders_all_categories_and_escapes_dictionary_text(self):
        data = {
            "commands": [{"name": "c.cmd", "opcode": 42, "commandKind": "async",
                          "formalParams": [{"name": "arg", "type": {"name": "U8", "kind": "integer"},
                                            "annotation": "<unsafe>"}]}],
            "telemetryChannels": [{"name": "c.tlm", "id": 3, "type": {"name": "U32", "kind": "integer"},
                                   "telemetryUpdate": "on change", "limits": {"high": {"red": 5}}}],
            "events": [{"name": "c.event", "id": 7, "severity": "WARNING_HI", "format": "bad {}"}],
        }
        page = build_ctl.render(data)
        for text in ("Commands table of contents (1)", "Channel telemetry table of contents (1)",
                     "Event telemetry table of contents (1)", "0x2A", "arg", "U8", "Bit Offset",
                     "&lt;unsafe&gt;", "on change", "&quot;red&quot;: 5", "WARNING_HI", "bad {}"):
            self.assertIn(text, page)
        self.assertNotIn("<unsafe>", page)

    def test_named_enum_and_unknown_sizes_are_not_confused(self):
        definitions = {"Modes.State": {"kind": "enum", "representationType": {"size": 16}},
                       "Modes.Alias": {"kind": "alias", "underlyingType": {
                           "kind": "qualifiedIdentifier", "name": "Modes.State"}}}
        self.assertEqual(build_ctl.type_details({"kind": "qualifiedIdentifier", "name": "Modes.Alias"},
                                                definitions), ("Modes.Alias", 16))
        self.assertEqual(build_ctl.type_details({"kind": "string", "name": "string", "size": 40},
                                                definitions), ("string", None))

    def test_missing_category_fails(self):
        with self.assertRaises(KeyError):
            build_ctl.render({"commands": [], "events": []})

    def test_cli_writes_html_csv_and_exact_dictionary(self):
        data = {"commands": [{"name": "comp.cmd", "opcode": 7}],
                "telemetryChannels": [{"name": "comp.tlm", "id": 8}],
                "events": [{"name": "comp.event", "id": 9}]}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dictionary = root / "dict.json"
            dictionary.write_text(json.dumps(data), encoding="utf-8")
            output = root / "output"
            subprocess.run([sys.executable, str(Path(build_ctl.__file__)), str(dictionary), str(output)], check=True)
            self.assertEqual((output / "FlightComputerTopologyDictionary.json").read_bytes(), dictionary.read_bytes())
            with (output / "catalog.csv").open(newline="", encoding="utf-8") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual([(row["kind"], row["name"], row["id"]) for row in rows],
                             [("command", "comp.cmd", "7"), ("telemetry", "comp.tlm", "8"),
                              ("event", "comp.event", "9")])
            self.assertIn('href="catalog.csv"', (output / "index.html").read_text())


if __name__ == "__main__":
    unittest.main()
