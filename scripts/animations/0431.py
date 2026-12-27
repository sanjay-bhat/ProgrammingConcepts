#!/usr/bin/env python3
"""#431 Encode N-ary Tree to Binary Tree: left leads to the first child, right to the next sibling.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The tree is above, the binary tree below. While decoding,
only the nodes that have been rebuilt so far are drawn above.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

N = None
MAIN = [1, N, 3, 2, 4, N, 5, 6]                                  # LeetCode example 1
SAMPLE_2 = [1, N, 2, 3, 4, 5, N, N, 6, 7, N, 8, N, 9, 10, N, N, 11, N, 12, N, 13, N, N, 14]

# Hard examples (interactive page only). Notes are keyed by (phase, kind of step, node index), or by the phase alone.
# 1) Linking the whole level: right leads to the next node on the level, whoever its parent is.
HARD_COUSINS = [1, N, 2, 3, 4, N, 5, 6, N, N, 7]
NOTES_COUSINS = {
    'start': "Look at the bottom row: 5, 6 and 7 stand side by side. But the 7 has a different parent.",
    ('encode', 'child', 6): "If the 6, its neighbour on this level, pointed to it as well, decoding would also give it to the 2.",
    ('decode', 'next', 5): "The way to the right ends here. That's how we know that the 2 has two children, and not three.",
    'done': "If you link whole levels, the 7 comes back twice: under the 4, and under the 2 as well.",
}
# 2) Decoding with a table that has the values as keys.
HARD_SAME = [5, N, 5, 5, 5, N, 5, N, 5, 5]
NOTES_SAME = {
    'start': "Every value is a 5. The letters are only for us, the code can't see them.",
    ('decode', 'first', 5): "We have the right node in our hand, because it was on the stack. A table that finds nodes by their value would take the newest 5.",
    ('decode', 'first', 4): "The same here. We never ask for a value, so it doesn't matter that all of them are equal.",
    'done': "With a table of values, the nodes come back under the wrong parents.",
}


class Node:
    def __init__(self, val=None, children=None):
        self.val, self.children = val, children


class TreeNode:
    def __init__(self, x):
        self.val, self.left, self.right = x, None, None


def parse(a):
    """LeetCode's form -> all nodes, in level order."""
    nodes, waiting, parent = [Node(a[0], [])], deque(), None
    waiting.append(nodes[0])
    for v in a[1:]:
        if v is None:
            parent = waiting.popleft()
        else:
            nodes.append(Node(v, []))
            parent.children.append(nodes[-1])
            waiting.append(nodes[-1])
    return nodes


def shape(n):
    return (n.val, [shape(c) for c in n.children])


def binary(n):
    return n and (n.val, binary(n.left), binary(n.right))


def by_level(a):
    """First attempt 1: right leads to the next node on the same level. Decoding is the right one."""
    nodes, copies = parse(a), {}
    level = [nodes[0]]
    while level:
        for n in level:
            copies[id(n)] = TreeNode(n.val)
        for x, y in zip(level, level[1:]):
            copies[id(x)].right = copies[id(y)]
        level = [c for n in level for c in n.children]
    for n in nodes:
        if n.children:
            copies[id(n)].left = copies[id(n.children[0])]
    return walk(copies[id(nodes[0])])


def walk(twin):
    """The plain way to decode, with recursion: left once, then right."""
    kids, c = [], twin.left
    while c:
        kids.append(walk(c))
        c = c.right
    return Node(twin.val, kids)


def by_value(data):
    """First attempt 2: decode with a table from value to node."""
    root = Node(data.val, [])
    made, stack = {data.val: root}, [data]
    while stack:
        twin = stack.pop()
        child = twin.left
        while child:
            node = Node(child.val, [])
            made[twin.val].children.append(node)
            made[child.val] = node
            stack.append(child)
            child = child.right
    return root


