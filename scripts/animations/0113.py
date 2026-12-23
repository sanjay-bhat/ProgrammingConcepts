#!/usr/bin/env python3
"""#113 Path Sum II: one shared path that grows on the way down and shrinks on the way back up.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

LEVEL, TARGET = [5, 4, 8, 11, None, 13, 4, 7, 2, None, None, 5, 1], 22          # LeetCode example 1
SAMPLES = [((LEVEL, TARGET), [[5, 4, 11, 2], [5, 8, 4, 5]]), (([1, 2, 3], 5), []), (([1, 2], 0), [])]

# Hard examples (interactive page only). Notes are keyed by (kind, node index)
# and replace that frame's second caption line (held as a KEY moment).
# 1) Negative numbers. "The total is already past the target, so give up on this
#    branch" passes all three samples and loses two of the three answers here.
HARD1 = ([5, 4, 8, 1, 6, -3, 9, None, None, -5], 10)
HARD1_NOTES = {
    ('visit', 4): "We're 5 over the target. It's tempting to stop here, but a negative number further down can bring it back.",
    ('found', 9): "The -5 made up for it. A search that gives up at 'already too much' never gets this far.",
    ('visit', 2): "Over the target again, and this node still has children. Keep going.",
    ('done', None): "Giving up as soon as the total passes the target finds only [5, 4, 1].",
}
# 2) A node in the middle of the tree reaches the target exactly. Saving the
#    path whenever nothing is left, without checking for a leaf, passes all
#    three samples and adds a path that stops halfway here.
HARD2 = ([3, 4, 1, 2, -4, 3, 6, -2], 7)
HARD2_NOTES = {
    ('visit', 1): "Exactly 0 left, but 4 has children, so this isn't the end of a path. Don't save it.",
    ('found', 7): "The same path went on: 2 more, then 2 back. This time it ends at a leaf, so it counts.",
    ('done', None): "Without the leaf check, [3, 4] is added too. A path has to go all the way to a leaf.",
}


class TreeNode:
    def __init__(self, val, idx):
        self.val, self.idx, self.left, self.right = val, idx, None, None


def make_tree(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (l, r) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(l), nodes.get(r)
    return nodes[0]


def gives_up_past_target(root, target):
    """First attempt 1: turn back as soon as the total is over the target."""
    result = []

    def dfs(node, rem, path):
        if not node or rem - node.val < 0:
            return
        path = path + [node.val]
        if not node.left and not node.right and rem == node.val:
            result.append(path)
        dfs(node.left, rem - node.val, path)
        dfs(node.right, rem - node.val, path)
    dfs(root, target, [])
    return result


def no_leaf_check(root, target):
    """First attempt 2: save the path whenever nothing is left, leaf or not."""
    result = []

    def dfs(node, rem, path):
        if not node:
            return
        path = path + [node.val]
        if rem == node.val:
            result.append(path)
        dfs(node.left, rem - node.val, path)
        dfs(node.right, rem - node.val, path)
    dfs(root, target, [])
    return result


def trace(level, target):
    events, calls, seen = [], [], set()
    st = {'result': [], 'path': []}

    def rec(kind, node=None, rem=target):
        events.append(dict(kind=kind, node=node.idx if node else None, rem=rem, calls=list(calls), seen=set(seen),
                           path=list(st['path']), result=[list(r) for r in st['result']]))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def pathSum(self, root, targetSum: int) -> list[list[int]]:
            result, path = [], []
            st['result'], st['path'] = result, path
            rec('start')

            def dfs(node, rem):
                if not node: return
                rem -= node.val
                path.append(node.val)
                calls.append((node.idx, rem))
                seen.add(node.idx)
                rec('visit', node, rem)
                if not node.left and not node.right and rem == 0:
                    result.append(list(path))
                    rec('found', node, rem)
                dfs(node.left,  rem)
                dfs(node.right, rem)
                path.pop()
                calls.pop()
                rec('pop', node, rem)

            dfs(root, targetSum)
            rec('done')
            return result

    Solution().pathSum(make_tree(level), target)
    return events


def words(e, level, kids, seen, notes=None):
    cap, sub, hold = _words(e, level, kids, seen)
    if notes is not None:
        if (e['kind'], e['node']) in notes:
            return cap, notes[(e['kind'], e['node'])], (END if e['kind'] == 'done' else KEY)
        if hold == KEY:
            hold = STEP
    return cap, sub, hold


def _words(e, level, kids, seen):
    k, i, rem = e['kind'], e['node'], e['rem']
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return (f"Find every route from the root down to a leaf that adds up to {rem}.",
                "Carry how much is still needed. Each node on the way down takes its value off.", STEP)
    if k == 'visit':
        v = level[i]
        leaf = kids[i] == [None, None]
        over = 'exactly 0 left' if rem == 0 else (f"{rem} still needed" if rem > 0 else f"{-rem} over the target")
        if leaf and rem:
            return (f"Go down to {v}: {over}. It's a leaf, so this route doesn't work.", "", STEP)
        return (f"Go down to {v} and add it to the path: {over}.", "", STEP)
    if k == 'found':
        return (f"{level[i]} is a leaf and nothing is left, so {e['path']} is an answer. Save a COPY.",
                "The path is one list that we keep changing. Save the list itself, and every answer would end up empty."
                if first else "", KEY if first else STEP)
    if k == 'pop':
        back = 'nothing' if not e['path'] else str(e['path'])
        dup = first or ('after_found' not in seen and 'found' in seen)
        if 'found' in seen and 'after_found' not in seen:
            seen.add('after_found')
            return (f"Leave {level[i]} and take it off the path. The path is {back} again.",
                    "The saved copy didn't change. That's why it had to be a copy.", KEY)
        return (f"Leave {level[i]} and take it off the path. {'The path is empty again.' if not e['path'] else f'Back to {back}.'}",
                "Otherwise the next route would start with a node it never went through." if dup else "", STEP if dup else QUICK * 2)
    ans = e['result'] if e['result'] else 'no routes'
    return (f"Every leaf has been checked. Answer: {ans}.",
            "The path grew on the way down and shrank on the way up, so one list was enough.", END)


def build(level, target, notes=None):
    kids = TreeView.structure(level)
    sc = Scene('#113 Path Sum II: add on the way down, take off on the way up',
               f'targetSum = {target}. The number under a node is how much is still needed after it.', height=740)
    legend = [(ACTIVE, 'here now'), (style('good')[1], 'on the path'), (style('muted')[1], 'finished with')]
    seen = set()
    for e in trace(level, target):
        k, i = e['kind'], e['node']
        on = [c for c, _ in e['calls']]
        styles = {c: 'muted' for c in e['seen']}
        styles.update({c: 'good' for c in on})
        if on and k != 'found':
            styles[on[-1]] = 'active'
        labels = {c: str(r) for c, r in e['calls']}
        edges = {(a, b): 'good' for a, b in zip(on, on[1:])}
        pst = {j: 'window' for j in range(len(e['path']))}
        if k == 'found':
            pst = {j: 'good' for j in pst}
        elif k == 'visit':
            pst[len(e['path']) - 1] = 'active'
        chips = [(str(r), 'good') for r in e['result']]
        cap, sub, hold = words(e, level, kids, seen, notes)
        stack = [(f'dfs({level[c]})  needs {r}', None) for c, r in e['calls']]
        sc.frame([ArrayView(e['path'] or [None], pst, title='path', indices=False, cell=44),
                  ChipsView(chips, title='Saved answers', max_rows=1),
                  TreeView(level, styles=styles, labels=labels, edges=edges)],
                 cap, sub, hold, side=StackView(stack, 'Call stack', base='pathSum'),
                 counters={'answers': len(e['result'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, wrong, right, bad in (
            (HARD1, gives_up_past_target, [[5, 4, 1], [5, 4, 6, -5], [5, 8, -3]], [[5, 4, 1]]),
            (HARD2, no_leaf_check, [[3, 4, 2, -2], [3, 1, 3]], [[3, 4], [3, 4, 2, -2], [3, 1, 3]])):
        assert trace(*case)[-1]['result'] == right and wrong(make_tree(case[0]), case[1]) == bad
        for (lvl, t), want in SAMPLES:                                   # all three samples pass
            assert trace(lvl, t)[-1]['result'] == want and wrong(make_tree(lvl), t) == want
    return [(build(*HARD1, HARD1_NOTES),
             "Two of the three answers go past the target and come back with a negative number. Stop as soon as the "
             "total is too big and every sample passes, but here you find one route out of three."),
            (build(*HARD2, HARD2_NOTES),
             "3 + 4 is already 7, but 4 isn't a leaf. Skip the leaf check and every sample passes, but here [3, 4] "
             "gets added even though it stops halfway down.")]


def main():
    args = cli()
    sc = build(LEVEL, TARGET)
    finish(sc, 113, "Watch what happens after 2: the path is copied into the answers, and then 2 is taken off so the "
                    "same list can be used for the next route.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
