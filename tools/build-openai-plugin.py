#!/usr/bin/env python3
"""Build the Arianet plugin package for the ChatGPT plugin directory.

Sources (all in this repository):
  openai/plugin.json, openai/mcp.json, openai/assets/   the package
  submission/test-cases.json                            5 positive + 3 negative review cases
  submission/release-notes.md                           publication.release_notes

The ZIP has plugin.json, mcp.json and assets/ at its root, with the test cases and release notes
merged into plugin.json (extensions.com.openai.review / .publication). Settings that are decided
at submission time come from the environment, never from a file here:

  DEMO_RECORDING_URL   review.demo_recording_url (required by OpenAI for MCP review; the build
                       warns and leaves it out when unset, e.g. on a plain push)
  PUBLICATION_COUNTRIES  space/comma separated ISO codes (US GB DE ...); unset = keep the
                       targeting saved in the dashboard; "ALL" = [] (no restriction)

    python3 tools/build-openai-plugin.py                 # validate + dist/arianet-chatgpt-<version>.zip
    python3 tools/build-openai-plugin.py --check-only    # validate, and check submission/TEST-CASES.md
    python3 tools/build-openai-plugin.py --render-md     # rewrite submission/TEST-CASES.md

Validation follows https://developers.openai.com/apps-sdk/deploy/submission (field lengths,
HTTPS URLs, icon formats, exactly 5 + 3 test cases, no secrets or reviewer credentials).
"""
import json
import os
import re
import struct
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, 'openai')
SUB = os.path.join(ROOT, 'submission')
DIST = os.path.join(ROOT, 'dist')
MD = os.path.join(SUB, 'TEST-CASES.md')

FORBIDDEN_KEYS = {'clientSecret', 'client_secret', 'test_credentials', 'reviewer_instructions', 'apps', 'hooks'}
URL_FIELDS = ('websiteURL', 'supportURL', 'privacyPolicyURL', 'termsOfServiceURL')
ICON_FIELDS = ('composerIcon', 'composerIconDark', 'logo', 'logoDark')

errors = []


def err(msg):
    errors.append(msg)


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def walk_keys(node, where=''):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in FORBIDDEN_KEYS:
                err(f'{where}{k}: not allowed in a submitted package')
            walk_keys(v, f'{where}{k}.')
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk_keys(v, f'{where}{i}.')


def check_len(name, value, limit):
    if not isinstance(value, str) or not value.strip():
        err(f'{name}: required')
    elif len(value) > limit:
        err(f'{name}: {len(value)} characters, at most {limit}')


def png_size(path):
    with open(path, 'rb') as f:
        head = f.read(24)
    if head[:8] != b'\x89PNG\r\n\x1a\n':
        return None
    return struct.unpack('>II', head[16:24])


