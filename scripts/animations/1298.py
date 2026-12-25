#!/usr/bin/env python3
"""#1298 Maximum Candies You Can Get from Boxes: a box opens when we have both the box and a way in.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# status, candies, keys, containedBoxes, initialBoxes
MAIN = ([1, 0, 1, 0], [7, 5, 4, 100], [[], [], [1], []], [[1, 2], [3], [], []], [0])          # LeetCode example 1
SAMPLES = [(MAIN, 16), (([1, 0, 0, 0, 0, 0], [1] * 6, [[1, 2, 3, 4, 5]] + [[]] * 5, [[1, 2, 3, 4, 5]] + [[]] * 5, [0]), 6)]
SPOT_MAIN = {0: (0.08, 0.08), 1: (0.4, 0.92), 2: (0.62, 0.08), 3: (0.9, 0.92)}

# Hard examples (interactive page only). The first attempts below pass both of LeetCode's examples.
# Notes are keyed by (kind, box) or by 'start' / 'done', and hold the frame.
# 1) Throwing a key away because its box isn't there yet.
HARD_EARLY = ([1, 1, 0, 0, 0], [3, 2, 4, 10, 20], [[3], [2], [], [4], []], [[2], [4], [3], [], []], [0, 1])
SPOT_EARLY = {0: (0.08, 0.06), 2: (0.5, 0.52), 3: (0.92, 0.06), 1: (0.08, 0.94), 4: (0.8, 0.94)}
NOTES_EARLY = {
    ('key', 3): "We've never seen box 3. Remember the key anyway, because the box may still turn up.",
    ('box', 3): "And here it is. The key has been waiting since the first box, so box 3 can be opened at once.",
    'done': "Throw away the key to box 3 because it fits nothing yet, and you'd stop at 9 candies.",
}
# 2) Opening a box because we have its key, or opening the same box twice.
HARD_NO_BOX = ([1, 1, 0, 0, 1], [2, 5, 3, 50, 4], [[1, 3], [2], [], [], []], [[2], [4], [], [], []], [0, 1])
SPOT_NO_BOX = {0: (0.06, 0.08), 2: (0.58, 0.92), 3: (0.6, 0.08), 1: (0.22, 0.92), 4: (0.92, 0.92)}
NOTES_NO_BOX = {
    ('key', 1): "Box 1 was open anyway, and it's waiting in the queue already. Now it's in there twice.",
    ('key', 3): "Box 3 is full of candies, but nobody gives it to us. A key without its box is useless.",
    ('skip', 1): "Open it a second time, and its candies count twice. So does the key in it, and that opens box 2 twice as well.",
    'done': "Open box 3 with the key alone, and you'd say 64. Open boxes twice, and you'd say 22.",
}


def by_rounds(status, candies, keys, inside, first):
    """The slow, certain answer: look at all the boxes again and again until nothing changes."""
    mine, key, done = set(first), set(), set()
    while True:
        new = {b for b in mine - done if status[b] or b in key}
        if not new:
            return sum(candies[b] for b in done)
        done |= new
        for b in new:
            key |= set(keys[b])
            mine |= set(inside[b])


def drop_early_keys(status, candies, keys, inside, first):
    """First attempt 1: a key that fits none of our boxes right now is thrown away."""
    mine, queue, total = set(first), deque(b for b in first if status[b]), 0
    while queue:
        b = queue.popleft()
        total += candies[b]
        for x in inside[b]:
            mine.add(x)
            if status[x]:
                queue.append(x)
        for k in keys[b]:
            if k in mine and not status[k]:
                queue.append(k)
    return total


def key_is_enough(status, candies, keys, inside, first):
    """First attempt 2: having the key counts as having the box."""
    done, queue = set(), deque(b for b in first if status[b])
    while queue:
        b = queue.popleft()
        if b not in done:
            done.add(b)
            queue += keys[b]
            queue += [x for x in inside[b] if status[x]]
    return sum(candies[b] for b in done)


def no_opened(status, candies, keys, inside, first):
    """First attempt 3: the right rule for opening, but no note about what's been opened already."""
    mine, key, queue, total = set(first), set(), deque(b for b in first if status[b]), 0
    while queue:
        b = queue.popleft()
        total += candies[b]
        for k in keys[b]:
            key.add(k)
            if k in mine:
                queue.append(k)
        for x in inside[b]:
            if x not in mine and (status[x] or x in key):
                queue.append(x)
            mine.add(x)
    return total


