#!/usr/bin/env python3
"""#106 Build Tree from Inorder + Postorder: read postorder from the back, and build the right side first.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The tree is the finished tree drawn
faintly from the start (it comes from running the solution first); nodes light
up as the recursion actually creates them.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

INO, POST = [9, 3, 15, 20, 7], [9, 15, 7, 20, 3]          # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, root value)
# and replace that frame's second caption line (held as a KEY moment).
# 1) A node with a left side and nothing on its right. "Nothing on the right, so
#    it's a leaf: return it" passes both samples and loses three nodes here.
HARD1 = ([5, 1, 2, 3, 6, 8, 9, 10], [5, 2, 1, 3, 8, 10, 9, 6])
HARD1_NOTES = {
    ('root', 9): "Values on both sides here. So far this looks just like the sample.",
    ('root', 3): "Nothing on the right of 3, but 5, 1 and 2 are on its left. It isn't a leaf, so don't stop here.",
    ('root', 1): "The right call for 3 found an empty range and used up no value, so the counter was still on 1.",
    ('done', None): "Treating 'nothing on the right' as a leaf returns [6, 3, 9, null, null, 8, 10]: 1, 5 and 2 are gone.",
}
# 2) A LEFT child with children of its own. A version without the shared counter
#    has to work out where the left root sits. Counting the right side up to the
#    end of the whole list, not the end of the range, passes both samples and
#    runs off the list here.
HARD2 = ([8, 1, 2, 3, 7, 5], [1, 8, 3, 2, 5, 7])
HARD2_NOTES = {
    ('root', 7): "This range is the whole list, so the end of the range and the end of the list are the same place.",
    ('root', 2): "Now the range stops at position 3. One value, 3, is on the right of 2. Count to the end of the list and you get 3.",
    ('root', 8): "The counter walked here by itself: 2, then 3 for its right side, then 8. Nothing had to be measured.",
    ('done', None): "Counting the right side of 2 to the end of the list jumps too far back and reads outside the list.",
}


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right


def no_right_means_leaf(inorder, postorder):
    """First attempt 1: a node with nothing on its right is returned as a leaf."""
    where = {v: i for i, v in enumerate(inorder)}
    at = [len(postorder) - 1]

    def build(start, end):
        if start > end:
            return None
        node = TreeNode(postorder[at[0]])
        at[0] -= 1
        pos = where[node.val]
        if pos == end:
            return node
        node.right = build(pos + 1, end)
        node.left = build(start, pos - 1)
        return node

    return build(0, len(inorder) - 1)


def counts_to_list_end(inorder, postorder):
    """First attempt 2: no shared counter; the left root's place comes from the
    size of the right side, measured to the end of the list, not of the range."""
    where = {v: i for i, v in enumerate(inorder)}
    last = len(inorder) - 1

    def build(start, end, at):
        if start > end:
            return None
        node = TreeNode(postorder[at])
        pos = where[node.val]
        right_size = last - pos
        node.right = build(pos + 1, end, at - 1)
        node.left = build(start, pos - 1, at - 1 - right_size)
        return node

    return build(0, last, last)


def as_list(root):
    """The tree in LeetCode's level-order form."""
    out, q = [], [root]
    while q:
        n = q.pop(0)
        out.append(n.val if n else None)
        if n:
            q += [n.left, n.right]
    while out[-1] is None:
        out.pop()
    return out


