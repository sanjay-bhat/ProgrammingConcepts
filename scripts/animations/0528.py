#!/usr/bin/env python3
"""#528 Random Pick with Weight: tickets for every index, and only the last ticket of each is stored.

The trace comes from running the notebook's Python class with a recorder added; the algorithm
lines are unchanged. The random rolls are seeded, so every run gives the same animation. The
looks of the binary search are the ones that Python's bisect_left really takes.
"""
import bisect
import os
import random
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# LeetCode's second example. With this seed, the five picks are the ones in the statement.
MAIN = ([1, 3], 5, 3)                                          # weights, number of picks, seed
ANSWERS = [1, 1, 1, 1, 0]
# Notes are keyed by (pick number, step) and hold the frame.
NOTES_MAIN = {
    (0, 'found'): "The 1 is smaller than 2, so ticket 2 isn't index 0's any more. The 4 is the first total that's large enough.",
    (4, 'found'): "Ticket 1 is the only one that index 0 has. It comes up once in four picks on average.",
}

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples,
# because every result is allowed there. The difference shows if you count who gets how many tickets.
# 1) Rolling from 0 to total - 1, but still looking for "at least as large".
HARD_ZERO = ([2, 1, 4, 1, 3, 1], 3, 28)
NOTES_ZERO = {
    (0, 'found'): "Index 0 owns the tickets 1 and 2. If you also had a ticket 0, it would go to index 0 as well: three, and not two.",
    (1, 'roll'): "It's the last ticket, and the only one that index 5 has. Rolling from 0 to 11, you'd never draw it.",
    (1, 'found'): "So with that mistake, index 5 would never be picked, however often you try.",
}
# 2) Looking for the first total that's larger, although the tickets start at 1.
HARD_LARGER = ([3, 1, 4, 2, 3], 3, 61)
NOTES_LARGER = {
    (0, 'found'): "8 is the last ticket of index 2. If you looked for a total that's larger than 8, you'd give it to index 3.",
    (1, 'found'): "It's the same at the edge between 0 and 1: ticket 3 is still index 0's.",
    (2, 'found'): "Ticket 9 is the first one of index 3. In the middle of a group, both ways agree. Only the edges are different.",
}


def running(w):
    out = []
    for x in w:
        out.append(x + (out[-1] if out else 0))
    return out


def owner(w, ticket):
    """The plain answer: write all tickets down."""
    return [i for i, x in enumerate(w) for _ in range(x)][ticket - 1]


def shares(w, pick, first):
    """How many of all possible rolls go to each index."""
    counts = [0] * len(w)
    for ticket in range(first, first + sum(w)):
        counts[pick(w, ticket)] += 1
    return counts


def at_least(w, ticket):
    return bisect.bisect_left(running(w), ticket)


def larger(w, ticket):
    """First attempt 2: the binary search with <= where < belongs."""
    prefix, lo, hi = running(w), 0, len(w) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if prefix[mid] <= ticket:
            lo = mid + 1
        else:
            hi = mid
    return lo


class Looks(list):
    """A list that reports every look that bisect_left takes at it."""
    report = None

    def __getitem__(self, i):
        value = list.__getitem__(self, i)
        if i >= 0 and self.report:
            self.report(i, value)
        return value


def trace(w, picks, seed):
    events = []
    st = {'pick': -1, 'prefix': [], 'target': None, 'lo': 0, 'hi': len(w)}

    def rec(kind, **kw):
        events.append(dict(kind=kind, **{**st, 'prefix': list(st['prefix'])}, **kw))

    def look(mid, value):
        # bisect_left keeps [lo, hi) as the possible answers and always looks in the middle
        assert mid == (st['lo'] + st['hi']) // 2
        if value < st['target']:
            st['lo'] = mid + 1
        else:
            st['hi'] = mid
        rec('look', mid=mid, value=value)

    # ---- the notebook's class, with rec() calls added ----
    class Solution:
        def __init__(self, w: list[int]):
            self.prefix: list[int] = []
            total = 0
            for i, weight in enumerate(w):
                total += weight
                self.prefix.append(total)
                st['prefix'] = self.prefix
                rec('add', i=i, weight=weight, total=total)

        def pickIndex(self) -> int:
            st['target'], st['lo'], st['hi'] = None, 0, len(w)
            target = random.randint(1, self.prefix[-1])
            st['target'] = target
            rec('roll')
            try:                                               # so the last step is tied to the return line
                return bisect.bisect_left(self.prefix, target)
            finally:
                rec('found', i=st['lo'])

    random.seed(seed)
    obj, out = Solution(w), []
    obj.prefix = Looks(obj.prefix)
    obj.prefix.report = look
    for st['pick'] in range(picks):
        out.append(obj.pickIndex())
        assert out[-1] == st['lo'] == owner(w, st['target'])
    return events, out


