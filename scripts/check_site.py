"""Check the website's files and the repo's own links. Standard library only.

    python3 scripts/check_site.py            # everything
    python3 scripts/check_site.py --offline  # without downloading the CDN scripts

The home page (tracker.html), problem.html, plan.html, review.html, the pattern guides, every walkthrough,
and the problem pages if scripts/build_pages.py has made them:
  - have a Content-Security-Policy and a viewport, and external links carry rel="noopener"
  - have the tags for a link preview, with a picture that exists and gets published
  - link only to pages and files of this site that exist
  - load scripts and stylesheets from elsewhere only with an integrity hash, and the hash matches the real file
Every walkthrough is in the index and has a notebook that links to it, and the other way round.
The quiz questions in scripts/questions.json are on their walkthroughs.
Every relative link in the Markdown files leads to a file.
"""
import argparse
import base64
import glob
import hashlib
import json
import os
import re
import sys
import urllib.request
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://sanjay-bhat.github.io/ProgrammingConcepts/'
PAGE_LINK = re.compile(r'/walkthroughs/(\d{4})\.html')


def read(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as f:
        return f.read()


def check_page(path, hashes):
    """Faults of one page. Adds {script address: hash} to `hashes`."""
    src = read(path)
    if 'http-equiv="Content-Security-Policy"' not in src:
        yield 'no Content-Security-Policy'
    if 'name="viewport"' not in src:
        yield 'no viewport, so phones show it tiny'
    yield from (f'no {tag}, so shared links have no preview' for tag in ('og:title', 'og:description', 'og:image')
                if not re.search(rf'<meta property="{tag}" content="[^"]+">', src))
    for picture in re.findall(r'<meta property="og:image" content="([^"]+)">', src):
        name = picture.removeprefix(SITE)
        if not picture.startswith(SITE) or not os.path.exists(os.path.join(ROOT, name)):
            yield f'its preview picture {picture} is not a file of this site'
        elif name not in read('.github/workflows/deploy.yml'):
            yield f'its preview picture {name} is not published by deploy.yml'
    # Google Fonts sends each browser its own stylesheet, so that one can't have a hash
    sheets = [t for t in re.findall(r'<link\b[^>]*rel="stylesheet"[^>]*>', src) if 'fonts.googleapis.com' not in t]
    for tag in re.findall(r'<script\b[^>]*\bsrc=[^>]*>', src) + sheets:
        url = re.search(r'(?:src|href)="([^"]+)"', tag)[1]
        mark = re.search(r'integrity="(sha384-[^"]+)"', tag)
        if not url.startswith('https://'):
            if not os.path.exists(os.path.join(ROOT, os.path.dirname(path), url)):
                yield f'{url} does not exist'
            continue
        if not mark or 'crossorigin' not in tag:
            yield f'{url} is loaded without integrity and crossorigin'
        elif hashes.setdefault(url, mark[1]) != mark[1]:
            yield f'{url} has another integrity hash than on other pages'
    if os.path.isdir(os.path.join(ROOT, 'problems')):
        for to in re.findall(r'<(?:a|img)\b[^>]*?(?:href|src)="([^"#?$]+)', src):
            if not re.match(r'[a-z]+:', to) and not os.path.exists(os.path.join(ROOT, os.path.dirname(path), to)):
                yield f'broken link: {to}'
    for tag in re.findall(r'<a\b[^>]*target="_blank"[^>]*>', src):
        if 'noopener' not in tag:
            yield f'a link opens a new tab without rel="noopener": {tag[:90]}'


def check_hashes(hashes):
    for url, want in sorted(hashes.items()):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                got = 'sha384-' + base64.b64encode(hashlib.sha384(r.read()).digest()).decode()
        except OSError as e:
            yield f'{url}: could not be downloaded to check it ({e})'
            continue
        if got != want:
            yield f'{url}: the file no longer matches its integrity hash, so browsers refuse it'


def check_walkthroughs():
    pages = {os.path.basename(p)[:4] for p in glob.glob(os.path.join(ROOT, 'walkthroughs', '[0-9]*.html'))}
    listed = set(re.findall(r'href="(\d{4})\.html"', read('walkthroughs/index.html')))
    linked = set()
    for path in glob.glob(os.path.join(ROOT, 'leetcode', '????.ipynb')):
        num = os.path.basename(path)[:4]
        with open(path, encoding='utf-8') as f:
            cells = json.load(f)['cells']
        links = {n for c in cells if c['cell_type'] == 'markdown' for n in PAGE_LINK.findall(''.join(c['source']))}
        linked |= links & {num}
        if links - pages:
            yield f'leetcode/{num}.ipynb links to missing walkthroughs {sorted(links - pages)}'
    for n, questions in json.loads(read('scripts/questions.json')).items():
        if n.zfill(4) not in pages or read(f'walkthroughs/{n.zfill(4)}.html').count('"ask":{') != len(questions):
            yield f'walkthroughs/{n.zfill(4)}.html lacks a question of scripts/questions.json: run python3 scripts/motion_build.py {n}'
    yield from (f'walkthroughs/{n}.html is not in walkthroughs/index.html' for n in sorted(pages - listed))
    yield from (f'walkthroughs/index.html lists {n}, which does not exist' for n in sorted(listed - pages))
    yield from (f'walkthroughs/{n}.html is not linked from its notebook' for n in sorted(pages - linked))


def check_links(path):
    folder = os.path.dirname(os.path.join(ROOT, path))
    text = re.sub(r'```.*?```|`[^`\n]*`', '', read(path), flags=re.S)
    for target in re.findall(r'\]\(([^)\s]+)\)', text) + re.findall(r'(?:src|href)="([^"]+)"', text):
        if re.match(r'[a-z]+:|#', target):
            continue
        if not os.path.exists(os.path.join(folder, unquote(target.split('#')[0]))):
            yield f'broken link: {target}'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--offline', action='store_true', help="don't download the CDN scripts")
    offline = ap.parse_args().offline

    faults, hashes = [], {}
    pages = ['tracker.html', 'problem.html', 'plan.html', 'review.html'] + sorted(os.path.relpath(p, ROOT) for g in ('patterns/*.html', 'problems/[a-z0-9]*.html', 'walkthroughs/[0-9]*.html') for p in glob.glob(os.path.join(ROOT, g)))
    for path in pages:
        faults += [(path, f) for f in check_page(path, hashes)]
    if not hashes:
        faults.append(('external scripts', 'none found: this check no longer recognises them'))
    if not offline:
        faults += [('external scripts', f) for f in check_hashes(hashes)]
    faults += [('walkthroughs/index.html', f) for f in check_walkthroughs()]
    docs = [p for d in ('', 'leetcode', 'lists', 'interview-prep/*', '.claude', '.github')
            for p in glob.glob(os.path.join(ROOT, d, '*.md'))]
    for path in sorted(os.path.relpath(p, ROOT) for p in docs):
        faults += [(path, f) for f in check_links(path)]

    for path, fault in faults:
        print(f'::error file={path}::{fault}' if os.environ.get('GITHUB_ACTIONS') else f'{path}: {fault}')
    print(f'{len(pages)} pages, {len(hashes)} external scripts, {len(docs)} Markdown files: '
          + (f'{len(faults)} fault(s)' if faults else 'no faults'))
    sys.exit(1 if faults else 0)


if __name__ == '__main__':
    main()
