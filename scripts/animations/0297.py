#!/usr/bin/env python3
"""#297 Serialize and Deserialize Binary Tree: a preorder walk that writes `null`
for every empty slot, then the same walk run backwards with one shared cursor.

The trace comes from running the notebook's Python Codec with a recorder added;
the algorithm lines are unchanged. The tree is LeetCode's example 1.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

LEVEL = [1, 2, 3, None, None, 4, 5]   # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, tokens written so far)
# while writing, (kind, token position) while reading, or 'start' / 'serialized' / 'done',
# and replace that frame's second caption line, or both lines if it's a pair (held as a
# KEY moment).
# 1) Two-digit and negative values. Gluing the tokens together and reading one character at
#    a time crashes on the 12, and using -1 to mean "empty" loses the real -1 and gives back
#    just [12]. Both pass LeetCode's samples.
HARD1 = [12, -1, 7, None, None, None, -34]
HARD1_NOTES = {
    'start': "The values here have two digits or a minus sign, and one of them is -1.",
    ('ser_node', 2): "A real -1. If -1 were also the marker for an empty slot, nobody could tell the two apart.",
    'serialized': ("Done: 12,-1,null,null,7,null,-34,null,null. The commas keep each value in one piece.",
                   "Without them it would start 12-1, and a reader taking one character at a time sees a 1, then a 2, then a minus."),
    ('de_node', 0): "The whole token 12 comes out at once, because the text was split at the commas.",
    ('de_node', 1): "This is a value and not a marker, so it gets a node, and two more tokens will fill its slots.",
    ('de_node', 6): "The minus sign and both digits arrive together as one token.",
    'done': "Reading one character at a time would have crashed, and -1 as the empty marker would have returned only the 12.",
}
# 2) Three 5s. Sending the preorder and inorder lists and rebuilding from those works only
#    when every value is different: it passes LeetCode's samples and returns a chain here.
HARD2 = [5, 5, 3, None, 5]
HARD2_NOTES = {
    'start': "Three of the four nodes hold a 5, so a value can't tell you which node you're looking at.",
    ('ser_null', 3): "This null says that the second 5 has nothing on its left. No list of plain values records that.",
    'serialized': ("Done: 4 values and 5 nulls. The nulls carry the shape, so equal values don't matter.",
                   "Listed in preorder and inorder, this tree gives 5, 5, 5, 3 both times, and so does a straight chain to the right."),
    ('de_null', 2): "The empty slot comes back exactly where it was, so the next 5 has to go on the right.",
    ('de_node', 3): "The third 5 hangs on the right of the second. From the two plain lists you could only guess that.",
    'done': "Rebuilding from preorder and inorder lists would have returned one long chain to the right.",
}


class TreeNode:
    def __init__(self, x, idx=None):
        self.val, self.idx, self.left, self.right = x, idx, None, None


def make(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (l, r) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(l), nodes.get(r)
    return nodes[0]


def to_level(root, kids=None):
    """Level-order list of a (partly built) tree plus {id(node): index} for styling.
    kids: optional {id(node): [left, right]} links to follow instead of .left/.right."""
    if root is None:
        return [], {}
    out, ids, q = [], {}, [root]
    while q:
        n = q.pop(0)
        if n is None:
            out.append(None)
            continue
        ids[id(n)] = len(out)
        out.append(n.val)
        q += kids.get(id(n), [None, None]) if kids is not None else [n.left, n.right]
    while out and out[-1] is None:
        out.pop()
    return out, ids


def trace(level):
    events, calls = [], []
    st = {'phase': 'ser', 'result': [], 'tokens': [], 'pos': -1, 'root': None, 'done': set()}
    # the drawing's links: node.left/right are only assigned when a child call returns,
    # so record each new node under its parent the moment it's created
    links, left_done = {}, set()

    def rec(kind, **kw):
        if kind == 'de_node' and kw['parent'] is not None:
            par = kw['parent']
            links.setdefault(id(par), [None, None])[1 if id(par) in left_done else 0] = kw['node']
        if kind == 'de_left_done':
            left_done.add(id(kw['node']))
        lv, ids = to_level(st['root'], links if st['phase'] == 'de' else None)
        events.append(dict(kind=kind, phase=st['phase'], result=list(st['result']), tokens=list(st['tokens']),
                           pos=st['pos'], calls=list(calls), built=lv, ids=ids, done=set(st['done']), **kw))

    class Codec:
        # ---- the notebook's solution, with rec() calls added ----
        def serialize(self, root) -> str:
            result = []
            st['result'] = result

            def dfs(node):
                if not node:
                    result.append('null')
                    rec('ser_null', parent=calls[-1] if calls else None)
                    return
                result.append(str(node.val))
                calls.append(node.idx)
                rec('ser_node', node=node.idx)
                dfs(node.left)
                dfs(node.right)
                calls.pop()
                st['done'].add(node.idx)
            dfs(root)
            return ','.join(result)

        def deserialize(self, data: str):
            tokens = iter(data.split(','))
            st['tokens'] = data.split(',')

            def dfs():
                val = next(tokens)
                st['pos'] += 1
                if val == 'null':
                    rec('de_null', parent=calls[-1] if calls else None)
                    return None
                node = TreeNode(int(val))
                if st['root'] is None:
                    st['root'] = node
                parent = calls[-1] if calls else None
                calls.append(node)
                rec('de_node', node=node, parent=parent)
                node.left = dfs()
                rec('de_left_done', node=node)
                node.right = dfs()
                calls.pop()
                return node
            return dfs()

    rec('start')
    c = Codec()
    data = c.serialize(make(level))
    st['phase'] = 'de'
    rec('serialized', data=data)
    back = c.deserialize(data)
    st['phase'] = 'end'
    rec('done', same=to_level(back)[0] == level)
    return events


def words(e, LEVEL, notes=None):
    k = e['kind']
    if notes is None:
        return _words(e, LEVEL)
    if k == 'ser_null':
        cap, sub, hold = f"Empty slot under {LEVEL[e['parent']]}: write 'null'.", "", QUICK * 2
    elif k == 'de_node' and e['parent'] is not None:
        cap, sub, hold = f"Token {e['pos']} is {e['node'].val}: make a node under {e['parent'].val}.", "", STEP
    else:
        cap, sub, hold = _words(e, LEVEL)
    key = k
    if k.startswith('ser_'):
        key = (k, len(e['result']))
    elif k in ('de_node', 'de_null'):
        key = (k, e['pos'])
    note = notes.get(key)
    if note:
        cap, sub = note if isinstance(note, tuple) else (cap, note)
        hold = END if k == 'done' else KEY
    return cap, sub, hold


def _words(e, LEVEL):
    k = e['kind']
    if k == 'start':
        return ("Serialize: write each node, then its left subtree, then its right subtree.",
                "Every empty child slot gets written down too, as 'null'.", STEP)
    if k == 'ser_node':
        v = LEVEL[e['node']]
        return (f"Write {v}. Then go left, then right.", "", STEP if e['node'] == 0 else QUICK * 2.5)
    if k == 'ser_null':
        p = e['parent']
        first = e['result'].count('null') == 1
        if first:
            return (f"{LEVEL[p]} has no left child: write 'null'.",
                    "This marker is what lets the reader know where 2's subtree ends.", KEY)
        return (f"Empty slot under {LEVEL[p]}: write 'null'.", "", QUICK * 1.5)
    if k == 'serialized':
        return (f"Done: 5 values and 6 nulls. A tree with n nodes always has n + 1 empty slots.",
                "Now read it back with the same walk: one token per call, one shared cursor.", KEY)
    if k == 'de_node':
        v = e['node'].val
        if e['pos'] == 4:
            return (f"Token 4 is {v}: the root's right child.",
                    "2's calls already used tokens 1 to 3, and the shared cursor is right here.", KEY)
        if e['parent'] is None:
            return (f"Token 0 is {v}: make the root, then build its left child.", "", STEP)
        return (f"Token {e['pos']} is {v}: make a node under {e['parent'].val}.", "", STEP)
    if k == 'de_null':
        p = e['parent']
        return (f"Token {e['pos']} is null: that slot under {p.val} stays empty.",
                "", QUICK * 2 if e['pos'] != 3 else STEP)
    if k == 'de_left_done':
        v = e['node'].val
        return (f"{v}'s left side is finished. The very next token belongs to its right side.", "", QUICK * 2)
    return ("Every token was used exactly once, and the rebuilt tree matches the original.",
            "Each node and each empty slot is written once and read once: O(n).", END)


def build(LEVEL, notes=None):
    sc = Scene('#297 Serialize / Deserialize: preorder with null markers',
               'Top: the tree. Bottom: the token list. Both directions walk node, left, right.')
    kids = TreeView.structure(LEVEL)
    parent = {c: p for p, cs in kids.items() for c in cs if c is not None}
    for e in trace(LEVEL):
        tok_styles, ptr = {}, {}
        if e['phase'] == 'ser' or e['kind'] == 'start':
            vals = e['result']
            styles = {i: 'muted' for i in e['done']}
            for i in e['calls']:
                styles[i] = 'window'
            cur = e.get('node', e.get('parent'))
            rings = [(cur, ACTIVE)] if cur is not None else []
            edges = {(parent[i], i): 'active' for i in e['calls'] if i in parent}
            tree = TreeView(LEVEL, styles=styles, rings=rings, edges=edges)
            for i, t in enumerate(vals):
                tok_styles[i] = 'muted' if t == 'null' else 'good'
            if vals:
                tok_styles[len(vals) - 1] = 'active'
            title = 'Tokens written so far'
            stack = [f'serialize({LEVEL[i]})' for i in e['calls']]
            if e['kind'] == 'ser_null':
                stack.append(('serialize(empty)', 'muted'))
            base = 'serialize'
        else:
            vals = e['tokens']
            lv, ids = e['built'], e['ids']
            styles, rings = {}, []
            on = {ids[id(n)] for n in e['calls'] if id(n) in ids}
            for i, v in enumerate(lv):
                if v is not None:
                    styles[i] = 'window' if i in on else 'good'
            node = e.get('node') or e.get('parent')
            if node is not None and id(node) in ids and e['kind'] != 'done':
                rings = [(ids[id(node)], ACTIVE)]
            tree = TreeView(lv, styles=styles, rings=rings) if lv else TextView(['(nothing built yet)'])
            for i, t in enumerate(vals):
                if i < e['pos']:
                    tok_styles[i] = 'muted'
                elif i == e['pos']:
                    tok_styles[i] = 'active'
            if 0 <= e['pos'] < len(vals) and e['kind'] != 'done':
                ptr = {'cursor': e['pos']}
            title = 'Tokens being read back'
            stack = [f'deserialize → {n.val}' for n in e['calls']]
            if e['kind'] == 'de_null':
                stack.append(('deserialize → null', 'muted'))
            base = 'deserialize' if e['phase'] != 'end' else 'done'
        cap, sub, hold = words(e, LEVEL, notes)
        arr = ArrayView(vals, styles=tok_styles, pointers=ptr, title=None, cell=44)
        sc.frame([tree, TextView([], title=title, size=14), arr], cap, sub, hold,
                 side=StackView(stack, 'Call stack', base=base),
                 counters={'tokens': len(vals) if e['phase'] == 'ser' else f'{max(0, e["pos"] + 1)}/{len(vals)}'})
    return sc


def write(node, empty, sep):
    if not node:
        return empty
    return sep.join([str(node.val), write(node.left, empty, sep), write(node.right, empty, sep)])


def read(tokens, empty):
    val = next(tokens)
    if val == empty:
        return None
    node = TreeNode(int(val))
    node.left, node.right = read(tokens, empty), read(tokens, empty)
    return node


def glued(level):
    """First attempt: no separator, and the reader takes one character at a time."""
    try:
        return to_level(read(iter(write(make(level), '#', '')), '#'))[0]
    except ValueError:
        return 'crash'


def minus_one(level):
    """First attempt: -1 stands for an empty slot."""
    return to_level(read(iter(write(make(level), '-1', ',').split(',')), '-1'))[0]


def two_lists(level):
    """First attempt: send the preorder and inorder values, and rebuild from those."""
    pre = lambda n: [n.val] + pre(n.left) + pre(n.right) if n else []
    ino = lambda n: ino(n.left) + [n.val] + ino(n.right) if n else []

    def rebuild(p, i):
        if not p:
            return None
        node, at = TreeNode(p[0]), i.index(p[0])
        node.left, node.right = rebuild(p[1:at + 1], i[:at]), rebuild(p[at + 1:], i[at + 1:])
        return node
    root = make(level)
    return to_level(rebuild(pre(root), ino(root)))[0]


def prove():
    """The first attempts bring LeetCode's sample back intact and get the hard examples wrong."""
    for lv in (LEVEL, HARD1, HARD2):
        assert trace(lv)[-1]['same']
    assert glued(LEVEL) == minus_one(LEVEL) == two_lists(LEVEL) == LEVEL
    assert glued(HARD1) == 'crash' and minus_one(HARD1) == [12]
    assert two_lists(HARD2) == [5, None, 5, None, 5, None, 3]


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(HARD1, HARD1_NOTES),
             "Two-digit and negative values. Leave out the commas and read one character at a time, and LeetCode's "
             "sample passes but this one crashes. Use -1 to mean empty and you get back only the 12."),
            (build(HARD2, HARD2_NOTES),
             "Three nodes hold a 5. Send the preorder and inorder lists instead of nulls and LeetCode's sample comes "
             "back fine, but this tree comes back as one long chain to the right.")]


def main():
    args = cli()
    sc = build(LEVEL)
    finish(sc, 297, "Watch the reader reach token 4: the calls that built 2 used tokens 1 to 3, so the shared "
                    "cursor is already on the 3, the root's right child.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