def trace(a):
    nodes = parse(a)
    want, index = shape(nodes[0]), {id(n): i for i, n in enumerate(nodes)}
    events, keep = [], []                                        # keep: so that no id is used twice
    st = dict(phase='encode', links=[], made=[0])

    def rec(kind, node=None, child=None, before=None, stack=()):
        events.append(dict(kind=kind, phase=st['phase'], node=node, child=child, before=before, links=list(st['links']),
                           made=list(st['made']), stack=[index[id(p[0])] for p in stack]))

    def same(old, new):                                          # display only: this copy stands for that node
        index[id(new)] = index[id(old)]
        keep.append(new)
        st['made'].append(index[id(old)])
        return index[id(old)]

    # ---- the notebook's solution, with rec() calls added ----
    class Codec:
        def encode(self, root):
            if not root:
                return None
            top = TreeNode(root.val)
            same(root, top)                                      # display only
            stack = [(root, top)]
            rec('start', stack=stack)
            while stack:
                node, twin = stack.pop()
                me = index[id(node)]                             # display only
                rec('take', me, stack=stack)
                last = None
                for child in node.children or []:
                    copy = TreeNode(child.val)
                    now = same(child, copy)                      # display only
                    if last is None:
                        twin.left = copy
                        st['links'].append((me, now, 'left'))    # display only
                        rec('first', me, now, stack=stack + [(child, copy)])
                    else:
                        last.right = copy
                        st['links'].append((index[id(last)], now, 'right'))
                        rec('child', me, now, index[id(last)], stack=stack + [(child, copy)])
                    last = copy
                    stack.append((child, copy))
            return top

        def decode(self, data):
            if not data:
                return None
            root = Node(data.val, [])
            st['phase'], st['made'] = 'decode', []               # display only
            same(data, root)                                     # display only
            stack = [(data, root)]
            rec('root', stack=stack)
            while stack:
                twin, node = stack.pop()
                me = index[id(twin)]                             # display only
                rec('take', me, stack=stack)
                child = twin.left
                while child:
                    copy = Node(child.val, [])
                    now = same(child, copy)                      # display only
                    node.children.append(copy)
                    stack.append((child, copy))
                    rec('first' if child is twin.left else 'next', me, now, stack=stack)
                    child = child.right
            try:                                                 # so the last step is tied to the return line
                return root
            finally:
                rec('done')

    codec = Codec()
    data = codec.encode(nodes[0])
    st['phase'] = 'sent'
    rec('sent')
    back = codec.decode(data)
    assert shape(back) == want == shape(walk(data)) and data.right is None
    return events, [n.val for n in nodes], [[index[id(c)] for c in n.children] for n in nodes], data


def words(e, name, kids, note, seen):
    k, p = e['kind'], e['phase']
    hold = KEY if note or (p, k) not in seen else STEP
    first = (p, k) not in seen
    me, it, before = (name(e[x]) if e[x] is not None else '' for x in ('node', 'child', 'before'))
    if k == 'start':
        return (f"A node in the new tree has only two places, left and right. But {me or name(0)} has {len(kids[0])} children.",
                note or "Where do we put all of them?", KEY)
    if k == 'sent':
        return "This is everything that decode gets: the binary tree below.", note or "The first tree is gone. Can we get it back?", KEY
    if k == 'root':
        return f"Start again with {name(0)}. It's the root in both trees.", note, STEP
    if k == 'done':
        return "The stack is empty, and the tree is back.", note or "Every node was copied once in each direction, without a single extra node.", END
    if p == 'encode':
        if k == 'take':
            many = len(kids[e['node']])
            if not many:
                return f"Take {me} from the stack. It has no children, so its left place stays empty.", note, KEY if note else 1.0
            return f"Take {me} from the stack, and go through its {'only child' if many == 1 else f'{many} children'}.", note, KEY if note else 1.0
        if k == 'first':
            return (f"{it[0].upper() + it[1:]} is the first child, so it goes to the left of {me}.",
                    note or ("The left place always means: my first child." if first else ''), hold)
        return (f"{it[0].upper() + it[1:]} isn't the first child. It goes to the right of {before}, the child before it.",
                note or ("The right place always means: the next child of my parent. The parent doesn't have to know it." if first else ''), hold)
    if k == 'take':
        if not kids[e['node']]:
            return f"Take {me}. There's nothing on its left, so it has no children.", note, KEY if note else 1.0
        return f"Take {me}. Its children start on its left.", note, KEY if note else 1.0
    if k == 'first':
        return f"One step to the left: that's {it}, the first child of {me}.", note, hold
    return (f"One step to the right: that's {it}, another child of {me}.",
            note or (f"It hangs on {name(e['made'][-2])} in the binary tree, but it's not a child of it." if first else ''), hold)


def places(kids, data, V):
    """Positions of both trees, both in 0..1."""
    up, row = {}, [0]

    def lay(i, d):
        xs = [lay(c, d + 1) for c in kids[i]]
        x = sum(xs) / len(xs) if xs else row[0]
        row[0] += not xs
        up[i] = (x, d)
        return x
    lay(0, 0)
    order, depth, turn = [], {}, iter(preorder(kids))            # left before right goes through both trees in the same order

    def low(twin, d):
        i = next(turn)
        assert V[i] == twin.val
        depth[i] = d
        if twin.left:
            low(twin.left, d + 1)
        order.append(i)
        if twin.right:
            low(twin.right, d + 1)
    low(data, 0)
    wide, deep, far = max(x for x, _ in up.values()) or 1, max(d for _, d in up.values()), max(depth.values())
    return ({str(i): (x / wide, d / deep) for i, (x, d) in up.items()}, deep,
            {str(i): (q / (len(order) - 1), depth[i] / far) for q, i in enumerate(order)}, far)


