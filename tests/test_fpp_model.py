"""Check the CTL-derived FPP model against the supplied handbook."""

import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'ctl'))
from generate_handbook import validate_model


@unittest.skipUnless(shutil.which('fpp-to-dict'), 'fpp-to-dict is not installed')
class FppModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        source = sorted(str(p) for p in (ROOT / 'ctl/fpp').glob('*.fpp'))
        subprocess.run(['fpp-to-dict', '-d', cls.temp.name, *source], check=True)
        cls.dictionary = json.loads((Path(cls.temp.name) / 'CTLTopologyDictionary.json').read_text())
        cls.snapshot = json.loads((ROOT / 'ctl/handbook.json').read_text())

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_dictionary_matches_all_recovered_entries(self):
        self.assertEqual([len(self.dictionary[k]) for k in ('commands', 'telemetryChannels', 'events')],
                         [82, 157, 141])
        validate_model(self.snapshot, self.dictionary)

    def test_changed_id_is_rendered_from_the_model_and_type_mismatch_is_rejected(self):
        changed = copy.deepcopy(self.dictionary)
        changed['commands'][0]['opcode'] += 1
        result = validate_model(self.snapshot, changed)
        name = changed['commands'][0]['name']
        entry = next(x for x in result['groups']['commands'] if name in x['description'])
        row = next(x for x in entry['rows'] if x[0] == 'OPCODE')
        self.assertEqual(row[2:5], [str(changed['commands'][0]['opcode'])] * 3)
        self.assertIn(str(changed['commands'][0]['opcode']), row[1])
        changed = copy.deepcopy(self.dictionary)
        changed['telemetryChannels'][0]['type'] = {'name': 'U8', 'kind': 'integer', 'size': 8}
        with self.assertRaisesRegex(ValueError, 'FPP type differs'):
            validate_model(self.snapshot, changed)


if __name__ == '__main__':
    unittest.main()
