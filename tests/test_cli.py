"""Verify archive-volume-placement through the installed command."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class CommandTests(unittest.TestCase):
    """Compare command results with independently specified cases."""

    def test_examples(self):
        """Check valid outputs and diagnostic failures through JSON and process status."""
        cases = [('choose',
          {'required': 50,
           'volumes': [{'name': 'cold', 'available': False, 'free': 100},
                       {'name': 'full', 'available': True, 'free': 49},
                       {'name': 'warm', 'available': True, 'free': 80}]},
          {'volume': 'warm',
           'trace': [['cold', 'disabled'], ['full', 'insufficient-space'], ['warm', 'selected']]},
          None),
         ('none',
          {'required': 81,
           'volumes': [{'name': 'cold', 'available': False, 'free': 100},
                       {'name': 'full', 'available': True, 'free': 49},
                       {'name': 'warm', 'available': True, 'free': 80}]},
          {'volume': None,
           'trace': [['cold', 'disabled'],
                     ['full', 'insufficient-space'],
                     ['warm', 'insufficient-space']]},
          None),
         ('exact',
          {'required': 49,
           'volumes': [{'name': 'cold', 'available': False, 'free': 100},
                       {'name': 'full', 'available': True, 'free': 49},
                       {'name': 'warm', 'available': True, 'free': 80}]},
          {'volume': 'full', 'trace': [['cold', 'disabled'], ['full', 'selected']]},
          None)]
        with tempfile.TemporaryDirectory() as work:
            scenario = Path(work) / "scenario.json"
            for name, payload, expected, diagnostic in cases:
                with self.subTest(case=name):
                    scenario.write_text(json.dumps(payload), encoding="utf-8")
                    result = subprocess.run(["archive-volume-placement", scenario], capture_output=True,
                                            text=True, timeout=8)
                    if diagnostic is None:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout), expected)
                    else:
                        self.assertEqual(result.returncode, 2)
                        self.assertEqual(result.stdout, "")
                        self.assertIn(diagnostic, result.stderr)
