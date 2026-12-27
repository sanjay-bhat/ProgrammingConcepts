#!/usr/bin/env python3
"""#428 Serialize and Deserialize N-ary Tree: each node says how many children it has, row by row.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NONE = None
EX1 = [1, NONE, 2, 3, 4, 5, NONE, NONE, 6, 7, NONE, 8, NONE, 9, 10, NONE, NONE, 11, NONE, 12, NONE, 13, NONE, NONE, 14]
EX2 = [1, NONE, 3, 2, 4, NONE, 5, 6]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind of step, number of the node), or by the kind, and hold the frame.
# Nodes are numbered row by row, starting with 0.
# 1) Write each node with the value of its parent.
HARD_SAME = [5, NONE, 5, 7, NONE, 3, NONE, 5, 7, NONE, NONE, 2]
NOTES_SAME = {
    'start': "Three nodes have the value 5, and two have a 7. So a value can't tell us which node we mean.",
    ('write', 1): "\"The 3 belongs to the 5\" wouldn't help. There are three of them. The number behind the value is clear.",
    ('read', 1): "It's this 5, because it's first in line. We never have to look for a value.",
    ('read', 4): "The last 5 takes the 2. The other 5s have had their turn.",
    'done': "Write the parent's value with each node, and the reader can't tell the 5s apart. Children would end up at the wrong one.",
}
# 2) Put the value and the number of children together without a separator.
HARD_TEN = [1, NONE] + [3, 4, 0, 2, 9, 6, 8, 5, 7, 1]
NOTES_TEN = {
    'start': "The root has 10 children. So the number of children has two digits this time.",
    ('write', 0): "Write that as 110, and nobody can tell whether it's 1 with 10 children, or 11 with 0.",
    ('root', 0): "The space shows where the value ends. So it's a 1, and it needs 10 children.",
    'done': "Without the separator, taking the last digit as the number, you'd read 11 with 0 children. And the other ten would be lost.",
}


class Node:
    def __init__(self, val=None, children=None):
        self.val, self.children = val, children if children is not None else []


def parse(a):
    """LeetCode's form -> all nodes, row by row"""
    if not a:
        return []
    nodes, i, k = [Node(a[0])], 2, 0
    while i < len(a):
        while i < len(a) and a[i] is not None:
            nodes.append(Node(a[i]))
            nodes[k].children.append(nodes[-1])
            i += 1
        i += 1
        k += 1
    return nodes


def shape(node):
    return node and (node.val, [shape(x) for x in node.children])


def parent_value(root):
    """First attempt 1: write 'value of the parent, value', and look the parent up by its value."""
    if not root:
        return None
    pairs, row = [(None, root.val)], deque([root])
    while row:
        x = row.popleft()
        for y in x.children:
            pairs.append((x.val, y.val))
            row.append(y)
    by_value, first = {}, None
    for above, v in pairs:
        node = Node(v)
        if above is None:
            first = node
        else:
            by_value[above].children.append(node)
        by_value.setdefault(v, node)
    return first


def no_separator(root):
    """First attempt 2: the last digit of each word is the number of children."""
    if not root:
        return None
    out, row = [], deque([root])
    while row:
        x = row.popleft()
        out.append(f'{x.val}{len(x.children)}')
        row.extend(x.children)
    pairs = [(int(w[:-1]), int(w[-1])) for w in out]
    first, pos = Node(pairs[0][0]), 1
    row = deque([(first, pairs[0][1])])
    while row:
        x, k = row.popleft()
        for v, c in pairs[pos:pos + k]:
            x.children.append(Node(v))
            row.append((x.children[-1], c))
        pos += k
    return first


