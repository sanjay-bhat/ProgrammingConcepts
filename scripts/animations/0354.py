#!/usr/bin/env python3
"""#354 Russian Doll Envelopes: sort by width, then keep the smallest end for each chain length.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from bisect import bisect_left
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

ENVELOPES = [[5, 4], [6, 4], [6, 7], [2, 3]]          # LeetCode example 1
SAMPLES = [(ENVELOPES, 3), ([[1, 1], [1, 1], [1, 1]], 1)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, position in the sorted list) or by kind, replace the second caption line and hold the frame.
# 1) Sorting equal widths with the shorter one first.
HARD_TIES = [[5, 6], [2, 3], [6, 8], [5, 4], [5, 7], [3, 5]]
NOTES_TIES = {
    'start': "Three of them are 5 wide. We put the tallest first, so their heights go down: 7, 6, 4.",
    ('replace', 3): "With the shorter one first, this 6 would come before the 7, and both would go in one chain.",
    ('replace', 4): "The list says 3, 4, 6 now, but 5 by 4 doesn't fit in 5 by 6. Each end can come from a different chain.",
    'done': "Sort the ties with the shorter one first and you'd get 5, with two envelopes of the same width in one chain.",
}
# 2) Taking every envelope that fits around the last one taken.
HARD_TALL = [[1, 1], [2, 9], [3, 3], [4, 10], [5, 4], [6, 5], [7, 6]]
NOTES_TALL = {
    ('append', 1): "The 9 fits, so it makes a chain of 2. But hardly anything will fit around something this tall.",
    ('replace', 2): "A chain of 2 can end with 3 and not 9. That's the one worth keeping.",
    'done': "Take every envelope that fits and the 9 blocks the way: you'd get 3. Keeping the smallest ends gives 5.",
}


def look_back(envelopes):
    """The answer worked out another way: compare each envelope with all the narrower ones."""
    env, best = sorted(map(tuple, envelopes)), []
    for i, (w, h) in enumerate(env):
        best.append(1 + max((best[j] for j in range(i) if env[j][0] < w and env[j][1] < h), default=0))
    return max(best)


def short_first(envelopes):
    """The first attempt that sorts the usual way, so equal widths go from short to tall."""
    tails = []
    for _, h in sorted(map(tuple, envelopes)):
        p = bisect_left(tails, h)
        tails[p:p + 1] = [h]
    return len(tails)


def take_what_fits(envelopes):
    """The first attempt that takes every envelope that fits around the last one taken."""
    count, last = 0, (0, 0)
    for w, h in sorted(map(tuple, envelopes), key=lambda e: (e[0], -e[1])):
        if w > last[0] and h > last[1]:
            count, last = count + 1, (w, h)
    return count


def trace(envelopes):
    events, chains = [], []
    at = [-1]

    def rec(kind, pos=None, old=None):
        events.append(dict(kind=kind, env=[list(x) for x in envelopes], tails=list(tails), pos=pos, old=old,
                           at=at[0], chains=[list(c) for c in chains]))

    tails = []

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxEnvelopes(self, envelopes: list[list[int]]) -> int:
            nonlocal tails
            envelopes.sort(key=lambda x: (x[0], -x[1]))
            rec('start')
            tails = []
            for _, h in envelopes:
                at[0] += 1                                      # display only
                pos = bisect_left(tails, h)
                rec('find', pos)
                chain = (chains[pos - 1] if pos else []) + [envelopes[at[0]]]    # display only: a real chain with this end
                chains[pos:pos + 1] = [chain]                   # display only
                old = tails[pos] if pos < len(tails) else None  # display only
                if pos == len(tails):
                    tails.append(h)
                    rec('append', pos)
                else:
                    tails[pos] = h
                    rec('replace', pos, old)
            try:                                                # so the step is tied to the return line
                return len(tails)
            finally:
                rec('done')

    envelopes = [list(x) for x in envelopes]
    assert Solution().maxEnvelopes(envelopes) == look_back(envelopes)
    for c in chains:                                            # every chain shown really nests
        assert all(a[0] < b[0] and a[1] < b[1] for a, b in zip(c, c[1:]))
    return events


def words(e, notes):
    k, p, at, t = e['kind'], e['pos'], e['at'], e['tails']
    note = (notes or {}).get(k if k in ('start', 'done') else (k, at))
    if k == 'start':
        return ("Sort by width, narrowest first. If two widths are equal, the taller one goes first.",
                note or "Here 6 by 7 comes before 6 by 4. From now on we only look at the heights.", KEY)
    if k == 'done':
        return (f"The list has {len(t)} {'entry' if len(t) == 1 else 'entries'}, so the longest chain has {len(t)} envelope{'' if len(t) == 1 else 's'}.",
                note or "Each envelope needed one binary search, not a look back at all the others.", END)
    w, h = e['env'][at]
    n = lambda q: f"{q} envelope" + ('' if q == 1 else 's')
    if k == 'find':
        if p == len(t):
            return (f"Next is {w} by {h}. " + ("The list is empty." if not t else f"Its height, {h}, is bigger than every end so far."),
                    note or "", KEY if note else 1.0)
        same = f"There's already a {h} in the list." if t[p] == h else f"The first end that isn't smaller than {h} is {t[p]}."
        return f"Next is {w} by {h}. {same}", note or "", KEY if note else 1.0
    if k == 'append':
        return (f"So it goes on the end. The longest chain now has {n(p + 1)}.",
                note or (f"The {h} goes around a chain that ends with {t[p - 1]}." if p else "One envelope is a chain of 1."), KEY if note else STEP)
    if e['old'] == h:
        return (f"Put {h} there. Nothing changes, and the longest chain stays the same.",
                note or "It's as wide as the envelope before it, so it was right not to make the chain longer.", KEY if notes is None or note else STEP)
    return (f"The {h} takes the place of the {e['old']}. A chain of {n(p + 1)} can now end with {h}.",
            note or "The number of entries stays the same, but more will fit around a smaller end.", KEY if note else STEP)


def build(envelopes, subtitle, notes=None):
    sc = Scene('#354 Russian Doll Envelopes: keep the smallest ends', subtitle, side_width=330)
    legend = [(ACTIVE, 'this envelope'), (style('window')[1], 'smallest end for each length'), (style('good')[1], 'just written')]
    for e in trace(envelopes):
        k, p, at, n = e['kind'], e['pos'], e['at'], len(envelopes)
        chain = e['chains'][-1] if k == 'done' else []
        st = {}
        for c, x in enumerate(e['env']):
            s = 'good' if x in chain else 'active' if c == at and k != 'done' else 'muted' if c < at or k == 'done' else 'plain'
            st |= {(0, c): 'muted' if s in ('plain', 'active') and k != 'start' else s, (1, c): s}
        ts = {q: 'window' for q in range(len(e['tails']))}
        if k in ('append', 'replace'):
            ts[p] = 'good'
        if k == 'find' and p < len(e['tails']):
            ts[p] = 'active'
        slots = e['tails'] + [''] * (n - len(e['tails']))
        main = [DPTableView([[x[0] for x in e['env']], [x[1] for x in e['env']]], row_labels=['width', 'height'], styles=st, max_cell=60),
                TextView(['tails: the smallest height that ends a chain of 1, 2, 3...'], size=14),
                ArrayView(slots, styles=ts | {q: 'muted' for q in range(len(e['tails']), n)}, cell=min(58, 500 // n - 6),
                          indices=False, subs={q: str(q + 1) for q in range(n)}, pointers={'pos': p} if p is not None else {})]
        real = [(f'{q + 1}:  ' + '  '.join(f'{a}x{b}' for a, b in c),
                 'good' if q == p and k in ('append', 'replace') or c == chain else None) for q, c in enumerate(e['chains'])]
        cap, sub, hold = words(e, notes)
        sc.frame(main, cap, sub, hold, side=StackView(real, 'A real chain with each end', note='longest on top', empty='(none yet)'), counters={'longest chain': len(e['tails'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for env, want in SAMPLES:                                  # both shortcuts pass both samples
        assert look_back(env) == short_first(env) == take_what_fits(env) == want
    assert look_back(HARD_TIES) == 4 and short_first(HARD_TIES) == 5
    assert look_back(HARD_TALL) == 5 and take_what_fits(HARD_TALL) == 3
    return [
        (build(HARD_TIES, 'Hard example: three envelopes with the same width.', NOTES_TIES),
         "Three envelopes are 5 wide, so no chain can use two of them. Sorting the ties with the shorter one first passes both "
         "samples, but here it gives 5. The answer is 4."),
        (build(HARD_TALL, 'Hard example: two tall envelopes that get in the way.', NOTES_TALL),
         "The second envelope is very tall. Taking every envelope that fits around the last one passes both samples, but here it "
         "gives 3. The answer is 5."),
    ]


def main():
    args = cli()
    sc = build(ENVELOPES, 'envelopes = [[5,4],[6,4],[6,7],[2,3]]. One fits in another only if both sides are smaller.')
    finish(sc, 354, "Watch the order after sorting: 6 by 7 comes before 6 by 4, so the two of them can never end up in the same chain.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
