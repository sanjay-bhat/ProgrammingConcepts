#!/usr/bin/env python3
"""#904 Fruit Into Baskets: when a third kind comes in, trees leave until one kind is gone.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 2, 3, 2, 2]                                           # LeetCode example 3
SAMPLES = [([1, 2, 1], 3), ([0, 1, 2, 2], 3), (MAIN, 4)]
# Notes are keyed by (kind of step, position of the new tree), or by the kind alone, and hold the frame.

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# 1) Starting again one tree back when a third kind comes up.
HARD_BACK = [1, 2, 2, 2, 3, 3]
NOTES_BACK = {
    ('over', 4): "Keep the 3 and the tree in front of it, and you'd have 2 trees. But how many could you keep?",
    ('gone', 4): "Only the 1 was in the way. All three trees of kind 2 can stay.",
    'done': "Start again one tree back, and two of the three trees of kind 2 are lost. You'd return 4.",
}
# 2) Adding up the two most common kinds.
HARD_COMMON = [1, 1, 3, 4, 2, 2, 1]
NOTES_COMMON = {
    'start': "Kind 1 has three trees and kind 2 has two. Together that's five. Can we get all of them?",
    ('fits', 2): "Two of kind 1 and one of kind 3. Length 3 is as good as it gets here, it turns out.",
    ('over', 4): "Kind 2 comes up, but on the way, we had to pick a 3 and a 4. You can't skip a tree.",
    'done': "Add up the two most common kinds, and you'd return 5. But those trees aren't next to each other.",
}


def by_walking(fruits):
    """The slow, certain answer: walk from every tree, as the story tells it."""
    most = 0
    for start in range(len(fruits)):
        kinds, stop = set(), start
        while stop < len(fruits) and len(kinds | {fruits[stop]}) <= 2:
            kinds.add(fruits[stop])
            stop += 1
        most = max(most, stop - start)
    return most


def one_tree_back(fruits):
    """First attempt 1: at a third kind, start again with the tree before it."""
    left = most = 0
    for right in range(len(fruits)):
        if len(set(fruits[left:right + 1])) > 2:
            left = right - 1
        most = max(most, right - left + 1)
    return most


def two_most_common(fruits):
    """First attempt 2: how many trees the two most common kinds have together."""
    return sum(n for _, n in Counter(fruits).most_common(2))


def trace(fruits):
    events = []
    st = dict(count={}, left=0, most=0, right=None, where=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, count=dict(st['count']), left=st['left'], most=st['most'], right=st['right'], where=st['where'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def totalFruit(self, fruits: list[int]) -> int:
            count = {}
            left = most = 0
            st['count'] = count                                  # display only
            rec('start')

            for right, fruit in enumerate(fruits):
                known = fruit in count                           # display only
                count[fruit] = count.get(fruit, 0) + 1
                st['right'] = right                              # display only
                rec('over' if len(count) > 2 else 'in', known=known)

                while len(count) > 2:
                    gone = fruits[left]
                    count[gone] -= 1
                    if count[gone] == 0:
                        del count[gone]
                    left += 1
                    st['left'] = left                            # display only
                    rec('drop' if gone in count else 'gone', out=gone)

                better = right - left + 1 > most                 # display only
                most = max(most, right - left + 1)
                if better:                                       # display only
                    st.update(most=most, where=(left, right))    # display only
                rec('fits', new=better)
            try:                                                 # so the last step is tied to the return line
                return most
            finally:
                rec('done')

    assert Solution().totalFruit(list(fruits)) == by_walking(fruits)
    return events


def trees(n):
    return f"{n} tree{'s' if n != 1 else ''}"


def words(e, fruits, note, seen):
    kind = e['kind']
    if kind == 'start':
        return "Two baskets means at most two kinds. We look for the longest piece with no more than that.", note or "The number on each tree is its kind of fruit.", KEY
    if kind == 'done':
        return f"That's the whole row. The longest piece with at most two kinds has {trees(e['most'])}.", note or "Each tree came in once and left at most once.", END
    if kind in ('in', 'over'):
        f = fruits[e['right']]
        if kind == 'over':
            return f"A tree of kind {f} comes in. That's a third kind, and we only have two baskets.", note, KEY
        if e['known']:
            return f"A tree of kind {f} comes in. We already have a basket for it.", note, KEY if note else STEP
        return f"A tree of kind {f} comes in. It gets a basket of its own.", note, KEY if note else STEP
    if kind == 'drop':
        return f"A tree of kind {e['out']} leaves on the left. There are more of them in the window, so we still have three kinds.", note, KEY if note else STEP
    if kind == 'gone':
        return f"A tree of kind {e['out']} leaves on the left. It was the last one of its kind, so two kinds are left.", note, KEY
    size = e['right'] - e['left'] + 1
    return f"The window has {trees(size)}. " + ("That's the longest so far." if e['new'] else f"The longest is still {e['most']}."), note, KEY if note else STEP if e['new'] else 0.9


def build(fruits, subtitle, notes=None):
    sc = Scene('#904 Fruit Into Baskets: at most two kinds in the window', subtitle, height=520)
    notes, seen = notes or {}, set()
    look = {f: f'region{i}' for i, f in enumerate(dict.fromkeys(fruits))}
    for e in trace(fruits):
        kind, left, right = e['kind'], e['left'], e['right']
        note = notes.get(kind) or notes.get((kind, right), '')
        cells, span, marks = {i: 'muted' for i in range(left)}, None, {}
        if right is not None and kind != 'done':
            cells.update({i: look[fruits[i]] for i in range(left, right + 1)})
            span, marks = (left, right), {'left': left, 'right': right}
        if kind == 'done':
            lo, hi = span = e['where']
            cells = {i: look[fruits[i]] if lo <= i <= hi else 'muted' for i in range(len(fruits))}
        views = [ArrayView(fruits, cells, pointers=marks, window=span)]
        if kind != 'done':
            chips = [(f'kind {f}: {trees(n)}', look[f]) for f, n in e['count'].items()]
            views.append(ChipsView(chips, title='Kinds in the window', empty='(none yet)'))
        cap, sub, hold = words(e, fruits, note, seen)
        seen.add(kind)
        sc.frame(views, cap, sub, hold, counters={'kinds': len(e['count']), 'longest': e['most']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_walking(case) == one_tree_back(case) == two_most_common(case) == want
    assert by_walking(HARD_BACK) == 5 and one_tree_back(HARD_BACK) == 4
    assert by_walking(HARD_COMMON) == 3 and two_most_common(HARD_COMMON) == 5
    return [
        (build(HARD_BACK, 'Hard example: fruits = [1,2,2,2,3,3]. How much can stay when the 3 comes up? Answer: 5.', NOTES_BACK),
         "When a third kind comes up, start again with the tree in front of it. That passes all three of LeetCode's examples. Here, there are three trees of "
         "that kind, not one, and you'd return 4. The right answer is 5."),
        (build(HARD_COMMON, 'Hard example: fruits = [1,1,3,4,2,2,1]. The two most common kinds are apart. Answer: 3.', NOTES_COMMON),
         "Count each kind, and add up the two most common ones. That passes all three of LeetCode's examples, too. Here, the 3 and the 4 stand between those "
         "trees, and you'd return 5. The right answer is 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: fruits = [1,2,3,2,2]')
    finish(sc, 904, "Watch what happens when the 3 comes in: trees leave on the left until one kind is gone, and the others stay.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
