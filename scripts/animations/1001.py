#!/usr/bin/env python3
"""#1001 Grid Illumination: count the lamps on each line, and take 1 away when a lamp goes off.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The grid is only drawn: the solution never looks at it.
"""
import os
import sys
from collections import defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (5, [[0, 0], [0, 4]], [[0, 4], [0, 1], [1, 4]])          # LeetCode example 3
SAMPLES = [((5, [[0, 0], [4, 4]], [[1, 1], [1, 0]]), [1, 0]), ((5, [[0, 0], [4, 4]], [[1, 1], [1, 1]]), [1, 1]), (MAIN, [1, 1, 0])]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (kind, row, column) or 'start' / 'done', and hold the frame.
# 1) Counting a lamp twice because it's in the list twice.
HARD_TWICE = (5, [[1, 1], [1, 1], [4, 3]], [[0, 0], [1, 4]])
NOTES_TWICE = {
    'start': "The lamp at (1, 1) is in the list twice. It's still only one lamp.",
    ('skip', 1, 1): "Add 1 again, and row 1 would have 2 lamps. But you can only turn off one.",
    ('off', 1, 1): "Row 1 is back to 0. With the lamp counted twice, there'd still be 1 left.",
    'done': "Count the lamp twice, and row 1 keeps a lamp that doesn't exist. Then the second answer is 1, and that's wrong.",
}
# 2) Taking 1 away again, because the lamp was never taken out of the set.
HARD_AGAIN = (5, [[0, 0], [0, 4]], [[1, 1], [1, 0], [0, 2]])
NOTES_AGAIN = {
    'start': "The first two queries are both next to the lamp at (0, 0).",
    ('off', 0, 0): "The lamp also has to come out of the set. Otherwise the next query turns it off again.",
    ('none', 1, 0): "(0, 0) is in this square again, but it's off already. So row 0 keeps its count of 1.",
    'done': "Turn off the same lamp twice, and row 0 is down to 0 although (0, 4) is still on. Then the last answer is 0, and that's wrong.",
}


def by_looking(n, lamps, queries):
    """The slow, certain answer: look at every lamp for every query."""
    on, out = {tuple(x) for x in lamps}, []
    for r, c in queries:
        out.append(int(any(r == a or c == b or r - c == a - b or r + c == a + b for a, b in on)))
        on = {(a, b) for a, b in on if max(abs(a - r), abs(b - c)) > 1}
    return out


def with_slip(n, lamps, queries, twice=False, again=False):
    """First attempts: 1) duplicates are counted again, 2) a lamp stays in the set after it's turned off."""
    on, count, out = set(), defaultdict(int), []
    lines = lambda r, c: (('row', r), ('col', c), ('diag', r - c), ('anti', r + c))
    for r, c in lamps:
        if twice or (r, c) not in on:
            on.add((r, c))
            for x in lines(r, c):
                count[x] += 1
    for r, c in queries:
        out.append(int(any(count[x] > 0 for x in lines(r, c))))
        for p in [(r + a, c + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]:
            if p in on:
                if not again:
                    on.remove(p)
                for x in lines(*p):
                    count[x] -= 1
    return out


def trace(n, lamps, queries):
    events = []
    st = {'on': set(), 'counts': (), 'ans': []}

    def rec(kind, r=None, c=None, q=None):
        events.append(dict(kind=kind, r=r, c=c, q=q, on=set(st['on']), counts=[dict(d) for d in st['counts']], ans=list(st['ans'])))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def gridIllumination(self, n: int, lamps: list[list[int]], queries: list[list[int]]) -> list[int]:
            lamp_set = set()
            row = defaultdict(int)
            col = defaultdict(int)
            diag = defaultdict(int)
            anti = defaultdict(int)
            st.update(on=lamp_set, counts=(row, col, diag, anti))
            rec('start')

            for r, c in lamps:
                if (r, c) in lamp_set:
                    rec('skip', r, c)
                    continue
                lamp_set.add((r, c))
                row[r] += 1
                col[c] += 1
                diag[r - c] += 1
                anti[r + c] += 1
                rec('on', r, c)

            ans = []
            st['ans'] = ans
            dirs = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,0),(0,1),(1,-1),(1,0),(1,1)]

            for qr, qc in queries:
                lit = row[qr] or col[qc] or diag[qr - qc] or anti[qr + qc]
                ans.append(1 if lit else 0)
                rec('ask', qr, qc, (qr, qc))
                found = False

                for dr, dc in dirs:
                    nr, nc = qr + dr, qc + dc
                    if (nr, nc) in lamp_set:
                        lamp_set.remove((nr, nc))
                        row[nr] -= 1
                        col[nc] -= 1
                        diag[nr - nc] -= 1
                        anti[nr + nc] -= 1
                        found = True
                        rec('off', nr, nc, (qr, qc))
                if not found:
                    rec('none', qr, qc, (qr, qc))

            try:                                               # so the step is tied to the return line
                return ans
            finally:
                rec('done')

    assert Solution().gridIllumination(n, lamps, queries) == by_looking(n, lamps, queries)
    return events


NAMES = ('row {}', 'column {}', 'r - c = {}', 'r + c = {}')
lines_of = lambda r, c: (r, c, r - c, r + c)


def lamps_word(k):
    return f"{k} lamp{'' if k == 1 else 's'}"


