"""Build one web page per problem from its notebook, and the sitemap.

    python3 scripts/build_pages.py            # into problems/ here, to look at them (not committed)
    python3 scripts/build_pages.py _site      # into another folder (publishing does this)

problems/number-of-islands.html shows leetcode/0200.ipynb: the question, hints that fold out, the interview, the
code and the examples. Everything is in the page itself, so search engines and link previews see it;
assets/problem.js adds the tabs, the colours and the reader's marks. The frame is scripts/problem_page.html.
It fails if a notebook lacks a part or has a heading it doesn't recognise, instead of leaving something out.
"""
import base64
import html
import json
import os
import re
import struct
import sys
from concurrent.futures import ProcessPoolExecutor

from build_lists import LEVEL, ROOT, read
from markdown_lite import blocks, inline

SITE = 'https://sanjay-bhat.github.io/ProgrammingConcepts/'
LANGS = {'C#': 'csharp', 'Python': 'python', 'Go': 'go', 'Rust': 'rust'}
LABELS = [(r'^Primer', "a building block you'll need"), (r'(?i)\bidea\b', 'the key idea'), (r'(?i)\bcode\b', 'what that means in code'),
          (r'(?i)mistakes|worth knowing|good to know', 'mistakes to avoid, and things worth knowing')]


def slug(address):
    return address.rstrip('/').split('/')[-1]


def sections(md, level):
    """[(title, body)] for every heading of this level. The text above the first one has the title ''."""
    mark, out, fenced = '#' * level + ' ', [['', '']], False
    for line in md.split('\n'):
        if re.match(r'\s*```', line):
            fenced = not fenced
        if not fenced and line.startswith(mark):
            out.append([line[len(mark):].strip(), ''])
        else:
            out[-1][1] += line + '\n'
    return [(t, b) for t, b in out if t or b.strip()]


def notebook(cells):
    """Finds every part by its heading, never by position: some notebooks have no newbie or interview section."""
    nb = dict(overview=''.join(cells[0]['source']), newbie='', interview='', examples='', code={}, picture=None)
    lang, lead = None, ''
    for cell in cells:
        src = ''.join(cell['source'])
        if cell['cell_type'] == 'code':
            if lang:
                nb['code'][lang] = (lead, src.rstrip())
            lang = None
            continue
        heading = re.search(r'^### (C#|Python|Go|Rust)\s*$', src, re.M)
        lang = heading[1] if heading else None
        lead = src[heading.end():].strip() if heading else ''
        for part, start in (('newbie', "## Explain Like I'm a Newbie"), ('interview', '## Talking It Through'), ('examples', '## Example')):
            if src.startswith(start):
                nb[part] = src.partition('\n')[2]
        for files in (cell.get('attachments') or {}).values():
            if files.get('image/png') and not nb['picture']:
                nb['picture'] = base64.b64decode(''.join(files['image/png']))
    return nb


def ladder(nb):
    """The question, then the hints in the order to reveal them. A hint's label must not give its content away."""
    if nb['newbie']:
        question, steps = [], []
        for title, body in sections(nb['newbie'], 3):
            if not title or title.startswith('What the question'):
                question.append((title, body))
                continue
            label = next((label for pattern, label in LABELS if re.search(pattern, title)), 'the next step')
            if steps and steps[-1][0] == label:
                steps[-1][1].append((title, body))
            else:
                steps.append((label, [(title, body)]))
        return question, steps
    chapters = sections(nb['overview'].partition('\n')[2], 2)
    question = [c for c in chapters if c[0].startswith('The problem')]
    methods = [s for title, body in chapters if re.match(r'(?i)Understanding|Methodology|Synchronization', title)
               for s in sections(body, 3) if re.sub(r'(?m)^\s*---\s*$', '', s[1]).strip()]
    return question, [(f'approach {i} of {len(methods)}' if len(methods) > 1 else 'the approach', [m]) for i, m in enumerate(methods, 1)]


