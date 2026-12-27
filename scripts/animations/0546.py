#!/usr/bin/env python3
"""#546 Remove Boxes: solve a piece of the row together with the equal boxes that wait in front of it.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
from functools import cache
from itertools import groupby
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 3, 2, 2, 2, 3, 4, 3, 1]                              # LeetCode example 1
SAMPLES = [(MAIN, 23), ([1, 1, 1], 9), ([1], 1)]

# Hard examples (interactive page only). Notes are keyed by (kind of step, left, waiting), and hold the frame.
# 1) A rule in place of comparing: open the way between two equal groups, and otherwise take the smallest group.
#    It gets all three of LeetCode's examples right.
HARD_RULE = [3, 3, 2, 2, 1, 1, 3]
NOTES_RULE = {
    ('ask', 1, 1): "The rule sees a single 3 at the end, the smallest group, and takes it at once for 1 point. We compare first.",
    ('wait', 1, 1): "The single 3 at the end isn't worthless. Two others can wait for it, and then it's part of a group of three.",
}
END_RULE = "Take the single 3 first, because it's the smallest group, and only 13 points are possible."
# 2) A table that only knows start and end, without the number of waiting boxes.
HARD_TWO = [1, 3, 3, 2, 1, 4, 1]
NOTES_TWO = {
    ('ask', 4, 1): "The piece alone doesn't show that a 1 is waiting in front of it. That's why the question has a third number.",
    ('now', 6, 2): "The same single box is worth 1 point with nobody waiting, and 9 points here.",
}
END_TWO = "A table with only start and end can't know that two 1s are waiting for the last one. You'd get 11."


def brute(row):
    """The slow, certain answer: take away each group first, in every possible order."""
    @cache
    def go(t):
        out, i = 0, 0
        for _, g in groupby(t):
            k = len(list(g))
            out, i = max(out, k * k + go(t[:i] + t[i + k:])), i + k
        return out
    return go(tuple(row))


def by_rule(row):
    """First attempt 1: the smallest group between two equal ones goes first, otherwise the smallest group."""
    row, total = list(row), 0
    while row:
        runs, i = [], 0
        for v, g in groupby(row):
            k = len(list(g))
            runs.append((v, i, k))
            i += k
        between = [runs[j] for j in range(1, len(runs) - 1) if runs[j - 1][0] == runs[j + 1][0]]
        _, i, k = min(between or runs, key=lambda r: r[2])
        total += k * k
        del row[i:i + k]
    return total


def start_and_end(row):
    """First attempt 2: the best for each piece alone. Split it, or join the equal groups at both ends."""
    @cache
    def go(l, r):
        if l > r:
            return 0
        if len(set(row[l:r + 1])) == 1:
            return (r - l + 1) ** 2
        out = max(go(l, m) + go(m + 1, r) for m in range(l, r))
        if row[l] == row[r]:
            i, j = l, r
            while row[i] == row[l]:
                i += 1
            while row[j] == row[l]:
                j -= 1
            out = max(out, (i - l + r - j) ** 2 + go(i, j))
        return out
    return go(0, len(row) - 1)


def solver(boxes):
    """The same question without a recorder: for the numbers in the captions, and for the plan at the end."""
    @cache
    def value(l, r, w):
        if l > r:
            return 0
        while l < r and boxes[l + 1] == boxes[l]:
            l, w = l + 1, w + 1
        return max([(w + 1) ** 2 + value(l + 1, r, 0)] + [value(l + 1, m - 1, 0) + value(m, r, w + 1) for m in range(l + 2, r + 1) if boxes[m] == boxes[l]])

    def plan(l, r, ids):
        if l > r:
            return []
        while l < r and boxes[l + 1] == boxes[l]:
            l, ids = l + 1, ids + [l]
        w = len(ids)
        for m in range(l + 2, r + 1):
            if boxes[m] == boxes[l] and value(l + 1, m - 1, 0) + value(m, r, w + 1) == value(l, r, w):
                return plan(l + 1, m - 1, []) + plan(m, r, ids + [l])
        return [ids + [l]] + plan(l + 1, r, [])

    rounds, left = plan(0, len(boxes) - 1, []), list(range(len(boxes)))
    for g in rounds:                                                 # check the plan: each group is in one piece when it goes
        at = left.index(g[0])
        assert left[at:at + len(g)] == g and len({boxes[i] for i in g}) == 1
        del left[at:at + len(g)]
    assert not left and sum(len(g) ** 2 for g in rounds) == value(0, len(boxes) - 1, 0)
    return value, rounds


def trace(boxes):
    events, stack = [], []                                           # stack: the open questions, outermost first
    st = dict(known=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, stack=[dict(q) for q in stack], known=st['known'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def removeBoxes(self, boxes: list[int]) -> int:
            @cache
            def best(left, right, waiting):
                if left > right:
                    return 0
                ids = stack[-1]['ids'] + [stack[-1]['left']] if waiting else []      # display only: which boxes are waiting
                joined = 0                                           # display only
                while left < right and boxes[left + 1] == boxes[left]:
                    ids, joined = ids + [left], joined + 1           # display only
                    left += 1
                    waiting += 1
                stack.append(dict(left=left, right=right, ids=ids, best=None))       # display only
                if left < right:                                     # display only: a single box needs no question
                    rec('ask', joined=joined)
                points = (waiting + 1) ** 2 + best(left + 1, right, 0)
                stack[-1]['best'] = points                           # display only
                rec('now', joined=joined)
                for mid in range(left + 2, right + 1):
                    if boxes[mid] == boxes[left]:
                        was = points                                 # display only
                        points = max(points, best(left + 1, mid - 1, 0) + best(mid, right, waiting + 1))
                        stack[-1]['best'] = points                   # display only
                        rec('wait', mid=mid, was=was)
                stack.pop()                                          # display only
                st['known'] += 1                                     # display only
                return points
            try:                                                     # so the last step is tied to the return line
                return best(0, len(boxes) - 1, 0)
            finally:
                rec('done')

    assert Solution().removeBoxes(boxes) == brute(boxes)
    return events


def words(e, boxes, value, notes, end, seen):
    k = e['kind']
    first = k not in seen
    seen.add(k)
    if k == 'done':
        return f"All the choices are compared. The most points for the whole row: {value(0, len(boxes) - 1, 0)}.", end, END
    q = e['stack'][-1]
    l, r, w = q['left'], q['right'], len(q['ids'])
    c = boxes[l]
    note = notes.get((k, l, w)) if (k, l, w) not in seen else None
    if note:
        seen.add((k, l, w))
    hold = KEY if note else STEP
    many = 'nobody is waiting' if not w else f"{w} equal box{'es are' if w > 1 else ' is'} waiting"
    if k == 'ask':
        if first and not w:
            return f"The first box is a {c}. It can go now, or it can wait for another {c} further right.", note or "We work out both, and keep the better one.", hold
        if e['joined']:
            return f"Equal neighbours stay together. So we look at the last {c} of the group, and {many}.", note or '', hold
        return f"New question: the best for boxes {l} to {r}, when {many} in front?", note or '', hold
    if k == 'now':
        rest = value(l + 1, r, 0)
        got = (w + 1) ** 2
        text = f"The {c} goes now, alone, for 1 point." if not w else f"The {c} goes now, and takes the {w} waiting one{'s' if w > 1 else ''} along: {w + 1} x {w + 1} = {got} points."
        if l == r:
            return text, note or '', hold if w or note else 1.0
        return f"{text} The rest gives {rest}. Together: {got + rest}.", note or '', hold
    m = e['mid']
    a, b = value(l + 1, m - 1, 0), value(m, r, w + 1)
    better = f"better than {e['was']}" if a + b > e['was'] else f"not better than {e['was']}"
    return (f"Or the {c} waits for the {c} at place {m}. Between them: {a} point{"" if a == 1 else "s"}. From there on: {b}. Together {a + b}, {better}.",
            note or ("The boxes between them go first. Then the two lie next to each other." if first else ''), KEY if first or note else hold)


def build(boxes, subtitle, notes=None, end=''):
    value, rounds = solver(boxes)
    sc = Scene('#546 Remove Boxes: go now, or wait', subtitle, width=960, height=560, side_width=300)
    legend = [(ACTIVE, 'first box of the piece'), (style('window')[1], 'waiting in front'), (style('gold')[1], 'the box it waits for'), (style('muted')[1], 'not in the piece')]
    seen = set()
    for e in trace(boxes):
        cap, sub, hold = words(e, boxes, value, notes or {}, end, seen)
        counters = {'answers known': e['known']}
        if e['kind'] == 'done':
            rows = [(' '.join(str(boxes[i]) for i in g), f'{len(g)} x {len(g)} = {len(g) ** 2}', 'good') for g in rounds]
            views = [ArrayView(boxes, styles={i: 'good' for i in range(len(boxes))}, cell=52),
                     ChipsView([(f"{len(g) ** 2}", 'good') for g in rounds], title='Points, round by round')]
            sc.frame(views, cap, sub, hold, legend=legend, counters=counters, side=MapView(rows, 'The best plan', headers=('these boxes go', 'points')))
            continue
        q = e['stack'][-1]
        l, r, ids, m = q['left'], q['right'], q['ids'], e.get('mid')
        looks = {i: 'plain' if l <= i <= r else 'muted' for i in range(len(boxes))}
        looks.update({i: 'window' for i in ids})
        looks[l] = 'active'
        if m is not None:
            looks[m] = 'gold'
        now = [(str(boxes[i]), 'window') for i in ids] or [('nobody', 'muted')]
        piece = [(str(boxes[i]), looks[i]) for i in range(l, r + 1)]
        rows = [(f"{p['left']} to {p['right']}, {len(p['ids'])} waiting", '?' if p['best'] is None else p['best'], 'active' if p is e['stack'][-1] else None) for p in e['stack']]
        sc.frame([ArrayView(boxes, styles=looks, cell=52), ChipsView(now, title='Waiting in front'), ChipsView(piece, title='The piece')],
                 cap, sub, hold, legend=legend, counters=counters, side=MapView(rows, 'Open questions', headers=('boxes', 'best so far')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for boxes, want in SAMPLES:
        assert brute(boxes) == by_rule(boxes) == want
    assert start_and_end(MAIN) == 19
    assert brute(HARD_RULE) == 17 and by_rule(HARD_RULE) == 13
    assert brute(HARD_TWO) == 15 and start_and_end(HARD_TWO) == 11
    return [
        (build(HARD_RULE, 'Hard example: a single box at the end that looks worthless. Answer: 17.', NOTES_RULE, END_RULE),
         "Follow a simple rule: first take a group that stands between two equal ones, and if there's none, take the smallest group. "
         "That gets all three of LeetCode's examples right. Here, it takes the single 3 at the end first, and gets 13. The right answer is 17."),
        (build(HARD_TWO, 'Hard example: the same colour has to be collected from three places. Answer: 15.', NOTES_TWO, END_TWO),
         "Use a table that only knows where a piece starts and ends. It can join the two ends of a piece, but it can't remember how many boxes have already gathered in front of it. "
         "You'd get 11. The right answer is 15."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1. The row at the top never changes. Below it is the question we are working on.',
               None, "The 4 gives only 1 point. But it has to go early, so that all three 3s come together.")
    finish(sc, 546, "Watch the boxes that are waiting in front. The same single 3 is worth 1 point alone, and 9 points when two others are waiting for it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
