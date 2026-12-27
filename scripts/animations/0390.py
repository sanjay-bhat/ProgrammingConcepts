#!/usr/bin/env python3
"""#390 Elimination Game: follow the first number, the gap and the count.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. Beside it, the game is really played
on a list, and every step checks that the three numbers describe that list.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 9                                              # LeetCode example 1: 6
SAMPLES = [(9, 6), (1, 1)]

# The hard example (interactive page only): the first attempt passes both of LeetCode's examples.
# It says that a round from the right never touches the first number.
HARD = 22
# Notes are keyed by (round, kind of step); they replace the second caption line and hold the frame.
NOTES = {
    (2, 'ask'): "It's tempting to say that the 2 is safe, because we start at the other end.",
    (2, 'first'): "Counting from the right, we hit the 11th, the 9th, and so on down to the 1st. The 2 isn't safe at all.",
    (4, 'ask'): "From the right again, but this time the count is even.",
    (4, 'first'): "We hit the 2nd and we're done, so the 8 stays.",
    'done': "Leave out the test for an odd count, and you'd answer 6. That one was crossed out in round 2.",
}


def always_safe_from_the_right(n):
    """First attempt: from the right, the first number never moves."""
    first, gap, count, from_left = 1, 1, n, True
    while count > 1:
        if from_left:
            first += gap
        count //= 2
        gap *= 2
        from_left = not from_left
    return first


def play(row, from_left):
    """One round of the real game: (the numbers that go, the numbers that stay)."""
    go = (row if from_left else row[::-1])[::2]
    return go, [x for x in row if x not in go]


def trace(n):
    events = []
    st = dict(first=1, gap=1, count=n, from_left=True, turn=0, row=list(range(1, n + 1)), go=[], moved=False)

    def rec(kind, **kw):
        events.append(dict(kind=kind, **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def lastRemaining(self, n: int) -> int:
            first, gap, count = 1, 1, n
            from_left = True
            rec('start')
            while count > 1:
                st.update(turn=st['turn'] + 1, go=[], from_left=from_left)       # display only
                rec('ask')
                go, stay = play(st['row'], from_left)                            # display only
                before = first                                                   # display only
                if from_left or count % 2 == 1:
                    first += gap
                st.update(go=go, moved=first != before, first=first)             # display only
                rec('first', before=before)
                count //= 2
                gap *= 2
                st.update(row=stay, go=[], count=count, gap=gap)                 # display only
                assert stay == [first + gap * i for i in range(count)]           # the three numbers describe the row
                rec('halve')
                from_left = not from_left
            rec('done')
            return first

    assert Solution().lastRemaining(n) == st['row'][0]
    return events


def words(e, notes):
    k = e['kind']
    note = notes.get((e['turn'], k)) or notes.get(k)
    if k == 'start':
        return (f"The numbers 1 to {e['count']}. We only keep three things: the first number, the gap and the count.",
                note or "The first one is 1, the gap to the next is 1. We'll check them against the real row.", KEY)
    way = 'left' if e['from_left'] else 'right'
    if k == 'ask':
        return (f"Round {e['turn']}, from the {way}. There are {e['count']} numbers, and the first one is {e['first']}.",
                note or "Does the first number go in this round?", KEY if note or not e['from_left'] else STEP)
    if k == 'first':
        a, b = e['before'], e['first']
        if e['from_left']:
            return (f"From the left, the {a} is the first one to go. The next one is a gap of {e['gap']} further, so first is {b}.",
                    note or '', KEY if note else STEP)
        if e['moved']:
            return (f"{e['count']} is odd, so we hit the {a} as well. First moves by the gap of {e['gap']}, to {b}.", note or '', KEY)
        return f"{e['count']} is even, so we stop one before the {a}. First stays {a}.", note or "We cross out the 4th and the 2nd. The 1st isn't touched.", KEY
    if k == 'halve':
        if e['count'] == 1:
            return f"The count is halved to 1. Only the {e['first']} is left.", '', STEP
        return (f"The rest: the count is halved to {e['count']}, and the gap doubles to {e['gap']}.",
                "The numbers are evenly spaced again." if e['turn'] == 1 else '', STEP)
    return (f"One number is left, so the first one is the last one. The answer is {e['first']}.",
            note or f"{e['turn']} rounds for {MAIN} numbers. A billion numbers take only 29, so it's O(log n) time.", END)


def board(e, n):
    wide = n if n <= 11 else 11
    cells = []
    for lo in range(1, n + 1, wide):
        cells.append([])
        for x in range(lo, lo + wide):
            style = 'muted' if x not in e['row'] else 'bad' if x in e['go'] else 'good' if e['kind'] == 'done' else 'plain'
            cells[-1].append({'style': style, 'label': str(x)})
    at = e['first'] - 1
    return GridView(cells, outlines=[((at // wide, at % wide), ACTIVE, 4)], bridges=False, indices=False, cell=48)


def build(n, subtitle, notes=None):
    sc = Scene('#390 Elimination Game: first, gap and count', subtitle, side_width=250)
    after = []
    for e in trace(n):
        cap, sub, hold = words(e, notes or {})
        way = '-' if e['count'] == 1 else 'left' if e['from_left'] != (e['kind'] == 'halve') else 'right'
        new = {'first': ['first'] if e['moved'] else [], 'halve': ['gap', 'count']}.get(e['kind'], [])
        rows = [(name, str(v)) + (('good',) if name in new else ()) for name, v in
                (('first', e['first']), ('gap', e['gap']), ('count', e['count']), ('from the', way))]
        view = [board(e, n)]
        if e['kind'] in ('halve', 'done') and (not after or after[-1] != e['row']):
            after.append(e['row'])
        for k, left in enumerate(after, 1):               # the row after each round so far
            last = left == e['row']
            mark = {i: 'bad' if last and x in e['go'] else 'good' if last and e['kind'] == 'done' else 'plain' if last else 'muted'
                    for i, x in enumerate(left)}
            view.append(ArrayView(left, mark, title=f'after {k}', indices=False, cell=38))
        sc.frame(view, cap, sub, hold, side=MapView(rows, 'What we keep', headers=('name', 'value')),
                 counters={'round': e['turn']},
                 legend=[(ACTIVE, 'the first number'), (REJECT, 'goes in this round')])
    return sc


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    for n, want in SAMPLES:                           # the first attempt passes both samples
        assert always_safe_from_the_right(n) == trace(n)[-1]['first'] == want
    assert trace(HARD)[-1]['first'] == 8 and always_safe_from_the_right(HARD) == 6
    return (build(HARD, 'Hard example: 22 numbers, with an odd and an even count on the way back. Answer 8.', NOTES),
            "Say that a round from the right never touches the first number, and you pass both of LeetCode's examples. Here, "
            "11 numbers are left when we first come from the right, and the first one goes, too. You'd say 6, and the answer is 8.")


def main():
    args = cli()
    sc = build(MAIN, 'Cross out every other number, from the left and from the right in turn, until one is left.')
    finish(sc, 390, "Watch round 2: we come from the right, and because 4 is an even count, the first number isn't touched.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
