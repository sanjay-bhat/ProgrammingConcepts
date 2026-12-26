"""Build the problem lists from the home page's data, so they can't disagree with it.

    python3.14 scripts/build_lists.py           # rewrite the lists
    python3.14 scripts/build_lists.py --check   # change nothing, fail if one is out of date (CI)

The problems (number, title, solved, level, complexity, category) live in tracker.html, in `const P`.
What an approach means (the tooltips) lives in scripts/approaches.json: {"number": [name, explanation]}.
After adding a notebook or a walkthrough, edit those two and run this. It writes README.md,
leetcode/README.md, the four files in lists/, the ticks and totals in interview-prep/google/README.md,
problems.json (what problem.html knows about each problem) and the list of walkthroughs in tracker.html.
"""
import argparse
import html
import json
import os
import re
import sys
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIELD = r'"((?:[^"\\]|\\.)*)"'
ROW = re.compile(rf'\{{c:{FIELD},n:(\d+),t:{FIELD},s:(true|false),d:{FIELD},tc:{FIELD},sc:{FIELD},ds:{FIELD}\}}')

# The short names of the tracker, slowest-growing first, with the colour each one has in the README
COMPLEXITY = {
    '1': ('O(1)', '166534'), 'logn': ('O(log n)', '0e7490'), 'n': ('O(n)', '1d4ed8'),
    'nlogn': ('O(n log n)', '6d28d9'), 'n2': ('O(n²)', 'c2410c'), 'n3': ('O(n³)', '9f1239'),
    'exp': ('O(2^n)', '7c2d12'),
}
LEVEL = {'easy': ('Easy', '166534'), 'medium': ('Medium', 'a16207'), 'hard': ('Hard', '991b1b')}


def read(path):
    path = os.path.join(ROOT, path)
    if not os.path.exists(path):
        return ''
    with open(path, encoding='utf-8') as f:
        return f.read()


def problems():
    """The tracker's rows, as dicts."""
    source = read('tracker.html')
    block = source[source.index('const P = ['):]
    block = block[:block.index('\n];')]
    rows = []
    for m in ROW.finditer(block):
        c, n, t, s, d, tc, sc, ds = (x.replace('\\"', '"').replace('\\\\', '\\') for x in m.groups())
        rows.append(dict(category=c, n=int(n), title=t, solved=s == 'true', level=d, time=tc, space=sc, approach=ds))
    if len(rows) != len(re.findall(r'\{c:"', block)):
        sys.exit('tracker.html: some rows of `const P` have an unexpected form')
    return rows


def faults(rows):
    """What's wrong with the data itself."""
    out = []
    seen = set()
    for r in rows:
        if r['n'] in seen:
            out.append(f"#{r['n']} is listed twice in tracker.html")
        seen.add(r['n'])
        if r['level'] not in LEVEL:
            out.append(f"#{r['n']}: unknown level {r['level']!r}")
    solved = {r['n'] for r in rows if r['solved']}
    files = {int(f[:4]) for f in os.listdir(os.path.join(ROOT, 'leetcode')) if re.fullmatch(r'\d{4}\.ipynb', f)}
    out += [f'#{n} is marked solved but has no notebook' for n in sorted(solved - files)]
    out += [f'#{n} has a notebook but is not marked solved in tracker.html' for n in sorted(files - solved)]
    for weeks, plan in json.loads(read('plans.json')).items():
        chosen = [n for week in plan for n in week['p']]
        out += [f'plans.json: #{n} is in the {weeks}-week plan twice' for n in sorted(set(chosen)) if chosen.count(n) > 1]
        out += [f'plans.json: #{n} is in the {weeks}-week plan but not solved' for n in chosen if n not in solved]
    for r in rows:
        if r['n'] not in files:
            continue
        cell = json.loads(read(f"leetcode/{r['n']:04d}.ipynb"))['cells'][0]['source']
        first = ''.join(cell).split('\n')[0]
        m = re.search(r'#(\d+)[:.]\s*(.*?)\s*$', first)
        if not m or int(m[1]) != r['n'] or m[2] != r['title']:
            out.append(f"#{r['n']} {r['title']!r}: its notebook is headed {first!r}")
    return out


