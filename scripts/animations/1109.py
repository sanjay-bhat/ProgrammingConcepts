#!/usr/bin/env python3
"""#1109 Corporate Flight Bookings: note where each booking begins and ends, then add up from left to right.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([[1, 2, 10], [2, 3, 20], [2, 5, 25]], 5)                 # LeetCode example 1
SAMPLES = [(*MAIN, [10, 55, 45, 25, 25]), ([[1, 2, 10], [2, 2, 15]], 2, [10, 25])]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by the flight that's added up, or by 'start' / 'marked' / 'done', and hold the frame.
# 1) Keeping the running bookings in a queue, as if the one that began first also ended first.
HARD_NESTED = ([[1, 6, 10], [2, 3, 20], [3, 4, 5]], 6)
NOTES_NESTED = {
    'start': "The first booking lasts all the way to flight 6. The other two begin later, but they end earlier.",
    4: "Booking 2 is over, although booking 1 is still running. The minus 20 doesn't care which one came first.",
    'done': "Keep the bookings in a queue, and only ever remove the oldest, and you'd be stuck at 35 from flight 3 on.",
}
# 2) Trusting that the list is sorted by the first flight, or storing one ending per flight.
HARD_ORDER = ([[4, 5, 10], [1, 2, 20], [2, 5, 5]], 6)
NOTES_ORDER = {
    'start': "The list isn't sorted: the first booking begins at flight 4. And two of them end at the same flight.",
    'marked': "Behind flight 5, two endings share one box: minus 10 and minus 5 make minus 15.",
    1: "Booking 2 begins here, although it's the second one in the list. The boxes are always in the order of the flights.",
    6: "Both endings count. If the second one had replaced the first, there'd still be 10 seats here.",
    'done': "Go through a list that you take for sorted, and you'd wait for flight 4 and lose the bookings before it.",
}


def by_writing(bookings, n):
    """The slow, certain answer: add the seats to each flight of each booking."""
    ans = [0] * n
    for a, b, s in bookings:
        for f in range(a, b + 1):
            ans[f - 1] += s
    return ans


def oldest_first(bookings, n):
    """First attempt 1: a queue of running bookings, and only the oldest one can leave."""
    waiting, running, now, ans = sorted(bookings, key=lambda b: b[0]), deque(), 0, []
    for f in range(1, n + 1):
        while running and running[0][1] < f:
            now -= running.popleft()[2]
        while waiting and waiting[0][0] == f:
            running.append(waiting.pop(0))
            now += running[-1][2]
        ans.append(now)
    return ans


def trust_the_order(bookings, n):
    """First attempt 2a: one pointer into the list, as if it were sorted by the first flight."""
    ends, k, now, ans = [0] * (n + 2), 0, 0, []
    for f in range(1, n + 1):
        while k < len(bookings) and bookings[k][0] == f:
            now += bookings[k][2]
            ends[bookings[k][1] + 1] += bookings[k][2]
            k += 1
        now -= ends[f]
        ans.append(now)
    return ans


def one_ending(bookings, n):
    """First attempt 2b: a new ending replaces the one that's there already."""
    diff, now, ans = [0] * (n + 1), 0, []
    ends = {}
    for a, b, s in bookings:
        diff[a - 1] += s
        ends[b] = s
    for f in range(n):
        now += diff[f] - ends.get(f, 0)
        ans.append(now)
    return ans


def trace(bookings, n):
    events = []

    def rec(kind, diff, b=None, at=None, ans=(), running=0):
        events.append(dict(kind=kind, diff=list(diff), b=b, at=at, ans=list(ans), running=running))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def corpFlightBookings(self, bookings: list[list[int]], n: int) -> list[int]:
            diff = [0] * (n + 1)
            rec('start', diff)
            b = 0
            for first, last, seats in bookings:
                diff[first - 1] += seats
                rec('begin', diff, b, first - 1)
                diff[last] -= seats
                rec('end', diff, b, last)
                b += 1

            ans = []
            running = 0
            rec('marked', diff)
            for i in range(n):
                running += diff[i]
                ans.append(running)
                rec('sum', diff, None, i, ans, running)
            try:                                                 # so the step is tied to the return line
                return ans
            finally:
                rec('done', diff, None, None, ans, running)

    assert Solution().corpFlightBookings(bookings, n) == by_writing(bookings, n)
    return events


