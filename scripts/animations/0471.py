#!/usr/bin/env python3
"""#471 Encode String with Shortest Length: the best form of every piece, from short pieces to long ones.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. LeetCode's examples have only one letter each, so the main
example is one that needs a fold and a cut.
"""
import functools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = ('ababababc', '4[ab]c')

# Notes are keyed by (lo, hi, kind of step) and hold the frame.
NOTES_MAIN = {
    (0, 5, 'fold'): "Three units of two letters. The number and the brackets cost three characters, so it pays by one.",
    (0, 7, 'fold'): "One more unit, and it's still five characters. Only the number changes.",
    (0, 8, 'cut'): "One cut is enough. Both sides are already in the table, in their best form.",
}
# Hard examples (interactive page only).
HARD_LEFT = ('aaaaabaaaab', 'a2[aaaab]')
NOTES_LEFT = {
    (0, 4, 'fold'): "From the left, this looks like the best thing to do. But it uses up five letters that another fold needs.",
    (1, 10, 'fold'): "This unit starts at the second letter. If we'd folded the five a's before, we'd have missed it.",
    (0, 10, 'cut'): "Folding from the left gives 5[a]baaaab. That's 10 characters, so one more.",
}
HARD_NEST = ('aaaaabaaaaab', '2[5[a]b]')
NOTES_NEST = {
    (0, 5, 'cut'): "Remember this one. It's the unit of the whole string.",
    (0, 11, 'fold'): "The brackets get the best form of the unit, not its letters. With the letters, it would be 2[aaaaab], and that's 9 characters.",
}


