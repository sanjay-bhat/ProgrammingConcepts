#!/usr/bin/env python3
"""#352 Data Stream as Disjoint Intervals: a new number only meets its two neighbours.

The trace comes from running the notebook's Python class with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from bisect import bisect_right
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

ASK = 'ask'                                                      # a call of getIntervals
MAIN = [1, ASK, 3, ASK, 7, ASK, 2, ASK, 6, ASK]                  # LeetCode's only example
MAIN_ANSWER = [[1, 3], [6, 7]]

# Hard examples (interactive page only). Both first attempts pass LeetCode's example.
# Notes are keyed by (number of the call, kind of step), and they hold the frame.
# 1) No check for a number that's already inside a range.
HARD_TWICE = [5, 2, 4, 3, 3, 5, 2, 7, ASK]
NOTES_TWICE = {
    (3, 'both'): "Four numbers, one range. From now on, 2, 3, 4 and 5 may come again without changing anything.",
    (4, 'inside'): "3 touches neither 1 nor 6, so without this check it would become a new range in the middle of an old one.",
    (5, 'inside'): "5 is the end of the range. The end belongs to it, so the check has to be \"at most 5\", not \"less than 5\".",
    (6, 'find'): "2 is the start of the range. We look for a start after 2, so this range is still the left neighbour.",
    (7, 'new'): "6 is missing between 5 and 7. So they don't touch, and there are two ranges.",
    (8, 'ask'): "Without the check for old numbers, you'd get two more ranges here: 2 to 3, and just 5. They're both inside the first one.",
}
# 2) A map from the end of a range to its start, where a start of 0 looks like "no range".
HARD_ZERO = [0, 1, 4, 2, 0, 3, ASK]
NOTES_ZERO = {
    (0, 'new'): "0 is a normal number. It has no left neighbour, because nothing is smaller.",
    (1, 'left'): "The range on the left starts at 0. If you write \"if start\", then 0 counts as no, and you lose it.",
    (3, 'find'): "The left neighbour is the range from 0 to 1, and the right one starts at 4.",
    (4, 'inside'): "0 is there already, as the start of the first range.",
    (6, 'ask'): "One range from 0 to 4. With the slip, the 0 stands alone, and the second range starts at 1.",
}


def by_sorting(todo):
    """The slow, certain answer: sort all numbers, and walk through them."""
    out = []
    for x in sorted({v for v in todo if v != ASK}):
        if out and out[-1][1] == x - 1:
            out[-1][1] = x
        else:
            out.append([x, x])
    return out


def without_check(todo):
    """First attempt 1: the four cases without \"already inside\"."""
    starts, ends = [], []
    for v in todo:
        if v == ASK:
            continue
        i = bisect_right(starts, v)
        left, right = i > 0 and ends[i - 1] == v - 1, i < len(starts) and starts[i] == v + 1
        if left and right:
            ends[i - 1] = ends[i]
            del starts[i], ends[i]
        elif left:
            ends[i - 1] = v
        elif right:
            starts[i] = v
        else:
            starts.insert(i, v)
            ends.insert(i, v)
    return [[a, b] for a, b in zip(starts, ends)]


def zero_is_nothing(todo):
    """First attempt 2: one map from start to end, one from end to start, and \"if start\" to see if there is one."""
    end_of, start_of, seen = {}, {}, set()
    for v in todo:
        if v == ASK or v in seen:
            continue
        seen.add(v)
        start, end = start_of.get(v - 1), end_of.get(v + 1)
        a = start if start else v                                # the slip: 0 is a start, too
        b = end if end else v
        start_of.pop(v - 1, None)
        end_of.pop(v + 1, None)
        end_of[a], start_of[b] = b, a
    return [[a, b] for a, b in sorted(end_of.items())]


def trace(todo):
    events = []
    st = dict(call=0)

    def rec(kind, **kw):
        o = st['o']
        events.append(dict(kind=kind, call=st['call'], ranges=list(zip(o.starts, o.ends)), **kw))

    # ---- the notebook's class, with rec() calls added ----
    class SummaryRanges:

        def __init__(self):
            self.starts = []
            self.ends = []

        def addNum(self, value: int) -> None:
            i = bisect_right(self.starts, value)
            rec('find', value=value, i=i)
            if i > 0 and value <= self.ends[i - 1]:
                rec('inside', value=value, i=i)
                return

            touches_left = i > 0 and self.ends[i - 1] == value - 1
            touches_right = i < len(self.starts) and self.starts[i] == value + 1

            if touches_left and touches_right:
                old = (self.starts[i - 1], self.ends[i - 1], self.starts[i], self.ends[i])      # display only
                self.ends[i - 1] = self.ends[i]
                del self.starts[i]
                del self.ends[i]
                rec('both', value=value, i=i - 1, old=old)
            elif touches_left:
                self.ends[i - 1] = value
                rec('left', value=value, i=i - 1)
            elif touches_right:
                self.starts[i] = value
                rec('right', value=value, i=i)
            else:
                self.starts.insert(i, value)
                self.ends.insert(i, value)
                rec('new', value=value, i=i)

        def getIntervals(self) -> list[list[int]]:
            try:                                                 # so the step is tied to the return line
                return [[start, end] for start, end in zip(self.starts, self.ends)]
            finally:
                rec('ask')

    o = st['o'] = SummaryRanges()
    for k, v in enumerate(todo):
        st['call'] = k
        if v == ASK:
            assert o.getIntervals() == by_sorting(todo[:k])
        else:
            o.addNum(v)
    return events


def span(r):
    return f"{r[0]} to {r[1]}" if r[0] < r[1] else f"just {r[0]}"