def preorder(kids, i=0):
    return [i] + [x for c in kids[i] for x in preorder(kids, c)]


def build(a, subtitle, notes=None):
    events, V, kids, data = trace(a)
    up, deep, low, far = places(kids, data, V)
    letters = len(set(V)) < len(V)
    name = (lambda i: f'node {"abcdefghij"[i]}') if letters else (lambda i: f'the {V[i]}')
    text = {str(i): str(v) for i, v in enumerate(V)}
    tags = {str(i): "abcdefghij"[i] for i in range(len(V))} if letters else {}
    gap = 22 if letters else 0                                   # room for the letters under the nodes
    h1, h2 = 62 + (62 + gap) * deep, 62 + (56 + gap) * far
    sc = Scene('#431 N-ary Tree to Binary Tree: first child, next sibling', subtitle, side_width=170, height=112 + h1 + h2 + 180)
    legend = [(ACTIVE, 'taken from the stack'), (style('good')[1], 'just copied'), (style('gold')[1], 'left: first child'), (style('window')[1], 'right: next sibling')]
    notes, seen = notes or {}, set()
    for e in events:
        k, p = e['kind'], e['phase']
        note = notes.get((p, k, e['child'] if e['child'] is not None else e['node']), notes.get(k, ''))
        cap, sub, hold = words(e, name, kids, note, seen)
        seen.add((p, k))
        above = [str(i) for i in range(len(V))] if p != 'decode' else [str(i) for i in e['made']]
        below = [str(i) for i in range(len(V))] if p != 'encode' else [str(i) for i in e['made']]
        looks = {}
        if e['node'] is not None:
            looks[str(e['node'])] = 'active'
        if e['child'] is not None:
            looks[str(e['child'])] = 'good'
        if k == 'done':
            looks = {x: 'good' for x in above}
        top = GraphView({x: up[x] for x in above}, [(str(i), str(c)) for i in range(len(V)) for c in kids[i] if str(i) in above and str(c) in above],
                        styles={x: 'muted' for x in above} if p == 'sent' else looks, text=text, labels={x: t for x, t in tags.items() if x in above}, height=h1)
        bottom = GraphView({x: low[x] for x in below}, [(str(u), str(v)) for u, v, _ in e['links']], text=text, height=h2,
                           styles={} if k == 'done' else looks, labels={x: t for x, t in tags.items() if x in below},
                           edge_styles={(str(u), str(v)): 'gold' if s == 'left' else 'window' for u, v, s in e['links']})
        sc.frame([top, bottom], cap, sub, hold, legend=legend, counters={'now': {'sent': 'handing over'}.get(p, p)},
                 side=StackView([name(i) for i in e['stack']], 'The stack', note='newest on top'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    right = lambda a: shape(parse(a)[0])
    assert shape(by_level(MAIN)) == right(MAIN)                  # the first attempts pass LeetCode's example 1
    for a in (MAIN, SAMPLE_2):
        assert shape(by_value(trace(a)[3])) == right(a)
    assert shape(by_level(HARD_COUSINS)) == right([1, N, 2, 3, 4, N, 5, 6, 7, N, N, 7]) != right(HARD_COUSINS)
    assert shape(by_value(trace(HARD_SAME)[3])) != right(HARD_SAME)
    return [
        (build(HARD_COUSINS, 'Hard example: the 6 and the 7 are neighbours, but not siblings. root = [1,null,2,3,4,null,5,6,null,null,7]', NOTES_COUSINS),
         "Let every node point to its neighbour on the right, whoever the parent is. LeetCode's first example still comes back correctly, because only one "
         "node has grandchildren there. Here, the 7 would come back twice, once under the 4 and once under the 2."),
        (build(HARD_SAME, 'Hard example: seven nodes with the same value. root = [5,null,5,5,5,null,5,null,5,5]', NOTES_SAME),
         "Decode with a table that finds each node by its value. In LeetCode's examples all values are different, so that works. Here, every value is a 5, "
         "and the table only knows the newest one. The nodes come back under the wrong parents."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'Above: the tree. Below: the binary tree. Each node has two places there, left and right.')
    finish(sc, 431, "Watch the 2: it doesn't hang on its parent, but on the right of the 3. That's how two pointers are enough for any number of children.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