def words(e, notes, seen):
    k, r, c = e['kind'], e['r'], e['c']
    note = (notes or {}).get(k) or (notes or {}).get((k, r, c), '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return ("The grid can be huge, so we don't store it. We only count the lamps on each line.",
                note or "Each cell is on four lines: a row, a column, and two diagonals.", KEY if note else 3.0)
    if k == 'on':
        why = "Along one diagonal, row minus column stays the same. Along the other one, it's row plus column." if first else ''
        return f"There's a lamp at ({r}, {c}). Add 1 to each of its four lines.", why, 3.2 if why else STEP
    if k == 'skip':
        return f"({r}, {c}) is in the set already, so skip it.", note, KEY
    if k == 'ask':
        got = [(name.format(v), d.get(v, 0)) for name, d, v in zip(NAMES, e['counts'], lines_of(r, c))]
        lit = next(((a, b) for a, b in got if b), None)
        if lit:
            line = lit[0].replace('r - c =', 'the diagonal with r minus c equal to').replace('r + c =', 'the diagonal with r plus c equal to')
            line = line[0].upper() + line[1:]
            return f"Is ({r}, {c}) lit? {line} has {lamps_word(lit[1])}, so yes.", note or ("One line with a lamp is enough." if first else ''), KEY if first or note else 1.8
        return f"Is ({r}, {c}) lit? Its row, its column and both diagonals have no lamp, so no.", note, KEY
    if k == 'off':
        left = e['counts'][0].get(r, 0)
        cap = f"There's a lamp at ({r}, {c}) in the square around it. Turn it off, and take 1 away from its four lines."
        why = f"Row {r} still has {lamps_word(left)}. That's why we count, and don't just store yes or no." if left and notes is None else ''
        return cap, note or why, KEY if note or why else 2.2
    if k == 'none':
        return "No lamp is on in the square around it, so there's nothing to turn off.", note, KEY if note else STEP
    return f"All queries are answered: {e['ans']}.", note or "We never looked at the whole grid. Four counts and nine cells for each query were enough.", END


def build(n, lamps, queries, subtitle, notes=None):
    sc = Scene('#1001 Grid Illumination: count the lamps on each line', subtitle, side_width=210)
    legend = [(style('gold')[1], 'lit (L = lamp)'), (ACTIVE, 'this cell'), (style('window')[1], 'the square around it')]
    seen = set()
    for e in trace(n, lamps, queries):
        k = e['kind']
        cells = [[{'style': 'gold' if by_looking(n, e['on'], [[r, c]]) == [1] else 'plain', 'label': 'L' if (r, c) in e['on'] else ''}
                  for c in range(n)] for r in range(n)]
        rings = []
        if e['q']:
            qr, qc = e['q']
            if k != 'ask':
                rings += [((r, c), style('window')[1], 3) for r in range(n) for c in range(n) if max(abs(r - qr), abs(c - qc)) <= 1]
            rings = [x for x in rings if x[0] != (qr, qc)] + [((qr, qc), ACTIVE, 4)]
        elif e['r'] is not None:
            rings = [((e['r'], e['c']), ACTIVE, 4)]
        if k == 'off':
            cells[e['r']][e['c']]['label'] = '×'
        main = [GridView(cells, rings, cell=42)]
        if k == 'done' or e['q']:
            main.append(ChipsView([(str(a), 'good' if a else 'muted') for a in e['ans']], title='Answers'))
        mine = dict(zip(range(4), lines_of(e['r'], e['c']))) if e['r'] is not None else {}
        rows = [(NAMES[i].format(v), str(cnt), 'active' if mine.get(i) == v else None)
                for i, d in enumerate(e['counts']) for v, cnt in sorted(d.items()) if cnt]
        cap, sub, hold = words(e, notes, seen)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Lamps on each line', headers=('line', 'lamps'), empty='(all 0)'),
                 counters={'lamps on': len(e['on'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for args, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_looking(*args) == with_slip(*args, twice=True) == with_slip(*args, again=True) == want
    assert by_looking(*HARD_TWICE) == with_slip(*HARD_TWICE) == [1, 0] and with_slip(*HARD_TWICE, twice=True) == [1, 1]
    assert by_looking(*HARD_AGAIN) == with_slip(*HARD_AGAIN) == [1, 0, 1] and with_slip(*HARD_AGAIN, again=True) == [1, 0, 0]
    return [
        (build(*HARD_TWICE, 'Hard example: the lamp at (1, 1) is listed twice. Queries (0, 0), (1, 4). Answer: [1, 0].', NOTES_TWICE),
         "If you add 1 for every entry in the list, a lamp that's listed twice counts as two. LeetCode's examples have no duplicates, so they pass. "
         "Here one lamp is left in row 1 after the only one there is off, and you'd answer [1, 1]. The right answer is [1, 0]."),
        (build(*HARD_AGAIN, 'Hard example: two queries next to the same lamp. Queries (1, 1), (1, 0), (0, 2). Answer: [1, 0, 1].', NOTES_AGAIN),
         "If you take 1 away from the counts, but leave the lamp in the set, the next query nearby takes 1 away again. All of LeetCode's examples pass. "
         "Here row 0 gets down to 0 although it still has a lamp, and you'd answer [1, 0, 0]. The right answer is [1, 0, 1]."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'LeetCode example 3: n = 5, lamps (0, 0) and (0, 4), queries (0, 4), (0, 1), (1, 4)')
    finish(sc, 1001, "Watch row 0 when the first lamp goes off: its count drops from 2 to 1, so the row stays lit.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
