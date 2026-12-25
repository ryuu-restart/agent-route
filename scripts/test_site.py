"""README is canonical. Old Pages bookmarks have only a fixed GitHub destination."""
import json
from pathlib import Path
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET

from build_site import ROOT, REPO, build, render, setup_prompt
from rule_catalog import BASE_URL, BUSINESS, CLIENT_FORMATS, GUARD

README = (ROOT / 'README.md').read_text(encoding='utf-8')


class SiteTests(unittest.TestCase):
    def test_setup_text_is_only_in_the_readme(self):
        self.assertNotIn('github.io', README)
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

    def test_readme_has_one_local_responsive_wordmark(self):
        # GitHub can load a different asset by theme and viewport. No web fonts or scripts.
        self.assertEqual(README.count('<picture>'), 1)
        self.assertEqual(README.count('<img '), 1)
        self.assertEqual(README.count('<source '), 3)
        picture = README.split('<picture>', 1)[1].split('</picture>', 1)[0]
        mobile, dark = '(max-width: 767px)', '(prefers-color-scheme: dark)'
        self.assertEqual(re.findall(r'<source media="([^"]+)" srcset="([^"]+)">', picture), [
            (f'{mobile} and {dark}', 'assets/routes-mobile-dark.svg'),
            (mobile, 'assets/routes-mobile.svg'),
            (dark, 'assets/routes-dark.svg'),
        ])
        self.assertRegex(picture, r'<img src="assets/routes\.svg" width="900" alt="AgentRoute[^"]*">')
        for file in re.findall(r'\bsrc(?:set)?="([^"]+)"', picture):
            with self.subTest(file=file):
                data = (ROOT / file).read_text(encoding='utf-8')
                self.assertNotIn('<!', data)
                self.assertNotIn('<?', data)
                image = ET.fromstring(data)
                self.assertEqual(image.tag, '{http://www.w3.org/2000/svg}svg')
                self.assertEqual(image.get('width'), '360' if '-mobile' in file else '900')
                self.assertIn('AgentRoute', image.findtext('{*}title'))
                for node in image.iter():
                    self.assertIn(node.tag.split('}')[-1], {
                        'svg', 'title', 'defs', 'clipPath', 'g', 'rect', 'path', 'circle'})
                    for attr, value in node.items():
                        self.assertNotIn(attr.lower(), ('style', 'href'))
                        self.assertFalse(attr.lower().startswith('on') or '}' in attr)
                        if 'url' in value.lower():
                            self.assertEqual((attr, value), ('clip-path', 'url(#frame)'))

    def test_readme_actions_and_safety_boundaries(self):
        zh, en = README.split('## English\n')
        for body in (zh, en):
            self.assertIn('](#rule-subscriptions)', body)
            self.assertIn('](docs/VPS.md)', body)
            self.assertIn('SOCKS5', body)
            self.assertIn('UDP', body)
            self.assertIn('Codex', body)
        self.assertIn('](#english)', zh)
        self.assertIn('](#agent-prompt)', zh)
        self.assertIn('拒绝全部 UDP', zh)
        self.assertIn('rejects all UDP', en)
        self.assertNotIn('<details>', zh.split('## 规则直链')[0])
        self.assertNotIn('<details>', en.split('```text')[0])
        self.assertIn('## 快速开始', zh)
        for line in en.split('```text', 1)[1].split('```', 1)[0].splitlines():
            self.assertLessEqual(len(line), 28, 'Leave room for the copy control at 390px')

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