def trace(level):
    all_nodes = parse(level)
    number = {id(x): i for i, x in enumerate(all_nodes)}     # display only: nodes by row
    events = []
    st = dict(text=[], queue=[], built=[], links=[], phase='write')

    def rec(kind, node=None, **kw):
        events.append(dict(kind=kind, node=node, **{k: list(v) if isinstance(v, list) else v for k, v in st.items()}, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Codec:
        def serialize(self, root):
            if not root:
                return ""

            parts = []
            nodes = deque([root])
            st['queue'] = [0]                                    # display only
            rec('start')
            while nodes:
                node = nodes.popleft()
                parts.append(str(node.val))
                parts.append(str(len(node.children)))
                nodes.extend(node.children)
                st['queue'] = [number[id(x)] for x in nodes]     # display only
                st['text'] = list(parts)                         # display only
                rec('write', number[id(node)], kids=[number[id(x)] for x in node.children])
            try:                                                 # so the step is tied to the return line
                return " ".join(parts)
            finally:
                rec('text')

        def deserialize(self, data):
            if not data:
                return None

            numbers = [int(x) for x in data.split()]
            root = Node(numbers[0], [])
            waiting = deque([(root, numbers[1])])
            st.update(phase='read', built=[0], queue=[0], pos=2)  # display only
            rec('root', 0, need=numbers[1])
            pos = 2
            seen = {id(root): 0}                                 # display only
            while waiting:
                node, count = waiting.popleft()
                for _ in range(count):
                    child = Node(numbers[pos], [])
                    node.children.append(child)
                    waiting.append((child, numbers[pos + 1]))
                    seen[id(child)] = pos // 2                   # display only
                    st['built'].append(pos // 2)                 # display only
                    st['links'].append((seen[id(node)], pos // 2))      # display only
                    pos += 2
                st['queue'] = [seen[id(x)] for x, _ in waiting]  # display only
                st['pos'] = pos                                  # display only
                rec('read', seen[id(node)], kids=[seen[id(x)] for x in node.children])
            try:                                                 # so the step is tied to the return line
                return root
            finally:
                rec('done')

    codec = Codec()
    back = codec.deserialize(codec.serialize(all_nodes[0]))
    assert shape(back) == shape(all_nodes[0])
    return events


def listed(xs):
    return str(xs[0]) if len(xs) == 1 else ', '.join(map(str, xs[:-1])) + f' and {xs[-1]}'


def quiet(events):
    """Join neighbouring leaves (no children) into one step; the text and the queue are those after the last one."""
    out = []
    for e in events:
        if e['kind'] in ('write', 'read') and not e['kids']:
            if out and out[-1]['kind'] == e['kind'] and 'group' in out[-1]:
                e = dict(e, group=out[-1]['group'] + [e['node']])
                out.pop()
            else:
                e = dict(e, group=[e['node']])
        out.append(e)
    return out


def words(e, val, notes, fresh):
    k, v = e['kind'], e['node']
    note = notes.get((k, v), notes.get(k, ''))
    if k == 'start':
        return "Turn this tree into a text. For each node, write its value and how many children it has.", note or "The queue starts with the root. We go through the tree row by row.", KEY
    if k == 'text':
        return f"The queue is empty, so the text is finished: {len(e['text'])} numbers for {len(val)} nodes.", note or "Now forget the tree. The text must be enough to build it again.", KEY
    if k == 'root':
        need = e['need']
        return f"Read the first two numbers. The root is {val[0]}, and it needs {need} child{'ren' * (need != 1)}.", note or "It waits in the queue until it has them.", KEY
    if k == 'done':
        return "The queue is empty, and the text is used up. It's the same tree again.", note or "Both queues ran in step. That's why every child got to the right parent.", END
    if 'group' in e:
        names, many = listed([val[i] for i in e['group']]), len(e['group']) > 1
        names = names if many else f'The {names}'
        if k == 'write':
            return f"{names} {'have' if many else 'has'} no children. Write a 0 behind {'each value' if many else 'it'}.", note, KEY if note else STEP
        return f"{names} {'need' if many else 'needs'} no children, so {'they leave' if many else 'it leaves'} the queue.", note, KEY if note else STEP
    kids, one = listed([val[i] for i in e['kids']]), len(e['kids']) == 1
    if k == 'write':
        return (f"Take the {val[v]} out. Write {val[v]} and {len(e['kids'])}, and put its child{'ren' * (not one)} {kids} in the queue.",
                note or ("Without the number, nobody could tell later where its children end." if fresh else ''), KEY)
    return (f"The {val[v]} is first in line and needs {len(e['kids'])}. The next pair{'s' * (not one)} in the text: {kids}.",
            note or ("They go to the end of the queue, each with its own number." if fresh else ''), KEY)


def layout(nodes):
    """Spot for every node, by its number: leaves from left to right, one row per level."""
    number, pos, count, deep = {id(x): i for i, x in enumerate(nodes)}, {}, [0], [0]

    def walk(x, d):
        deep[0] = max(deep[0], d)
        if x.children:
            xs = [walk(y, d + 1) for y in x.children]
            at = (xs[0] + xs[-1]) / 2
        else:
            at = count[0]
            count[0] += 1
        pos[number[id(x)]] = (at, d)
        return at
    walk(nodes[0], 0)
    return {i: (x / max(1, count[0] - 1) if count[0] > 1 else 0.5, d / max(1, deep[0])) for i, (x, d) in pos.items()}


def build(level, subtitle, notes=None):
    nodes = parse(level)
    val, pos = [x.val for x in nodes], layout(nodes)
    links = [(i, nodes.index(y)) for i, x in enumerate(nodes) for y in x.children]
    deep = len({y for _, y in pos.values()})
    sc = Scene('#428 Serialize an N-ary Tree: say how many children are coming', subtitle, width=900, height=76 * deep + 432)
    legend = [(ACTIVE, 'has its turn'), (style('window')[1], 'waits in the queue'), (style('gold')[1], 'number of children')]
    key, first = (lambda i: f'n{i}'), {'write': True, 'read': True}
    for e in quiet(trace(level)):
        k, reading = e['kind'], e['phase'] == 'read'
        shown = e['built'] if reading else list(range(len(nodes)))
        turn = e.get('group') or ([e['node']] if e['node'] is not None else [])
        styles = {key(i): 'window' for i in e['queue']}
        styles.update({key(i): 'good' for i in shown if reading and i not in e['queue']})
        styles.update({key(i): 'muted' for i in range(len(e['text']) // 2) if not reading and i not in e['queue']})
        if k in ('text', 'done'):
            styles = {key(i): 'good' if k == 'done' else 'plain' for i in shown}
        styles.update({key(i): 'active' for i in turn})
        graph = GraphView({key(i): pos[i] for i in shown}, [(key(a), key(b)) for a, b in (e['links'] if reading else links)],
                          styles=styles, text={key(i): str(val[i]) for i in shown}, height=76 * deep + 10)
        look = {}
        for j in range(len(e['text'])):
            i = j // 2
            if k == 'write' and i in turn:
                look[j] = 'active'
            elif k == 'read' and i in e['kids'] or k == 'root' and i == 0:
                look[j] = 'active'
            elif reading and 2 * i >= e['pos']:
                look[j] = 'plain' if j % 2 == 0 else 'gold'
            elif reading:
                look[j] = 'muted'
            else:
                look[j] = 'plain' if j % 2 == 0 else 'gold'
        cap, sub, hold = words(e, val, notes or {}, first.get(k, False) and bool(e.get('kids')))
        if e.get('kids'):
            first[k] = False
        text = ArrayView(e['text'], look, title='text', indices=False, cell=min(34, 720 // (2 * len(nodes)) - 5)) if e['text'] else TextView(['The text is still empty.'], size=15)
        queue = ChipsView([(str(val[i]) + (f" ({len(nodes[i].children)})" if reading else ''), 'window') for i in e['queue']], title='Queue: first in line on the left' + (', in brackets the children it needs' if reading else ''), empty='(empty)')
        sc.frame([graph, text, queue], cap, sub, hold, legend=legend, counters={'now': 'reading' if reading else 'writing'})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for ex in (EX1, EX2, []):
        root = (parse(ex) or [None])[0]
        assert shape(parent_value(root)) == shape(no_separator(root)) == shape(root)
    same, ten = parse(HARD_SAME)[0], parse(HARD_TEN)[0]
    assert shape(parent_value(same)) != shape(same) and shape(no_separator(ten)) == (11, [])
    assert shape(no_separator(same)) == shape(same)
    return [
        (build(HARD_SAME, 'Hard example: the same values several times. root = [5,null,5,7,null,3,null,5,7,null,null,2]', NOTES_SAME),
         "Write each node together with the value of its parent, and look the parent up by that value. In LeetCode's three examples, all values are different, so that passes. "
         "Here, there are three 5s and two 7s, and every child of a 5 would end up at the root."),
        (build(HARD_TEN, 'Hard example: a root with 10 children. root = [1,null,3,4,0,2,9,6,8,5,7,1]', NOTES_TEN),
         "Save the separator inside a pair: write 13 for \"a 1 with 3 children\", and take the last digit as the number. In LeetCode's three examples, no node has more than 4 children, so that passes. "
         "Here, the root becomes 110. That's read as 11 with 0 children, and the other ten nodes are lost."),
    ]


def main():
    args = cli()
    sc = build(EX2, "LeetCode's example 2: root = [1,null,3,2,4,null,5,6]")
    finish(sc, 428, "Watch the queue. When reading, the first one in line takes as many nodes from the text as it needs, and they're always the right ones.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
