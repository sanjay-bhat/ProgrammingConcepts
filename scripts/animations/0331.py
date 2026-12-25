#!/usr/bin/env python3
"""#331 Verify Preorder Serialization of a Binary Tree: count the free places.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The tree is only drawn for the reader: the code never builds it.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = '9,3,4,#,#,1,#,#,2,#,6,#,#'                               # LeetCode example 1
SAMPLES = [(MAIN, True), ('1,#', False), ('9,#,#,1', False)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by the position of an entry, or by 'start' / 'done', and hold the frame.
# 1) Only compare the totals: one more # than numbers.
HARD_TOTALS = '5,1,#,#,#,7,#'
NOTES_TOTALS = {
    'start': "Three numbers and four # signs. That's exactly the right mix for a tree. Is that enough?",
    4: "No free place is left, so the tree is complete. But there are two more entries in the string.",
    5: "The totals are right, but the order isn't. This 7 comes after the end of the tree.",
}
# 2) Read the string character by character.
HARD_DIGITS = '12,7,#,#,100,#,#'
NOTES_DIGITS = {
    'start': "Some of these numbers have more than one digit. How many nodes are there?",
    0: "12 is one node, so it takes one place. Read the 1 and the 2 one by one, and you'd have two nodes.",
    4: "And 100 is one node too, not three.",
    'done': "Read it character by character, and you'd count six numbers and say false.",
}


def by_parsing(preorder):
    """The slow, certain answer: read one whole tree, and see if anything is left over."""
    t = preorder.split(',')

    def end(i):                                                 # the entry after the tree that starts at i
        if i is None or i >= len(t):
            return None
        return i + 1 if t[i] == '#' else end(end(i + 1))
    return end(0) == len(t)


def totals_only(preorder):
    """First attempt 1: a tree has one more # than numbers, so compare the totals."""
    t = preorder.split(',')
    return 2 * t.count('#') == len(t) + 1


def by_character(preorder):
    """First attempt 2: the right counting, but every digit is taken for a node."""
    slots = 1
    for ch in preorder.replace(',', ''):
        slots -= 1
        if slots < 0:
            return False
        if ch != '#':
            slots += 2
    return slots == 0


