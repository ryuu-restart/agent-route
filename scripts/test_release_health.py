"""Public availability is independent of the status of a build or a client."""
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import yaml

from check_release import inspect_release, main

WORKFLOWS = Path(__file__).resolve().parents[1] / '.github/workflows'


class HealthTests(unittest.TestCase):
    def inspect(self, seconds, *, corrupt=False, mixed=False):
        now = datetime.now(timezone.utc)
        stamp = (now - timedelta(seconds=seconds)).isoformat()
        index = json.dumps({'schema_version': 1, 'generated_at_utc': '' if mixed else stamp}).encode()
        digest = hashlib.sha256(index).hexdigest()
        manifest = {'schema_version': 1, 'generated_at_utc': stamp, 'scope': 'domestic_direct_and_adblock',
                    'files': {'index.json': digest}}
        def fetch(url):
            if url.endswith('/manifest.json'):
                return json.dumps(manifest).encode()
            return b'{}' if corrupt else index
        return inspect_release(fetch, now)

    def test_thresholds_and_failure_exit_codes(self):
        for age, status in ((172800, 'fresh'), (172801, 'stale'), (-300, 'fresh'), (-301, 'future')):
            with self.subTest(age=age):
                result = self.inspect(age)
                self.assertEqual(result['status'], status)
                with patch('check_release.inspect_release', return_value=result), patch('builtins.print'):
                    self.assertEqual(main(), 0 if status == 'fresh' else 1)

    def test_corruption_mixed_generations_and_missing_data(self):
        with self.assertRaisesRegex(ValueError, 'digest_mismatch'):
            self.inspect(0, corrupt=True)
        with self.assertRaisesRegex(ValueError, 'generation_mismatch'):
            self.inspect(0, mixed=True)
        with patch('check_release.inspect_release', side_effect=OSError('offline')), patch('builtins.print'):
            self.assertEqual(main(), 2)

    def test_independent_read_only_monitor_and_source_test_matrix(self):
        health = yaml.safe_load((WORKFLOWS / 'freshness.yml').read_text())
        self.assertEqual(health['permissions'], {'contents': 'read'})
        self.assertTrue(health[True]['schedule'])  # YAML 1.1 reads "on" as True
        self.assertNotIn('needs', health['jobs']['check'])
        self.assertEqual(health['jobs']['check']['runs-on'], 'ubuntu-latest')
        run = yaml.safe_load((WORKFLOWS / 'run.yml').read_text())
        jobs = run['jobs']
        os = jobs['test']['strategy']['matrix']['os']
        self.assertIn("github.event_name == 'schedule' &&", os)
        self.assertIn("""'["ubuntu-latest","windows-latest"]' || '["ubuntu-latest","macos-latest","windows-latest"]'""", os)
        self.assertEqual(jobs['build']['needs'], 'test')
        self.assertEqual(jobs['validate']['needs'], 'build')
        self.assertEqual(jobs['publish']['needs'], ['build', 'validate'])
        self.assertNotIn('allow_shrink', str(run))