def faults(nb, text):
    question, steps = ladder(nb)
    yield from (f'no {name} code' for name in LANGS if not nb['code'].get(name, ('', ''))[1].strip())
    if not nb['examples']:
        yield 'no examples'
    if not steps:
        yield 'nothing to reveal after the question'
    if nb['newbie'] and not any(title for title, _ in question):
        yield 'the newbie section has no "What the question is actually asking"'
    if not nb['newbie'] and 'Explain Like' in text:
        yield 'its newbie section was not found'
    if not nb['interview'] and '## Talking It' in text:
        yield 'its interview section was not found'


SYMBOL = {r'\times': '×', r'\cdot': '·', r'\leq': '≤', r'\le': '≤', r'\geq': '≥', r'\ge': '≥', r'\log': 'log', r'\approx': '≈',
          r'\to': '→', r'\rightarrow': '→', r'\pm': '±', r'\ldots': '…', r'\dots': '…'}


def summary(md, limit=158):
    """The first sentences as plain text, for search results and link previews."""
    first = '\n'.join(p for p in re.split(r'\n\s*\n', re.sub(r'(?ms)^```.*?^```', '', md)) if not re.match(r'\s*[|#>]|\s*---', p))
    text = html.unescape(re.sub(r'<[^>]+>', '', inline(first)))
    text = re.sub(r'\\[a-z]+', lambda m: SYMBOL.get(m[0], ''), text).replace('{', '').replace('}', '') if '\\' in text else text
    text = ' '.join(text.split())
    if len(text) <= limit:
        return text
    whole = text[:limit + 1]
    end = max(whole.rfind(mark) for mark in ('. ', '? ', '! '))
    return whole[:end + 1] if end > 60 else whole[:whole.rfind(' ', 0, limit)].rstrip(',;:. ') + '…'


def further(n, guides, rows, category):
    """The guide to this problem's pattern, and the problems before and after it there."""
    def to(k):
        return f'<a href="{slug(rows[k]["u"])}.html">{html.escape(rows[k]["t"])}</a>'
    out = []
    for g in [g for g in guides if n in g['p']][:2]:
        at, more = g['p'].index(n), ''
        if at + 1 < len(g['p']):
            more += f' One step further: {to(g["p"][at + 1])}.'
        if at:
            more += f' If this was too hard, try {to(g["p"][at - 1])} first.'
        out.append(f'<p>The pattern here: <a href="../patterns/{g["id"]}.html">{g["t"]}</a>.<span class="further">{more}</span></p>')
    if not out:
        out = [f'<p>Read the guide to this pattern: <a href="../patterns/{g["id"]}.html">{g["t"]}</a>.</p>' for g in guides if g['c'] == category][:1]
    return f'<nav class="done" id="next" aria-labelledby="next-title"><h2 id="next-title">What next</h2>{"".join(out)}</nav>' if out else ''