def trace(preorder):
    events = []
    st = dict(slots=1, i=-1)

    def rec(kind, **kw):
        events.append(dict(kind=kind, i=st['i'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def isValidSerialization(self, preorder: str) -> bool:
            slots = 1
            rec('start', slots=slots)
            for node in preorder.split(','):
                st['i'] += 1                                    # display only
                slots -= 1
                if slots < 0:
                    try:                                        # so the step is tied to the return line
                        return False
                    finally:
                        rec('nowhere', slots=slots, node=node)
                if node != '#':
                    slots += 2
                    rec('number', slots=slots, node=node)
                else:                                           # display only
                    rec('null', slots=slots, node=node)
            try:                                                # so the step is tied to the return line
                return slots == 0
            finally:
                rec('done', slots=slots)

    assert Solution().isValidSerialization(preorder) == by_parsing(preorder)
    return events


def places(tokens):
    """The place of each entry, as a path from the root ('r', 'rL', 'rLR', ...). None if there's none."""
    free, out = ['r'], []
    for t in tokens:
        spot = free.pop() if free else None
        out.append(spot)
        if spot and t != '#':
            free += [spot + 'R', spot + 'L']
    return out


def layout(paths):
    order = []

    def walk(at):
        if at in paths:
            walk(at + 'L')
            order.append(at)
            walk(at + 'R')
    walk('r')
    deep = max(map(len, order)) - 1
    return {q: (k / max(1, len(order) - 1) if len(order) > 1 else 0.5, (len(q) - 1) / max(1, deep)) for k, q in enumerate(order)}


def many(k):
    return 'no place is free' if k == 0 else '1 place is free' if k == 1 else f'{k} places are free'


def words(e, total, note, seen):
    k, s = e['kind'], e['slots']
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return ("Before we read anything, there's one free place: the one for the root.",
                note or "Every entry needs a place. We only count how many are free.", KEY if note else 2.6)
    if k == 'done':
        if s:
            return f"Everything is read, but {many(s)}. Something is missing, so the answer is false.", note, END
        return ("Everything is read, and no place is free. The tree is complete, so the answer is true.",
                note or "We've only counted. The code never built this tree.", END)
    if k == 'nowhere':
        return f"{e['node']} needs a place, but there isn't one. So the answer is false.", note or 'The tree was complete already, and nothing may come after it.', END
    left = e['i'] == total - 1
    if k == 'number':
        return (f"{e['node']} takes a place and opens two new ones, for its children. Now {many(s)}.",
                note or ("The next entry goes to the left child. That's what preorder means." if first else ''), KEY if note or first else 1.5)
    return (f"# means that nobody's here. It takes a place and opens none. Now {many(s)}.",
            note or ("The string ends exactly when the last place is taken." if left and s == 0 else "Next comes the place that was left open last." if first else ''),
            KEY if note or (left and s == 0) else 1.8 if first else 1.2)


def build(preorder, subtitle, notes=None):
    t = preorder.split(',')
    spots = places(t)
    every = {'r'} | {q + x for q, v in zip(spots, t) if q and v != '#' for x in 'LR'}
    at = layout(every)
    sc = Scene('#331 Verify Preorder Serialization: count the free places', subtitle, side_width=210)
    legend = [(ACTIVE, 'now'), (style('good')[1], 'number'), (style('window')[1], 'free place')]
    seen = set()
    for e in trace(preorder):
        k, i = e['kind'], e['i']
        note = (notes or {}).get(k if k in ('start', 'done') else i, '')
        done = t[:i + 1] if k != 'nowhere' else t[:i]
        nodes, looks, text, edges = {'r': at['r']}, {'r': 'window'}, {'r': '?'}, []
        for j, v in enumerate(done):
            q = spots[j]
            text[q], looks[q] = v, 'muted' if v == '#' else 'good'
            if j == i and k in ('number', 'null'):
                looks[q] = 'active'
            if v != '#':
                for x in 'LR':
                    nodes[q + x], looks[q + x], text[q + x] = at[q + x], 'window', '?'
                    edges.append((q, q + x))
        cells = {j: 'good' if v != '#' else 'muted' for j, v in enumerate(done)}
        if k != 'done' and i >= 0:
            cells[i] = 'bad' if k == 'nowhere' else 'active'
        if k in ('number', 'null', 'nowhere'):
            before = e['slots'] + (-1 if k == 'number' else 1)
            rows = [('before', str(before)), ('change', '- 1 + 2' if k == 'number' else '- 1', 'active'),
                    ('now', str(e['slots']) if k != 'nowhere' else '-1', *(['bad'] if k == 'nowhere' else []))]
        else:
            rows = [('now', str(e['slots']), *(['good'] if k == 'done' and not e['slots'] else []))]
        cap, sub, hold = words(e, len(t), note, seen)
        sc.frame([ArrayView(t, cells, indices=False, cell=38 if len(t) > 9 else 48),
                  GraphView(nodes, edges, styles=looks, text=text)],
                 cap, sub, hold, side=MapView(rows, 'Free places', headers=('', '')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert by_parsing(s) == totals_only(s) == by_character(s) == want
    assert not by_parsing(HARD_TOTALS) and totals_only(HARD_TOTALS)
    assert by_parsing(HARD_DIGITS) and not by_character(HARD_DIGITS)
    return [
        (build(HARD_TOTALS, 'Hard example: preorder = "5,1,#,#,#,7,#". Answer: false.', NOTES_TOTALS),
         "A complete tree always has one more # than numbers, so just compare the totals. That passes all three of LeetCode's examples. "
         "Here there are three numbers and four # signs, so you'd say true. But the tree is complete after five entries, and there's no place for the 7."),
        (build(HARD_DIGITS, 'Hard example: preorder = "12,7,#,#,100,#,#". Answer: true.', NOTES_DIGITS),
         "Go through the string character by character and skip the commas. That passes all three examples, because their numbers only have one digit. "
         "Here it takes 12 for two nodes and 100 for three, and returns false for a correct tree."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: preorder = "9,3,4,#,#,1,#,#,2,#,6,#,#"')
    finish(sc, 331, "Watch the number of free places: it never drops below zero, and it reaches zero with the very last entry.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
