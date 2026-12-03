from pathlib import Path
import sys
import subprocess
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1] / 'src'))
from review import fingerprint

class DraftTest(unittest.TestCase):
    def test_whitespace_reuse(self):
        self.assertEqual(fingerprint('Seed Soil'),fingerprint('Seed  Soil\n'))
    def test_a_change_is_detectable(self):
        self.assertNotEqual(fingerprint('Seed Soil'),fingerprint('Seed Roots'))
    def test_empty_is_rejected(self):
        with self.assertRaises(ValueError):
            fingerprint('   ')

    def test_cli_example_comparisons_and_single_file(self):
        root = Path(__file__).resolve().parents[1]
        draft = root / 'examples' / 'draft.txt'
        command = [sys.executable, str(root / 'src' / 'review.py'), str(draft)]
        for other, expected in [
            (None, fingerprint(draft.read_text(encoding='utf-8'))),
            ('draft-reflowed.txt', 'Same text'),
            ('draft-edited.txt', 'Changed text'),
        ]:
            with self.subTest(other=other):
                args = command + ([str(root / 'examples' / other)] if other else [])
                result = subprocess.run(args, capture_output=True, text=True, check=True)
                self.assertEqual(result.stdout.strip(), expected)

    def test_cli_accepts_leading_hyphen_and_names_the_invalid_file(self):
        script = Path(__file__).resolve().parents[1] / 'src' / 'review.py'
        with tempfile.TemporaryDirectory() as directory:
            draft = Path(directory) / '-draft.txt'
            draft.write_text('Soil', encoding='utf-8')
            command = [sys.executable, str(script)]
            result = subprocess.run(command + [draft.name], cwd=directory,
                                    capture_output=True, text=True, check=True)
            self.assertEqual(result.stdout.strip(), fingerprint('Soil'))
            bad = Path(directory) / 'broken.txt'
            for contents in (b'   ', bytes([255])):
                bad.write_bytes(contents)
                for args in ([bad.name, draft.name], [draft.name, bad.name]):
                    with self.subTest(contents=contents, args=args):
                        result = subprocess.run(command + args, cwd=directory,
                                                capture_output=True, text=True)
                        self.assertNotEqual(result.returncode, 0)
                        self.assertIn(bad.name, result.stderr)
