#!/usr/bin/env python3
"""#165 Compare Version Numbers: part by part from the left, missing parts are 0.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from itertools import zip_longest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

CASE = ('1.2', '1.10')                                # LeetCode example 1: -1
SAMPLES = [(CASE, -1), (('1.01', '1.001'), 0), (('1.0', '1.0.0.0'), 0)]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by (kind, part) or a kind, replace the second caption line and hold the frame.
# 1) Stopping at the end of the shorter version calls these two the same.
HARD_LONGER = ('4.02.1', '4.2.1.0.3')
NOTES_LONGER = {
    ('same', 1): "One was written 02 and the other 2. As whole numbers they're the same.",
    ('same', 2): "This is where version1 ends. Stop here, and you'd say the two versions are the same.",
    ('same', 3): "version1 has no fourth part, so it counts as 0.",
    ('differ', 4): "version1 has no fifth part either. And this time there's a real number on the other side.",
    'done': "Stop at the end of the shorter version, and you'd return 0 instead.",
}
# 2) Packing the parts into one number, 1000 per part, lets a big part spill over.
HARD_BIG = ('2.9.1200', '2.10.150')
NOTES_BIG = {
    ('differ', 1): "This settles it. The 1200 and the 150 behind it can't change the answer any more.",
    'done': "Pack the parts into one number with 1000 per part, and the 1200 spills over: 2010200 beats 2010150, and you'd return 1.",
}


def plain_solution(version1, version2):
    """The notebook's solution, to cross-check the traced run."""
    v1 = list(map(int, version1.split('.')))
    v2 = list(map(int, version2.split('.')))
    for a, b in zip_longest(v1, v2, fillvalue=0):
        if a < b:
            return -1
        if a > b:
            return 1
    return 0


def stop_at_shorter(version1, version2):
    """First attempt 1: compare only the parts that both versions have."""
    for a, b in zip(map(int, version1.split('.')), map(int, version2.split('.'))):
        if a != b:
            return -1 if a < b else 1
    return 0


def one_big_number(version1, version2):
    """First attempt 2: pack the parts into one number, 1000 per part."""
    x = y = 0
    for a, b in zip_longest(map(int, version1.split('.')), map(int, version2.split('.')), fillvalue=0):
        x, y = x * 1000 + a, y * 1000 + b
    return (x > y) - (x < y)


def trace(version1, version2):
    events = []

    def rec(kind, v1=None, v2=None, i=None, a=None, b=None):
        events.append(dict(kind=kind, v1=v1, v2=v2, i=i, a=a, b=b))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def compareVersion(self, version1: str, version2: str) -> int:
            rec('start')
            v1 = list(map(int, version1.split('.')))
            rec('split1', v1)
            v2 = list(map(int, version2.split('.')))
            rec('split2', v1, v2)
            i, a, b = -1, None, None                           # display only
            try:                                               # so the last step is tied to the return line
                for a, b in zip_longest(v1, v2, fillvalue=0):
                    i += 1                                     # display only
                    if a != b:                                 # display only
                        rec('differ', v1, v2, i, a, b)
                    if a < b: return -1
                    if a > b: return 1
                    rec('same', v1, v2, i, a, b)
                return 0
            finally:
                rec('done', v1, v2, i, a, b)

    got = Solution().compareVersion(version1, version2)
    events[-1]['answer'] = got
    assert got == plain_solution(version1, version2)
    return events


NTH = ['first', 'second', 'third', 'fourth', 'fifth', 'sixth']


def words(e, notes):
    k, i, a, b = e['kind'], e['i'], e['a'], e['b']
    note = (notes or {}).get('done' if k == 'done' else (k, i))
    own = notes is None
    if k == 'start':
        return ("Which version is newer? The dots only separate the parts. They aren't decimal points.",
                "So we compare part by part, starting from the left.", STEP)
    if k == 'split1':
        return ("Cut version1 at the dots, and turn every piece into a whole number.", '', STEP)
    if k == 'split2':
        short = len(e['v1']) != len(e['v2'])
        return ("Do the same with version2.", "The shorter version is filled up with zeros." if short else '', STEP)
    if k == 'same':
        return (f"The {NTH[i]} parts are {a} and {b}. They're equal, so move on.", note or '', KEY if note else STEP)
    if k == 'differ':
        return (f"The {NTH[i]} parts are {a} and {b}, and {min(a, b)} is less than {max(a, b)}.",
                note or ("As decimals, 1.2 would beat 1.10. But these are whole numbers, and 10 is more than 2." if own else ''), KEY)
    ans = e['answer']
    what = {-1: 'version1 is older', 1: 'version1 is newer', 0: 'The versions are the same'}[ans]
    return (f"{what[0].upper() + what[1:] if ans == 0 else what}, so return {ans}.",
            note or "The first difference decides. Every character was read only once or twice: O(n + m) time.", END)


