"""Build patterns/*.html and patterns.json (what the problem pages link to) from the guides in scripts/patterns.py.

    python3 scripts/build_patterns.py           # write the pages
    python3 scripts/build_patterns.py --check   # change nothing, fail if a page is out of date (CI)

Both run every guide's skeleton with its checks, and make sure its problems are solved here.
"""
import argparse
import html
import json
import os
import re
import sys

from build_lists import CATEGORIES, LEVEL, ROOT, address, problems, read, walkthroughs
from patterns import GUIDES

SITE = 'https://sanjay-bhat.github.io/ProgrammingConcepts/'
KEYWORDS = ('and as break class continue def del else for from global if import in is lambda nonlocal not or pass return while '
            'True False None self').split()
TOKEN = re.compile(r'(#.*)|(\'[^\']*\'|"[^"]*")|\b(\d+)\b|\b(' + '|'.join(KEYWORDS) + r')\b|(?<=def )(\w+)|(?<=class )(\w+)')


def rich(text):
    """`code` and *stress* in otherwise plain text."""
    out = re.sub(r'`([^`]+)`', r'<code>\1</code>', html.escape(text, quote=False))
    parts = re.split(r'(<code>.*?</code>)', out)
    return ''.join(p if p.startswith('<code>') else re.sub(r'\*([^*]+)\*', r'<em>\1</em>', p) for p in parts)


def python(code):
    """Python with its words coloured."""
    out, at = [], 0
    for m in TOKEN.finditer(code):
        kind = next(k for k, g in zip(('c', 's', 'n', 'k', 'f', 'f'), m.groups()) if g is not None)
        out += [html.escape(code[at:m.start()], quote=False), f'<i class="{kind}">{html.escape(m[0], quote=False)}</i>']
        at = m.end()
    return ''.join(out) + html.escape(code[at:], quote=False)


def faults(rows):
    for g in GUIDES:
        space = {}
        exec(g['code'] + '\n' + g.get('setup', ''), space)
        for test in g['check']:
            if eval(test, space) is not True:
                yield f"{g['id']}: this is not true for its skeleton: {test}"
        numbers = [n for n, _ in g['problems']]
        yield from (f"{g['id']}: #{n} has no solution here" for n in numbers if n not in rows)
        yield from (f"{g['id']}: #{n} is listed twice" for n in set(numbers) if numbers.count(n) > 1)
    yield from (f"{g['id']}: unknown category {g['category']!r}" for g in GUIDES if g.get('category') and g['category'] not in CATEGORIES)
    ids = [g['id'] for g in GUIDES]
    yield from (f'two guides are called {i}' for i in set(ids) if ids.count(i) > 1)


def page(path, title, description, body):
    template = read('scripts/pattern_page.html')
    for mark, text in (('__ADDRESS__', SITE + path), ('__TITLE__', html.escape(title)), ('__DESCRIPTION__', html.escape(description)), ('__BODY__', body)):
        template = template.replace(mark, text)
    return template