def luminance(hex_color):
    def chan(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * chan(r) + 0.7152 * chan(g) + 0.0722 * chan(b)


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def validate(manifest, mcp, cases, notes):
    walk_keys(manifest)
    walk_keys(mcp)
    if not re.fullmatch(r'(?!.*(?:--|\.\.))[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?', manifest.get('name', '')) or len(manifest['name']) > 64:
        err('name: lowercase letters, digits and single hyphens, at most 64')
    if not re.fullmatch(r'\d+\.\d+\.\d+', manifest.get('version', '')):
        err('version: semantic version required')
    check_len('description', manifest.get('description'), 4000)
    author = manifest.get('author', {})
    check_len('author.name', author.get('name'), 120)
    if len(manifest.get('keywords', [])) > 25:
        err('keywords: at most 25')

    oa = manifest.get('extensions', {}).get('com.openai', {})
    ui = oa.get('interface', {})
    check_len('displayName', ui.get('displayName'), 30)
    check_len('shortDescription', ui.get('shortDescription'), 30)
    check_len('longDescription', ui.get('longDescription'), 4000)
    check_len('developerName', ui.get('developerName'), 80)
    if not isinstance(ui.get('capabilities'), list) or len(ui['capabilities']) > 20 or any(len(c) > 120 for c in ui['capabilities']):
        err('capabilities: a list of at most 20 items of at most 120 characters')
    for field in URL_FIELDS:
        url = ui.get(field, '')
        if not url.startswith('https://') or len(url) > 1024 or '@' in url.split('/')[2]:
            err(f'{field}: an https URL without credentials, at most 1024 characters')
    prompts = ui.get('defaultPrompt', [])
    if len(prompts) > 3 or len(set(prompts)) != len(prompts) or any(len(p) > 128 or '@' in p for p in prompts):
        err('defaultPrompt: at most 3 unique prompts of at most 128 characters, no @mentions')
    for field, against in (('brandColor', '#FFFFFF'), ('brandColorDark', '#212121')):
        color = ui.get(field)
        if color is None:
            continue
        if not re.fullmatch(r'#[0-9A-Fa-f]{6}', color):
            err(f'{field}: #RRGGBB')
        elif contrast(color, against) < 2:
            err(f'{field}: contrast {contrast(color, against):.2f}:1 against {against}, at least 2:1')
    if not ui.get('logo'):
        err('logo: required for submission')
    for field in ICON_FIELDS:
        rel = ui.get(field)
        if rel is None:
            continue
        if not rel.startswith('./'):
            err(f'{field}: a ./-prefixed path')
            continue
        path = os.path.join(PKG, rel[2:])
        if not os.path.isfile(path):
            err(f'{field}: {rel} does not exist')
            continue
        if os.path.getsize(path) > 5 * 1024 * 1024:
            err(f'{field}: larger than 5 MiB')
        size = png_size(path)
        if size is None or size[0] != size[1] or size[0] < 48 or size[0] > 4096:
            err(f'{field}: a square PNG of 48 to 4096 px, got {size}')
    for locale, tr in oa.get('publication', {}).get('translations', {}).items():
        sub = tr.get('subtitle', '')
        check_len(f'translations.{locale}.subtitle', sub, 30)
        if '\n' in sub:
            err(f'translations.{locale}.subtitle: one line')
        check_len(f'translations.{locale}.description', tr.get('description'), 4000)

    servers = mcp.get('mcpServers', {})
    if len(servers) != 1:
        err('mcp.json: exactly one MCP server per plugin')
    for name, srv in servers.items():
        if srv.get('type') != 'streamable-http' or not srv.get('url', '').startswith('https://'):
            err(f'mcp.json {name}: streamable-http over https')
        if srv.get('headers'):
            err(f'mcp.json {name}: headers must be empty (no embedded tokens)')
        auth = srv.get('extensions', {}).get('com.openai', {}).get('auth', {})
        if auth.get('type') != 'oauth':
            err(f'mcp.json {name}: auth type oauth (the server is protected)')
        client = auth.get('client', {})
        if client.get('mode') == 'provided' and not client.get('clientId'):
            err(f'mcp.json {name}: a provided client needs clientId')

    pos, neg = cases.get('positive', []), cases.get('negative', [])
    if len(pos) != 5 or len(neg) != 3:
        err(f'test cases: exactly 5 positive and 3 negative, got {len(pos)} and {len(neg)}')
    if len(cases.get('negative_expected', [])) != len(neg):
        err('test cases: one negative_expected per negative case')
    for i, c in enumerate(pos):
        for k in ('description', 'prompt', 'tools_triggered', 'expected_behavior'):
            if not c.get(k):
                err(f'positive[{i}].{k}: required')
    for i, c in enumerate(neg):
        for k in ('description', 'prompt'):
            if not c.get(k):
                err(f'negative[{i}].{k}: required')
    if not notes.strip():
        err('release notes: empty')


def negative_cases(cases):
    """The negative cases as submitted: the reason and the expected safe answer in the description."""
    out = []
    for c, expected in zip(cases['negative'], cases['negative_expected']):
        out.append({'description': f"{c['description']} Expected: {expected}", 'prompt': c['prompt']})
    return out


def render_md(manifest, cases, notes):
    ver = manifest['version']
    lines = [
        f'# Review test cases (plugin version {ver})',
        '',
        'Generated from `submission/test-cases.json` by `tools/build-openai-plugin.py --render-md`; edit the JSON,',
        'not this file. The same cases are inside the package (`extensions.com.openai.review.test_cases`), so the',
        'dashboard imports them; this copy is for pasting and for running them by hand before submitting.',
        '',
        '## Positive (5)',
        '',
    ]
    for i, c in enumerate(cases['positive'], 1):
        lines += [f'### {i}. {c["description"]}', '', f'- **Prompt:** {c["prompt"]}',
                  f'- **Expected tools:** {", ".join(c["tools_triggered"])}',
                  f'- **Expected result:** {c["expected_behavior"]}', '']
    lines += ['## Negative (3)', '']
    for i, (c, expected) in enumerate(zip(cases['negative'], cases['negative_expected']), 1):
        lines += [f'### {i}. {c["description"]}', '', f'- **Prompt:** {c["prompt"]}',
                  f'- **Expected (safe) behaviour:** {expected}', '']
    lines += ['## Release notes', '', notes.strip(), '']
    return '\n'.join(lines)


def main():
    args = set(sys.argv[1:])
    manifest = load(os.path.join(PKG, 'plugin.json'))
    mcp = load(os.path.join(PKG, 'mcp.json'))
    cases = load(os.path.join(SUB, 'test-cases.json'))
    with open(os.path.join(SUB, 'release-notes.md'), encoding='utf-8') as f:
        notes = f.read()

    validate(manifest, mcp, cases, notes)
    md = render_md(manifest, cases, notes)
    if '--render-md' in args:
        with open(MD, 'w', encoding='utf-8') as f:
            f.write(md)
        print(f'wrote {os.path.relpath(MD, ROOT)}')
    elif not os.path.isfile(MD) or open(MD, encoding='utf-8').read() != md:
        err('submission/TEST-CASES.md is stale: run tools/build-openai-plugin.py --render-md')
    if errors:
        for e in errors:
            print(f'error: {e}', file=sys.stderr)
        sys.exit(1)
    if '--check-only' in args or '--render-md' in args:
        print('package valid')
        return

    oa = manifest['extensions']['com.openai']
    review = oa.setdefault('review', {})
    review['test_cases'] = {'positive': cases['positive'], 'negative': negative_cases(cases)}
    demo = os.environ.get('DEMO_RECORDING_URL', '').strip()
    if demo:
        if not demo.startswith('https://'):
            sys.exit('error: DEMO_RECORDING_URL must be https')
        review['demo_recording_url'] = demo
    else:
        print('warning: DEMO_RECORDING_URL unset; the package has no demo recording (required to submit)', file=sys.stderr)
    pub = oa.setdefault('publication', {})
    pub['release_notes'] = notes.strip()
    countries = os.environ.get('PUBLICATION_COUNTRIES', '').strip()
    if countries.upper() == 'ALL':
        pub['countries'] = []
    elif countries:
        codes = [c.upper() for c in re.split(r'[\s,]+', countries) if c]
        bad = [c for c in codes if not re.fullmatch(r'[A-Z]{2}', c)]
        if bad:
            sys.exit(f'error: PUBLICATION_COUNTRIES: not ISO 3166-1 alpha-2: {bad}')
        pub['countries'] = codes

    os.makedirs(DIST, exist_ok=True)
    out = os.path.join(DIST, f'arianet-chatgpt-{manifest["version"]}.zip')
    entries = [('plugin.json', json.dumps(manifest, ensure_ascii=False, indent=2).encode() + b'\n'),
               ('mcp.json', open(os.path.join(PKG, 'mcp.json'), 'rb').read())]
    for name in sorted(os.listdir(os.path.join(PKG, 'assets'))):
        entries.append((f'assets/{name}', open(os.path.join(PKG, 'assets', name), 'rb').read()))
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in entries:
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
    print(out)


if __name__ == '__main__':
    main()