def trace(*case):
    events = []

    def rec(kind, box=None, to=None, **kw):
        events.append(dict(kind=kind, box=box, to=to, has_box=list(st['has_box']), has_key=list(st['has_key']), opened=list(st['opened']),
                           queue=list(st['queue']), total=st['total'], **kw))
    st = {}

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxCandies(self, status: list[int], candies: list[int],
                       keys: list[list[int]], containedBoxes: list[list[int]],
                       initialBoxes: list[int]) -> int:
            n = len(status)
            has_box = [False] * n
            has_key = [False] * n
            opened  = [False] * n

            queue: deque[int] = deque()
            total = 0
            st.update(has_box=has_box, has_key=has_key, opened=opened, queue=queue, total=0)    # display only
            for b in initialBoxes:
                has_box[b] = True
                if status[b] == 1:
                    queue.append(b)
            rec('start')

            while queue:
                box = queue.popleft()
                if opened[box]:
                    rec('skip', box)
                    continue
                opened[box] = True
                total += candies[box]
                st['total'] = total                              # display only
                rec('open', box)

                for k in keys[box]:
                    has_key[k] = True
                    if has_box[k] and not opened[k]:
                        queue.append(k)
                    rec('key', box, k, now=has_box[k] and not opened[k])

                for cb in containedBoxes[box]:
                    has_box[cb] = True
                    if (status[cb] == 1 or has_key[cb]) and not opened[cb]:
                        queue.append(cb)
                    rec('box', box, cb, now=status[cb] == 1 or has_key[cb])

            try:                                                 # so the step is tied to the return line
                return total
            finally:
                rec('done')

    assert Solution().maxCandies(*case) == by_rounds(*case)
    return events


def words(e, case, notes, seen):
    status, candies, keys, inside, first = case
    k, b, to = e['kind'], e['box'], e['to']
    note = (notes or {}).get(k if b is None else (k, to if to is not None else b), '')
    new = k not in seen
    seen.add(k)
    if k == 'start':
        who = f"box {first[0]}" if len(first) == 1 else f"boxes {' and '.join(map(str, first))}"
        return (f"We start with {who}. {'It is' if len(first) == 1 else 'They are'} open, so {'it goes' if len(first) == 1 else 'they go'} into the queue.",
                note or "To open a box, we need two things: the box itself, and a way in. That's an open lid or a key.", KEY)
    if k == 'open':
        got = [f"{len(keys[b])} key{'s' if len(keys[b]) > 1 else ''}"] if keys[b] else []
        got += [f"{len(inside[b])} box{'es' if len(inside[b]) > 1 else ''}"] if inside[b] else []
        return (f"Open box {b} and take the {candies[b]} candies. That makes {e['total']}.",
                note or (f"There's more in it: {' and '.join(got)}." if got else "There's nothing else in it."), 1.8)
    if k == 'skip':
        return f"Box {b} again. We've opened it before, so skip it.", note, KEY if note else 1.8
    if k == 'key':
        if e['now']:
            return (f"A key to box {to}. We have that box, so it goes into the queue.",
                    note or ("It was closed, and it was waiting for exactly this." if not status[to] else ''), KEY if note or not status[to] else 1.8)
        return f"A key to box {to}, but we don't have that box. Keep the key.", note, KEY if note else 2.0
    if k == 'box':
        if status[to]:
            return f"Box {to} is ours now. It's open, so it goes into the queue.", note, 1.6
        if e['now']:
            return f"Box {to} is ours now. It's closed, but we have the key. Into the queue.", note, KEY if note else 1.8
        return f"Box {to} is ours now. But it's closed, and we don't have the key.", note or "Don't forget about it. The key may be in a box that we open later.", KEY if note else 2.4
    shut = [x for x in range(len(status)) if e['has_box'][x] and not e['opened'][x]]
    return (f"The queue is empty. We got {e['total']} candies.",
            note or (f"Box {shut[0]} stays closed, because its key never turned up." if shut else "Every box that we could open has been opened."), END)