def address(title):
    slug = re.sub(r'[\s-]+', '-', re.sub(r'[^a-z0-9\s-]', '', title.lower()).strip())
    return f'https://leetcode.com/problems/{slug}/'


def link(r, folder):
    title = r['title'].replace('|', '\\|')
    return f"[📓 {title}]({folder}{r['n']:04d}.ipynb)" if r['solved'] else f"[{title}]({address(r['title'])})"


def approach(r, notes):
    name, note = notes.get(str(r['n']), (r['approach'], ''))
    name = html.escape(name, quote=False)
    cell = f'<span title="{html.escape(note)}">{name}</span>' if note else name
    return cell.replace('|', '\\|')   # a bare | would end the table cell


def complexity(key):
    return COMPLEXITY[key][0] if key in COMPLEXITY else f'O({key})' if key else '–'


def cost(r):
    if not r['time'] and not r['space']:
        return '–'
    return f"Time: {complexity(r['time'])}, Space: {complexity(r['space'])}".replace('|', '\\|')


def badge(text, colour):
    label = quote(text.replace('-', '--').replace('_', '__').replace(' ', '_'), safe='')
    return f'![{text}](https://img.shields.io/badge/{label}-{colour}?style=flat-square)'.replace('|', '\\|')


def colour(key):
    if key in COMPLEXITY:
        return COMPLEXITY[key][1]
    if re.search(r'\^[a-zA-Z(]|!', key):
        return COMPLEXITY['exp'][1]
    if re.fullmatch(r'log[^·+]*', key):
        return COMPLEXITY['logn'][1]
    if '²' in key or '³' in key or '^' in key:
        return COMPLEXITY['n2'][1]
    return COMPLEXITY['nlogn'][1] if 'log' in key else COMPLEXITY['n'][1]


HEAD = '| # | Problem | Approach | Complexity | Level |\n|:---:|---|---|---|---|\n'


def table(rows, folder, notes):
    return HEAD + ''.join(
        f"| {r['n']} | {link(r, folder)} | {approach(r, notes)} | {cost(r)} | {LEVEL[r['level']][0]} |\n" for r in rows)


def sections(groups, folder, notes):
    return '\n'.join(f'## {name}\n\n{table(rows, folder, notes)}' for name, rows in groups if rows)


def readme(rows, notes):
    """The front page: its own introduction, then every problem, with badges on the solved ones."""
    old = read('README.md')
    start = old.index('| # | Problem |')
    solved = sum(r['solved'] for r in rows)
    intro = re.sub(r'^> 📓 marks the \d+ problems.*$',
                   f'> 📓 marks the {solved} problems with a **solution notebook**. The other titles link to the problem on LeetCode.',
                   old[:start], flags=re.M)
    lines = []
    for r in rows:
        if r['solved'] and r['time']:
            price = ' · '.join(badge(complexity(k), colour(k)) for k in (r['time'], r['space']) if k)
        else:
            price = cost(r)
        level = badge(*LEVEL[r['level']]) if r['solved'] else LEVEL[r['level']][0]
        lines.append(f"| {r['n']} | {link(r, 'leetcode/')} | {approach(r, notes)} | {price} | {level} |\n")
    return intro + '| # | Problem | Approach | Complexity | Level |\n|:---:|---|---|:---:|:---:|\n' + ''.join(lines)


