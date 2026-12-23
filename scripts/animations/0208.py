#!/usr/bin/env python3
"""#208 Implement Trie: one walk from the root, letter by letter. insert creates
missing nodes and flags the last one; search needs the flag, startsWith doesn't.

The trace comes from running the notebook's Python Trie with a recorder added;
the algorithm lines are unchanged. The calls are LeetCode's example sequence.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

OPS = [('insert', 'apple'), ('search', 'apple'), ('search', 'app'),
       ('startsWith', 'app'), ('insert', 'app'), ('search', 'app')]   # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, call, word) or
# (kind, call, word, letters walked), or 'done', and replace that frame's second caption
# line (held as a KEY moment).
# 1) A longer word is added AFTER its own prefix. Writing the flag inside the loop, as
#    "is this the last letter?", passes LeetCode's sample (apple first, then app), but here
#    adding card switches car's flag back off and search("car") says false. Answer: true.
HARD1 = [('insert', 'car'), ('insert', 'card'), ('search', 'car'), ('search', 'ca'), ('startsWith', 'ca')]
HARD1_NOTES = {
    ('step', 'insert', 'card', 'car'): "This node is already marked as a word. Walking through it must leave that mark alone.",
    ('flag', 'insert', 'card'): "Now two flags are on, one for car and one for card. Adding a word only ever switches a flag on.",
    ('return', 'search', 'car'): "Rewriting the flag at every letter would have switched it off when card went in.",
    ('return', 'search', 'ca'): "Both words pass through it, but nobody added ca.",
    'done': "Writing the flag at every letter would have said false for car.",
}
# 2) Three words that share letters but mostly not nodes. In Python, a children dict written
#    in the class body is shared by every node. That passes LeetCode's sample, but here every
#    letter leads to every other: search("pen") and startsWith("an") say true. Answer: false.
HARD2 = [('insert', 'tan'), ('insert', 'pea'), ('insert', 'pet'), ('search', 'pen'),
         ('startsWith', 'an'), ('startsWith', 'pe')]
HARD2_NOTES = {
    ('step', 'insert', 'pea', 'pea'): "There's already an a under t, but this is a different node. Each node keeps its own children.",
    ('missing', 'search', 'pen'): "There is an n in the trie, but it's under t and a. If all nodes shared one map, this walk would find it and say true.",
    ('missing', 'startsWith', 'an'): "tan contains an, but no word starts with it. Every walk begins at the root, never in the middle.",
    'done': "With one map shared by all nodes, pen and an would both have come out true.",
}


def trace(ops):
    events, log = [], []
    name = {}            # id(node) -> the prefix its path spells ('' for the root)
    st = {'op': None, 'at': None, 'walked': '', 'trie': None}

    def snapshot():
        nodes, ends = {}, set()

        def walk(n, pre):
            nodes[pre] = sorted(n.children)
            if n.is_end:
                ends.add(pre)
            for ch, kid in n.children.items():
                walk(kid, pre + ch)
        walk(st['trie'].root, '')
        return nodes, ends

    def rec(kind, **kw):
        nodes, ends = snapshot()
        events.append(dict(kind=kind, op=st['op'], at=st['at'], walked=st['walked'], nodes=nodes,
                           ends=ends, log=list(log), **kw))

    def answered(res):                 # recorder only: logs what this call returns
        op, arg = st['op']
        log.append((f'{op}("{arg}")', 'null') if op == 'insert' else
                   (f'{op}("{arg}")', str(res).lower(), 'good' if res else 'bad'))
        rec('return', result=res)

    # ---- the notebook's solution, with rec() calls added ----
    class TrieNode:
        def __init__(self):
            self.children: dict[str, 'TrieNode'] = {}
            self.is_end = False

    class Trie:
        def __init__(self):
            self.root = TrieNode()
            name[id(self.root)] = ''

        def insert(self, word: str) -> None:
            node = self.root
            for c in word:
                created = False
                if c not in node.children:
                    node.children[c] = TrieNode()
                    name[id(node.children[c])] = name[id(node)] + c; created = True
                node = node.children[c]
                st['at'], st['walked'] = name[id(node)], name[id(node)]
                rec('step', c=c, created=created)
            node.is_end = True
            rec('flag', node=name[id(node)])
            answered(None)

        def search(self, word: str) -> bool:
            node = self._find(word)
            try:
                return node is not None and node.is_end
            finally:
                answered(node is not None and node.is_end)

        def startsWith(self, prefix: str) -> bool:
            try:
                return self._find(prefix) is not None
            finally:
                answered(st['walked'] == prefix)

        def _find(self, s: str) -> TrieNode | None:
            node = self.root
            for c in s:
                if c not in node.children:
                    rec('missing', c=c)
                    return None
                node = node.children[c]
                st['at'], st['walked'] = name[id(node)], name[id(node)]
                rec('step', c=c, created=False)
            return node

    st['trie'] = Trie()
    for op, arg in ops:
        st['op'], st['at'], st['walked'] = (op, arg), '', ''
        rec('call')
        assert getattr(st['trie'], op)(arg) == events[-1]['result']
    st['op'], st['at'], st['walked'] = None, None, ''
    rec('done')
    return events


def layout(nodes):
    """Vertical chain(s): depth top to bottom; siblings spread sideways."""
    pos, depth = {}, {}
    leaves = []

    def walk(pre, d):
        depth[pre] = d
        kids = nodes[pre]
        if not kids:
            leaves.append(pre)
        for ch in kids:
            walk(pre + ch, d + 1)
    walk('', 0)
    maxd = max(depth.values()) or 1
    order = {}

    def x(pre):
        kids = nodes[pre]
        if not kids:
            order[pre] = leaves.index(pre)
        else:
            order[pre] = sum(x(pre + ch) for ch in kids) / len(kids)
        return order[pre]
    x('')
    span = max(1, len(leaves) - 1)
    for pre in nodes:
        pos[pre] = (0.5 if len(leaves) == 1 else 0.3 + 0.4 * order[pre] / span, 0.92 * depth[pre] / max(5, maxd))
    return pos


def words(e, seen, notes=None):
    if notes is None:
        return _words(e)
    k = e['kind']
    op, arg = e['op'] or (None, None)
    cap, sub, hold = _words(e)
    if k == 'step' and op == 'insert' and not e['created']:
        cap, sub, hold = f"'{e['c']}' is already there: just step into it.", "", STEP
    if k == 'flag':
        cap = f'Out of letters: set the end flag on "{e["node"]}", and only there.'
        sub = "" if 'flag' in seen else 'Setting it inside the loop would make every prefix a word.'
    if k == 'missing':
        cap = f"There's no '{e['c']}' child here: the walk falls off, so the answer is false."
    if k == 'return' and op == 'search' and not e['result']:
        cap = (f'The "{arg}" node exists, but its end flag is off. search returns false.' if e['walked'] == arg
               else f'search("{arg}") returns false.')
        sub, hold = "", STEP
    if k == 'return' and op == 'startsWith':
        cap = (f"The path {'-'.join(arg)} exists, so startsWith returns true. No flag needed." if e['result']
               else f'startsWith("{arg}") returns false.')
        sub, hold = "", STEP
    if k == 'done':
        cap = f"All {len(e['log'])} calls done: {', '.join(row[1] for row in e['log'])}."
    seen.add(k)
    note = notes.get((k, op, arg, e['walked'])) or notes.get('done' if k == 'done' else (k, op, arg))
    if note:
        sub, hold = note, (END if k == 'done' else KEY)
    return cap, sub, hold


def _words(e):
    k = e['kind']
    op, arg = e['op'] or (None, None)
    if k == 'call':
        if op == 'insert':
            return (f'insert("{arg}"): walk from the root, creating any letter that is missing.', '', STEP)
        if op == 'search':
            return (f'search("{arg}"): walk the letters, then the last node must be flagged as a word end.', '', STEP)
        return (f'startsWith("{arg}"): walk the letters. If the path exists, that is enough.', '', STEP)
    if k == 'step':
        if e['created']:
            return (f"'{e['c']}' isn't there yet: create it, then step into it.", "", QUICK * 2)
        if op == 'insert':
            return (f"'{e['c']}' already exists (shared prefix): just step into it.",
                    "No new node: 'app' reuses the path 'apple' made.", STEP if e['walked'] == 'a' else QUICK * 2)
        return (f"Follow '{e['c']}': now at \"{e['walked']}\".", "", QUICK * 2)
    if k == 'flag':
        if e['node'] == 'app':
            return ('Set the end flag on "app". Nothing was created: only the flag changed.',
                    'Now "app" counts as a word, not just a prefix.', KEY)
        return (f'Out of letters: set the end flag on "{e["node"]}", and only there.',
                'Setting it inside the loop would make every prefix a word.', STEP)
    if k == 'missing':
        return (f"No '{e['c']}' child: the walk falls off, so the answer is false.", "", STEP)
    if k == 'return':
        if op == 'insert':
            return (f'insert("{arg}") is done.', '', QUICK * 2)
        if op == 'search' and arg == 'app' and not e['result']:
            return ('The "app" node exists, but its end flag is off. search returns false.',
                    'It exists only because "apple" runs through it.', KEY)
        if op == 'startsWith':
            return ('The path a-p-p exists, so startsWith returns true. No flag needed.',
                    'Same walk as search; the only difference is that one check.', KEY)
        if op == 'search' and arg == 'app':
            return ('Same walk as before, and this time the flag is on. search returns true.', '', KEY)
        return (f'Landed on "{arg}" and its flag is on: search returns {str(e["result"]).lower()}.', '', STEP)
    return ('All six calls done: null, true, false, true, null, true.',
            'Every call cost one step per letter of its own word: O(L).', END)


def build(OPS, notes=None):
    seen = set()
    sc = Scene('#208 Implement Trie: one edge per letter, a flag for word ends',
               'Green node: a word ends here. Orange path: the walk for the current call.')
    legend = [(ACTIVE, 'current node'), (style('good')[1], 'end of a word'),
              (style('window')[1], 'on the current walk')]
    final = trace(OPS)[-1]['nodes']
    pos_all = layout(final)
    for e in trace(OPS):
        nodes = e['nodes']
        ids = list(nodes)
        pos = {p: pos_all[p] for p in ids}
        edges = [(p, p + ch) for p in ids for ch in nodes[p]]
        walked = e['walked']
        on = {walked[:i] for i in range(len(walked) + 1)} if e['op'] else set()
        styles = {}
        for p in ids:
            if p in e['ends']:
                styles[p] = 'good'
            elif p in on:
                styles[p] = 'window'
        estyles = {(walked[:i], walked[:i + 1]): 'active' for i in range(len(walked))}
        labels = {}
        text = {p: (p[-1] if p else 'root') for p in ids}
        rings = [(e['at'], ACTIVE)] if e['at'] is not None and e['at'] in pos and e['kind'] != 'done' else []
        g = GraphView(pos, edges, styles=styles, edge_styles=estyles, labels=labels, rings=rings, text=text)
        op = e['op']
        head = (f'{op[0]}("{op[1]}")' if op else 'all calls finished')
        log = list(e['log'])
        if op and e['kind'] != 'return':
            log.append((head, '…', 'active'))
        cap, sub, hold = words(e, seen, notes)
        sc.frame(g, cap, sub, hold, side=MapView(log, 'Calls so far', headers=('call', 'returns'),
                                                 empty='(no calls yet)'),
                 counters={'nodes': len(ids) - 1}, legend=legend)
    return sc


def attempt(ops, shared=False, flag_in_loop=False):
    """The notebook's Trie with one common slip switched on; returns the answers."""
    one_map = {}

    class Node:
        def __init__(self):
            self.children = one_map if shared else {}
            self.is_end = False

    root, out = Node(), []
    for op, arg in ops:
        node = root
        if op == 'insert':
            for i, c in enumerate(arg):
                if c not in node.children:
                    node.children[c] = Node()
                node = node.children[c]
                if flag_in_loop:
                    node.is_end = i == len(arg) - 1
            node.is_end = True
            out.append(None)
            continue
        for c in arg:
            node = node.children.get(c) if node else None
        out.append(node is not None and (op == 'startsWith' or node.is_end))
    return out