def trace(INO, POST):
    events, calls, made = [], [], []

    def rec(kind, **kw):
        events.append(dict(kind=kind, calls=[tuple(c) for c in calls], made=list(made), **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def buildTree(self, inorder: list[int], postorder: list[int]):
            in_map     = {v: i for i, v in enumerate(inorder)}
            post_index = [len(postorder) - 1]
            rec('start', nxt=post_index[0])

            def build(in_start, in_end):
                if in_start > in_end:
                    rec('empty', rng=(in_start, in_end), nxt=post_index[0])
                    return None
                root_val        = postorder[post_index[0]]
                post_index[0]  -= 1
                in_root         = in_map[root_val]
                node            = TreeNode(root_val)
                calls.append((root_val, in_start, in_end))
                made.append(root_val)
                rec('root', rng=(in_start, in_end), root=root_val, in_root=in_root, nxt=post_index[0])
                node.right      = build(in_root + 1, in_end)
                if in_root < in_end:
                    rec('right', rng=(in_start, in_end), root=root_val, in_root=in_root, nxt=post_index[0])
                node.left       = build(in_start,    in_root - 1)
                if in_start < in_root:
                    rec('left', rng=(in_start, in_end), root=root_val, in_root=in_root, nxt=post_index[0])
                calls.pop()
                return node

            return build(0, len(inorder) - 1)

    root = Solution().buildTree(INO, POST)
    out = as_list(root)
    rec('done', level=out, nxt=-1)
    return events, out


def words(e, POST, notes=None):
    cap, sub, hold = _words(e, POST)
    if notes is not None:
        key = (e['kind'], e.get('root'))
        if key in notes:
            return cap, notes[key], (END if e['kind'] == 'done' else KEY)
        if hold == KEY:
            hold = STEP                    # pause only where a note says why
    return cap, sub, hold


def count(k):
    return f"{k} value{'' if k == 1 else 's'}"


def _words(e, POST):
    k = e['kind']
    if k == 'start':
        back = ', '.join(map(str, POST[::-1]))
        return (f"Postorder puts the root last, so read it from the back: {back}.",
                "Backwards, it goes root, then the whole right side, then the whole left side.", STEP)
    if k == 'root':
        r, ir, (s, end) = e['root'], e['in_root'], e['rng']
        left, right = ir - s, end - ir
        if not left and not right:
            return (f"The counter gives {r}, the only value in its range. It's a leaf.",
                    "Both of its child ranges will be empty.", STEP)
        if len(e['made']) == 1:
            nxt = POST[e['nxt']]
            if right:
                return (f"The last value, {r}, is the root. Inorder puts {count(left)} on its left and {count(right)} on its right.",
                        f"The counter moves back to {nxt}, and {nxt} is on the right. So the right side has to be built first.", KEY)
            return (f"The last value, {r}, is the root. Inorder puts {count(left)} on its left and nothing on its right.",
                    f"The counter moves back to {nxt}.", STEP)
        return (f"The counter gives {r}. In its range, {count(left)} on the left and {count(right)} on the right.",
                "Same again: right side first, then left." if right else "The right side is empty, so the next value belongs to the left side.", STEP)
    if k == 'empty':
        return ("Empty range: no node here, and the counter doesn't move.", "", QUICK * 1.6)
    if k == 'right':
        r, ir, (s, end) = e['root'], e['in_root'], e['rng']
        if s < ir:
            nxt = POST[e['nxt']]
            return (f"The right side of {r} is built. It used up exactly {count(end - ir)}.",
                    f"So the counter now sits on {nxt}, the root of the left side. Nobody had to work out where that was.",
                    KEY if len(e['calls']) == 1 else STEP)
        return (f"The right side of {r} is built, and there's nothing on its left.", "", STEP)
    if k == 'left':
        return (f"The left side of {e['root']} is built too, so this subtree is finished.", "", QUICK * 2)
    return (f"Built: {e['level']}.".replace('None', 'null'),
            "Each value was read once and looked up once: O(n) time.", END)


def build(INO, POST, notes=None):
    events, final = trace(INO, POST)
    idx = {v: i for i, v in enumerate(final) if v is not None}
    kids = TreeView.structure(final)
    parent = {c: p for p, cs in kids.items() for c in cs if c is not None}
    sc = Scene('#106 Inorder + Postorder: read from the back, right side first',
               'Gold = root, pink = its right side, blue = its left side. Grey postorder values are used up.', height=740)
    legend = [(ACTIVE, 'root just found'), (style('good')[1], 'node created'), (style('muted')[1], 'not built yet')]
    for e in events:
        k, nxt = e['kind'], e['nxt']
        pst = {j: 'muted' for j in range(nxt + 1, len(POST))}
        ist, ptr_i, win, rings = {}, {}, e.get('rng'), []
        if 'root' in e:
            (s, end), ir = e['rng'], e['in_root']
            ist = {ir: 'gold', **{j: 'window' for j in range(s, ir)}, **{j: 'region2' for j in range(ir + 1, end + 1)}}
            ptr_i = {'root': ir}
            rings = [(idx[e['root']], ACTIVE)]
            if k == 'root':
                pst[nxt + 1] = 'gold'
        styles = {i: 'muted' for i in kids}
        styles.update({idx[v]: 'good' for v in e['made']})
        edges = {(parent[idx[v]], idx[v]): 'good' for v in e['made'] if idx[v] in parent}
        stack = [(f'build({s}, {t})  root {v}', None) for v, s, t in e['calls']]
        if k == 'empty':
            stack.append((f'build({win[0]}, {win[1]})  empty', 'muted'))
        cap, sub, hold = words(e, POST, notes)
        sc.frame([ArrayView(POST, styles=pst, pointers={'next': nxt} if nxt >= 0 else {}, title='postorder', cell=46),
                  ArrayView(INO, styles=ist, pointers=ptr_i, window=win if win and win[0] <= win[1] else None,
                            title='inorder  ', cell=46),
                  TreeView(final, styles=styles, edges=edges, rings=rings)],
                 cap, sub, hold, side=StackView(stack, 'Call stack', base='buildTree'),
                 counters={'nodes built': len(e['made'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for wrong in (no_right_means_leaf, counts_to_list_end):
        assert as_list(wrong(INO, POST)) == trace(INO, POST)[1] and as_list(wrong([-1], [-1])) == [-1]   # samples pass
    assert trace(*HARD1)[1] == [6, 3, 9, 1, None, 8, 10, 5, 2]
    assert as_list(no_right_means_leaf(*HARD1)) == [6, 3, 9, None, None, 8, 10]
    assert trace(*HARD2)[1] == [7, 2, 5, 8, 3, None, None, None, 1]
    try:
        counts_to_list_end(*HARD2)
        raise AssertionError('expected to run off the list')
    except IndexError:
        pass
    return [(build(*HARD1, HARD1_NOTES),
             "3 has a whole subtree on its left and nothing on its right. Stop at 'nothing on the right, so it's a "
             "leaf' and both samples pass, but three nodes of this tree disappear."),
            (build(*HARD2, HARD2_NOTES),
             "2 is a left child with children of its own. If you replace the counter with arithmetic and count its right "
             "side to the end of the list, both samples pass and this one crashes. The counter needs no arithmetic.")]


def main():
    args = cli()
    sc = build(INO, POST)
    finish(sc, 106, "Watch the counter after 3 is used: the next value back is 20, which belongs on the right. "
                    "That's why the right side has to be built before the left.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
