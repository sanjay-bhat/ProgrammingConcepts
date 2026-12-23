#!/usr/bin/env python3
"""#652 Find Duplicate Subtrees: every different subtree gets a number, and equal subtrees get the same one.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The numbers are shown as p1, p2 ... (pattern 1, pattern 2),
so that they can't be mixed up with the values in the nodes.
"""
import os
import sys
from collections import defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLES = [[1, 2, 3, 4, None, 2, 4, None, None, 4], [2, 1, 1], [2, 2, 2, 3, None, 3, None]]
SAMPLE = SAMPLES[0]                                             # LeetCode example 1
# Notes are keyed by (kind, position in the level-order list) or 'done', and hold the frame.
SAMPLE_NOTES = {
    ('again', 5): "We didn't have to look at the 4 below it again. Its number says it all.",
    ('more', 6): "It's in the answer already. Each kind is only needed once.",
}

# Hard examples (interactive page only), each breaking a first attempt that passes all three of LeetCode's examples.
# 1) Writing each subtree as text, without a sign for the empty places.
HARD_SIDES = [5, 1, 6, 2, None, 1, 2, None, None, None, 2]
NOTES_SIDES = {
    ('new', 1): "The 2 is on the left here.",
    ('look', 5): "This 1 has a 2 below it as well, but on the right. So the parts are in another order.",
    ('new', 5): "It's a new pattern. If you write both down as \"1, 2\", they look the same.",
    'done': "Without a sign for the empty places, you'd also report the 1 with its 2, but there are no two of the same kind.",
}
# 2) Writing each subtree as text in the order left, node, right.
HARD_ORDER = [4, 2, 8, 3, None, 3, 2, None, None, None, 2, 3]
NOTES_ORDER = {
    ('new', 1): "In the order left, node, right, this one would read: nothing, 3, nothing, 2, nothing.",
    ('new', 5): "This one would read: nothing, 3, nothing, 2, nothing. That's the same text, for a different subtree.",
    ('again', 6): "This is the real repeat: a 2 with a 3 on its left.",
    'done': "In the order left, node, right, you'd report the 3 with a 2 on its right, and miss the real repeat.",
}


class TreeNode:
    def __init__(self, val, idx):
        self.val, self.idx, self.left, self.right = val, idx, None, None


def make(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0]


def as_list(root):
    """LeetCode's level-order list."""
    out, q = [], [root]
    while q:
        n = q.pop(0)
        out.append(n.val if n else None)
        if n:
            q += [n.left, n.right]
    while out[-1] is None:
        out.pop()
    return out


def by_comparing(root):
    """The slow, certain answer: write out every subtree in full and count."""
    found = []

    def go(n):
        if n:
            found.append(as_list(n))
            go(n.left)
            go(n.right)
    go(root)
    return sorted((list(t) for t in {tuple(f) for f in found if found.count(f) > 1}), key=str)


def with_texts(root, write):
    """Both first attempts: turn each subtree into a text with write(value, left text, right text), and count the texts."""
    count, out = defaultdict(int), []

    def go(n):
        if n is None:
            return None
        text = write(n.val, go(n.left), go(n.right))
        count[text] += 1
        if count[text] == 2:
            out.append(as_list(n))
        return text
    go(root)
    return sorted(out, key=str)


def without_gaps(val, left, right):
    return ','.join(str(t) for t in (val, left, right) if t is not None)


def left_node_right(val, left, right):
    return f"{left or '#'},{val},{right or '#'}"


