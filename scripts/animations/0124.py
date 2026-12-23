#!/usr/bin/env python3
"""#124 Binary Tree Maximum Path Sum: each node records the path that bends at it,
and passes only one side up to its parent.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The tree is LeetCode's example 2,
where the best path (15-20-7) never touches the root.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

LEVEL = [-10, 9, 20, None, None, 15, 7]   # LeetCode example 2

# Hard examples (interactive page only). Notes are keyed by (kind, node value) or
# 'start' / 'done' and replace that frame's second caption line, or both lines if it's a
# pair (held as a KEY moment).
# 1) A fork two levels down, on the way to a best path that bends at the root. Passing the
#    bent total up lets the root extend 7-11-2, which has three ends: it says 50. Answer: 48.
HARD1 = [5, 4, 8, 11, None, 13, -6, 7, 2]
HARD1_NOTES = {
    'start': ("Each node finds the best path that bends at it, then passes one side up to its parent.",
              "Watch what 11 hands up. It has two good sides, and only one of them may go."),
    ('bend', 11): "7 - 11 - 2 is a real path worth 20, the best so far. Recording it is right. Passing it up isn't.",
    ('return', 11): "It passes up 18, not 20. The 2 is left behind, because 4 is about to extend this path.",
    ('return', -6): "Going down to -6 would only make a path worse, so its parent will count this side as 0.",
    ('bend', 8): "The -6 side is counted as 0. The path simply stops at 8 instead of going down there.",
    ('bend', 5): "The best path runs 7, 11, 4, 5, 8, 13. Had 11 passed up its bent total, this would say 50.",
    'done': ("maxPathSum returns 48: the path 7 - 11 - 4 - 5 - 8 - 13.",
             "Passing bent totals up gives 50, but that shape has three ends, so it isn't a path."),
}
# 2) Every value is negative and the best single node has children. Starting the best at 0
#    answers 0; keeping negative sides sinks -3 to -12 and answers -4. Answer: -3.
HARD2 = [-8, -3, -6, -5, -4, None, -9]
HARD2_NOTES = {
    'start': ("Every value is negative, and a path needs at least one node.",
              "So the answer has to be negative too. Zero isn't the total of any path here."),
    ('bend', -5): "The best started at minus infinity, so even -5 beats it. Had it started at 0, nothing here ever would.",
    ('bend', -3): "Both sides are negative, so both count as 0 and -3 stands alone. Adding them would sink it to -12.",
    ('return', -3): "The sides can be dropped, but -3 itself can't: every path through a node includes that node.",
    'done': ("maxPathSum returns -3: the single node -3.",
             "Starting the best at 0 would say 0, and keeping negative sides would say -4."),
}


class TreeNode:
    def __init__(self, val, idx):
        self.val, self.idx, self.left, self.right = val, idx, None, None


def make(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (l, r) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(l), nodes.get(r)
    return nodes[0]


def trace(level):
    events, calls, up = [], [], {}
    st = {'best': None}

    def rec(kind, **kw):
        events.append(dict(kind=kind, calls=[list(c) for c in calls], up=dict(up), best=st['best'], **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def maxPathSum(self, root) -> int:
            self.ans = float('-inf')

            def dfs(node):
                if not node:
                    rec('null', parent=calls[-1][0])
                    return 0
                calls.append([node.idx, None, None])
                rec('enter', node=node.idx)
                left = max(0, dfs(node.left))
                calls[-1][1] = left
                right = max(0, dfs(node.right))
                calls[-1][2] = right
                old = self.ans
                self.ans = max(self.ans, node.val + left + right)
                st['best'] = self.ans
                rec('bend', node=node.idx, left=left, right=right, bend=node.val + left + right,
                    improved=self.ans != old, old=old)
                try:
                    return node.val + max(left, right)
                finally:                                   # recorder only
                    up[node.idx] = node.val + max(left, right)
                    rec('return', node=node.idx, left=left, right=right, ret=up[node.idx])
                    calls.pop()
            dfs(root)
            return self.ans

    rec('start')
    ans = Solution().maxPathSum(make(level))
    rec('done', ans=ans)
    return events


def words(e, LEVEL, notes=None):
    k = e['kind']
    v = LEVEL[e['node']] if 'node' in e else None
    cap, sub, hold = _words(e, LEVEL, notes is None)
    note = (notes or {}).get(k if v is None else (k, v))
    if note:
        cap, sub = note if isinstance(note, tuple) else (cap, note)
        hold = END if k == 'done' else KEY
    return cap, sub, hold


def _words(e, LEVEL, standard):
    k = e['kind']
    v = LEVEL[e['node']] if 'node' in e else None
    if k == 'start':
        return ("Each node answers two questions: the best path that bends here,",
                "and the best path that keeps going up to its parent, which can only use one side.", STEP)
    if k == 'enter':
        return (f"dfs({v}): ask both children first. It can't answer until they do.", "", QUICK * 2)
    if k == 'null':
        return (f"An empty child of {LEVEL[e['parent']]} adds nothing: return 0.", "", QUICK)
    if k == 'bend':
        L, R, b = e['left'], e['right'], e['bend']
        if not standard:
            total = f"Bend at {v}: {L} + {f'({v})' if v < 0 else v} + {R} = {b}."
            return (f"{total} New best = {b}." if e['improved'] else f"{total} Best stays {e['best']}.", "", STEP)
        if v == 20:
            return (f"Bend at 20: {L} + 20 + {R} = {b}. That beats {e['old']}, so best = {b}.",
                    "This path uses both sides of 20. It's recorded, but it will never be passed up.", KEY)
        if v == -10:
            return (f"Bend at the root: {L} + (-10) + {R} = {b}. That's less than 42, so best stays 42.",
                    "The best path never has to touch the root.", KEY)
        if e['improved']:
            extra = "A side that summed to less than 0 would be counted as 0: stop instead." if v == 9 else ""
            return (f"Bend at {v}: {L} + {v} + {R} = {b}. New best = {b}.", extra, STEP)
        return (f"Bend at {v}: {L} + {v} + {R} = {b}. Not better than {e['best']}.", "", STEP)
    if k == 'return':
        L, R, r = e['left'], e['right'], e['ret']
        if not standard and e['node'] == 0:
            return (f"The root returns {r}, but nobody is waiting for it.", "", STEP)
        if standard and v == 20:
            return (f"20 passes up 20 + max(15, 7) = {r}, not 42.",
                    "Its parent will extend this path, and a path that used both sides would fork.", KEY)
        if standard and v == -10:
            return (f"The root returns {r}, but nobody is waiting for it.", "", STEP)
        return (f"{v} passes up {v} + max({L}, {R}) = {r}.", "", STEP)
    return (f"maxPathSum returns {e['ans']}: the path 15 - 20 - 7.",
            "Each node was visited once and did a few additions: O(n).", END)


def build(LEVEL, subtitle, notes=None):
    sc = Scene('#124 Max Path Sum: bend here, or pass one side up',
               subtitle)
    legend = [(ACTIVE, 'current call'), (style('window')[1], 'waiting for children'),
              (style('good')[1], 'best bend so far'), (style('muted')[1], 'finished')]
    kids = TreeView.structure(LEVEL)
    parent = {c: p for p, cs in kids.items() for c in cs if c is not None}
    best_node = None
    for e in trace(LEVEL):
        if e['kind'] == 'bend' and e['improved']:
            best_node = e['node']
        styles = {i: 'muted' for i in e['up']}
        waiting = [c[0] for c in e['calls']]
        for i in waiting:
            styles[i] = 'window'
        if best_node is not None:
            styles[best_node] = 'good'
        cur = e.get('node', e.get('parent'))
        rings = [(cur, ACTIVE)] if cur is not None and e['kind'] != 'done' else []
        edges = {(parent[i], i): 'active' for i in waiting if i in parent}
        if e['kind'] in ('bend', 'done') or (e['kind'] == 'return' and best_node is not None):
            if best_node is not None:
                for c in kids[best_node]:
                    if c is not None and e['up'].get(c, 0) > 0:
                        edges[(best_node, c)] = 'good'
        labels = {i: f'up {r}' for i, r in e['up'].items()}
        if e['kind'] == 'bend':
            labels[e['node']] = f'bend {e["bend"]}'
        stack = []
        for i, L, R in e['calls']:
            s = f'dfs({LEVEL[i]})'
            if L is not None:
                s += f'  left={L}'
            if R is not None:
                s += f' right={R}'
            stack.append(s)
        if e['kind'] == 'null':
            stack.append(('dfs(empty) = 0', 'muted'))
        cap, sub, hold = words(e, LEVEL, notes)
        best = '-∞' if e['best'] is None else e['best']
        sc.frame(TreeView(LEVEL, styles=styles, labels=labels, edges=edges, rings=rings),
                 cap, sub, hold, side=StackView(stack, 'Call stack', base='maxPathSum'),
                 counters={'best': best}, legend=legend)
    return sc


def first_try(root, bent_up=False, clamp=True, start=float('-inf')):
    """The notebook's code with one common slip switched on."""
    best = start

    def dfs(node):
        nonlocal best
        if not node:
            return 0
        left, right = dfs(node.left), dfs(node.right)
        if clamp:
            left, right = max(0, left), max(0, right)
        best = max(best, node.val + left + right)
        return node.val + (left + right if bent_up else max(left, right))
    dfs(root)
    return best


