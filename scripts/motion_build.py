#!/usr/bin/env python3
"""Build the interactive Motion walkthrough page for a notebook.

    python3 scripts/motion_build.py 200            # writes walkthroughs/0200.html
    python3 scripts/motion_build.py 200 3 42       # several
    python3 scripts/motion_build.py --all          # every scripts/animations/NNNN.py
    python3 scripts/motion_build.py 200 --link     # also link it from the notebook

It runs scripts/animations/NNNN.py exactly as written (the same trace that
makes the notebook's GIF), but instead of drawing pixels it records each
frame's views as data. scripts/motion_player.html turns that data into a page
you can play, pause, scrub and step through, animated with Motion.

A script also defines `hard()`, returning `(scene, blurb)`, or a list of one
or two of them, for harder inputs than LeetCode's sample. Each appears as
its own tab on the page. The page
also shows the notebook's Python with the running line highlighted, worked out
automatically by motion_code.py. The GIF
stays on the standard example; the hard one lives only on the page, where the
reader can scrub through a long trace.
"""
import argparse
import collections
import contextlib
import importlib.util
import json
import multiprocessing
import os
import re
import sys
import zlib
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import anim_lib  # noqa: E402
import nbcells  # noqa: E402
from motion_code import LineTracker  # noqa: E402

PAGES_URL = 'https://sanjay-bhat.github.io/ProgrammingConcepts/walkthroughs/{num:04d}.html'
LINK_MARK = 'Step through it yourself'
# Below this share of steps with a known line, the walkthrough isn't really playing the
# notebook's code (#62 draws a table; its solution is a formula), so the code is left out.
MIN_CODE_SHARE = 0.4


# ------------------------------------------------------------------ capture
def to_json(v):
    """Views and their parameters -> plain JSON. Tuple dict keys become 'a|b'."""
    if isinstance(v, anim_lib.View):
        d = {'type': type(v).__name__}
        for k, x in vars(v).items():
            if k != 'used':
                d[k] = to_json(x)
        return d
    if isinstance(v, dict):
        out = {}
        for k, x in v.items():
            key = '|'.join(map(str, k)) if isinstance(k, tuple) else str(k)
            out[key] = to_json(x)
        return out
    if isinstance(v, (list, tuple, set, range, collections.deque, type({}.keys()), type({}.values()))):
        return [to_json(x) for x in v]
    if isinstance(v, (str, int, float, bool)) or v is None:
        return v
    return str(v)


class Capture:
    """Patches Scene.frame and anim_lib.finish while a script runs."""

    def __init__(self, tracker=None):
        self.scenes = []          # [(scene, blurb)]
        self.tracker = tracker

    def __enter__(self):
        self._frame, self._finish = anim_lib.Scene.frame, anim_lib.finish
        cap = self

        def frame(scene, main, caption, sub='', hold=anim_lib.STEP, side=None,
                  counters=None, legend=None):
            mains = main if isinstance(main, (list, tuple)) else [main]
            line = cap.tracker.line_for(sys._getframe(1)) if cap.tracker else None
            scene.__dict__.setdefault('specs', []).append({
                'main': [to_json(m) for m in mains],
                'side': to_json(side) if side is not None else None,
                'caption': caption, 'sub': sub or '', 'hold': round(float(hold), 2),
                'counters': to_json(counters or {}),
                'legend': [[c, t] for c, t in (legend or [])],
                'line': line,
            })

        def finish(scene, num, blurb, **_):
            cap.scenes.append((scene, blurb))

        anim_lib.Scene.frame, anim_lib.finish = frame, finish
        return self

    def __exit__(self, *exc):
        anim_lib.Scene.frame, anim_lib.finish = self._frame, self._finish


