#!/usr/bin/env python3
"""#1199 Minimum Time to Build Blocks: build the tree of splits from the bottom up.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import heapq
import os
import sys
from functools import lru_cache
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 2, 3], 1                                              # LeetCode example 3
SAMPLES = [(([1], 1), 1), (([1, 2], 5), 7), (MAIN, 4)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (first, second) of a merge, or by the kind of step, and hold the frame.
# 1) One worker sends off a helper for each block.
HARD_CHAIN = [1, 2, 3, 3, 4, 5], 2
NOTES_CHAIN = {
    'start': "Six blocks with similar times. It would be a waste if only one worker did all the splitting.",
    (3, 3): "These two are smaller than the pair we just made. So a second pair starts next to the first one.",
    'done': "If one worker did all the splitting, the last blocks would wait for five splits. That takes 12.",
}
# 2) Pairing up neighbors once, round after round.
HARD_ROUNDS = [1, 2, 3, 4, 5, 14], 2
NOTES_ROUNDS = {
    'start': "One block takes much longer than all the others. Which one should it be paired with?",
    (4, 5): "Here the finished pair with a 4 goes together with the 5. The block with 14 has to be left alone for now.",
    (9, 14): "The long block comes in last. That puts it right at the top, after a single split.",
    'done': "If you pair 5 with 14 in the first round, the long block has to wait for two splits, and you'd get 18.",
}


def every_split(blocks, split):
    """The slow, certain answer: try every way to share the blocks between the two workers after each split."""
    @lru_cache(None)
    def best(group):
        if group & (group - 1) == 0:
            return blocks[group.bit_length() - 1]
        fastest, part = float('inf'), (group - 1) & group
        while part:
            fastest = min(fastest, split + max(best(part), best(group ^ part)))
            part = (part - 1) & group
        return fastest
    return best((1 << len(blocks)) - 1)


def one_helper_each(blocks, split):
    """First attempt: go through the sorted blocks, and always add the next one to the same tree."""
    total, *rest = sorted(blocks)
    for b in rest:
        total = max(total, b) + split
    return total


def in_rounds(blocks, split):
    """First attempt: sort once, then pair up neighbors, round after round."""
    row = sorted(blocks)
    while len(row) > 1:
        row = [max(row[i:i + 2]) + split if i + 1 < len(row) else row[i] for i in range(0, len(row), 2)]
    return row[0]


def trace(blocks, split):
    events = []
    want = every_split(tuple(blocks), split)
    kids, value, waiting = {}, {}, []                           # the drawing: nodes, and which of them are in the heap

    def node(v, under=()):
        n = len(value)
        value[n], kids[n] = v, list(under)
        waiting.append(n)
        return n

    def taken(v):
        n = next(n for n in waiting if value[n] == v)
        waiting.remove(n)
        return n

    def rec(kind, **kw):
        events.append(dict(kind=kind, heap=sorted((value[n], n) for n in waiting), kids=dict(kids), value=dict(value), **kw))

    for b in blocks:
        node(b)

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minBuildTime(self, blocks, split):
            heap = blocks[:]
            heapq.heapify(heap)
            rec('start')
            while len(heap) > 1:
                a = heapq.heappop(heap)
                b = heapq.heappop(heap)
                pair = taken(a), taken(b)                       # display only
                rec('take', a=a, b=b, pair=pair)
                heapq.heappush(heap, max(a, b) + split)
                new = node(max(a, b) + split, pair)             # display only
                rec('merge', a=a, b=b, pair=pair, new=new)
            rec('done')
            return heap[0]

    assert Solution().minBuildTime(blocks, split) == want
    return events


def layout(kids, root):
    """Places in the finished tree: x by the order of the blocks at the bottom, y by the number of splits above."""
    pos, blocks = {}, []

    def walk(n, depth):
        if not kids[n]:
            blocks.append(n)
            pos[n] = len(blocks) - 1, depth
            return
        for k in kids[n]:
            walk(k, depth + 1)
        pos[n] = sum(pos[k][0] for k in kids[n]) / 2, depth
    walk(root, 0)
    wide, deep = max(1, len(blocks) - 1), max(1, max(y for _, y in pos.values()))
    return {n: (0.04 + 0.92 * x / wide, y / deep) for n, (x, y) in pos.items()}


def words(e, blocks, split, note):
    k, left = e['kind'], len(e['heap'])
    if k == 'start':
        return (f"{len(blocks)} blocks. Each needs its own worker, and we start with only one. A split takes {split}.",
                note or "We plan it backwards: which two workers are the last ones to come from a split?", KEY)
    if k == 'done':
        v = e['heap'][0][0]
        return (f"Only one number is left, and that's the one worker we start with. The answer is {v}.",
                note or 'Read the tree from the top now: each fork is a split, and each block at the bottom gets a worker.', END)
    a, b = e['a'], e['b']
    if k == 'take':
        return (f"Take the two smallest numbers, {a} and {b}. They'll come from the same split.",
                'Whatever is quick to do can wait for the most splits.' if left + 2 == len(blocks) else '', STEP)
    v = e['value'][e['new']]
    return (f"The two work side by side, so only the slower one counts: {b}. Plus {split} for the split makes {v}.",
            note or (f"The {v} goes back in. From now on, it counts as one single task." if left > 1 else 'And that was the last pair.'), KEY)


def build(problem, subtitle, notes=None):
    blocks, split = problem
    events = trace(blocks, split)
    last = events[-1]
    pos = layout(last['kids'], last['heap'][0][1])
    names = {n: v for n, v in last['value'].items()}
    sc = Scene('#1199 Minimum Time to Build Blocks: the last split comes first', subtitle, side_width=270)
    legend = [(style('window')[1], 'block'), (style('gold')[1], 'split'), (ACTIVE, 'taken now')]
    merges, bottom = [], len(blocks)
    for e in events:
        k = e['kind']
        note = (notes or {}).get((e['a'], e['b']) if k == 'merge' else k, '')
        styles = {n: 'window' if n < bottom else 'gold' for n in e['value']}
        if k in ('take', 'merge'):
            styles.update({n: 'active' for n in e['pair']})
        if k == 'merge':
            styles[e['new']] = 'good'
            merges.append((f"{e['a']} and {e['b']}", f"{e['b']} + {split} = {e['value'][e['new']]}"))
        if k == 'done':
            styles[e['heap'][0][1]] = 'good'
        edges = [(n, c) for n, cs in e['kids'].items() for c in cs]
        lit = {(e['new'], c): 'active' for c in e['pair']} if k == 'merge' else {}
        tree = GraphView({n: pos[n] for n in e['value']}, edges, styles=styles, edge_styles=lit,
                         text={n: names[n] for n in e['value']}, height=286)
        chips = [(str(v), 'good' if k == 'merge' and n == e['new'] or k == 'done' else 'plain') for v, n in e['heap']]
        rows = [(*m, 'active') if k == 'merge' and i == len(merges) - 1 else m for i, m in enumerate(merges)]
        cap, sub, hold = words(e, blocks, split, note)
        sc.frame([tree, ChipsView(chips, 'Heap, smallest first', empty='(empty)')], cap, sub, hold, legend=legend,
                 side=MapView(rows, 'Pairs', headers=('taken', 'time needed'), empty='(none yet)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert every_split(tuple(a[0]), a[1]) == one_helper_each(*a) == in_rounds(*a) == want
    assert every_split(tuple(HARD_CHAIN[0]), HARD_CHAIN[1]) == 9 and one_helper_each(*HARD_CHAIN) == 12
    assert every_split(tuple(HARD_ROUNDS[0]), HARD_ROUNDS[1]) == 16 and in_rounds(*HARD_ROUNDS) == 18
    return [
        (build(HARD_CHAIN, 'Hard example: blocks = [1,2,3,3,4,5], split = 2. Answer: 9.', NOTES_CHAIN),
         "Sort the blocks, and always add the next one to the same tree. In other words: one worker splits off a helper for each block, the longest first. "
         "That passes all three of LeetCode's examples. Here it takes 12, because the helpers never split. If they do, it takes 9."),
        (build(HARD_ROUNDS, 'Hard example: blocks = [1,2,3,4,5,14], split = 2. Answer: 16.', NOTES_ROUNDS),
         "Sort once, and pair up neighbors round by round. That passes all three examples too. Here it pairs 5 with 14 right away, so the longest block sits "
         "below two splits and you get 18. The heap puts each new number back in its place, and the 14 stays alone until the end: 16."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: blocks = [1,2,3], split = 1')
    finish(sc, 1199, "Watch the pair with 1 and 2: together they need 3, and from then on they're treated like a single block that takes 3.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
