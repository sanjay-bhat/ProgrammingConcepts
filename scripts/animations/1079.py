#!/usr/bin/env python3
"""#1079 Letter Tile Possibilities: choose a letter, not a tile.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 'AAB'                                                    # LeetCode example 1
SAMPLES = [(MAIN, 8), ('AAABBC', 188), ('V', 1)]

# Hard example (interactive page only): it breaks a first attempt that passes LeetCode's examples.
# Notes are keyed by (kind, row) or by kind alone, and hold the frame.
# "Skip a tile if the one before it has the same letter and isn't used", without sorting the tiles.
HARD = 'ABBA'
NOTES = {
    'start': "The two A are at the two ends. A trick that compares each tile with its neighbour never sees that they're the same.",
    ('place', 'A'): "One choice for both A. A version that goes tile by tile would start with the first A here, and later with the last one again.",
    ('back', 'A'): "All rows that begin with an A are counted. The second A won't get a turn of its own.",
    'done': "Compare only neighbours, and you'd return 34, because many rows are counted twice.",
}


def by_set(tiles):
    """The slow, certain answer: build all rows from the tiles and keep the different ones."""
    return len({row for k in range(1, len(tiles) + 1) for row in itertools.permutations(tiles, k)})


def skip_neighbours(tiles):
    """First attempt: skip a tile if the one before it is the same and isn't used. The tiles aren't sorted."""
    used = [False] * len(tiles)

    def go():
        total = 0
        for i in range(len(tiles)):
            if used[i] or i > 0 and tiles[i] == tiles[i - 1] and not used[i - 1]:
                continue
            used[i] = True
            total += 1 + go()
            used[i] = False
        return total
    return go()


def trace(tiles):
    events = []
    st = {'row': '', 'totals': [], 'found': []}

    def rec(kind, freq, **kw):
        events.append(dict(kind=kind, row=st['row'], totals=list(st['totals']), found=list(st['found']), freq=list(freq), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numTilePossibilities(self, tiles: str) -> int:
            freq = [0] * 26
            for ch in tiles:
                freq[ord(ch) - ord('A')] += 1
            rec('start', freq)

            def backtrack() -> int:
                total = 0
                st['totals'].append(('', 0) if not st['row'] else (st['row'], 0))
                for i in range(26):
                    if freq[i] == 0:
                        continue
                    total += 1
                    freq[i] -= 1
                    st['totals'][-1] = (st['row'], total)
                    st['row'] += chr(65 + i)
                    st['found'].append(st['row'])
                    rec('place', freq, letter=chr(65 + i))
                    got = backtrack()
                    total += got
                    freq[i] += 1
                    st['totals'][-1] = (st['row'][:-1], total)
                    rec('back', freq, letter=chr(65 + i), got=got, total=total)
                    st['row'] = st['row'][:-1]
                st['totals'].pop()
                return total

            ans = backtrack()
            rec('done', freq, ans=ans)
            return ans

    assert Solution().numTilePossibilities(tiles) == by_set(tiles)
    return events


def words(e, tiles, notes, seen):
    kind, row = e['kind'], e['row']
    note = (notes or {}).get(kind) or (notes or {}).get((kind, row), '')
    first = kind not in seen
    seen.add(kind)
    left = sum(e['freq'])
    if kind == 'start':
        return (f"How many different rows can you lay with these {len(tiles)} tiles?",
                note or "Put equal tiles on one pile. From now on, only the piles matter.", KEY if note else 2.8)
    if kind == 'place':
        k = len(e['found'])
        why = "A short row counts as well, no matter how it goes on." if first else "No tiles are left, so the next call finds nothing." if not left and 'empty' not in seen else ''
        if not left:
            seen.add('empty')
        head = f"Take one {e['letter']}. That makes {row}, and it's row number {k}."
        return head, note or why, KEY if note else 2.6 if first else 2.2 if why else 1.1
    if kind == 'back':
        before = row[:-1]
        why = ''
        if first:
            why = "If it stayed away, the rows that come later would be missing a tile."
        elif not before and e['got']:
            others = [chr(65 + i) for i, c in enumerate(e['freq']) if c and chr(65 + i) > e['letter']]
            why = f"Everything that begins with {e['letter']} is counted. Now the {others[0]} gets its turn." if others else ''
        g = e['got']
        head = f"Put the {e['letter']} back. " + (f"{g} row{'s' if g != 1 else ''} went on from {row}." if g else f"Nothing goes on from {row}.")
        return head, note or why, KEY if note or (why and not first) else 2.4 if why else 1.0
    return f"There are {e['ans']} different rows.", note or "At the start there were two choices, not three. That's why nothing came up twice.", END


def layout(tiles):
    """Place every possible row in the picture: the letters decide the branch, the length decides the depth."""
    rows = {''} | {''.join(r) for k in range(1, len(tiles) + 1) for r in itertools.permutations(tiles, k)}
    leaves = sorted(r for r in rows if len(r) == len(tiles))
    x = {}
    for r in sorted(rows, key=len, reverse=True):
        kids = [q for q in rows if len(q) == len(r) + 1 and q.startswith(r)]
        x[r] = leaves.index(r) if not kids else (min(x[q] for q in kids) + max(x[q] for q in kids)) / 2
    return {r or '-': (0.03 + 0.94 * x[r] / max(1, len(leaves) - 1), len(r) / len(tiles)) for r in rows}


def build(tiles, subtitle, notes=None):
    sc = Scene('#1079 Letter Tile Possibilities: a letter, not a tile', subtitle, side_width=250)
    legend = [(ACTIVE, 'the row right now'), (style('window')[1], 'on the way to it'), (style('good')[1], 'counted')]
    spots, seen = layout(tiles), set()
    letters = sorted(set(tiles))
    for e in trace(tiles):
        kind, row = e['kind'], e['row']
        shown = ['-'] + e['found']
        nodes = {r: spots[r] for r in shown}
        edges = [(r[:-1] or '-', r) for r in e['found']]
        path = [row[:k] or '-' for k in range(len(row) + 1)]
        nst = {r: 'good' for r in e['found']}
        nst['-'] = 'plain'
        if kind in ('place', 'back'):
            nst.update({r: 'window' for r in path})
            nst[row] = 'active'
        est = {(a, b): 'window' for a, b in zip(path, path[1:])}
        counts = [e['freq'][ord(ch) - 65] for ch in letters]
        cst = {(0, i): 'gold' if c else 'muted' for i, c in enumerate(counts)}
        if kind in ('place', 'back'):
            cst[(0, letters.index(e['letter']))] = 'active'
        calls = [f"{r or 'start'}: {t}" for r, t in e['totals']]
        cap, sub, hold = words(e, tiles, notes, seen)
        sc.frame([GraphView(nodes, edges, styles=nst, edge_styles=est, height=62 * (len(tiles) + 1)),
                  DPTableView([counts], row_labels=['left'], col_labels=letters, styles=cst, max_cell=42, gap=8, font=17)],
                 cap, sub, hold, side=StackView(calls, 'Calls', note='how many rows each one has found', empty='(none)'),
                 counters={'rows': len(e['found'])}, legend=legend if kind != 'start' else None)
    return sc


def hard():
    """A harder input for the interactive page (scripts/motion_build.py)."""
    for tiles, want in SAMPLES:                                 # the first attempt passes LeetCode's examples
        assert by_set(tiles) == skip_neighbours(tiles) == want
    assert by_set(HARD) == 18 and skip_neighbours(HARD) == 34
    return [
        (build(HARD, f'Hard example: tiles = "{HARD}". The equal letters aren\'t next to each other. Answer: 18.', NOTES),
         "A well-known trick skips a tile if the one before it has the same letter and isn't used. It passes all of LeetCode's examples, because their letters are "
         "sorted. In ABBA, the two A are far apart, so the trick never sees them as equal. It returns 34. The answer is 18. Counting the letters first doesn't care about the order."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'tiles = "{MAIN}"')
    assert trace(MAIN)[-1]['ans'] == 8
    finish(sc, 1079, "Watch the start: with three tiles, only two branches grow from it, because the two A are a single choice.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
