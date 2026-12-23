#!/usr/bin/env python3
"""#98 Validate BST: every node must fit the (lo, hi) range handed down by ALL its ancestors.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The tree is the notebook's scenario 2,
where 6 passes a parent-only check (6 < 15) but breaks its grandparent's rule.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'          # the input isn't one of LeetCode's examples, or adds to one

LEVEL = [10, 5, 15, None, None, 6, 20]

# Hard examples (interactive page only). Notes are keyed by (kind, node index)
# and replace that frame's second caption line (held as a KEY moment).
# 1) An ancestor holding 0. Starting with "no limit" as None and testing
#    `if lo and node.val <= lo` treats a limit of 0 as no limit at all: both
#    LeetCode samples pass, and this invalid tree comes back valid.
HARD1 = [0, -6, 8, -9, -2, -3, 12]
HARD1_NOTES = {
    ('pass', 0): "The root is 0, so 0 becomes a real limit for both sides. Keep an eye on it.",
    ('pass', 1): "The ceiling here is 0. Written as 'if hi and ...', that check is skipped: 0 counts as false.",
    ('pass', 2): "On this side 0 is the floor, for 8 and for everything under it.",
    ('fail', 5): "-3 < 8 suits its parent, but the floor is 0. 'if lo and ...' skips a floor of 0 and lets it through.",
    ('done', None): "'if lo and node.val <= lo' answers true. Use infinities, or test 'lo is not None'.",
}
# 2) A repeat of the root, two levels down. Writing < and > where the rule needs
#    <= and >= passes both samples and calls this tree valid.
HARD2 = [10, 5, 15, 3, 7, 12, 20, None, None, 6, 10]
HARD2_NOTES = {
    ('pass', 1): "Everything under 5 still has to stay below the root's 10. Not equal to it: below it.",
    ('pass', 4): "7's right child has to fit (7, 10). The 10 comes from the root, two levels further up.",
    ('fail', 10): "It's equal to the ceiling, and a BST doesn't allow repeats. '>' instead of '>=' would accept it.",
    ('done', None): "With '<' and '>' instead of '<=' and '>=' this answers true: the second 10 slips in.",
}


def truthy_bounds(node, lo=None, hi=None):
    """First attempt 1: None means 'no limit', tested with plain truthiness."""
    if not node:
        return True
    if lo and node.val <= lo:
        return False
    if hi and node.val >= hi:
        return False
    return truthy_bounds(node.left, lo, node.val) and truthy_bounds(node.right, node.val, hi)


def allows_equal(node, lo=float('-inf'), hi=float('inf')):
    """First attempt 2: a value equal to a limit is accepted."""
    if not node:
        return True
    if node.val < lo or node.val > hi:
        return False
    return allows_equal(node.left, lo, node.val) and allows_equal(node.right, node.val, hi)


class TreeNode:
    def __init__(self, val, idx):
        self.val, self.idx, self.left, self.right = val, idx, None, None


def make_tree(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (l, r) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(l), nodes.get(r)
    return nodes[0]


def b(x):
    return '-∞' if x == float('-inf') else ('+∞' if x == float('inf') else str(x))


def trace(level):
    events, calls, verdict, rng = [], [], {}, {}

    def rec(kind, **kw):
        events.append(dict(kind=kind, calls=[list(c) for c in calls], verdict=dict(verdict),
                           rng=dict(rng), **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def isValidBST(self, root) -> bool:
            def validate(node, lo, hi):
                if not node:
                    rec('null', parent=calls[-1][0], lo=lo, hi=hi)
                    return True
                calls.append([node.idx, lo, hi, None])
                rng[node.idx] = (lo, hi)
                if node.val <= lo or node.val >= hi:
                    verdict[node.idx] = False; calls[-1][3] = False
                    rec('fail', node=node.idx, lo=lo, hi=hi); calls.pop()
                    return False
                verdict[node.idx] = True
                rec('pass', node=node.idx, lo=lo, hi=hi)
                ans = validate(node.left, lo, node.val) and \
                    validate(node.right, node.val, hi)
                calls[-1][3] = ans
                rec('return', node=node.idx, ans=ans); calls.pop()
                return ans

            return validate(root, float('-inf'), float('inf'))

    rec('start')
    ans = Solution().isValidBST(make_tree(level))
    rec('done', ans=ans)
    return events


def words(e, LEVEL, notes=None):
    cap, sub, hold = _words(e, LEVEL)
    if notes is not None and (e['kind'], e.get('node')) in notes:
        sub, hold = notes[(e['kind'], e.get('node'))], (END if e['kind'] == 'done' else KEY)
    return cap, sub, hold


def _words(e, LEVEL):
    k = e['kind']
    main = LEVEL == [10, 5, 15, None, None, 6, 20]
    v = LEVEL[e['node']] if 'node' in e else None
    if k == 'start':
        return ("Each node must lie strictly inside a range (lo, hi) set by all its ancestors.",
                "The root has no limits. Going left caps the range; going right raises its floor.", STEP)
    if k == 'pass':
        lo, hi = b(e['lo']), b(e['hi'])
        if e['node'] == 2 and main:
            return (f"15 is inside ({lo}, {hi}): fine. Its children get ({lo}, 15) and (15, {hi}).",
                    "The 10 from the root is still in force: anything under 15 must be above 10.", KEY)
        return (f"{v} is inside ({lo}, {hi}): fine.",
                f"Left child gets ({lo}, {v}); right child gets ({v}, {hi}).", STEP)
    if k == 'null':
        return (f"An empty child of {LEVEL[e['parent']]}: nothing there to break a rule.", "", QUICK)
    if k == 'fail':
        broken = f"not above {b(e['lo'])}" if v <= e['lo'] else f"not below {b(e['hi'])}"
        return (f"{v} must be inside ({b(e['lo'])}, {b(e['hi'])}), and {v} is {broken}. Invalid.",
                "6 < 15 passes a parent-only check. The range remembers the grandparent's rule.", KEY)
    if k == 'return':
        if e['ans']:
            return (f"Everything under {v} checks out: return true.", "", STEP)
        return (f"{v} got false from below, so it returns false at once.",
                "'and' stops at the first false: 20 is never checked." if main else
                "'and' stops at the first false, so nothing further right is checked.", STEP)
    return (f"isValidBST returns {str(e['ans']).lower()}.",
            "Each node was checked once against its range: O(n), stopping at the first failure.", END)


def build(LEVEL, notes=None):
    sc = Scene('#98 Validate BST: carry the (lo, hi) range down',
               'Under each node: the range it had to fit when it was checked.')
    legend = [(ACTIVE, 'current call'), (style('window')[1], 'waiting'),
              (style('good')[1], 'inside its range'), (style('bad')[1], 'outside its range')]
    kids = TreeView.structure(LEVEL)
    parent = {c: p for p, cs in kids.items() for c in cs if c is not None}
    for e in trace(LEVEL):
        styles = {i: ('good' if ok else 'bad') for i, ok in e['verdict'].items()}
        waiting = [c[0] for c in e['calls']]
        for i in waiting:
            if e['verdict'].get(i):
                styles[i] = 'window'
        if e['kind'] == 'done':
            styles.update({i: 'muted' for i in kids if i not in e['verdict']})
        cur = e.get('node', e.get('parent'))
        rings = [(cur, ACTIVE)] if cur is not None and e['kind'] != 'done' else []
        edges = {(parent[i], i): 'active' for i in waiting if i in parent}
        labels = {i: f'({b(lo)}, {b(hi)})' for i, (lo, hi) in e['rng'].items()}
        stack = []
        for i, lo, hi, res in e['calls']:
            stack.append((f'validate({LEVEL[i]}, {b(lo)}, {b(hi)})' + ('' if res is None else f' = {str(res).lower()}'),
                          None if res is None else ('good' if res else 'bad')))
        if e['kind'] == 'null':
            stack.append((f'validate(empty, {b(e["lo"])}, {b(e["hi"])}) = true', 'muted'))
        cap, sub, hold = words(e, LEVEL, notes)
        sc.frame(TreeView(LEVEL, styles=styles, labels=labels, edges=edges, rings=rings),
                 cap, sub, hold, side=StackView(stack, 'Call stack', base='isValidBST'),
                 counters={'answer': str(e['ans']).lower() if e['kind'] == 'done' else '?'}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, wrong in ((HARD1, truthy_bounds), (HARD2, allows_equal)):
        assert trace(level)[-1]['ans'] is False and wrong(make_tree(level)) is True
        assert wrong(make_tree([2, 1, 3])) and not wrong(make_tree([5, 1, 4, None, None, 3, 6]))   # samples pass
    return [(build(HARD1, HARD1_NOTES),
             "The root is 0, and -3 sits in its right subtree. Test the limits with 'if lo and ...' and a "
             "limit of 0 is ignored, so this invalid tree comes back valid. Watch -3 meet the range (0, 8)."),
            (build(HARD2, HARD2_NOTES),
             "A second 10 hides two levels under the root's 10. Its range is (7, 10), and 10 isn't below 10. "
             "Compare with '>' instead of '>=' and the repeat is accepted.")]


def main():
    args = cli()
    sc = build(LEVEL)
    finish(sc, 98, "Watch 6: it's smaller than its parent 15, which looks fine, but its range is (10, 15) "
                   "because it's in 10's right subtree, and 6 isn't above 10.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
