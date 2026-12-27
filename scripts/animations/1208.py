#!/usr/bin/env python3
"""#1208 Get Equal Substrings Within Budget: a window whose price stays within the budget.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('abcd', 'bcdf', 3)                                       # LeetCode example 1
SAMPLES = [(MAIN, 3), (('abcd', 'cdef', 3), 1), (('abcd', 'acde', 0), 1)]
# Notes are keyed by (kind of step, position of the end), or by 'start' / 'done', and hold the frame. 'drop' takes the start as well.
NOTES_MAIN = {
    ('fits', 2): "The budget is used up exactly. That's allowed.",
    ('drop', 3, 0): "We don't start again from scratch. We only give up positions on the left, one at a time.",
}
# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# 1) Starting from scratch when it gets too expensive.
HARD_RESET = ('silver', 'winter', 4)
NOTES_RESET = {
    ('over', 2): "It's tempting to throw everything away here, and to go on with an empty window.",
    ('drop', 2, 0): "One position was enough. The next two are still ours, and that will pay off.",
    'done': "Start from scratch whenever it gets too expensive, and you'd return 3.",
}
# 2) Taking the cheapest positions anywhere.
HARD_CHEAP = ('whisper', 'weather', 4)
NOTES_CHEAP = {
    'start': "Five of the prices are 3 or less, and together they cost 4. But they aren't next to each other.",
    ('drop', 2, 2): "This position costs 8 by itself. It can never be in a window, so nothing can reach across it.",
    'done': "Take the cheapest positions, wherever they are, and you'd return 5.",
}


def prices(s, t):
    return [abs(ord(a) - ord(b)) for a, b in zip(s, t)]


def by_adding(s, t, budget):
    """The slow, certain answer: add up every stretch."""
    p = prices(s, t)
    return max([j - i for i in range(len(p)) for j in range(i + 1, len(p) + 1) if sum(p[i:j]) <= budget], default=0)


def reset(s, t, budget):
    """First attempt 1: begin again after the position where it got too expensive."""
    cost = length = longest = 0
    for p in prices(s, t):
        cost, length = cost + p, length + 1
        if cost > budget:
            cost = length = 0
        longest = max(longest, length)
    return longest


def cheapest(s, t, budget):
    """First attempt 2: take the cheapest positions, wherever they are."""
    n = 0
    for p in sorted(prices(s, t)):
        if p > budget:
            break
        budget, n = budget - p, n + 1
    return n


def trace(s, t, maxCost):
    events = []
    st = dict(start=0, end=None, cost=0, longest=0, best=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def equalSubstring(self, s: str, t: str, maxCost: int) -> int:
            start = cost = longest = 0
            rec('start')
            for end in range(len(s)):
                cost += abs(ord(s[end]) - ord(t[end]))
                st.update(end=end, cost=cost)                    # display only
                rec('over' if cost > maxCost else 'enter')

                while cost > maxCost:
                    cost -= abs(ord(s[start]) - ord(t[start]))
                    start += 1
                    st.update(start=start, cost=cost)            # display only
                    rec('drop', out=start - 1)
                old = longest                                    # display only
                longest = max(longest, end - start + 1)
                if longest > old:                                # display only
                    st.update(longest=longest, best=(start, end))
                rec('fits', length=end - start + 1, better=longest > old)
            try:                                                 # so the step is tied to the return line
                return longest
            finally:
                rec('done')

    assert Solution().equalSubstring(s, t, maxCost) == by_adding(s, t, maxCost)
    return events


def words(e, s, t, budget, note, seen):
    kind, p = e['kind'], prices(s, t)
    first_time = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return (f"Each position has a price: how far apart are the two letters? We want the longest stretch for {budget} or less.",
                note or "From now on, only the prices matter.", KEY)
    if kind == 'done':
        n = e['longest']
        return f"All positions are done. The longest stretch within the budget has {n} letter{'s' if n != 1 else ''}.", note or "Each position came in once, and left at most once.", END
    i = e['end']
    if kind in ('enter', 'over'):
        same = f"{s[i]} stays {t[i]}, and that's free" if p[i] == 0 else f"{s[i]} to {t[i]} costs {p[i]}"
        if kind == 'enter':
            return f"Position {i} comes in: {same}. The window costs {e['cost']}.", note, KEY if note else 1.3
        return f"Position {i} comes in: {same}. The window costs {e['cost']}, and that's over the budget of {budget}.", note, KEY if note or first_time else 1.8
    if kind == 'drop':
        o, c = e['out'], e['cost']
        tail = "That's still too much." if c > budget else 'Now it fits.' if e['start'] <= i else 'The window is empty.'
        return f"Position {o} leaves, and we get {p[o]} back. The window costs {c}. {tail}", note, KEY if note else 1.8
    n = e['length']
    if n == 0:
        return "An empty window has a length of 0, so there's nothing to compare.", note, KEY if note else 1.3
    return f"The window has {n} letter{'s' if n > 1 else ''}{', the longest so far' if e['better'] else f', and the longest so far has ' + str(e['longest'])}.", note, KEY if note else 1.3


def build(case, subtitle, notes=None):
    s, t, budget = case
    n = len(s)
    sc = Scene('#1208 Get Equal Substrings Within Budget: only the prices matter', subtitle, height=520)
    legend = [(ACTIVE, 'comes in'), (style('window')[1], 'the window'), (style('bad')[1], 'leaves'), (style('good')[1], 'the longest stretch')]
    seen = set()
    for e in trace(s, t, budget):
        kind, start, end = e['kind'], e['start'], e['end']
        key = kind if kind in ('start', 'done') else (kind, end, e['out']) if kind == 'drop' else (kind, end)
        note = (notes or {}).get(key, '')
        looks = {}
        for c in range(n):
            look = 'plain'
            if kind == 'done':
                look = 'good' if e['best'] and e['best'][0] <= c <= e['best'][1] else 'muted'
            elif end is not None:
                look = 'bad' if kind == 'drop' and c == e['out'] else 'muted' if c < start else 'active' if c == end and kind in ('enter', 'over') else 'window' if c <= end else 'plain'
            for r in range(3):
                looks[(r, c)] = look
        table = DPTableView([list(s), list(t), prices(s, t)], row_labels=['s', 't', 'price'], col_labels=[str(j) for j in range(n)], styles=looks, max_cell=66, font=22)
        cap, sub, hold = words(e, s, t, budget, note, seen)
        sc.frame(table, cap, sub, hold, counters={'cost': f"{e['cost']} of {budget}", 'longest': e['longest']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_adding(*case) == reset(*case) == cheapest(*case) == want
    assert by_adding(*HARD_RESET) == 5 and reset(*HARD_RESET) == 3
    assert by_adding(*HARD_CHEAP) == 2 and cheapest(*HARD_CHEAP) == 5
    return [
        (build(HARD_RESET, 'Hard example: s = "silver", t = "winter", maxCost = 4. The longest stretch begins inside an old one. Answer: 5.', NOTES_RESET),
         "Start from scratch when the window gets too expensive. That passes all of LeetCode's examples. Here, the end of the old window is the beginning of "
         "the longest one. You'd return 3. The right answer is 5."),
        (build(HARD_CHEAP, 'Hard example: s = "whisper", t = "weather", maxCost = 4. Cheap letters with expensive ones in between. Answer: 2.', NOTES_CHEAP),
         "Take the cheapest letters first, until the budget is used up. That passes all of LeetCode's examples, too. But the letters have to be next to each other. "
         "You'd return 5. The right answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: s = "abcd", t = "bcdf", maxCost = 3', NOTES_MAIN)
    finish(sc, 1208, "Watch the last letter come in. It's too expensive, so letters leave on the left, one at a time, until the rest fits again.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