def words(e, note, last, seen):
    kind, v, rs = e['kind'], e.get('value'), e['ranges']
    first = kind not in seen
    seen.add(kind)
    if kind == 'find':
        i = e['i']
        if not rs:
            return (f"{v} comes in. There are no ranges yet, so it has no neighbours.", note or
                    "We'll keep the finished summary all the time, and not the single numbers.", KEY)
        left = f"on the left, {span(rs[i - 1])}" if i else "nothing on the left"
        right = f"on the right, {span(rs[i])}" if i < len(rs) else "nothing on the right"
        return (f"{v} comes in. Its neighbours: {left}, and {right}.", note or
                ("A binary search finds the first range that starts after the new number. That's the right neighbour." if len(rs) == 1 and first else ""),
                KEY if note or len(rs) > 2 else STEP + .4)
    if kind == 'inside':
        return (f"{v} is already inside {span(rs[e['i'] - 1])}. So nothing changes.", note, KEY)
    if kind == 'new':
        return (f"{v} {'touches neither of them' if 0 < e['i'] < len(rs) - 1 else 'does not touch it'}. So it's a new range, with only {v} in it.".replace('does not', "doesn't") if len(rs) > 1 else f"So {v} is a new range, with only itself in it.",
                note, KEY if note else STEP)
    if kind == 'both':
        a, b, c, d = e['old']
        return (f"{v} touches both. {span((a, b)).capitalize()} and {span((c, d))} become one: {a} to {d}.",
                note or "It was the missing piece. The left range takes the end of the right one, and the right one goes.", KEY)
    if kind in ('left', 'right'):
        r = rs[e['i']]
        return (f"{v} touches only the range on its {kind}. That range gets longer: {r[0]} to {r[1]}.", note, KEY if note else STEP + .6)
    said = [span(r) for r in rs]
    return (f"getIntervals: the summary is ready, so we only copy it. {', '.join(said).capitalize()}.",
            note or ("Each new number changed only the ranges next to it." if last else ""), END if last else STEP)


def build(todo, subtitle, notes=None):
    sc = Scene('#352 Data Stream as Disjoint Intervals', subtitle, side_width=230)
    legend = [(ACTIVE, 'the new number'), (style('window')[1], 'neighbour'), (style('good')[1], 'changed range')]
    top = max(v for v in todo if v != ASK) + 1
    events, seen = trace(todo), set()
    for n, e in enumerate(events):
        kind, rs, v = e['kind'], e['ranges'], e.get('value')
        colour = {}
        if kind == 'find':
            colour = {k: 'window' for k in (e['i'] - 1, e['i']) if 0 <= k < len(rs)}
        elif kind == 'inside':
            colour = {e['i'] - 1: 'good'}
        elif kind != 'ask':
            colour = {e['i']: 'good'}
        looks, cuts = {}, []
        for k, (a, b) in enumerate(rs):
            for x in range(a, b + 1):
                looks[x] = colour.get(k, 'gold')
        if v is not None and kind == 'find':
            looks[v] = 'active'
        line = ArrayView([x if x in looks else '' for x in range(top + 1)], {x: looks.get(x, 'muted') for x in range(top + 1)},
                         pointers={'new': v} if v is not None else {})
        rows = [(str(k), f'[{a}, {b}]', colour.get(k, 'gold')) for k, (a, b) in enumerate(rs)]
        calls = [('ask' if x == ASK else str(x), 'active' if k == e['call'] else 'muted' if k < e['call'] else 'plain') for k, x in enumerate(todo)]
        cap, sub, hold = words(e, (notes or {}).get((e['call'], kind), ''), n == len(events) - 1, seen)
        sc.frame([line, ChipsView(calls, 'The calls')], cap, sub, hold, legend=legend, counters={'ranges': len(rs)},
                 side=MapView(rows, 'The summary', headers=('range', 'from, to'), empty='(empty)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for k in range(1, len(MAIN) + 1):                            # both first attempts pass LeetCode's example, at every question
        assert by_sorting(MAIN[:k]) == without_check(MAIN[:k]) == zero_is_nothing(MAIN[:k])
    assert by_sorting(MAIN) == MAIN_ANSWER
    assert by_sorting(HARD_TWICE) == [[2, 5], [7, 7]] and without_check(HARD_TWICE) == [[2, 5], [2, 3], [5, 5], [7, 7]]
    assert by_sorting(HARD_ZERO) == [[0, 4]] and zero_is_nothing(HARD_ZERO) == [[0, 0], [1, 4]]
    return [
        (build(HARD_TWICE, 'Hard example: 5, 2, 4, 3, and then 3, 5 and 2 again. Answer: [2,5], [7,7].', NOTES_TWICE),
         "Leave out the check for numbers that are already inside a range. LeetCode's example has no number twice, so you pass it. Here, 3, 5 and 2 "
         "come again, and you'd end up with [2,3] and [5,5] inside the old range."),
        (build(HARD_ZERO, 'Hard example: 0, 1, 4, 2, 0, 3. The first range starts at 0. Answer: [0,4].', NOTES_ZERO),
         "Another way keeps a map from the end of each range to its start. It works, unless you ask \"is there a start?\" with a plain if. Then a start of 0 "
         "looks like no start at all. LeetCode's example has no 0. Here, you'd get [0,0] and [1,4]. The right answer is [0,4]."),
    ]


def main():
    args = cli()
    sc = build(MAIN, "LeetCode's example: 1, 3, 7, 2 and 6 come in, and we're asked after each one.")
    finish(sc, 352, "Watch what happens when 2 comes in. It touches the range on its left and the one on its right, so two ranges become one.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