@functools.lru_cache(None)
def shortest_length(s):
    """Written separately: the first item is a letter, or a fold of any length."""
    if not s:
        return 0
    found = 1 + shortest_length(s[1:])
    for unit in range(1, len(s) // 2 + 1):
        k = 2
        while s[:unit] * k == s[:unit * k]:
            found = min(found, len(f'{k}[]') + shortest_length(s[:unit]) + shortest_length(s[unit * k:]))
            k += 1
    return found


def from_the_left(s):
    """First attempt 1: at each place, take the repetition that saves the most, and go on after it."""
    out, i = '', 0
    while i < len(s):
        saved, text, step = 0, s[i], 1
        for unit in range(1, (len(s) - i) // 2 + 1):
            k = 1
            while s[i + k * unit:i + (k + 1) * unit] == s[i:i + unit]:
                k += 1
            folded = f'{k}[{from_the_left(s[i:i + unit])}]'
            if k > 1 and k * unit - len(folded) > saved:
                saved, text, step = k * unit - len(folded), folded, k * unit
        out, i = out + text, i + step
    return out


def plain_brackets(s):
    """First attempt 2: the same table, but the brackets always get the plain letters."""
    n = len(s)
    best = {}
    for size in range(1, n + 1):
        for lo in range(n - size + 1):
            hi = lo + size - 1
            piece = s[lo:hi + 1]
            ways = [piece] + [f'{size // u}[{piece[:u]}]' for u in range(1, size // 2 + 1) if piece == piece[:u] * (size // u) and size % u == 0]
            ways += [best[lo, mid] + best[mid + 1, hi] for mid in range(lo, hi)]
            best[lo, hi] = min(ways, key=len)
    return best[0, n - 1]


def trace(s):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def encode(self, s: str) -> str:
            n = len(s)
            best = [[''] * n for _ in range(n)]
            snap = lambda: [r[:] for r in best]                                      # display only
            rec('start', best=snap(), lo=0, hi=n - 1)
            for size in range(1, n + 1):
                for lo in range(n - size + 1):
                    hi = lo + size - 1
                    piece = s[lo:hi + 1]
                    shortest = piece
                    how = None                                                       # display only
                    for unit in range(1, size // 2 + 1):
                        if size % unit == 0 and piece[unit:] == piece[:size - unit]:
                            folded = f'{size // unit}[{best[lo][lo + unit - 1]}]'
                            if size > 4:                                             # display only
                                rec('fold', best=snap(), lo=lo, hi=hi, unit=unit, text=folded, was=shortest)
                            if len(folded) < len(shortest):
                                shortest = folded
                                how = 'fold'
                    for mid in range(lo, hi):
                        if len(best[lo][mid]) + len(best[mid + 1][hi]) < len(shortest):
                            shortest = best[lo][mid] + best[mid + 1][hi]
                            how = 'cut'
                            rec('cut', best=snap(), lo=lo, hi=hi, mid=mid, text=shortest, left=best[lo][mid], right=best[mid + 1][hi])
                    best[lo][hi] = shortest
                    if size > 4 and how is None:                                     # display only
                        rec('same', best=snap(), lo=lo, hi=hi, text=shortest)
                if size == 4:                                                        # display only
                    rec('short', best=snap(), lo=0, hi=3)
            rec('done', best=snap(), lo=0, hi=n - 1)
            return best[0][n - 1]

    answer = Solution().encode(s)
    assert len(answer) == shortest_length(s)
    return events, answer


def words(e, s, notes, seen):
    k, lo, hi = e['kind'], e['lo'], e['hi']
    piece, note, first = s[lo:hi + 1], notes.get((lo, hi, k), ''), k not in seen
    if k != 'fold' or len(e['text']) < len(e['was']):
        seen.add(k)
    if k == 'start':
        return "We look for the shortest form of every piece of this string, from short pieces to long ones.", \
            "In the table, the row says where a piece starts, and the column where it ends.", KEY
    if k == 'short':
        return "Pieces with up to four letters stay as they are.", "Even the smallest fold, like 2[a], already has four characters.", KEY
    if k == 'done':
        a = e['best'][0][-1]
        return f"The whole string needs {len(a)} characters instead of {len(s)}: {a}.", notes.get('done', "The answer is in the top right corner, because that's the piece from the first letter to the last."), END
    if k == 'same':
        size, many = hi - lo + 1, len(e['group'])
        cap = f"{piece}: no fold and no cut makes it shorter, so it stays." if many == 1 else \
            f"The next {many} pieces with {size} letters stay as they are. No fold and no cut makes them shorter."
        return cap, f"A unit has to fit into {size} letters evenly, and here, none does." if first else '', STEP
    if k == 'fold':
        n = len(piece) // e['unit']
        cap = f"{piece} is {piece[:e['unit']]}, {'twice' if n == 2 else f'{n} times'}. So we can write {e['text']}."
        if len(e['text']) < len(e['was']):
            return cap, note or f"{len(e['text'])} characters instead of {len(e['was'])}.", KEY if note or first else STEP
        return cap, f"That has {len(e['text'])} characters, and {e['was']} has {len(e['was'])}. So it doesn't help.", STEP
    return f"{piece}: we cut it into {s[lo:e['mid'] + 1]} and {s[e['mid'] + 1:hi + 1]}. That gives {e['text']}.", \
        note or f"{len(e['left'])} plus {len(e['right'])} is {len(e['text'])} characters.", KEY if note or first else STEP


def merged(events):
    """Neighbouring pieces of one size that stay as they are become one step. Of several cuts, only the best is shown."""
    out = []
    for e in events:
        if e['kind'] == 'cut' and out[-1]['kind'] == 'cut' and (out[-1]['lo'], out[-1]['hi']) == (e['lo'], e['hi']):
            out.pop()
        if e['kind'] == 'same':
            old = out[-1] if out and out[-1]['kind'] == 'same' and out[-1]['hi'] - out[-1]['lo'] == e['hi'] - e['lo'] else None
            e['group'] = (out.pop()['group'] if old else []) + [(e['lo'], e['hi'])]
        out.append(e)
    return out


def build(case, subtitle, notes):
    s, want = case
    n = len(s)
    sc = Scene('#471 Encode String: the shortest form of every piece', subtitle, side_width=270, height=720)
    legend = [(ACTIVE, 'this piece'), (style('good')[1], 'got shorter'), (style('window')[1], 'left part or unit'), (style('gold')[1], 'right part')]
    seen = set()
    events, answer = trace(s)
    assert answer == want
    for e in merged(events):
        k, lo, hi, best = e['kind'], e['lo'], e['hi'], e['best']
        cap, sub, hold = words(e, s, notes, seen)
        looks = {(r, c): 'muted' if c < r else 'good' if best[r][c] and len(best[r][c]) < c - r + 1 else 'plain' for r in range(n) for c in range(n)}
        row, cuts, rows, rings = {i: 'plain' if lo <= i <= hi else 'muted' for i in range(n)}, (), [], []
        best = [r[:] for r in best]
        if k in ('fold', 'cut'):
            best[lo][hi] = min(e['text'], e.get('was', e['text']), key=len)
            looks[lo, hi] = 'good'
        if k in ('fold', 'cut', 'same'):
            rings = [((lo, hi), ACTIVE)]
            rows = [('letters', hi - lo + 1)]
        if k == 'fold':
            u = e['unit']
            for i in range(lo, hi + 1):
                row[i] = 'window' if (i - lo) // u % 2 == 0 else 'plain'
            cuts = [i for i in range(lo + u, hi + 1, u)]
            looks[lo, lo + u - 1] = 'window'
            rows += [('unit', best[lo][lo + u - 1], 'window'), ('folded', e['text'], 'good' if len(e['text']) < len(e['was']) else None), ('length', len(e['text']))]
        elif k == 'cut':
            m = e['mid']
            for i in range(lo, hi + 1):
                row[i] = 'window' if i <= m else 'gold'
            cuts = [m + 1]
            looks[lo, m], looks[m + 1, hi] = 'window', 'gold'
            rows += [('left', e['left'], 'window'), ('right', e['right'], 'gold'), ('together', e['text'], 'good'), ('length', len(e['text']))]
        elif k == 'same':
            rings = [(at, ACTIVE) for at in e['group']]
            if len(rings) > 1:
                row = {i: 'plain' for i in range(n)}
            rows += [('pieces', len(rings)), ('shorter', 'none')]
        elif k == 'done':
            rings, rows = [((0, n - 1), ACTIVE)], [('answer', e['text'] if 'text' in e else best[0][-1], 'good'), ('length', len(best[0][-1]))]
            row = {i: 'good' for i in range(n)}
        sc.frame([ArrayView(list(s), row, indices=False, cell=40 if n > 9 else 46, cuts=cuts),
                  DPTableView([[len(best[r][c]) if best[r][c] else '' for c in range(n)] for r in range(n)], list(s), list(s), looks, rings=rings,
                              title='Shortest length of each piece', max_cell=44, font=15)],
                 cap, sub, hold, side=MapView(rows, 'This piece', headers=('', ''), empty='(none yet)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in (('aaa', 'aaa'), ('aaaaa', '5[a]'), ('a' * 10, '10[a]')):               # both first attempts pass LeetCode's examples
        assert from_the_left(s) == plain_brackets(s) == want
    assert from_the_left(HARD_LEFT[0]) == '5[a]baaaab'
    assert plain_brackets(HARD_NEST[0]) == '2[aaaaab]'
    return [
        (build(HARD_LEFT, 'Hard example: the best fold starts at the second letter.', NOTES_LEFT),
         "Going from left to right, you'd fold the five a's at once and end up with 10 characters. But if the first a stays alone, "
         "the rest is one unit, twice, and that makes 9."),
        (build(HARD_NEST, 'Hard example: the unit can be folded, too.', NOTES_NEST),
         "If you put the plain letters into the brackets, you get 2[aaaaab], with 9 characters. The unit has a shorter form itself, "
         "so brackets inside of brackets save one more."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 's = "ababababc". Work out the shortest form of each piece, short pieces first.', NOTES_MAIN)
    finish(sc, 471, "Watch the last piece, the whole string: it isn't a repetition itself, but it can be cut into two parts that are already done.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