def build(case, spots, subtitle, notes=None):
    status, candies, keys, inside, first = case
    n = len(status)
    sc = Scene('#1298 Maximum Candies: a box and a way in', subtitle, side_width=270)
    legend = [(ACTIVE, 'being opened'), (style('window')[1], 'in the queue'), (style('gold')[1], 'ours, but closed'), (style('good')[1], 'opened')]
    edges = [(a, b) for a in range(n) for b in inside[a]] + [(a, b, 'key') for a in range(n) for b in keys[a]]
    seen = set()
    for e in trace(*case):
        k, box, to = e['kind'], e['box'], e['to']
        nst = {b: 'good' if e['opened'][b] else 'window' if b in e['queue'] else 'gold' if e['has_box'][b] else 'muted' for b in range(n)}
        est = {(a, b): 'good' if e['opened'][a] else None for a, b, *_ in edges}
        rings = []
        if box is not None:
            nst[box] = 'active'
        if to is not None:
            est[box, to] = 'active'
            rings = [(to, ACTIVE)]
        yes = lambda flags: [('yes' if f else '') for f in flags]
        cols = [yes(e['has_box']), yes([status[b] or e['has_key'][b] for b in range(n)]), yes(e['opened'])]
        table = [[cols[c][b] for c in range(3)] for b in range(n)]
        tst = {(b, c): 'good' if table[b][c] else 'plain' for b in range(n) for c in range(3)}
        if to is not None:
            tst[to, 1 if k == 'key' else 0] = 'active'
        if k == 'open':
            tst[box, 2] = 'active'
        cap, sub, hold = words(e, case, notes, seen)
        sc.frame([GraphView(spots, edges, directed=True, styles=nst, edge_styles={x: s for x, s in est.items() if s}, rings=rings, height=235,
                            labels={b: f'{candies[b]} candies' for b in range(n)}),
                  QueueView([f'box {b}' for b in e['queue']], 'Queue')],
                 cap, sub, hold, side=TableView(table, row_labels=[f'box {b}' for b in range(n)], col_labels=['ours', 'way in', 'opened'], styles=tst),
                 legend=legend, counters={'candies': e['total']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # the first attempts pass LeetCode's examples
        assert by_rounds(*case) == drop_early_keys(*case) == key_is_enough(*case) == no_opened(*case) == want
    assert by_rounds(*HARD_EARLY) == 39 and drop_early_keys(*HARD_EARLY) == 9
    assert by_rounds(*HARD_NO_BOX) == 14 and key_is_enough(*HARD_NO_BOX) == 64 and no_opened(*HARD_NO_BOX) == 22
    return [
        (build(HARD_EARLY, SPOT_EARLY, 'Hard example: the key to box 3 turns up long before box 3 does. Answer: 39.', NOTES_EARLY),
         "If a key fits none of your boxes, throw it away. That passes both of LeetCode's examples. Here, the first box holds the key to box 3, and box 3 comes much later. "
         "Without that key, box 3 stays closed, and so does box 4. You'd get 9 candies, not 39."),
        (build(HARD_NO_BOX, SPOT_NO_BOX, 'Hard example: a key without a box, and a box that gets into the queue twice. Answer: 14.', NOTES_NO_BOX),
         "Two shortcuts pass both examples. The first one treats a key like the box itself: here it opens box 3, which we never get, and returns 64. The second one doesn't note "
         "which boxes have been opened: boxes 1 and 2 are counted twice, and you'd return 22. The right answer is 14."),
    ]


def main():
    args = cli()
    sc = build(MAIN, SPOT_MAIN, 'LeetCode example 1: a plain arrow means "contains the box", a "key" arrow means "contains the key"')
    finish(sc, 1298, "Watch box 1. We get it early, but it stays closed until its key turns up in box 2.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
