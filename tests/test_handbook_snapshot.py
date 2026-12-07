"""Round-trip the recovered handbook without inventing dictionary metadata."""

import csv
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('import_handbook', ROOT / 'ctl/import_handbook.py')
importer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(importer)


def record(group, name, columns, rows, description='Description'):
    return {'id': name, 'title': name, 'description': description, 'columns': columns, 'rows': rows}


class HandbookTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = {'schema_version': 1, 'source': {'note': 'fixture'}, 'groups': {
            'tc_frame': [record('tc_frame', 'tc-transfer-frame', ['Item Name', 'Description'], [['head', 'TC frame']])],
            'commands': [record('commands', 'cmd_one', ['Item Name', 'Description', 'Min'], [['arg', '<unsafe> & text', '0']])],
            'tm_frame': [record('tm_frame', 'tm-transfer-frame', ['Item Name', 'Description'], [['head', 'TM frame']])],
            'telemetry': [record('telemetry', 'tlm_one', ['Item Name', 'Bit Size'], [['value', '16']])],
            'events': [record('events', 'evt_one', ['Item Name', 'Format'], [['event', '{}']])],
        }}

    def run_generator(self, root):
        source = root / 'snapshot.json'
        source.write_text(json.dumps(self.snapshot), encoding='utf-8')
        out = root / 'site'
        subprocess.run([sys.executable, str(ROOT / 'ctl/generate_handbook.py'), str(source), str(out)], check=True)
        return out

    def test_html_and_csv_round_trip_without_losing_table_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.run_generator(Path(tmp))
            html = (out / 'index.html').read_text(encoding='utf-8')
            self.assertEqual(importer.extract(html), self.snapshot['groups'])
            self.assertNotIn('<unsafe>', html)
            self.assertIn('&lt;unsafe&gt; &amp; text', html)
            with (out / 'handbook.csv').open(newline='', encoding='utf-8') as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), 5)
            self.assertEqual(rows[1]['Entry ID'], 'cmd_one')
            self.assertEqual(rows[1]['Description'], '<unsafe> & text')
            self.assertEqual(rows[1]['Min'], '0')

    def test_nested_markup_in_frame_description_preserves_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.run_generator(Path(tmp))
            html = (out / 'index.html').read_text(encoding='utf-8')
            html = html.replace('>Description</div>', '>Description <code>TC_PRIMARY_HEADER</code></div>', 1)
            parsed = importer.extract(html)
            self.assertEqual(parsed['tc_frame'][0]['description'], 'Description TC_PRIMARY_HEADER')

    def test_importer_rejects_missing_groups(self):
        with self.assertRaisesRegex(ValueError, 'Missing handbook group'):
            importer.extract('<section id="commands"></section>')

    def test_generator_rejects_malformed_table(self):
        self.snapshot['groups']['events'][0]['rows'] = [['one cell']]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'snapshot.json'
            source.write_text(json.dumps(self.snapshot), encoding='utf-8')
            result = subprocess.run([sys.executable, str(ROOT / 'ctl/generate_handbook.py'), str(source), str(root / 'out')], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('Mismatched table width', result.stderr)


if __name__ == '__main__':
    unittest.main()
