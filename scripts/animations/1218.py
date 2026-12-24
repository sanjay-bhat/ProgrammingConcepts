#!/usr/bin/env python3
"""#1218 Longest Arithmetic Subsequence of Given Difference: one number per value, the longest chain that ends there.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 5, 7, 8, 5, 3, 4, 2, 1], -2                           # LeetCode example 3
SAMPLES = [(([1, 2, 3, 4], 1), 4), (([1, 3, 5, 7], 1), 1), (MAIN, 4)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind, position in arr) and hold the frame.
# 1) Putting all the numbers into a set, and following the chains there.
HARD_SET = [5, 3, 4, 1, 2], 1
NOTES_SET = {
    'start': "All the numbers from 1 to 5 are there. But are they in the right order?",
    ('take', 1): "There's a 2 in the list, but it comes later. We haven't seen it yet, so it isn't in the table.",
    'done': "In a set, you'd find 1, 2, 3, 4, 5, and return 5. But a subsequence keeps the order of the list.",
}
# 2) Returning the chain that ends at the last number.
HARD_LAST = [2, 1, 2, 3, 2], 1
NOTES_LAST = {
    'start': "The same number appears three times here, and the list doesn't end with the longest chain.",
    ('set', 2): "The old chain at 2 had length 1. The new one is never shorter, so we can write over it.",
    ('set', 4): "Nothing better, but we still remember the 3 from the step before.",
    'done': "If you returned the length at the last number, you'd get 2.",
}


def longest(arr, d):
    """The slow, certain answer: try every selection of positions."""
    return max(len(t) for size in range(1, len(arr) + 1) for t in itertools.combinations(arr, size)
               if all(b - a == d for a, b in zip(t, t[1:])))


def in_a_set(arr, d):
    """First attempt: put the numbers into a set, and follow the chain from each one."""
    known, best = set(arr), 0
    for v in known:
        size = 0
        while v in known:
            size, v = size + 1, v + d
        best = max(best, size)
    return best


def at_the_end(arr, d):
    """First attempt: the right table, but then return what it says about the last number."""
    dp = {}
    for v in arr:
        dp[v] = dp.get(v - d, 0) + 1
    return dp[arr[-1]]


def trace(arr, difference):
    events, want = [], longest(arr, difference)
    st = dict(dp={}, best=1, at=-1, chain={})

    def rec(kind, **kw):
        events.append(dict(kind=kind, dp=dict(st['dp']), best=st['best'], at=st['at'], chains=dict(st['chain']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def longestSubsequence(self, arr, difference):
            dp: dict[int, int] = {}
            st['dp'] = dp                                       # display only
            rec('start')
            best = 1
            for v in arr:
                st['at'] += 1                                   # display only
                rec('take', v=v, look=v - difference, found=dp.get(v - difference, 0))
                old = dp.get(v)                                 # display only
                dp[v] = dp.get(v - difference, 0) + 1
                st['chain'][v] = st['chain'].get(v - difference, ()) + (st['at'],)  # display only
                rec('set', v=v, old=old, better=dp[v] > best)
                if dp[v] > best:
                    best = dp[v]
                    st['best'] = best                           # display only
                    events[-1]['best'] = best                   # display only
            try:                                                # so the step is tied to the return line
                return best
            finally:
                rec('done')

    assert Solution().longestSubsequence(arr, difference) == want
    return events


def words(e, arr, d, note, first):
    kind = e['kind']
    if kind == 'start':
        return (f"Find the longest chain in the list where every number is {'larger' if d > 0 else 'smaller'} than the one before it by {abs(d)}.",
                note or "You may skip numbers, but you can't change their order. The table on the right says how long the chains are so far.", KEY)
    if kind == 'take':
        return (f"Take {e['v']}. The number before it in a chain would have to be {e['look']}. Did we have a {e['look']} already?",
                note or (f"To go back one step, we take away the difference: {e['v']} - {f'({d})' if d < 0 else d} = {e['look']}." if first else ''),
                KEY if note or first else 1.4)
    if kind == 'set':
        n, v = e['dp'][e['v']], e['v']
        sub = 'That is the longest one so far.' if e['better'] else ''
        if n == 1:
            cap = f"No, so {v} starts a new chain. Its length is 1."
        else:
            cap = f"Yes, a chain of {n - 1} ends there. Put {v} behind it, and it's a chain of {n}."
        if e['old'] and n > e['old']:
            sub = f"We had {v} before, with {e['old']}. The new chain is longer. " + sub
        return cap, note or sub, KEY if note or (e['old'] and n > e['old']) or n == 2 and e['better'] else 1.5
    return f"We've seen all the numbers. The longest chain had {e['best']} numbers, so that's the answer.", note, END


def build(problem, subtitle, notes=None):
    arr, d = problem
    sc = Scene('#1218 Longest Arithmetic Subsequence: how long is the chain that ends here?', subtitle, side_width=230)
    legend = [(ACTIVE, 'this number'), (style('good')[1], 'its chain')]
    top, first = (), True
    for e in trace(arr, d):
        kind, at = e['kind'], e['at']
        note = (notes or {}).get((kind, at) if kind in ('take', 'set') else kind, '')
        styles = {i: 'muted' for i in range(at)}
        chain, title = (), ''
        if kind == 'take':
            chain, title = e['chains'].get(e['look'], ()), f"Chain that ends at {e['look']}"
            styles.update({i: 'good' for i in chain})
            styles[at] = 'active'
        elif kind == 'set':
            chain, title = e['chains'][e['v']], f"Chain that ends at {e['v']}"
            styles.update({i: 'good' for i in chain})
            if e['better']:
                top = chain
        elif kind == 'done':
            chain, title = top, 'The longest chain'
            assert len(top) == e['best']
            styles = {i: 'good' if i in top else 'muted' for i in range(len(arr))}
        look = e['look'] if kind == 'take' else e['v'] if kind == 'set' else None
        rows = [(v, n, 'good') if v == look else (v, n) for v, n in e['dp'].items()]
        main = [ArrayView(arr, styles, title='arr', indices=False, cell=52)]
        if chain:
            main.append(ChipsView([(str(arr[i]), 'good') for i in chain], title))
        elif kind == 'take':
            main.append(ChipsView([('none', 'muted')], title))
        cap, sub, hold = words(e, arr, d, note, first)
        first = first and kind != 'take'
        sc.frame(main, cap, sub, hold, legend=legend, side=MapView(rows, 'Longest chain', headers=('ends at', 'length')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert longest(*a) == in_a_set(*a) == at_the_end(*a) == want
    assert longest(*HARD_SET) == 2 and in_a_set(*HARD_SET) == 5
    assert longest(*HARD_LAST) == 3 and at_the_end(*HARD_LAST) == 2
    return [
        (build(HARD_SET, 'Hard example: arr = [5,3,4,1,2], difference = 1. The order matters. Answer: 2.', NOTES_SET),
         "Put all the numbers into a set, and count up from each one for as long as the next number is there. That passes all three of LeetCode's examples. "
         "But a set doesn't know the order. Here it finds 1, 2, 3, 4, 5, and you'd return 5. In the list, the 3 comes before the 2, so the answer is only 2."),
        (build(HARD_LAST, 'Hard example: arr = [2,1,2,3,2], difference = 1. The best chain ends early. Answer: 3.', NOTES_LAST),
         "Fill the table correctly, and return the length for the last number. That passes all three examples as well, because the longest chain always ends there. "
         "Here it ends at the 3, one step earlier. You'd return 2, and the answer is 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: arr = [1,5,7,8,5,3,4,2,1], difference = -2')
    finish(sc, 1218, "Watch the second 5: it comes after the 7, so its chain is longer than the one of the first 5, and the table gets a new number.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