def words(e, bookings, n, notes, seen):
    k, at = e['kind'], e['at']
    note = (notes or {}).get(at + 1 if k == 'sum' else k, '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return (f"{len(bookings)} bookings, and each one reserves seats on several flights in a row. How many seats does each flight need?",
                note or "Don't fill in every flight. Only note where the number of seats changes.", KEY if note else 2.8)
    if k == 'marked':
        return ("All changes are written down. Now go from left to right, and keep adding them up.",
                note or "What will the second flight get?", KEY)
    if k == 'done':
        return (f"That's all {n} flights: {', '.join(map(str, e['ans']))}.", note or "Each booking cost two notes, no matter how many flights it covers.", END)
    if k == 'begin':
        s = bookings[e['b']][2]
        return (f"Booking {e['b'] + 1} begins at flight {at + 1}: plus {s}.",
                "From here on, each flight needs these seats." if first else '', 2.2 if first else STEP)
    if k == 'end':
        a, b, s = bookings[e['b']]
        if at == n:
            return (f"It lasts until flight {b}, the last one. Write minus {s} into the extra box.",
                    note or "No flight comes after that, so nobody will ever read it." if 'extra' not in seen and not seen.add('extra') else '', KEY if note else 2.4)
        return (f"It lasts until flight {b}. Write minus {s} one box later, at flight {at + 1}.",
                f"Flight {b} is still part of the booking, so it has to keep its seats." if first else '', KEY if first else STEP)
    d, now = e['diff'][at], e['running']
    if at == 0:
        head = f"Flight 1: it starts with {now} seats."
    elif d:
        head = f"Flight {at + 1}: {now - d} {'plus' if d > 0 else 'minus'} {abs(d)} is {now}."
    else:
        head = f"Flight {at + 1}: nothing changes, so it's still {now}."
    parts = [str(s) for a, b, s in bookings if a <= at + 1 <= b]
    if not note and len(parts) > 1 and 'check' not in seen:
        seen.add('check')
        return head, f"That's right: {' plus '.join(parts)}, from the bookings that cover this flight.", KEY
    return head, note, KEY if note else 1.6


def build(bookings, n, subtitle, notes=None):
    sc = Scene('#1109 Corporate Flight Bookings', subtitle)
    legend = [(ACTIVE, 'looked at now'), (style('good')[1], 'seats start here, or finished'), (style('gold')[1], 'seats stop before this flight')]
    seen, k = set(), len(bookings)
    labels = [f'{q + 1}.' for q in range(k)] + ['change', 'seats']
    cols = [str(f) for f in range(1, n + 1)] + ['extra']
    for e in trace(bookings, n):
        kind, at = e['kind'], e['at']
        rows, st, rings = [], {}, []
        for q, (a, b, s) in enumerate(bookings):
            rows.append([s if a <= f <= b else None for f in range(1, n + 2)])
            for f in range(n + 1):
                on = a <= f + 1 <= b
                st[(q, f)] = (f'region{(1, 2, 4, 5)[q]}' if on else 'plain') if e['b'] in (None, q) else 'muted'
                if kind == 'sum' and f != at:
                    st[(q, f)] = 'muted'
        rows.append([(f'+{v}' if v > 0 else v) if v or kind in ('marked', 'sum', 'done') else 0 for v in e['diff']])
        rows.append([e['ans'][f] if f < len(e['ans']) else None for f in range(n + 1)])
        for f, v in enumerate(e['diff']):
            st[(k, f)] = 'good' if v > 0 else 'gold' if v < 0 else 'plain'
        for f in range(n + 1):
            st[(k + 1, f)] = 'good' if f < len(e['ans']) else 'plain' if f < n else 'muted'
        if kind in ('begin', 'end'):
            st[(k, at)] = 'active'
        if kind == 'sum':
            st[(k, at)] = st[(k + 1, at)] = 'active'
        cap, sub, hold = words(e, bookings, n, notes, seen)
        sc.frame([DPTableView(rows, row_labels=labels, col_labels=cols, styles=st, rings=rings, max_cell=66, font=19, gap=6,
                              title='Bookings 1 to %d, one column for each flight' % k)],
                 cap, sub, hold, counters={'running': e['running']} if kind in ('marked', 'sum', 'done') else None, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for b, n, want in SAMPLES:                                  # all first attempts pass LeetCode's examples
        assert by_writing(b, n) == oldest_first(b, n) == trust_the_order(b, n) == one_ending(b, n) == want
    b, n = HARD_NESTED
    assert by_writing(b, n) == [10, 30, 35, 15, 10, 10] and oldest_first(b, n) == [10, 30, 35, 35, 35, 35]
    b, n = HARD_ORDER
    assert by_writing(b, n) == [20, 25, 5, 15, 15, 0]
    assert trust_the_order(b, n) == [0, 0, 0, 10, 10, 0] and one_ending(b, n) == [20, 25, 5, 15, 15, 10]
    return [
        (build(*HARD_NESTED, 'Hard example: bookings = [[1,6,10],[2,3,20],[3,4,5]], n = 6. The first one ends last. Answer: [10,30,35,15,10,10].', NOTES_NESTED),
         "Go from flight to flight with a queue of the bookings that are running, and remove the oldest one when it's over. That passes both of LeetCode's "
         "examples. Here, the oldest booking ends last and blocks the others, and you'd get [10,30,35,35,35,35]."),
        (build(*HARD_ORDER, 'Hard example: bookings = [[4,5,10],[1,2,20],[2,5,5]], n = 6. The list isn\'t sorted. Answer: [20,25,5,15,15,0].', NOTES_ORDER),
         "In both of LeetCode's examples, the bookings are sorted by their first flight. Rely on that, and here you'd get [0,0,0,10,10,0]. And two bookings "
         "end at flight 5. If you store only one ending for each flight, 10 seats too many are left on flight 6."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'LeetCode example 1: bookings = [[1,2,10],[2,3,20],[2,5,25]], n = 5')
    finish(sc, 1109, "Watch where the minus goes: one box after the last flight of the booking, because that flight still needs its seats.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