def words(e, w, notes, seen):
    k, t = e['kind'], e['target']
    first = k not in seen
    seen.add(k)
    if k == 'add':
        i, x, total = e['i'], e['weight'], e['total']
        lo = total - x + 1
        cap = f"Index {i} has weight {x}. " + (f"It gets ticket {lo}." if x == 1 else f"It gets the tickets {lo} to {total}.")
        return cap, f"Write down the last one, {total}. It's the running total." if first else f"The running total is {total}.", 2.4 if first else 1.5
    if k == 'roll':
        cap = f"pickIndex(): draw a ticket from 1 to {e['prefix'][-1]}. It's {t}."
        sub, hold = "Who owns it? Find the first total that's at least as large." if first else '', 2.4 if first else 1.3
    elif k == 'look':
        m, v = e['mid'], e['value']
        if v < t:
            cap = f"Look at index {m}: its last ticket is {v}, smaller than {t}. So the owner is further right."
        elif v == t:
            cap = f"Look at index {m}: its last ticket is {t} itself. So it's this one, or one further left."
        else:
            cap = f"Look at index {m}: its last ticket is {v}, larger than {t}. So it's this one, or one further left."
        sub, hold = "The totals only go up. That's why one look rules out a whole side." if first else '', 2.4 if first else 1.6
    else:
        cap, sub, hold = f"Ticket {t} belongs to index {e['i']}. Return {e['i']}.", '', 1.5
    note = notes.get((e['pick'], k), '')
    return cap, note or sub, KEY if note else hold


def build(w, picks, seed, subtitle, notes):
    sc = Scene('#528 Random Pick with Weight: whose ticket is it?', subtitle)
    legend = [(ACTIVE, 'this step'), (style('muted')[1], 'ruled out'), (style('good')[1], 'the owner')]
    events, out = trace(w, picks, seed)
    n, total, seen = len(w), sum(w), set()
    own = [i for i, x in enumerate(w) for _ in range(x)]
    for q, e in enumerate(events):
        k, t = e['kind'], e['target']
        known = len(e['prefix'])
        st = {(r, i): f'region{i}' for r in (0, 1) for i in range(known)}
        rings, tick, trings = [], {(0, j): f'region{own[j]}' for j in range(total) if own[j] < known}, []
        if k == 'add':
            rings = [((1, e['i']), ACTIVE)]
        else:
            trings = [((0, t - 1), ACTIVE)]
        if k in ('look', 'found'):
            st.update({(1, i): 'muted' for i in range(n) if i < e['lo'] or i > e['hi']})
        if k == 'look':
            rings = [((1, e['mid']), ACTIVE)]
        if k == 'found':
            st.update({(1, i): 'muted' for i in range(n) if i != e['i']})
            st[(1, e['i'])] = 'good'
        finished = max(0, e['pick']) + (1 if k == 'found' else 0)
        rows = [(f'index {i}', f'{out[:finished].count(i)} x, share {w[i]}/{total}', 'good' if k == 'found' and i == e['i'] else None) for i in range(known)]
        cap, sub, hold = words(e, w, notes, seen)
        if q + 1 == len(events):
            hold = END
            sub = sub or "The more tickets an index has, the more often it comes up."
        sc.frame([TableView([w, e['prefix'] + [None] * (n - known)], row_labels=['w', 'prefix'], col_labels=list(range(n)), styles=st, rings=rings),
                  TableView([[j + 1 if own[j] < known else None for j in range(total)]], row_labels=['tickets'], styles=tick, rings=trings)],
                 cap, sub, hold, side=MapView(rows, 'Picked so far', ('', 'times picked')),
                 counters={'ticket': t if t else '-'}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    # LeetCode's examples can't tell the attempts apart: [1] always gives 0, and for [1,3] both results are allowed.
    assert shares([1], at_least, 0) == shares([1], larger, 1) == [1]
    w = HARD_ZERO[0]
    assert shares(w, at_least, 1) == w and shares(w, at_least, 0) == [3, 1, 4, 1, 3, 0]
    v = HARD_LARGER[0]
    assert shares(v, at_least, 1) == v and shares(v, larger, 1) == [2, 1, 4, 2, 4]
    assert (trace(*HARD_ZERO)[1], trace(*HARD_LARGER)[1]) == ([0, 5, 1], [2, 0, 3])
    assert (larger(v, 8), larger(v, 3), larger(v, 9)) == (3, 1, 3)
    return [
        (build(*HARD_ZERO, 'Hard example: the last index has only one ticket.', NOTES_ZERO),
         "Most random functions start at 0. If you roll from 0 to 11 and still look for 'at least as large', the shares are 3, 1, 4, 1, 3 and 0 "
         "tickets. The right ones are 2, 1, 4, 1, 3 and 1. LeetCode's examples allow any result, so nothing shows there."),
        (build(*HARD_LARGER, 'Hard example: two of the three tickets are right at an edge.', NOTES_LARGER),
         "If you look for the first total that's larger, and not at least as large, each last ticket goes to the wrong index. For the tickets 8, 3 "
         "and 9 you'd return 3, 1 and 3. The right answer is 2, 0 and 3."),
    ]


def main():
    args = cli()
    assert trace(*MAIN)[1] == ANSWERS
    sc = build(*MAIN, 'w = [1,3] and five picks. The rolls are fixed, so it always looks the same.', NOTES_MAIN)
    finish(sc, 528, "Watch the last pick: ticket 1 is the only one of the four that belongs to index 0.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
