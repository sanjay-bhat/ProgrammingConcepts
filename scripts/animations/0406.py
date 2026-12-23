#!/usr/bin/env python3
"""#406 Queue Reconstruction by Height: tallest first, and each one goes to position k.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import permutations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[7, 0], [4, 4], [7, 1], [5, 0], [6, 1], [5, 2]]         # LeetCode example 1
SAMPLES = [MAIN, [[6, 0], [5, 0], [4, 0], [3, 2], [2, 2], [1, 4]]]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (step, person) or 'sort' / 'done', and hold the frame.
# 1) Sorting by height only: people of the same height stay in the order of the input.
HARD_TIES = [[5, 2], [7, 0], [5, 0], [6, 1], [5, 1]]
NOTES_TIES = {
    'sort': "The three people of height 5 are now in the order of their counts. Sort by height only, and 5 with count 2 comes first.",
    ('insert', (5, 2)): "It's the last one of its height, so nobody else pushes in ahead of it. The count of 2 stays right.",
    'done': "Sorted by height only, the 5 with count 2 would have four people in front.",
}
# 2) Sorting by count, and putting each person as far in front as the count allows.
HARD_COUNTS = [[4, 0], [6, 0], [5, 1], [6, 1], [3, 3]]
NOTES_COUNTS = {
    'sort': "Sorting by count sounds natural too: 4 with count 0 would be the first one to be placed.",
    ('insert', (4, 0)): "The 4 comes late and moves everybody back, but it's shorter, so nobody counts it.",
    'done': "By count, the 6 would have been put in front of the 4, and then the 4 has somebody taller ahead.",
}


def in_front(queue, i):
    return sum(q[0] >= queue[i][0] for q in queue[:i])


def by_trying(people):
    """The slow, certain answer: try every order."""
    return next([list(p) for p in q] for q in permutations(map(tuple, people))
                if all(in_front(q, i) == q[i][1] for i in range(len(q))))


def height_only(people):
    """First attempt 1: no rule for equal heights."""
    out = []
    for p in sorted(people, key=lambda p: -p[0]):
        out.insert(p[1], p)
    return out


def by_count(people):
    """First attempt 2: smallest count first, each at the first place where the count is right."""
    out = []
    for p in sorted(people, key=lambda p: p[1]):
        at = next((i for i in range(len(out) + 1) if sum(q[0] >= p[0] for q in out[:i]) == p[1]), len(out))
        out.insert(at, p)
    return out


def trace(people):
    events = []

    def rec(kind, people, result, **kw):
        events.append(dict(kind=kind, people=[tuple(p) for p in people], result=[tuple(p) for p in result], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def reconstructQueue(self, people):
            rec('start', people, [])
            people.sort(key=lambda x: (-x[0], x[1]))
            rec('sort', people, [])
            result = []
            for p in people:
                rec('take', people, result, p=tuple(p))
                result.insert(p[1], p)
                rec('insert', people, result, p=tuple(p))
            rec('done', people, result)
            return result

    assert Solution().reconstructQueue([list(p) for p in people]) == by_trying(people)
    return events


def who(p):
    return f'{p[0]} with count {p[1]}'


def words(e, note, seen):
    k = e['kind']
    if k == 'start':
        return "Each person has a height and a count: how many in front are at least as tall.", "Rebuild the queue.", 2.4
    if k == 'sort':
        return "Sort them: the tallest first, and for equal heights the smaller count first.", note or "Shorter people don't count for taller ones, so they can come last.", KEY if note else 2.4
    if k == 'done':
        return "Everybody is in the queue, and every count is right.", note or "One sort, and then one insert for each person.", END
    p, n = e['p'], len(e['result'])
    if k == 'take':
        if n == 0:
            return f"First {who(p)}. The queue is empty.", '', 1.3
        key = 'take' not in seen and p[1] < n
        if key:
            seen.add('take')
        return (f"Next, {who(p)}. Everybody in the queue is at least as tall.",
                f"So {p[1]} of them must be in front: the place is position {p[1]}." if key else f"The place is position {p[1]}.", KEY if key else 1.3)
    behind = n - 1 - p[1]
    first = 'push' not in seen and p[1] == 0 and n > 1
    if first:
        seen.add('push')
    cap = f"Insert it at position {p[1]}." + (f" {behind} move{'s' if behind == 1 else ''} back." if behind else '')
    return cap, note or ("They're all taller, so they don't count the new one. No number changes." if first else ''), KEY if note or first else 1.3


def build(people, subtitle, notes=None):
    sc = Scene('#406 Queue Reconstruction by Height: tallest first', subtitle, side_width=270)
    legend = [(ACTIVE, 'being placed'), (style('window')[1], 'in the queue'), (style('good')[1], 'just inserted')]
    seen = set()
    for e in trace(people):
        k, p = e['kind'], e.get('p')
        note = next(((notes or {})[x] for x in (k, (k, p)) if x in (notes or {})), '')
        placed = set(e['result'])
        st = {i: 'active' if q == p else 'muted' if q in placed else 'plain' for i, q in enumerate(e['people'])}
        if k == 'insert':
            st = {i: 'muted' if q in placed else 'plain' for i, q in enumerate(e['people'])}
        main = [TextView([], title='People as given' if k == 'start' else 'Sorted: tallest first, then smaller count'),
                ArrayView([q[0] for q in e['people']], styles=st, subs={i: f'k={q[1]}' for i, q in enumerate(e['people'])}, cell=62, indices=False)]
        if e['result']:
            rs = {i: 'good' if k == 'insert' and q == p else 'good' if k == 'done' else 'window' for i, q in enumerate(e['result'])}
            main += [TextView([], title='The queue, front on the left'),
                     ArrayView([q[0] for q in e['result']], styles=rs, subs={i: f'k={q[1]}' for i, q in enumerate(e['result'])}, cell=62,
                               cuts=[p[1]] if k == 'take' else ())]
        rows = [(f'{q[0]}, k={q[1]}', f'{in_front(e["result"], i)} in front', 'good' if k == 'insert' and q == p else None) for i, q in enumerate(e['result'])]
        cap, sub, hold = words(e, note, seen)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Check the counts', headers=('person', 'at least as tall'), empty='(nobody yet)'), legend=legend)
        assert all(in_front(e['result'], i) == q[1] for i, q in enumerate(e['result']))     # true after every single insert
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for ps in SAMPLES:                                          # both first attempts pass LeetCode's examples
        assert height_only(ps) == by_count(ps) == by_trying(ps)
    assert by_trying(HARD_TIES) == [[5, 0], [5, 1], [5, 2], [7, 0], [6, 1]]
    assert height_only(HARD_TIES) == [[5, 0], [5, 1], [7, 0], [6, 1], [5, 2]]
    assert by_trying(HARD_COUNTS) == [[4, 0], [6, 0], [5, 1], [3, 3], [6, 1]]
    assert by_count(HARD_COUNTS) == [[6, 0], [6, 1], [5, 1], [3, 3], [4, 0]]
    return [
        (build(HARD_TIES, 'Hard example: three people of height 5, and the one with the largest count is given first.', NOTES_TIES),
         "If you sort by height only, people of the same height stay as they were given. LeetCode's examples have them in a good order already. "
         "Here 5 with count 2 is placed first, and the other two push in ahead of it. It ends up at the back with four people in front."),
        (build(HARD_COUNTS, 'Hard example: a short person says 0, and so does a tall one.', NOTES_COUNTS),
         "It's natural to start with everybody who says 0. But then the 6 is put in front of the 4 that's already there, and the 4 suddenly "
         "has somebody taller ahead. Tallest first can't go wrong like that: whoever comes later is shorter."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'people = [7,0], [4,4], [7,1], [5,0], [6,1], [5,2]')
    finish(sc, 406, "Watch the 5 with count 0: it goes to the front and everybody moves back, but no count changes, because they're all taller.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