def page(p, nb, guides, rows, template):
    n, name = p['n'], html.escape(p['t'])
    file = f'{n:04d}'
    question, steps = ladder(nb)
    asked = ''.join(blocks(body) for _, body in question)
    about = summary('\n\n'.join(body for _, body in question)) if question else ''
    if len(about) < 60:
        about = f'{about} {p["t"]} explained one approach at a time, with code in Python, C#, Go and Rust.'.strip()
    hints = ''.join(
        f'<details class="hint"><summary>Hint {i} of {len(steps)} <span>{label}</span></summary>'
        + ''.join(f'<h2>{inline(title or "The approach")}</h2>{blocks(body)}' for title, body in parts) + '</details>'
        for i, (label, parts) in enumerate(steps, 1))
    code = ''.join(f'<div class="lang" data-lang="{LANGS[lang]}"><h3>{lang}</h3>{blocks(lead)}'
                   f'<pre tabindex="0"><code class="language-{LANGS[lang]}">{html.escape(src, quote=False)}</code></pre></div>'
                   for lang, (lead, src) in nb['code'].items())
    # The notebook's first cell without its title and LeetCode address. There the code comes after it, here before.
    overview = re.sub(r'^\s*https://leetcode\.com\S*\s*', '', nb['overview'].partition('\n')[2]).replace(' (the one coded below)', '')
    picture = ''
    if nb['picture']:
        wide, high = struct.unpack('>II', nb['picture'][16:24])
        picture = f'<img class="picture" src="{file}.png" width="{wide}" height="{high}" loading="lazy" alt="The same examples as a picture">'
    body = {
        'N': str(n), 'NAME': name, 'LEVEL': p['d'], 'LEVEL_NAME': LEVEL[p['d']], 'CATEGORY': html.escape(p['c']),
        'TITLE': f'{name} (LeetCode {n}), explained', 'DESCRIPTION': html.escape(about),
        'ADDRESS': f'{SITE}problems/{slug(p["u"])}.html', 'LEETCODE': p['u'], 'FILE': file,
        'WALK': f'<a class="big" href="../walkthroughs/{file}.html">Step through it</a>' if p['w'] else '',
        'QUESTION': asked or '<p class="note">This older problem has no plain-language version yet. Read the question on LeetCode, then take the approaches one at a time.</p>',
        'HINTS': hints, 'CODE': code, 'OVERVIEW': blocks(overview), 'EXAMPLES': blocks(nb['examples']) + picture,
        'INTERVIEW': f'<section id="part-interview" aria-labelledby="tab-interview"><h2>Talking it through in an interview</h2>{blocks(nb["interview"])}</section>' if nb['interview'] else '',
        'NEXT': further(n, guides, rows, p['c']),
    }
    return re.sub(r'__([A-Z_]+?)__', lambda m: body[m[1]], template)


def write(path, content):
    with open(path, 'wb' if isinstance(content, bytes) else 'w', **({} if isinstance(content, bytes) else {'encoding': 'utf-8'})) as f:
        f.write(content)


def build(job):
    p, folder = job
    text = read(f'leetcode/{p["n"]:04d}.ipynb')
    nb = notebook(json.loads(text)['cells'])
    wrong = [f'leetcode/{p["n"]:04d}.ipynb: {f}' for f in faults(nb, text)]
    if not wrong:
        rows = {r['n']: r for r in json.loads(read('problems.json'))}
        write(os.path.join(folder, f'{slug(p["u"])}.html'), page(p, nb, json.loads(read('patterns.json')), rows, read('scripts/problem_page.html')))
        if nb['picture']:
            write(os.path.join(folder, f'{p["n"]:04d}.png'), nb['picture'])
    return wrong


def sitemap(rows):
    """Every page worth finding. Not the reader's own marks, and not the old addresses."""
    pages = ['', 'plan.html', 'patterns/', 'walkthroughs/']
    pages += [f'patterns/{g["id"]}.html' for g in json.loads(read('patterns.json'))]
    pages += [f'problems/{slug(p["u"])}.html' for p in rows]
    pages += [f'walkthroughs/{p["n"]:04d}.html' for p in rows if p['w']]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + ''.join(f'<url><loc>{SITE}{page}</loc></url>\n' for page in pages) + '</urlset>\n'), len(pages)


def main():
    out = os.path.join(ROOT, sys.argv[1] if len(sys.argv) > 1 else '')
    folder = os.path.join(out, 'problems')
    os.makedirs(folder, exist_ok=True)
    rows = json.loads(read('problems.json'))
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        wrong = [w for found in pool.map(build, [(p, folder) for p in rows], chunksize=20) for w in found]
    text, count = sitemap(rows)
    if len(sys.argv) > 1:
        write(os.path.join(out, 'sitemap.xml'), text)
    for w in wrong:
        print(f'::error::{w}' if os.environ.get('GITHUB_ACTIONS') else w)
    print(f'{len(rows)} problem pages, {count} addresses in the sitemap: ' + (f'{len(wrong)} fault(s)' if wrong else 'no faults'))
    sys.exit(1 if wrong else 0)


if __name__ == '__main__':
    main()