def prove():
    """Both slips pass LeetCode's sample and get their hard example wrong."""
    answers = lambda ops: [e['result'] for e in trace(ops) if e['kind'] == 'return']
    assert answers(OPS) == attempt(OPS) == attempt(OPS, shared=True) == attempt(OPS, flag_in_loop=True)
    assert answers(HARD1) == [None, None, True, False, True]
    assert attempt(HARD1, flag_in_loop=True) == [None, None, False, False, True]
    assert answers(HARD2) == [None, None, None, False, False, True]
    assert attempt(HARD2, shared=True) == [None, None, None, True, True, True]


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(HARD1, HARD1_NOTES),
             "card is added after car. Write the end flag at every letter, on for the last one and off for the rest, "
             "and LeetCode's sample passes, but here adding card erases car and search says false. The answer is true."),
            (build(HARD2, HARD2_NOTES),
             "tan, pea and pet share letters, not paths. In Python, let every node share one children map and "
             "LeetCode's sample passes, but here pen counts as a word and an as a prefix. Both answers are false.")]


def main():
    args = cli()
    sc = build(OPS)
    finish(sc, 208, 'Watch search("app") right after inserting "apple": the walk succeeds, but the node\'s '
                    'end flag is off, so the answer is false. startsWith("app") takes the same walk and says true.',
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
