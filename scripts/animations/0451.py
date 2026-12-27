#!/usr/bin/env python3
"""#451 Sort Characters By Frequency: make a pile for each character, sort the piles, write them out.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. There can be several right answers, so the trace checks
the rules and doesn't compare with one text.
"""
import os
import sys
from itertools import groupby
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 'tree'                                                    # LeetCode example 1
NOTES_MAIN = {
    'order': "The pile of e moves to the top, because it's the only one with 2.",
    ('write', 't'): "It could have been r as well. The two are tied, and any order is right.",
}
SAMPLES = ['tree', 'cccaaa', 'Aabb']

# Hard examples (interactive page only). Both first attempts pass LeetCode's three examples.
# Notes are keyed by the place in the text, by ('write', character), or by a kind of step.
# 1) Sorting the whole text by the count alone.
HARD_TIE = 'onion'
NOTES_TIE = {
    'order': "o and n are tied, so either one can go first. But each pile stays in one piece.",
    ('write', 'n'): "If you sort the five characters by count alone, o, n, o and n are all equal, and they stay as they are.",
    'done': "Sorting the whole text by count alone gives ononi. The two piles would be mixed.",
}
# 2) Counting only characters that are next to each other.
HARD_RUNS = 'bookkeeper'
NOTES_RUNS = {
    6: "These two e are next to each other. If you only count neighbours, you stop at 2 here.",
    8: "Here's another e, with the p in between. It goes onto the same pile, so that's 3.",
    'order': "With only the neighbours counted, there'd be an e group of 2 and one of 1, and oo would come first.",
    'done': "If you only count neighbours, you get ookkeebper. The third e isn't with the others, and that's wrong.",
}


def right(s, answer):
    """The rules: the same characters, each one in a single block, and the blocks never get longer."""
    blocks = [(ch, len(list(g))) for ch, g in groupby(answer)]
    return (sorted(s) == sorted(answer) and len(blocks) == len(set(s))
            and all(a[1] >= b[1] for a, b in zip(blocks, blocks[1:])))


def sort_text(s):
    """First attempt 1: sort all the characters, with only the count as the key."""
    return ''.join(sorted(s, key=lambda ch: -s.count(ch)))


def neighbours(s):
    """First attempt 2: count how many equal characters stand next to each other, and sort these groups."""
    return ''.join(sorted((''.join(g) for _, g in groupby(s)), key=len, reverse=True))


