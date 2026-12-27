#!/usr/bin/env python3
"""#403 Frog Jump: for each stone, collect every jump length that can land there.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [0, 1, 3, 5, 6, 8, 12, 17]                      # LeetCode example 1
SAMPLES = [(MAIN, True), ([0, 1, 2, 3, 4, 8, 9, 11], False)]
# Notes are keyed by (stone, last jump) or by the kind of step, and hold the frame.
NOTES_MAIN = {
    (3, 2): "Stone 6 now knows a jump of 3. Another one will come.",
    (6, 1): "After a jump of 3, the frog had other choices than now, after a jump of 1. So we go through both.",
    (8, 3): "After a jump of 3, a jump of 4 is allowed, and that's just enough.",
}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# 1) Visit each stone only once.
HARD_TWICE = [0, 1, 3, 4, 6, 7]
NOTES_TWICE = {
    (3, 2): "Stone 6 has been reached for the first time, with a jump of 3. If we marked it as visited now, no other jump could come.",
    (4, 1): "Stone 6 gets a second length. It's a slower jump, and that's the one we'll need.",
    (6, 2): "The slower jump gets the frog to the last stone.",
    (6, 3): "The jump of 3 is too fast. The next one would have to be at least 2, and that's past the last stone.",
    'done': "If you visit each stone only once, stone 6 only knows the jump of 3, and you'd return false.",
}
# 2) Try every path, with no memory. It's right, but it does the same work again and again.
HARD_AGAIN = list(range(12)) + [18]
NOTES_AGAIN = {
    'start': "The stones stand close together, so there are a lot of ways. But the last stone is far away.",
    'done': "Without the sets, you'd try every path to the end: 279 calls here. We looked at 29 pairs of a stone and a jump.",
}


def every_path(stones):
    """First attempt 2, and the certain answer: every path, no memory. Returns (answer, number of calls)."""
    places, calls = set(stones), 0

    def go(place, k):
        nonlocal calls
        calls += 1
        if place == stones[-1]:
            return True
        return any(go(place + step, step) for step in (k - 1, k, k + 1) if step > 0 and place + step in places)
    return go(0, 0), calls


def each_stone_once(stones):
    """First attempt 1: a search that marks a stone as visited when the frog first gets there."""
    places, visited, queue = set(stones), {0}, [(0, 0)]
    for place, k in queue:
        for step in (k - 1, k, k + 1):
            if step > 0 and place + step in places and place + step not in visited:
                visited.add(place + step)
                queue.append((place + step, step))
    return stones[-1] in visited


def trace(stones):
    events, st = [], dict(place=None, k=None, pairs=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, jumps={p: sorted(s) for p, s in jumps.items()}, **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def canCross(self, stones: list[int]) -> bool:
            nonlocal jumps
            jumps = {place: set() for place in stones}
            jumps[0].add(0)
            rec('start')

            for place in stones:
                if not jumps[place]:                                         # display only
                    st.update(place=place, k=None)                           # display only
                    rec('empty')
                for k in jumps[place]:
                    st.update(place=place, k=k, pairs=st['pairs'] + 1)       # display only
                    landed, wet, new = [], [], []                            # display only
                    for step in (k - 1, k, k + 1):
                        if step > 0:                                         # display only
                            (landed if place + step in jumps else wet).append(place + step)
                        if step > 0 and place + step in jumps:
                            if step not in jumps[place + step]:              # display only
                                new.append(place + step)
                            jumps[place + step].add(step)
                    rec('tries', landed=landed, wet=wet, new=new)

            st.update(place=None, k=None)                                    # display only
            try:                                                             # so the last step is tied to the return line
                return len(jumps[stones[-1]]) > 0
            finally:
                rec('done')

    jumps = {}
    got = Solution().canCross(list(stones))
    assert got is every_path(stones)[0]
    events[-1]['got'] = got
    return events


def both(items, word='and'):
    items = [str(x) for x in items]
    return items[0] if len(items) == 1 else ', '.join(items[:-1]) + f' {word} ' + items[-1]


def words(e, stones, note):
    kind, place, k = e['kind'], e['place'], e['k']
    if kind == 'start':
        return "The frog is on stone 0. We pretend that it got there with a jump of 0, so only a jump of 1 can follow.", note or "For each stone, we collect all the jumps that can land there.", KEY
    if kind == 'done':
        last, have = stones[-1], e['jumps'][stones[-1]]
        if have:
            return f"A jump of {both(have, 'or')} lands on the last stone. So the answer is true.", note or "We always knew with which jumps a stone can be reached, and that decides where the frog can go next.", END
        return f"No jump lands on the last stone. So the answer is false.", note, END
    if kind == 'empty':
        return f"No jump lands on stone {place}. So nothing can go on from there.", note, KEY if note else STEP
    tried = [s for s in (k - 1, k, k + 1) if s > 0]
    first = f"From stone {place}, after a jump of {k}: the next jump can be {both(tried, 'or')}. "
    if place == stones[-1]:
        return f"This is the last stone, {place}, reached with a jump of {k}. There's nothing further on.", note, STEP
    if not e['landed']:
        return first + "But there's only water.", note, KEY if note else STEP + .4
    return first + f"The frog can land on {both(e['landed'])}.", note, KEY if note else STEP + .6


def build(stones, subtitle, notes=None):
    sc = Scene('#403 Frog Jump: which jumps land here?', subtitle, height=640)
    notes = notes or {}
    legend = [(ACTIVE, 'the frog'), (style('good')[1], 'it can land here'), (style('bad')[1], 'water')]
    top = max(max(s, default=0) for s in trace(stones)[-1]['jumps'].values())
    for e in trace(stones):
        note = notes.get(e['kind']) or notes.get((e['place'], e['k']), '') if e['k'] is not None or e['kind'] in ('start', 'done') else notes.get(('empty', e['place']), '')
        units = stones[-1] + 1
        cells = {u: 'land' if u in e['jumps'] else 'muted' for u in range(units)}
        at = 0 if e['kind'] == 'start' else stones[-1] if e.get('got') else e['place']
        for u in e.get('landed', ()):
            cells[u] = 'good'
        for u in e.get('wet', ()):
            if u < units:
                cells[u] = 'bad'
        if at is not None:
            cells[at] = 'active'
        river = ArrayView([u if u in e['jumps'] else None for u in range(units)], cells, indices=False,
                          pointers={'frog': at} if at is not None else {})
        table, styles = [], {}
        for r in range(1, top + 1):
            table.append(['✓' if r in e['jumps'][p] else None for p in stones])
            for c, p in enumerate(stones):
                if r in e['jumps'][p]:
                    styles[r - 1, c] = 'good' if p in e.get('landed', ()) and p - e['place'] == r else 'window'
        if e['k']:
            styles[e['k'] - 1, stones.index(e['place'])] = 'active'
        view = DPTableView(table, row_labels=[f'jump {r}' for r in range(1, top + 1)], col_labels=[str(p) for p in stones], styles=styles,
                           title='Which jumps can land on which stone?', max_cell=46)
        cap, sub, hold = words(e, stones, note)
        sc.frame([river, view], cap, sub, hold, legend=legend, counters={'pairs': e['pairs']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for stones, want in SAMPLES:                                 # both first attempts pass LeetCode's examples
        assert every_path(stones)[0] is each_stone_once(stones) is want
    assert every_path(HARD_TWICE)[0] and not each_stone_once(HARD_TWICE)
    assert every_path(HARD_AGAIN) == (False, 279) and trace(HARD_AGAIN)[-1]['pairs'] == 29
    return [
        (build(HARD_TWICE, 'Hard example: stones = [0,1,3,4,6,7]. One stone is reached with two different jumps. Answer: true.', NOTES_TWICE),
         "Visit each stone only once. That passes both of LeetCode's examples. Here, the frog first gets to stone 6 with a jump of 3, and that's too fast for the "
         "last unit. Later, it could get there with a jump of 2. If the stone is already marked as visited, you'd return false."),
        (build(HARD_AGAIN, 'Hard example: 12 stones side by side, then a gap up to 18. Answer: false.', NOTES_AGAIN),
         "Try every path, without writing anything down. The answer is right, but the same stone with the same jump comes up again and again: 279 calls here, "
         "for only 29 different pairs. With 30 stones side by side, it's already 2.8 million calls."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: stones = [0,1,3,5,6,8,12,17]', NOTES_MAIN)
    finish(sc, 403, "Watch stone 6 and stone 8: the frog can land there with different jumps, and we keep all of them.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