def load_script(num):
    path = os.path.join(HERE, 'animations', f'{num:04d}.py')
    spec = importlib.util.spec_from_file_location(f'anim_{num:04d}', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def make_tracker(num):
    """Follows which line of the notebook's Python each step shows, or None."""
    nb = os.path.join(ROOT, 'leetcode', f'{num:04d}.ipynb')
    script = os.path.join(HERE, 'animations', f'{num:04d}.py')
    cells = nbcells.code_cells(nbcells.load(nb))
    if len(cells) < 2:
        return None
    with open(script) as f:
        return LineTracker(script, f.read(), cells[1][1])


def capture(num):
    """([scenario, ...], [solution line, ...])"""
    mod = load_script(num)
    tracker = make_tracker(num)
    if tracker:
        tracker.watch(mod)
    with Capture(tracker) as cap, tracker or contextlib.nullcontext():
        mod.finish = anim_lib.finish          # scripts bind finish at import ('from anim_lib import *')
        argv, sys.argv = sys.argv, [f'{num:04d}.py', '--no-embed']
        try:
            mod.main()
        finally:
            sys.argv = argv
        if not cap.scenes:
            raise SystemExit(f'#{num}: the script never called finish()')
        # A script whose main input isn't one of LeetCode's examples says so with MAIN_TAB = 'Main example'.
        scenarios = [dict(name=getattr(mod, 'MAIN_TAB', 'LeetCode example'), scene=cap.scenes[0][0], blurb=cap.scenes[0][1])]
        if hasattr(mod, 'hard'):
            extra = mod.hard()
            extra = [extra] if isinstance(extra, tuple) else list(extra)
            for k, (sc, blurb) in enumerate(extra, 1):
                name = 'Hard example' if len(extra) == 1 else f'Hard example {k}'
                scenarios.append(dict(name=name, scene=sc, blurb=blurb))
    if tracker:
        for s in scenarios:
            last = s['scene'].specs[-1]
            last['line'] = tracker.closing_line(last['line'])
    steps = [f['line'] for s in scenarios for f in s['scene'].specs]
    shown = sum(k is not None for k in steps) >= MIN_CODE_SHARE * len(steps)
    return scenarios, (tracker.code if tracker and shown else [])


# ------------------------------------------------------------------ theme
def _rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def _hex(c):
    return '#%02x%02x%02x' % tuple(max(0, min(255, round(v))) for v in c)


def _mix(a, b, t):
    a, b = _rgb(a), _rgb(b)
    return _hex(tuple(x + (y - x) * t for x, y in zip(a, b)))


def style_tokens():
    """CSS custom properties for every anim_lib style, light and dark."""
    names = list(anim_lib.STYLES)
    # Dark mode: a uniform darken made every state the same murky shade, so a
    # bar chart drawn as a grid (#11) lost its bars. Keep "nothing here" states
    # close to the surface and give every other state real colour.
    QUIET = {'plain': ('#172a35', '#3b5566', '#dbe6ec'),
             'muted': ('#13232d', '#2a4352', '#7d93a2')}
    light, dark = [], []
    for n in names:
        f, b, t = anim_lib.style(n)
        light.append(f'--{n}-f:{f};--{n}-b:{b};--{n}-t:{t};')
        df, db, dt = QUIET.get(n) or (_mix(b, '#13232d', 0.5), _mix(b, '#ffffff', 0.25), _mix(f, '#ffffff', 0.35))
        dark.append(f'--{n}-f:{df};--{n}-b:{db};--{n}-t:{dt};')
    return ''.join(light), ''.join(dark)


# ------------------------------------------------------------------ page
def read_json(*path):
    with open(os.path.join(ROOT, *path), encoding='utf-8') as f:
        return json.load(f)


def slug(problem):
    return problem['u'].rstrip('/').split('/')[-1]


def add_questions(num, frames):
    """Puts the written quiz questions (scripts/questions.json) on the steps they come before."""
    at = 0
    for q in read_json('scripts', 'questions.json').get(str(num), []):
        found = [i for i, f in enumerate(frames) if f['caption'].startswith(q['before'])]
        if not found or found[0] <= at:
            raise SystemExit(f"#{num}: no later step begins with {q['before']!r}, see scripts/questions.json")
        at = found[0]
        options = [q['right'], *q['wrong']]
        turn = zlib.crc32(q['ask'].encode()) % len(options)      # the right answer isn't always in the same place
        options = options[-turn:] + options[:-turn] if turn else options
        frames[at] = {**frames[at], 'ask': {'q': q['ask'], 'options': options, 'right': options.index(q['right']), 'why': q['why']}}


def onward(num, problems):
    """'One step further': the next problem in this pattern's guide."""
    for guide in read_json('patterns.json'):
        if num in guide['p'][:-1]:
            p = problems[guide['p'][guide['p'].index(num) + 1]]
            to = f"{p['n']:04d}.html" if p['w'] else f'../problems/{slug(p)}.html'
            return (f'<span>One step further: <a href="{to}">{escape(p["t"])}</a> · '
                    f'the pattern: <a href="../patterns/{guide["id"]}.html">{escape(guide["t"])}</a></span>\n    ')
    return ''


def page_html(num, scenarios, code=()):
    tpl = open(os.path.join(HERE, 'motion_player.html')).read()
    first = scenarios[0]['scene']
    problems = {p['n']: p for p in read_json('problems.json')}
    if num not in problems:
        raise SystemExit(f'#{num} is not marked solved in tracker.html, or scripts/build_lists.py has not run since')
    add_questions(num, first.specs)
    data = {
        'subtitle': first.subtitle,
        'code': list(code),
        'scenarios': [dict(name=s['name'], blurb=s['blurb'], subtitle=s['scene'].subtitle,
                           frames=s['scene'].specs) for s in scenarios],
        'colors': {anim_lib.CURSOR: 'var(--cursor)', anim_lib.ACTIVE: 'var(--accent)',
                   anim_lib.REJECT: 'var(--reject)',
                   **{anim_lib.style(n)[1]: f'var(--{n}-b)' for n in anim_lib.STYLES}},
    }
    light, dark = style_tokens()
    title = problems[num]['t']      # LeetCode's own; a scene may shorten it
    how = first.title.partition(':')[2].strip()
    desc = f'Step through LeetCode {num}, {title}: watch the solution run one step at a time, with the code beside it and a harder example.'
    html = (tpl.replace('__PAGE_TITLE__', escape(f'{title} (LeetCode {num}), step by step')).replace('__PAGE_DESC__', escape(desc))
               .replace('__ADDRESS__', PAGES_URL.format(num=num)).replace('__NUM__', str(num)).replace('__SLUG__', slug(problems[num]))
               .replace('__HEADING__', escape(f'{title}: {how}' if how else title)).replace('__SUBTITLE__', escape(first.subtitle or ''))
               .replace('__NEXT__', onward(num, problems))
               .replace('__STYLE_LIGHT__', light).replace('__STYLE_DARK__', dark)
               .replace('__DATA__', json.dumps(data, separators=(',', ':'), ensure_ascii=False)))
    return html


def link_notebook(num):
    """Add (once) a link to the page under the GIF in the 'Watch It Run' cell."""
    path = os.path.join(ROOT, 'leetcode', f'{num:04d}.ipynb')
    nb = nbcells.load(path)
    i = nbcells.find_animation(nb)
    if i is None:
        return False
    src = nbcells.text(nb['cells'][i])
    if LINK_MARK in src:
        return False
    src = (src.rstrip('\n') + f'\n\n**[{LINK_MARK}: play, pause, scrub and step through '
           f'this walkthrough, plus a harder example]({PAGES_URL.format(num=num)})**')
    nb['cells'][i]['source'] = src.splitlines(keepends=True)
    nbcells.save(nb, path)
    return True


def write_index(out_dir):
    """walkthroughs/index.html: every page, linked, in problem order."""
    rows, titles = [], {p['n']: p['t'] for p in read_json('problems.json')}
    for f in sorted(os.listdir(out_dir)):
        m = re.fullmatch(r'(\d{4})\.html', f)
        if not m:
            continue
        rows.append(f'<li><a href="{f}"><b>#{int(m.group(1))}</b> {escape(titles.get(int(m.group(1)), f))}</a></li>')
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>LeetCode Walkthroughs</title>
<meta name="description" content="{len(rows)} LeetCode problems you can play, pause and step through, each with a harder example.">
<link rel="canonical" href="https://sanjay-bhat.github.io/ProgrammingConcepts/walkthroughs/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="DS+Algo">
<meta property="og:title" content="LeetCode Walkthroughs">
<meta property="og:description" content="{len(rows)} LeetCode problems you can play, pause and step through, each with a harder example.">
<meta property="og:image" content="https://sanjay-bhat.github.io/ProgrammingConcepts/assets/share.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="A grid with three islands, being counted one square at a time">
<meta name="twitter:card" content="summary_large_image">
<style>
:root{{--bg:#edf2f5;--card:#fff;--ink:#13212b;--muted:#566875;--line:#cfd9e1;--accent:#df5a12}}
@media (prefers-color-scheme:dark){{:root{{--bg:#0d1820;--card:#13232d;--ink:#e5edf2;--muted:#93a5b2;--line:#263d4b;--accent:#ff7b34;color-scheme:dark}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 "IBM Plex Sans","Helvetica Neue",system-ui,sans-serif;
padding:32px max(16px,env(safe-area-inset-right,0px)) 48px max(16px,env(safe-area-inset-left,0px))}}
main{{max-width:900px;margin:0 auto}} h1{{font-size:32px;margin:0 0 6px}} p{{color:var(--muted);margin:0 0 22px}}
ul{{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:10px}}
a{{display:block;padding:12px 14px;background:var(--card);border:1px solid var(--line);border-radius:12px;color:inherit;text-decoration:none}}
a:hover,a:focus-visible{{border-color:var(--accent);outline:none}} b{{color:var(--accent);font-family:"JetBrains Mono",Menlo,monospace}}
</style></head><body><main><h1>LeetCode walkthroughs</h1>
<p>Interactive, step-through walkthroughs: play, pause, scrub, and try a harder example. {len(rows)} problems so far.</p>
<ul>{''.join(rows)}</ul></main></body></html>
"""
    with open(os.path.join(out_dir, 'index.html'), 'w') as f:
        f.write(page)


def build(num, out_dir, link):
    styles = dict(anim_lib.STYLES)            # a script may add its own colours: they must not reach the next page
    try:
        scenarios, code = capture(num)
        html = page_html(num, scenarios, code)
    finally:
        anim_lib.STYLES.clear()
        anim_lib.STYLES.update(styles)
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f'{num:04d}.html')
    with open(path, 'w') as f:
        f.write(html)
    steps = '+'.join(str(len(s['scene'].specs)) for s in scenarios)
    linked = ' (notebook linked)' if link and link_notebook(num) else ''
    print(f'#{num}: {len(scenarios)} example(s), {steps} steps, {len(html) // 1024} KB -> {os.path.relpath(path, ROOT)}{linked}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('nums', nargs='*', type=int)
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--link', action='store_true', help='link the page from the notebook')
    ap.add_argument('--out', default=os.path.join(ROOT, 'walkthroughs'))
    a = ap.parse_args()
    nums = a.nums
    if a.all:
        nums = sorted(int(f[:4]) for f in os.listdir(os.path.join(HERE, 'animations'))
                      if re.fullmatch(r'\d{4}\.py', f))
    if len(nums) > 1:
        with multiprocessing.Pool(min(4, len(nums))) as pool:       # four at once: a full rebuild is ~1/3 the time
            pool.starmap(build, [(n, a.out, a.link) for n in nums], chunksize=2)
    else:
        for n in nums:
            build(n, a.out, a.link)
    if nums:
        write_index(a.out)


if __name__ == '__main__':
    # Some scripts loop over sets, whose order changes from run to run. Fix it, so
    # rebuilding a page that hasn't changed gives the same file.
    if os.environ.get('PYTHONHASHSEED') != '0':
        os.execve(sys.executable, [sys.executable] + sys.argv, {**os.environ, 'PYTHONHASHSEED': '0'})
    main()