def trace(s):
    events = []
    st = dict(k=-1)

    def rec(kind, count, order=(), pieces=(), **kw):
        events.append(dict(kind=kind, count=dict(count), order=list(order), pieces=''.join(pieces), k=st['k'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def frequencySort(self, s: str) -> str:
            count = {}
            rec('start', count)
            for ch in s:
                st['k'] += 1                                     # display only
                count[ch] = count.get(ch, 0) + 1
                rec('count', count, ch=ch)

            order = sorted(count, key=lambda ch: count[ch], reverse=True)
            rec('order', count, order)

            pieces = []
            for ch in order:
                pieces.append(ch * count[ch])
                rec('write', count, order, pieces, ch=ch)
            try:                                                 # so the last step is tied to the return line
                return ''.join(pieces)
            finally:
                rec('done', count, order, pieces)

    assert right(s, Solution().frequencySort(s))
    return events


def words(e, s, notes, first):
    k = e['kind']
    if k == 'start':
        return (f"The text is {s}. The most frequent character has to come first, and equal ones have to stand together.",
                "So the answer is made of whole piles. Let's make a pile for each character.", KEY)
    if k == 'order':
        return ("Now forget the text, and sort the piles by size, the largest first.", notes.get(k) or "Piles of the same size can go in any order.", KEY)
    if k == 'done':
        return (f"All the piles are written out. The answer is {e['pieces']}.",
                notes.get(k) or f"We counted {len(s)} characters, but we only sorted {len(e['order'])} piles.", END)
    ch, many = e['ch'], e['count'][e['ch']]
    if k == 'count':
        note = notes.get(e['k'], '')
        if many == 1:
            return f"The next one is {ch}. It's new, so it starts a pile.", note, KEY if note else 1.5 if not first else STEP
        return f"The next one is {ch}. There's a pile for it already, and now it has {many}.", note, KEY if note else STEP
    note = notes.get(('write', ch), '')
    return (f"Write out the whole pile of {ch}: {'once' if many == 1 else 'twice' if many == 2 else f'{many} times'}.",
            note or ("The pile stays in one piece, so nothing can get in between." if first and many > 1 else ''), KEY if note or first else STEP)


def build(s, subtitle, notes=None):
    met, n, kinds = set(), len(s), len(set(s))
    sc = Scene('#451 Sort Characters By Frequency: piles', subtitle, side_width=200, height=max(500, 262 + 58 * (kinds + 2)))
    legend = [(ACTIVE, 'this one'), (style('window')[1], 'a pile'), (style('good')[1], 'written out')]
    for e in trace(s):
        k = e['kind']
        cap, sub, hold = words(e, s, notes or {}, k not in met)
        met.add(k)
        piles = e['order'] or list(e['count'])
        values = [list(s)] + [['' for _ in s] for _ in range(kinds)] + [list(e['pieces'].ljust(n))]
        looks = {(0, c): 'plain' if c > e['k'] else 'muted' for c in range(n)}
        looks |= {(kinds + 1, c): 'good' if c < len(e['pieces']) else 'muted' for c in range(n)}
        links, written = [], e['order'].index(e['ch']) if k == 'write' else kinds if k == 'done' else -1
        for r in range(kinds):
            size = e['count'][piles[r]] if r < len(piles) else 0
            for c in range(n):
                values[r + 1][c] = piles[r] if c < size else ''
                looks[r + 1, c] = ('good' if r <= written else 'window') if c < size else 'muted'
        if k == 'count':
            r, c = piles.index(e['ch']) + 1, e['count'][e['ch']] - 1
            looks[0, e['k']] = looks[r, c] = 'active'
            links = [dict(src=(0, e['k']), dst=(r, c), color=ACTIVE)]
        if k == 'write':
            size, end = e['count'][e['ch']], len(e['pieces'])
            for c in range(size):
                looks[written + 1, c] = looks[kinds + 1, end - size + c] = 'active'
        labels = ['text'] + [f'pile {ch}' for ch in piles] + [' '] * (kinds - len(piles)) + ['answer']
        rows = [(ch, str(e['count'][ch]), 'active' if ch == e.get('ch') else 'plain') for ch in piles]
        sc.frame(DPTableView(values, row_labels=labels, col_labels=[' '] * n, styles=looks, links=links, max_cell=48, gap=8), cap, sub, hold,
                 legend=legend, side=MapView(rows, 'Counts', headers=('character', 'count')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s in SAMPLES:                                            # both first attempts pass LeetCode's examples
        assert right(s, sort_text(s)) and right(s, neighbours(s))
    assert sort_text(HARD_TIE) == 'ononi' and not right(HARD_TIE, 'ononi')
    assert neighbours(HARD_RUNS) == 'ookkeebper' and not right(HARD_RUNS, 'ookkeebper')
    return [
        (build(HARD_TIE, 'Hard example: the text is onion, and o and n are tied. Answer: oonni or nnooi.', NOTES_TIE),
         "Sort all the characters of the text by how often they appear. LeetCode's examples come out right. But here, o and n both appear twice, so nothing "
         "says that equal ones belong together. You'd get ononi. The right answers are oonni and nnooi."),
        (build(HARD_RUNS, 'Hard example: the text is bookkeeper. The three e aren\'t all next to each other.', NOTES_RUNS),
         "Count how many equal characters stand next to each other, and sort these groups. In LeetCode's examples, equal characters are always neighbours, so you "
         "pass them. Here, the third e stands apart. You'd get ookkeebper, but all three e have to come first."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'The text is tree. Make a pile for each character, and sort the piles.', NOTES_MAIN)
    finish(sc, 451, "Watch the piles. As soon as every character is on one, the text itself isn't needed any more, and only the piles get sorted.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
