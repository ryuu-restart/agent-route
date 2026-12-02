"""Verify the public generation contract without network access or credentials."""
import contextlib
import datetime
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
import urllib.error
from unittest.mock import MagicMock, patch

import build_rules
from rule_fixtures import source_inputs
from build_rules import build, fetch, private_domains, refuse_large_shrink, stale_repositories


class SourceGenerationTests(unittest.TestCase):
    def response(self, body, headers=None):
        response = MagicMock(status=200, headers=headers or {})
        response.__enter__.return_value = response
        response.read.return_value = body
        return response

    def test_token_is_sent_only_to_the_api(self):
        with patch.dict(os.environ, {'GITHUB_TOKEN': 'token'}), patch('urllib.request.urlopen', return_value=self.response(b'data')) as opened:
            fetch('https://api.github.com/repos/a/b/commits/c')
            self.assertEqual(opened.call_args[0][0].get_header('Authorization'), 'Bearer token')
            fetch('https://raw.githubusercontent.com/a/b/c/d')
            self.assertIsNone(opened.call_args[0][0].get_header('Authorization'))

    def test_download_shorter_than_declared_is_retried_then_rejected(self):
        short = self.response(b'2400:da00::/3', {'Content-Length': '100000'})
        with patch('urllib.request.urlopen', return_value=short) as opened, patch('time.sleep'), \
             self.assertRaisesRegex(ValueError, 'download_truncated'):
            fetch('https://raw.githubusercontent.com/a/b/c/d')
        self.assertEqual(opened.call_count, 3)
        complete = self.response(b'data', {'Content-Length': '4'})
        with patch('urllib.request.urlopen', return_value=complete):
            self.assertEqual(fetch('https://raw.githubusercontent.com/a/b/c/d'), 'data')

    def test_build_refuses_a_china_prefix_cut_short(self):
        for line in ('2000::/3', '32.0.0.0/3'):
            raw = source_inputs()
            raw['china_ip'] += line + '\n'
            with self.subTest(line=line), tempfile.TemporaryDirectory() as folder, \
                 self.assertRaisesRegex(ValueError, 'china_ip_prefix_too_broad'):
                build(raw, Path(folder))

    def test_generation_preserves_foreign_input_and_private_matching_semantics(self):
        raw = source_inputs()
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            manifest = build(raw, output)
            self.assertEqual((output / 'proxy-source.txt').read_bytes(), raw['foreign_domains'].encode())
            self.assertEqual((output / 'private.domains').read_text(), 'router.asus.com\n.lan\n.ts.net\n')
            self.assertNotIn('.asus.com', (output / 'direct.domains').read_text().splitlines())
            self.assertIn('router.asus.com', (output / 'direct.domains').read_text().splitlines())
            self.assertEqual(set(manifest['files']),
                             {p.relative_to(output).as_posix() for p in output.rglob('*') if p.is_file()} - {'manifest.json'})
            for name, digest in manifest['files'].items():
                self.assertEqual(hashlib.sha256((output / name).read_bytes()).hexdigest(), digest)
            self.assertEqual(manifest['source_sha256']['foreign_domains'], manifest['files']['proxy-source.txt'])
            self.assertEqual(manifest['counts']['private_domains'], 3)
            self.assertEqual(manifest['excluded_advertising_domain_entries'], 0)
            self.assertEqual(json.loads((output / 'manifest.json').read_text()), manifest)

    def test_private_source_cannot_empty_or_override_public_and_forced_routes(self):
        for source in ('', 'domain:com', 'domain:com.cn', 'domain:google.com',
                       'domain:apple.com', 'domain:icloud.com', 'domain:claude.ai'):
            with self.subTest(source=source), self.assertRaises(ValueError):
                private_domains(source)

    def test_essential_sites_cannot_be_blocked_or_sent_direct(self):
        for field, line, error in (('advertising_domains', 'domain:raw.githubusercontent.com', 'advertising_blocks_protected_site'),
                                   ('advertising_domains', 'domain:chatgpt.com', 'advertising_blocks_protected_site'),
                                   ('china_domains', 'domain:chatgpt.com', 'foreign_domain_would_be_direct'),
                                   ('china_domains', 'domain:githubusercontent.com', 'foreign_domain_would_be_direct')):
            raw = source_inputs()
            raw[field] += line + '\n'
            with self.subTest(line=line, field=field), tempfile.TemporaryDirectory() as folder, \
                 self.assertRaisesRegex(ValueError, error):
                build(raw, Path(folder))
        with self.assertRaisesRegex(ValueError, 'private_overrides_public_service'):
            private_domains('domain:githubusercontent.com')

    def test_advertising_console_exclusions_apply_to_all_reject_exports(self):
        consoles = ('ads-api.x.com', 'ads-api.twitter.com', 'ads.twitter.com',
                    'ads-bidder-api.twitter.com', 'ads.tiktok.com', 'ads.pinterest.com',
                    'adsapi.snapchat.com')
        self.assertCountEqual(build_rules.ADVERTISING_ALLOWLIST, consoles)
        retained = ('ad.doubleclick.net', 'ads-twitter.com', 'ads.linkedin.com', 'ads.bing.com',
                    'notads-api.x.com', 'ads-api.x.com.example')
        raw = source_inputs()
        raw['advertising_domains'] += 'full:x.com\n'
        raw['advertising_domains'] += ''.join(f'full:{name}\n' for name in retained[1:])
        with tempfile.TemporaryDirectory() as folder:
            baseline, candidate = (Path(folder) / name for name in ('baseline', 'candidate'))
            before = build(raw, baseline)
            for host in consoles:
                for name in (host, f'v1.{host}'):
                    raw['advertising_domains'] += f'full:{name}\ndomain:{name}\n.{name.upper()}\n'
            build(raw, candidate)
            manifest = json.loads((candidate / 'manifest.json').read_text(encoding='utf-8'))
            self.assertEqual(manifest['excluded_advertising_domain_entries'], 4 * len(consoles))
            self.assertEqual(manifest['counts']['adblock_domains'], before['counts']['adblock_domains'])
            paths = ('reject.domains', 'reject.list', 'reject.json', 'mihomo/reject.yaml',
                     'surge/reject.list', 'sing-box/reject.json')
            for path in paths:
                with self.subTest(path=path):
                    self.assertEqual((candidate / path).read_bytes(), (baseline / path).read_bytes())
        exact, suffix, _ = build_rules.advertising_domains(raw['advertising_domains'])
        for host in (*retained, 'x.com'):
            with self.subTest(host=host):
                self.assertTrue(build_rules.matches(host, exact, suffix))
        for host in consoles:
            with self.subTest(host=host):
                self.assertFalse(build_rules.matches(host, exact, suffix))
                self.assertFalse(build_rules.matches(f'v1.{host}', exact, suffix))

    def test_advertising_parent_suffix_cannot_block_an_excluded_console(self):
        for parent, console in (('x.com', 'ads-api.x.com'), ('tiktok.com', 'ads.tiktok.com')):
            raw = source_inputs()
            raw['advertising_domains'] += f'domain:{parent}\nfull:{console}\n'
            with self.subTest(parent=parent):
                with self.assertRaisesRegex(ValueError, '^advertising_blocks_protected_site$'):
                    build_rules.advertising_domains(raw['advertising_domains'])
                with tempfile.TemporaryDirectory() as folder:
                    output = Path(folder) / 'candidate'
                    with self.assertRaisesRegex(ValueError, '^advertising_blocks_protected_site$'):
                        build(raw, output)
                    self.assertFalse(output.exists())

    def test_losing_core_overseas_coverage_is_refused(self):
        raw = source_inputs()
        raw['foreign_domains'] = raw['foreign_domains'].replace('domain:google.com\n', '')
        with tempfile.TemporaryDirectory() as folder, self.assertRaisesRegex(ValueError, 'foreign_domain_coverage_lost'):
            build(raw, Path(folder))

    def index(self, **sizes):
        return {'datasets': [{'id': name, 'resources': {'surge': {'entries': count}}} for name, count in sizes.items()]}

    def test_large_shrink_is_refused_and_small_changes_pass(self):
        previous = self.index(reject=1000, proxy=1000)
        refuse_large_shrink(previous, self.index(reject=700, proxy=1200))
        with self.assertRaisesRegex(ValueError, 'dataset_shrank_too_much:reject'):
            refuse_large_shrink(previous, self.index(reject=699, proxy=1000))
        with self.assertRaisesRegex(ValueError, 'dataset_shrank_too_much:proxy'):
            refuse_large_shrink(previous, self.index(reject=1000))

    def test_only_repositories_past_the_limit_are_stale(self):
        now = datetime.datetime(2026, 11, 15, tzinfo=datetime.timezone.utc)
        versions = {'old': {'repository': 'a/old', 'committed_at': '2026-10-31T23:59:59Z'},
                    'edge': {'repository': 'a/edge', 'committed_at': '2026-11-01T00:00:00Z'},
                    'new': {'repository': 'a/new', 'committed_at': '2026-11-14T00:00:00+00:00'}}
        self.assertEqual(stale_repositories(versions, now), ['a/old'])

    def run_main(self, folder, committed_at, published, environment=None):
        raw = source_inputs()
        inputs = build_rules.REGISTRY['inputs']

        urls = []
        refs_url = 'https://api.github.com/repos/test/rules/git/matching-refs/heads/release'
        release_sha = 'b' * 40
        index_url = 'https://raw.githubusercontent.com/test/rules/' + release_sha + '/index.json'

        def fake_fetch(url):
            urls.append(url)
            if url == refs_url:
                return json.dumps([] if published is None else [
                    {'ref': 'refs/heads/release', 'object': {'type': 'commit', 'sha': release_sha}}])
            if url == index_url:
                return json.dumps(published)
            if '/commits/' in url:
                return json.dumps({'sha': 'a' * 40, 'commit': {'committer': {'date': committed_at}}})
            return next(raw[key] for key, entry in inputs.items() if url.endswith('/' + entry['path']))

        step_output = Path(folder) / 'step-output'
        step_output.write_text('', encoding='utf-8')
        env = {'AGENTROUTE_RELEASE_REPOSITORY': 'test/rules', 'GITHUB_OUTPUT': str(step_output),
               'AGENTROUTE_ALLOW_SHRINK': '', **(environment or {})}
        with patch.object(build_rules, 'fetch', fake_fetch), patch.dict(os.environ, env), \
             contextlib.redirect_stdout(io.StringIO()):
            build_rules.main(Path(folder) / 'generated')
        expected_urls = [refs_url] if published is None else [refs_url, index_url]
        self.assertEqual(urls[:len(expected_urls)], expected_urls)
        return step_output.read_text(encoding='utf-8')

    def test_main_records_upstream_dates_and_reports_stale_sources(self):
        fresh = datetime.datetime.now(datetime.timezone.utc).isoformat()
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(self.run_main(folder, fresh, None), 'release_baseline=absent\n')
            manifest = json.loads((Path(folder) / 'generated/manifest.json').read_text(encoding='utf-8'))
            self.assertEqual({entry['committed_at'] for entry in manifest['source_versions'].values()}, {fresh})
        with tempfile.TemporaryDirectory() as folder:
            line = self.run_main(folder, '2020-01-01T00:00:00Z', None)
            self.assertRegex(line, r'\nstale_upstreams=Loyalsoldier/')

    def test_main_refuses_a_large_drop_from_the_published_generation(self):
        fresh = datetime.datetime.now(datetime.timezone.utc).isoformat()
        published = self.index(private=1, reject=1, proxy=27000, direct=1, **{'cn-ip': 1})
        with tempfile.TemporaryDirectory() as folder, self.assertRaisesRegex(ValueError, 'dataset_shrank_too_much:proxy'):
            self.run_main(folder, fresh, published)
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(self.run_main(folder, fresh, published, {'AGENTROUTE_ALLOW_SHRINK': 'true'}),
                             'release_baseline=' + 'b' * 40 + '\n')