def google(rows):
    """Ticks and totals of the Google list. Which problems are on it stays a manual choice."""
    solved = {r['n'] for r in rows if r['solved']}
    out, counts, section, numbers = [], {}, None, []
    for line in read('interview-prep/google/README.md').split('\n'):
        if line.startswith('## '):
            section, numbers = line[3:].strip(), []
        m = re.match(r'\| (\d+) \|.*\| *(?:✅|❌) \|$', line)
        if m:
            numbers.append(int(m[1]))
            counts[section] = (len(numbers), len(solved & set(numbers)))
            line = re.sub(r'(?:✅|❌) \|$', ('✅' if int(m[1]) in solved else '❌') + ' |', line)
        line = re.sub(r'\*\*\d+/\d+ solved\*\*', f'**{len(solved & set(numbers))}/{len(numbers)} solved**', line)
        out.append(line)
    for i, line in enumerate(out):
        m = re.match(r'\| ([^|]+?) \| \d+ \| \d+ \|$', line)
        if m and m[1] in counts:
            out[i] = f'| {m[1]} | {counts[m[1]][0]} | {counts[m[1]][1]} |'
    return '\n'.join(out)


def walkthroughs():
    return {int(f[:4]) for f in os.listdir(os.path.join(ROOT, 'walkthroughs')) if re.fullmatch(r'\d{4}\.html', f)}


def tracker(walks):
    line = f"const WALKS = new Set([{','.join(map(str, sorted(walks)))}]);"
    text, count = re.subn(r'^const WALKS = new Set\(\[[\d,]*\]\);$', line, read('tracker.html'), flags=re.M)
    if count != 1:
        sys.exit('tracker.html: expected one line `const WALKS = new Set([...]);`')
    return text


def facts(rows, walks):
    """problems.json: number, title, level, category, LeetCode address, and whether there is a walkthrough."""
    lines = [json.dumps({'n': r['n'], 't': r['title'], 'd': r['level'], 'c': r['category'], 'u': address(r['title']),
                         'w': r['n'] in walks}, ensure_ascii=False, separators=(',', ':')) for r in rows if r['solved']]
    return '[\n' + ',\n'.join(lines) + '\n]\n'


def build(rows):
    """{path: text} of every generated file."""
    notes = json.loads(read('scripts/approaches.json'))
    rows = sorted(rows, key=lambda r: r['n'])
    by_category = [(c, [r for r in rows if r['category'] == c]) for c in sorted({r['category'] for r in rows})]
    by_level = [(name, [r for r in rows if r['level'] == k]) for k, (name, _) in LEVEL.items()]
    by_time = [(f'{label} time', [r for r in rows if r['time'] == k]) for k, (label, _) in COMPLEXITY.items()]
    by_time += [('More than one size, or another formula', [r for r in rows if r['time'] and r['time'] not in COMPLEXITY]),
                ('Not worked out yet', [r for r in rows if not r['time']])]
    up = '../leetcode/'
    walks = walkthroughs()
    return {
        'README.md': readme(rows, notes),
        'leetcode/README.md': '# Problems by category\n\n' + sections(by_category, '', notes),
        'lists/README.md': '# Problems by category\n\n' + sections(by_category, up, notes),
        'lists/all-problems.md': '# All problems, by number\n\n' + table(rows, up, notes),
        'lists/by-difficulty.md': '# Problems by difficulty\n\n' + sections(by_level, up, notes),
        'lists/by-complexity.md': '# Problems by time complexity\n\n' + sections(by_time, up, notes),
        'interview-prep/google/README.md': google(rows),
        'problems.json': facts(rows, walks),
        'tracker.html': tracker(walks),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--check', action='store_true', help="change nothing; fail if a list doesn't match tracker.html")
    check = ap.parse_args().check
    rows = problems()
    wrong = faults(rows)
    stale = [path for path, text in build(rows).items() if read(path) != text]
    if check:
        wrong += [f'{path} is out of date: run python3 scripts/build_lists.py' for path in stale]
    else:
        for path, text in build(rows).items():
            if path in stale:
                with open(os.path.join(ROOT, path), 'w', encoding='utf-8') as f:
                    f.write(text)
        print('rewrote:', ', '.join(stale) or 'nothing, all up to date')
    for w in wrong:
        print(f'::error::{w}' if os.environ.get('GITHUB_ACTIONS') else w)
    print(f"{len(rows)} problems, {sum(r['solved'] for r in rows)} solved" + (f', {len(wrong)} fault(s)' if wrong else ', no faults'))
    sys.exit(1 if wrong else 0)


if __name__ == '__main__':
    main()