def prove():
    """The slips pass LeetCode's samples and get the hard examples wrong."""
    for lv, ans in (([1, 2, 3], 6), (LEVEL, 42)):
        for slip in (dict(bent_up=True), dict(clamp=False), dict(start=0)):
            assert first_try(make(lv), **slip) == trace(lv)[-1]['ans'] == ans
    assert trace(HARD1)[-1]['ans'] == 48 and first_try(make(HARD1), bent_up=True) == 50
    assert trace(HARD2)[-1]['ans'] == -3
    assert first_try(make(HARD2), start=0) == 0 and first_try(make(HARD2), clamp=False) == -4


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(HARD1, 'Hard example: a node with two good sides, deep inside the best path.', HARD1_NOTES),
             "Pass the bent total up from 11 and both of LeetCode's samples still pass, but here the root builds "
             "a shape with three ends and says 50. The best real path is worth 48."),
            (build(HARD2, 'Hard example: every value is negative.', HARD2_NOTES),
             "Every value is negative. Start the best at 0 and you get 0; keep negative sides and you get -4. "
             "The best path is the single node -3.")]


def main():
    args = cli()
    sc = build(LEVEL, 'Tag under a node: what it passed up to its parent. Green: where the best path bends.')
    finish(sc, 124, "Watch node 20: it records the bent path 15 + 20 + 7 = 42 as the best, "
                    "but passes only 35 up, because its parent can extend just one side.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