class ReleaseBaselineTests(unittest.TestCase):
    def test_ref_lookup_failures_and_missing_pinned_index_are_fatal(self):
        error = urllib.error.HTTPError('https://example.org', 404, 'Not Found', None, None)
        ref = {'ref': 'refs/heads/release', 'object': {'type': 'commit', 'sha': 'a' * 40}}
        for replies, exception in (([error], urllib.error.HTTPError),
                                   ([json.dumps([ref]), error], urllib.error.HTTPError),
                                   ([json.dumps({'message': 'failed'})], ValueError),
                                   ([json.dumps([ref, ref])], ValueError),
                                   ([json.dumps([ref]), '{"datasets": []}'], ValueError),
                                   ([json.dumps([{**ref, 'object': {'type': 'commit', 'sha': '0' * 40}}])],
                                    ValueError)):
            with self.subTest(replies=replies), patch.object(build_rules, 'fetch', side_effect=replies), \
                 self.assertRaises(exception):
                build_rules.release_baseline('test/rules')
        # The matching-refs API can return other branches beginning with "release".
        with patch.object(build_rules, 'fetch', return_value=json.dumps([{**ref, 'ref': 'refs/heads/release-old'}])):
            self.assertEqual(build_rules.release_baseline('test/rules'), ('absent', None))


if __name__ == '__main__':
    unittest.main()