def build(case, subtitle, notes=None):
    s1, s2 = (v.split('.') for v in case)
    n = max(len(s1), len(s2))
    cols = [f'part {i + 1}' for i in range(n)]
    sc = Scene('#165 Compare Version Numbers: part by part from the left', subtitle, side_width=250)
    legend = [(ACTIVE, 'being read'), (style('good')[1], 'equal'), (style('bad')[1], 'different'), (style('muted')[1], 'missing, counts as 0')]
    for e in trace(*case):
        k, i = e['kind'], e['i']
        text = [s1 + [None] * (n - len(s1)), s2 + [None] * (n - len(s2))]
        ts = {(r, c): 'muted' for r in (0, 1) for c in range(n) if text[r][c] is None}
        if k in ('split1', 'split2'):
            r = 0 if k == 'split1' else 1
            ts.update({(r, c): 'active' for c in range(n) if text[r][c] is not None})
        views = [TextView([], title='as written, cut at the dots'),
                 TableView(text, row_labels=['version1', 'version2'], col_labels=cols, styles=ts)]
        if e['v1'] is not None:
            both = e['v2'] is not None
            nums = [e['v1'] + [0 if both else None] * (n - len(e['v1'])),
                    e['v2'] + [0] * (n - len(e['v2'])) if both else [None] * n]
            st = {(0, c): 'muted' for c in range(len(e['v1']), n)}
            st.update({(1, c): 'muted' for c in range(len(e['v2']) if both else 0, n)})
            if i is not None:
                last = i if k != 'done' or e['answer'] else n
                for c in range(last):
                    st[(0, c)] = st[(1, c)] = 'good'
                if last < n:
                    st[(0, i)] = st[(1, i)] = 'good' if k == 'same' else 'bad'
            views += [TextView([], title='as whole numbers: v1 and v2'),
                      TableView(nums, row_labels=['      v1', '      v2'], styles=st)]
        rows = []
        if e['a'] is not None:
            rows = [('part', i + 1, None), ('a', e['a'], 'active'), ('b', e['b'], 'active')]
            rows.append(('so', 'equal' if e['a'] == e['b'] else 'a < b' if e['a'] < e['b'] else 'a > b', 'good' if e['a'] == e['b'] else 'bad'))
        if k == 'done':
            rows.append(('return', e['answer'], 'gold'))
        if not rows:
            rows = [('version1', case[0], None), ('version2', case[1], None)]
        cap, sub, hold = words(e, notes)
        sc.frame(views, cap, sub, hold, side=MapView(rows, 'This comparison' if e['a'] is not None else 'The input', headers=('name', 'value')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                 # both shortcuts pass all three samples
        assert plain_solution(*case) == stop_at_shorter(*case) == one_big_number(*case) == want
    assert plain_solution(*HARD_LONGER) == -1 and stop_at_shorter(*HARD_LONGER) == 0
    assert plain_solution(*HARD_BIG) == -1 and one_big_number(*HARD_BIG) == 1
    return [
        (build(HARD_LONGER, 'Hard example: "4.02.1" against "4.2.1.0.3". The only difference comes after version1 has ended. Answer -1.', NOTES_LONGER),
         "The difference is in a part that only one version has. Stop when the shorter version ends and all three samples pass, "
         "but here you'd return 0. The answer is -1."),
        (build(HARD_BIG, 'Hard example: "2.9.1200" against "2.10.150". The last part is a big build number. Answer -1.', NOTES_BIG),
         "The last part is over 1000. Pack all parts into one number with 1000 per part and all three samples pass, but here the "
         "1200 spills into the part before it, and you'd return 1. The answer is -1."),
    ]


def main():
    args = cli()
    sc = build(CASE, 'version1 = "1.2", version2 = "1.10"')
    finish(sc, 165, "Watch the second parts: as decimals 1.2 would win, but as whole numbers 2 is less than 10.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
