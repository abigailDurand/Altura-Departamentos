from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest
from harness.spec_loader import unique
from harness.validator import review


class ReviewTests(unittest.TestCase):
    def test_duplicate_rule(self):
        with self.assertRaises(ValueError):
            unique([('F01', 1), ('F01', 2)])

    def test_review(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'results.json'
            findings = {'H-S07': {'control':'S07', 'requirement':'RF-02'}}
            before = dict(findings=findings, cases={'S07':{'passed':False}}, sha256={'test':'v1'})
            path.write_text(json.dumps(before))
            path.with_name('findings.json').write_text(json.dumps(findings))
            patches = {'MIT-01':{'finding':'H-S07', 'control':'S07'}}
            after = dict(before, cases={'S07':{'passed':True}})
            self.assertIn('Cumple', review(after, patches, path))
            self.assertIn('Pendiente', review(before, patches, path))
            with self.assertRaises(ValueError):
                review(dict(after,sha256={'test':'v2'}), patches, path)
            with self.assertRaises(ValueError):
                review(dict(after,cases={}), patches, path)
            with self.assertRaises(ValueError):
                review(after, dict(patches, extra=patches['MIT-01']), path)