def trace(level):
    events, calls, number = [], [], {}

    def rec(kind, node, ids, count, result, **kw):
        events.append(dict(kind=kind, node=node and node.idx, calls=list(calls), number=dict(number), ids=dict(ids), count=dict(count),
                           result=[as_list(n) for n in result], picked=[n.idx for n in result], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findDuplicateSubtrees(self, root) -> list:
            ids = {}
            count = defaultdict(int)
            result = []

            def dfs(node):
                if not node:
                    return 0
                calls.append(node.idx)
                if node is root:
                    rec('start', node, ids, count, result)
                left = dfs(node.left)
                right = dfs(node.right)
                triple = (node.val, left, right)
                if left or right:
                    rec('look', node, ids, count, result, key=triple)
                fresh = triple not in ids
                if triple not in ids:
                    ids[triple] = len(ids) + 1
                    number[node.idx] = ids[triple]
                    rec('new', node, ids, {**count, ids[triple]: 1}, result, key=triple, sid=ids[triple])
                sid = ids[triple]
                number[node.idx] = sid
                count[sid] += 1
                if count[sid] == 2:
                    result.append(node)
                    rec('again', node, ids, count, result, key=triple, sid=sid)
                elif not fresh:
                    rec('more', node, ids, count, result, key=triple, sid=sid)
                calls.pop()
                return sid

            dfs(root)
            try:                                                # so the step is tied to the return line
                return result
            finally:
                rec('done', None, ids, count, result)

    got = Solution().findDuplicateSubtrees(make(level))
    assert sorted((as_list(n) for n in got), key=str) == by_comparing(make(level))
    return events


def part(n):
    return f'pattern {n}' if n else 'nothing'


def times(n):
    return {2: 'second', 3: 'third', 4: 'fourth', 5: 'fifth'}[n]


def words(e, level, notes, seen):
    k = e['kind']
    v = level[e['node']] if e['node'] is not None else None
    note = notes.get(k if k == 'done' else (k, e['node']))
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return "Start at the root, but do the children first.", "Every different subtree gets a pattern number, from the bottom up.", STEP
    _, left, right = e.get('key', (0, 0, 0))
    if k == 'look':
        return f"The {v} has {part(left)} on the left, and {part(right)} on the right.", note or ("These three parts describe the whole subtree." if first else ''), KEY if note else STEP
    leaf = not (left or right)
    if k == 'new':
        what = f"This {v} has nothing below it, and we haven't seen that yet." if leaf else "We haven't seen that yet."
        return f"{what} It's pattern {e['sid']}.", note or '', KEY if note else 1.6
    if k == 'again':
        what = f"Here's a {v} with nothing below it. That's" if leaf else "That's"
        return f"{what} pattern {e['sid']} for the second time, so it goes into the answer.", note or ("Two is the moment when we know that it repeats." if first else ''), KEY if note or first else STEP
    if k == 'more':
        what = f"Here's a {v} with nothing below it. That's" if leaf else "That's"
        return f"{what} pattern {e['sid']} for the {times(e['count'][e['sid']])} time. Nothing to add.", note or '', KEY if note else 1.6
    n = len(e['result'])
    return f"Finished. {n} pattern{'s' if n > 1 else ''} came up more than once.", notes.get('done') or "Each node took one lookup, however big its subtree was.", END


def build(level, subtitle, notes):
    sc = Scene('#652 Find Duplicate Subtrees: give every pattern a number', subtitle, side_width=290)
    legend = [(ACTIVE, 'we are here'), (style('window')[1], 'waiting for its children'), (style('good')[1], 'came up again'), (style('muted')[1], 'has its number')]
    kids = TreeView.structure(level)

    def below(i):
        return [] if i is None else [i] + below(kids[i][0]) + below(kids[i][1])
    seen = set()
    for e in trace(level):
        k, cur = e['kind'], e['node']
        styles = {i: 'muted' for i in e['number']}
        styles.update({i: 'window' for i in e['calls']})
        edges = {}
        same = [i for i, n in e['number'].items() if k in ('again', 'more') and n == e['sid']] if k != 'done' else \
               [i for i, n in e['number'].items() if e['count'][n] > 1]
        for i in same:
            for j in below(i):
                styles[j] = 'good'
                edges.update({(j, c): 'good' for c in kids[j] if c is not None})
        if cur is not None:
            styles[cur] = 'active'
        rows = []
        for (v, a, b), n in e['ids'].items():
            hot = k in ('new', 'again', 'more') and n == e['sid']
            rows.append((f'p{n}: {v}, {"p%d" % a if a else "-"}, {"p%d" % b if b else "-"}', f'x{e["count"].get(n, 0)}',
                         ('active' if k == 'new' else 'good') if hot else 'good' if k == 'done' and e['count'][n] > 1 else None))
        cap, sub, hold = words(e, level, notes, seen)
        tree = TreeView(level, styles=styles, edges=edges, labels={i: f'p{n}' for i, n in e['number'].items()}, rings=[(cur, ACTIVE)] if cur is not None else [])
        found = [(str(r).replace('None', 'null').replace(' ', ''), 'good') for r in e['result']]
        answer = ChipsView([('answer', 'muted')] + (found or [('nothing yet', 'plain')]))
        sc.frame([tree, answer], cap, sub, hold, side=MapView(rows, 'Patterns', headers=('value, left, right', 'seen'), empty='(none yet)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    n = None
    for lv in SAMPLES:                                          # both first attempts pass all of LeetCode's examples
        assert with_texts(make(lv), without_gaps) == with_texts(make(lv), left_node_right) == by_comparing(make(lv))
    assert by_comparing(make(HARD_SIDES)) == [[2]] and with_texts(make(HARD_SIDES), without_gaps) == [[1, n, 2], [2]]
    assert by_comparing(make(HARD_ORDER)) == [[2, 3], [3]] and with_texts(make(HARD_ORDER), left_node_right) == [[3, n, 2], [3]]
    return [(build(HARD_SIDES, 'Hard example: the same numbers, but one 2 is on the left and one is on the right.', NOTES_SIDES),
             "You can also write each subtree as text and count the texts. If you leave out the empty places, that passes all of LeetCode's examples. Here it "
             "says that the 1 with its 2 repeats. The answer is only the 2."),
            (build(HARD_ORDER, 'Hard example: two different subtrees that give the same text.', NOTES_ORDER),
             "What if you mark the empty places, but write the text in the order left, node, right? That passes all of LeetCode's examples too. Here two "
             "different subtrees get the same text. You'd report the wrong one, and miss the 2 with its 3.")]


def main():
    args = cli()
    sc = build(SAMPLE, 'Equal subtrees get the same number. p1 means pattern 1.', SAMPLE_NOTES)
    finish(sc, 652, "Watch the second 2: its left side is pattern 1, just like before, so one lookup shows that the whole subtree repeats.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
