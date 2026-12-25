"""README is canonical. Old Pages bookmarks have only a fixed GitHub destination."""
import json
from pathlib import Path
import re
import tempfile
import unittest

from build_site import ROOT, REPO, build, render, setup_prompt
from rule_catalog import BASE_URL, BUSINESS, CLIENT_FORMATS, GUARD

README = (ROOT / 'README.md').read_text(encoding='utf-8')


class SiteTests(unittest.TestCase):
    def test_setup_text_is_only_in_the_readme(self):
        self.assertNotIn('github.io', README)
        self.assertNotIn('<picture', README)
        self.assertNotIn('![', README)
        self.assertIn('## English', README)
        self.assertNotIn(setup_prompt(README), render())
        prompts = re.findall(r'^```text\n(.+?)\n```$', README, re.MULTILINE | re.DOTALL)
        self.assertEqual(len(prompts), 2)
        for prompt in prompts:
            self.assertIn('ryuu-restart/agent-route', prompt)
            self.assertIn('AGENTS.md', prompt)
            self.assertIn('master', prompt)
            self.assertNotRegex(prompt, '时区|定位|IPv6|WebRTC|所有浏览器|all browsers')
        self.assertIn('wait for approval', README)

    def test_missing_or_ambiguous_consent_fails_closed(self):
        for block in ('', '```text\nfirst\n```\n```text\nsecond\n```'):
            with self.assertRaises(ValueError):
                setup_prompt(f'<a id="agent-prompt"></a>\n{block}\n<a id="rule-subscriptions"></a>')

    def test_client_groups_match_the_public_files_and_actions(self):
        for name, fmt in CLIENT_FORMATS.items():
            with self.subTest(client=name):
                section = README.split(f'<a id="{name}"></a>', 1)[1].split('<!-- /rule-catalog:clients -->')[0]
                block = section.split('### ', 1)[1].split('<a id=', 1)[0]
                links = re.findall(r'\]\(([^)]+)\)', block)
                self.assertEqual([url for url in links if url.startswith(BASE_URL)],
                                 [BASE_URL + rule.path(fmt) for rule in (*BUSINESS, GUARD)])
                self.assertIn(f'docs/CLIENTS.md#{name}', links)
                info = json.loads((ROOT / 'subscriptions' / f'{name}.json').read_bytes())
                self.assertEqual(info['adapter_url'], REPO + '/blob/master/docs/CLIENTS.md#' + name)
                self.assertIn(BASE_URL.replace('/release/', '/master/') + f'subscriptions/{name}.json', links)
        for rule, action in zip(BUSINESS, ('直连', '拦截', '代理', '直连', '直连')):
            self.assertRegex(README, rf'`{rule.id}` [^→，。\n]*{action}')

    def test_published_files_are_self_contained(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'public'
            build(output)
            self.assertEqual({p.name for p in output.iterdir()}, {'.nojekyll', 'index.html', 'app.js'})
            html = (output / 'index.html').read_text(encoding='utf-8')
            self.assertNotIn('%%', html)
            self.assertIn(f'rel="canonical" href="{REPO}"', html)
            self.assertEqual(re.findall(r'src="([^"]+)"', html), ['./app.js'])
            self.assertIn("connect-src 'none'", html)
            self.assertNotIn('unsafe-inline', html)
            for anchor in ('readme', 'agent-prompt', 'rule-subscriptions', 'browser-checks', 'english'):
                self.assertIn(f'<a href="{REPO}#{anchor}">', html)
            js = (output / 'app.js').read_text(encoding='utf-8')
            for old, new in [('start', 'readme'), ('catalog', 'rule-subscriptions'),
                             ('checks', 'browser-checks'), ('setup', 'agent-prompt')]:
                self.assertIn(f"['{old}', '{new}']", js)
            for name in ('about', 'agentroute', '让我的-agent-接入', '按客户端拿规则', '记得经常更新',
                         '反馈问题', 'agent-prompt', 'rule-subscriptions', 'browser-checks', 'test-results',
                         'updates', *CLIENT_FORMATS):
                self.assertIn(f'<a id="{name}"></a>', README)
                self.assertIn(f"'{name}'", js)
            self.assertNotIn('location.search', js)
            self.assertIn('location.replace(home', js)
            with self.assertRaises(FileExistsError):
                build(output)
