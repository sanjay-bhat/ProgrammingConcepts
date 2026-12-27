#!/usr/bin/env python3
"""#255 Verify Preorder Sequence in Binary Search Tree: a larger number closes the left side of a node.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [5, 2, 6, 1, 3]                                           # LeetCode example 2
SAMPLES = [([5, 2, 1, 3, 6], True), (MAIN, False)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, number), or by the kind alone, and hold the frame.
# 1) Taking only one node off the stack ('if' instead of 'while').
HARD_ONE = [20, 10, 5, 15, 30, 25, 17]
NOTES_ONE = {
    ('pop', 5): "The 5 is off. Most first attempts get this far.",
    ('pop', 10): "That's why it's a while. With an if, we'd have stopped after the 5, and the floor would be 5.",
    ('push', 15): "The 20 stays. The 15 is on its left side, so somebody could still turn right at the 20.",
    ('pop', 20): "This is the one that counts. With only one node off, the floor would now be 15.",
    'fail': "It would have to be on the left of the 20, and we left there when the 30 came. A floor of 15 would let it through.",
}
# 2) Checking the root's two sides only.
HARD_ROOT = [20, 10, 5, 15, 12, 7, 30]
NOTES_ROOT = {
    ('push', 15): "We're still on the left of the root. But we've turned right at the 10 in there.",
    ('push', 12): "The 12 is smaller than the 15, and still above the floor. That's fine.",
    'fail': "It's smaller than the root, and nothing larger than the root has come yet. So a check of the root's two sides sees no problem.",
}


def by_building(numbers):
    """The certain answer for the check: build the only possible tree, and write down its preorder."""
    kids = {v: [None, None] for v in numbers}
    for v in numbers[1:]:
        x = numbers[0]
        while kids[x][v > x] is not None:
            x = kids[x][v > x]
        kids[x][v > x] = v

    def walk(x):
        return [] if x is None else [x] + walk(kids[x][0]) + walk(kids[x][1])
    return walk(numbers[0]) == numbers


def takes_one_off(numbers):
    """First attempt 1: 'if' instead of 'while'."""
    low, stack = 0, []
    for v in numbers:
        if v < low:
            return False
        if stack and stack[-1] < v:
            low = stack.pop()
        stack.append(v)
    return True


def root_only(numbers):
    """First attempt 2: after the first number above the root, everything has to be above it."""
    right = False
    for v in numbers[1:]:
        if v > numbers[0]:
            right = True
        elif right:
            return False
    return True


def trace(numbers):
    events = []
    st = dict(list=numbers, low=0, size=0)

    def rec(kind, value=None, node=None):
        events.append(dict(kind=kind, value=value, node=node, list=list(st['list']), low=st['low'], size=st['size']))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def verifyPreorder(self, preorder: list[int]) -> bool:
            st['list'] = preorder                                # display only
            low = 0
            size = 0
            rec('start')

            for value in preorder:
                if value < low:
                    rec('fail', value)
                    return False

                while size > 0 and preorder[size - 1] < value:
                    low = preorder[size - 1]
                    size -= 1
                    st.update(low=low, size=size)                # display only
                    rec('pop', value, low)

                preorder[size] = value
                size += 1
                st['size'] = size                                # display only
                rec('push', value)
            try:                                                 # so the last step is tied to the return line
                return True
            finally:
                rec('done')

    assert Solution().verifyPreorder(list(numbers)) == by_building(numbers)
    return events


def words(e, before, note):
    kind, v, x, low = e['kind'], e['value'], e['node'], e['low']
    if kind == 'start':
        return "Somebody wrote down a tree: the node first, then its left side, then its right side.", note or "We put the numbers back one by one, and see if they fit.", KEY
    if kind == 'push':
        if before == 'start':
            return f"The {v} comes first, so it's the root. It goes onto the stack.", note or "On the stack are all nodes where somebody could still turn right.", KEY if note else STEP
        if before == 'pop':
            top = "everything smaller is gone" if e['size'] == 1 else f"the {e['list'][e['size'] - 2]} is larger"
            return f"Now {top}, so we stop. The {v} goes onto the stack.", note or f"The floor is {low}. It counts for everything that comes from here on.", KEY if note else STEP
        return f"The {v} is smaller than the number before it, so we go left. Onto the stack.", note, KEY if note else STEP
    if kind == 'pop':
        if before != 'pop':
            return f"The {v} is larger than the {x} on top of the stack. So the left side of the {x} is finished.", note or f"We take the {x} off. Nothing below {low} may come any more.", KEY
        return f"The {x} is smaller than the {v} as well. It goes, too, and the floor rises to {low}.", note or f"We turned right at the {x}, so its whole left side is finished.", KEY
    if kind == 'fail':
        return f"The {v} is below the floor of {low}. There's no place left for it, so the answer is false.", note or f"We turned right at the {low} long ago. Its left side is finished.", END
    return "Every number found its place. The answer is true.", note, END


def places(numbers):
    """{number: (x, y)}: from left to right by size, and one level down for each step from the root."""
    level, kids = {numbers[0]: 0}, {}
    up = {}
    for v in numbers[1:]:
        x = numbers[0]
        while (x, v > x) in kids:
            x = kids[x, v > x]
        kids[x, v > x], level[v], up[v] = v, level[x] + 1, x
    order, deepest = sorted(numbers), max(level.values())
    return {v: (0.08 + 0.84 * order.index(v) / (len(order) - 1), level[v] / deepest) for v in numbers}, up


def build(numbers, subtitle, notes=None):
    sc = Scene('#255 Verify Preorder: a floor that only goes up', subtitle, height=620)
    spot, up = places(numbers)
    notes, before = notes or {}, None
    legend = [(ACTIVE, 'number we read'), (style('window')[1], 'on the stack'), (style('muted')[1], 'taken off')]
    for e in trace(numbers):
        kind, v, size = e['kind'], e['value'], e['size']
        i = numbers.index(v) if v is not None else -1 if kind == 'start' else len(numbers)
        read = numbers[:i + 1]
        stack = set(e['list'][:size])
        look = {str(x): 'window' if x in stack else 'muted' for x in read}
        if v is not None:
            look[str(v)] = 'bad' if kind == 'fail' else 'window' if kind == 'push' else 'active'
        lines = [(str(up[x]), str(x)) for x in read[1:] if not (kind in ('fail', 'pop') and x == v)]
        if kind == 'done':
            look = {str(x): 'good' for x in numbers}
        cells = {j: 'window' if j < size else 'muted' if j < i else 'plain' for j in range(len(numbers))}
        if 0 <= i < len(numbers) and kind != 'push':
            cells[i] = 'bad' if kind == 'fail' else 'active'
        rings = [(str(v), ACTIVE)] if v is not None else []
        cap, sub, hold = words(e, before, notes.get((kind, e['node'] if kind == 'pop' else v)) or notes.get(kind, ''))
        before = kind
        nodes = {str(x): spot[x] for x in read} or {'?': (0.5, 0.0)}
        sc.frame([ArrayView(e['list'], cells, pointers={'reading': i} if 0 <= i < len(numbers) else {}, cell=50),
                  GraphView(nodes, lines, styles=look, rings=rings, height=230)],
                 cap, sub, hold, legend=legend, counters={'floor': e['low'] or 'none', 'on the stack': size})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for numbers, want in SAMPLES:                                # both first attempts pass LeetCode's examples
        assert by_building(numbers) == takes_one_off(numbers) == root_only(numbers) == want
    assert by_building(HARD_ONE) is False and takes_one_off(HARD_ONE) is True
    assert by_building(HARD_ROOT) is False and root_only(HARD_ROOT) is True
    return [
        (build(HARD_ONE, 'Hard example: preorder = [20,10,5,15,30,25,17]. Answer: false.', NOTES_ONE),
         "Take one node off the stack for each larger number, and both of LeetCode's examples come out right. Here, the 15 is larger than two nodes, and so is the 30. "
         "Take one off each time, and the floor ends up at 15 instead of 20. The 17 gets through, and you'd return true."),
        (build(HARD_ROOT, 'Hard example: preorder = [20,10,5,15,12,7,30]. Answer: false.', NOTES_ROOT),
         "Check that all numbers smaller than the root come before all larger ones. That's right for the root, and it passes both of LeetCode's examples. "
         "But each node has two sides of its own. Here, the mistake is on the left of the root, and you'd return true."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: preorder = [5,2,6,1,3]')
    finish(sc, 255, "Watch the 6. It takes two nodes off the stack, and the last one becomes the floor. That's what stops the 1.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