def guide(at, rows, walks):
    g = GUIDES[at]
    problems_html = []
    for n, note in g['problems']:
        r = rows[n]
        walk = f'<a class="w" href="../walkthroughs/{n:04d}.html" aria-label="Step through {html.escape(r["title"])}">Step through</a>' if n in walks else ''
        problems_html.append(f'<li><a class="t" href="../problems/{address(r["title"]).split("/")[-2]}.html">{html.escape(r["title"])}</a> '
                             f'<span class="d {r["level"]}">{LEVEL[r["level"]]}</span>{walk}<p>{rich(note)}</p></li>')
    around = [(text, GUIDES[i]) for text, i in (('Before', at - 1), ('Next', at + 1)) if 0 <= i < len(GUIDES)]
    body = f'''<a class="back" href="./">← All patterns</a>
<header><h1>{g["title"]}</h1><p class="lead">{rich(g["lead"])}</p></header>
<main>
<section><h2>How to spot it</h2><ul>{"".join(f"<li>{rich(s)}</li>" for s in g["spot"])}</ul></section>
<section><h2>The idea</h2>{"".join(f"<p>{rich(p)}</p>" for p in g["idea"])}</section>
<section><h2>A skeleton to start from</h2><pre tabindex="0"><code>{python(g["code"])}</code></pre><p class="cost"><b>Cost:</b> {rich(g["cost"])}</p></section>
<section><h2>Where people slip</h2><dl>{"".join(f"<dt>{rich(a)}</dt><dd>{rich(b)}</dd>" for a, b in g["mistakes"])}</dl></section>
<section><h2>Solve these, in this order</h2><ol>{"".join(problems_html)}</ol></section>
<nav class="around" aria-label="Other patterns">{"".join(f'<a href="{o["id"]}.html"><span>{text}</span>{o["title"]}</a>' for text, o in around)}</nav>
</main>'''
    return page(f'patterns/{g["id"]}.html', f'{g["title"]}: how to spot it and use it', f'{g["lead"].replace("*", "")} How to recognise it, a skeleton in Python, common mistakes, and {len(g["problems"])} LeetCode problems in order.', body)


def index():
    items = ''.join(f'<li><a href="{g["id"]}.html"><b>{g["title"]}</b><span>{rich(g["lead"])}</span></a></li>' for g in GUIDES)
    body = f'''<a class="back" href="../">← All problems</a>
<header><h1>Patterns</h1><p class="lead">Most interview problems are one of these {len(GUIDES)} ideas in other clothes. Each guide shows how to spot the idea, a skeleton to start from, the usual mistakes, and problems in the order to solve them.</p></header>
<main><ul class="all">{items}</ul></main>'''
    return page('patterns/', 'Patterns behind LeetCode problems', f'{len(GUIDES)} short guides to the ideas behind most coding interview problems: how to spot each one, a skeleton, common mistakes, and problems in order.', body)


def build(rows, walks):
    out = {f'patterns/{g["id"]}.html': guide(i, rows, walks) for i, g in enumerate(GUIDES)}
    out['patterns/index.html'] = index()
    out['patterns.json'] = '[\n' + ',\n'.join(json.dumps({'id': g['id'], 't': g['title'], 'c': g.get('category', ''), 'p': [n for n, _ in g['problems']]}, ensure_ascii=False, separators=(',', ':')) for g in GUIDES) + '\n]\n'
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--check', action='store_true', help='change nothing; fail if a page is out of date')
    check = ap.parse_args().check
    rows = {r['n']: r for r in problems() if r['solved']}
    wrong = list(faults(rows))
    if not wrong:
        pages = build(rows, walkthroughs())
        folder = os.path.join(ROOT, 'patterns')
        extra = [f'patterns/{f}' for f in (os.listdir(folder) if os.path.isdir(folder) else []) if f.endswith('.html') and f'patterns/{f}' not in pages]
        wrong += [f'{path} belongs to no guide' for path in extra]
        stale = [path for path, text in pages.items() if read(path) != text]
        if check:
            wrong += [f'{path} is out of date: run python3 scripts/build_patterns.py' for path in stale]
        else:
            os.makedirs(folder, exist_ok=True)
            for path in stale:
                with open(os.path.join(ROOT, path), 'w', encoding='utf-8') as f:
                    f.write(pages[path])
            print('wrote:', ', '.join(stale) or 'nothing, all up to date')
    for w in wrong:
        print(f'::error::{w}' if os.environ.get('GITHUB_ACTIONS') else w)
    print(f'{len(GUIDES)} pattern guides, {sum(len(g["problems"]) for g in GUIDES)} problems: ' + (f'{len(wrong)} fault(s)' if wrong else 'no faults'))
    sys.exit(1 if wrong else 0)


if __name__ == '__main__':
    main()
