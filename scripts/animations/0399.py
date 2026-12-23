#!/usr/bin/env python3
"""#399 Evaluate Division: every equation is a road, and a query is a walk that multiplies.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import defaultdict, deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# LeetCode example 1, and the other two to check the first attempts
MAIN = ([['a', 'b'], ['b', 'c']], [2.0, 3.0], [['a', 'c'], ['b', 'a'], ['a', 'e'], ['a', 'a'], ['x', 'x']])
SAMPLES = [(MAIN, [6, 0.5, -1, 1, -1]),
           (([['a', 'b'], ['b', 'c'], ['bc', 'cd']], [1.5, 2.5, 5.0], [['a', 'c'], ['c', 'b'], ['bc', 'cd'], ['cd', 'bc']]), [3.75, 0.4, 5, 0.2]),
           (([['a', 'b']], [0.5], [['a', 'b'], ['b', 'a'], ['a', 'c'], ['x', 'y']]), [0.5, 2, -1, -1])]
MAIN_AT = {'a': (0.05, 0.35), 'b': (0.5, 0.35), 'c': (0.95, 0.35)}

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (query number, step, node, neighbour) or (query number, step), and hold the frame.
# 1) No memory of visited variables: walks in circles when there's no way to the goal.
HARD_CIRCLE = ([['a', 'b'], ['b', 'c'], ['a', 'c'], ['d', 'e']], [2.0, 3.0, 6.0, 4.0], [['a', 'd'], ['e', 'd']])
CIRCLE_AT = {'a': (0.05, 0.05), 'b': (0.33, 0.85), 'c': (0.61, 0.05), 'd': (0.95, 0.05), 'e': (0.95, 0.85)}
NOTES_CIRCLE = {
    (0, 'seen', 'b', 'a'): "Without a memory, a would go into the queue again, and then b again, and so on.",
    (0, 'empty'): "The queue only runs empty because nobody goes in twice. Without that, this would never end.",
}
# 2) Returning whatever the first neighbour gives.
HARD_DEAD_END = ([['a', 'b'], ['b', 'c'], ['a', 'd'], ['d', 'e']], [2.0, 3.0, 4.0, 5.0], [['a', 'e'], ['c', 'e']])
DEAD_END_AT = {'c': (0.05, 0.9), 'b': (0.27, 0.3), 'a': (0.5, 0.0), 'd': (0.73, 0.3), 'e': (0.95, 0.9)}
NOTES_DEAD_END = {
    (0, 'add', 'a', 'd'): "There's a second road from a. Follow only the first one and you'll never see it.",
    (0, 'add', 'b', 'c'): "This is a dead end. A version that returns what the first road gives would stop here with minus 6.",
    (0, 'found', 'd', 'e'): "The other road leads to the goal.",
}


def edges_of(equations, values):
    graph = defaultdict(list)
    for (a, b), v in zip(equations, values):
        graph[a].append((b, v))
        graph[b].append((a, 1.0 / v))
    return graph


def every_pair(equations, values, queries):
    """The slow, certain answer: connect every pair through every variable in the middle."""
    r = {}
    names = sorted({x for e in equations for x in e})
    for x in names:
        r[x, x] = 1.0
    for (a, b), v in zip(equations, values):
        r[a, b], r[b, a] = v, 1.0 / v
    for k in names:
        for i in names:
            for j in names:
                if (i, k) in r and (k, j) in r and (i, j) not in r:
                    r[i, j] = r[i, k] * r[k, j]
    return [r.get((a, b), -1.0) for a, b in queries]


def no_memory(equations, values, queries, limit=10000):
    """First attempt 1: a search without a visited set. None = still running after `limit` steps."""
    graph, out = edges_of(equations, values), []
    for src, dst in queries:
        ans = -1.0 if src not in graph or dst not in graph else 1.0 if src == dst else None
        queue = deque([(src, 1.0)])
        for _ in range(limit if ans is None else 0):
            node, val = queue.popleft()
            ans = next((val * w for nxt, w in graph[node] if nxt == dst), None)
            if ans is not None:
                break
            queue.extend((nxt, val * w) for nxt, w in graph[node])
        out.append(ans)
    return out


def first_road(equations, values, queries):
    """First attempt 2: return whatever the first unvisited neighbour gives."""
    graph = edges_of(equations, values)

    def go(node, dst, seen):
        if node == dst:
            return 1.0
        seen.add(node)
        for nxt, w in graph[node]:
            if nxt not in seen:
                return w * go(nxt, dst, seen)
        return -1.0
    return [go(a, b, set()) if a in graph and b in graph else -1.0 for a, b in queries]


def close(a, b):
    return len(a) == len(b) and all(x is not None and abs(x - y) < 1e-9 for x, y in zip(a, b))


def trace(equations, values, queries):
    events = []
    st = {'roads': 0, 'q': -1, 'val': {}, 'answers': []}

    def rec(kind, queue=(), **kw):
        events.append(dict(kind=kind, queue=list(queue), roads=st['roads'], q=st['q'], val=dict(st['val']), answers=list(st['answers']), **kw))
        if kind in ('unknown', 'same', 'found', 'empty'):
            st['answers'].append(kw['ans'])
            events[-1]['answers'] = list(st['answers'])

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def calcEquation(self, equations, values, queries):
            graph = defaultdict(list)
            for (a, b), v in zip(equations, values):
                graph[a].append((b, v))
                graph[b].append((a, 1.0 / v))
                st['roads'] += 1
                rec('road', a=a, b=b, v=v)

            def bfs(src, dst):
                st['q'] += 1
                st['val'] = {}
                if src not in graph or dst not in graph:
                    rec('unknown', src=src, dst=dst, who=src if src not in graph else dst, ans=-1.0)
                    return -1.0
                if src == dst:
                    rec('same', src=src, dst=dst, ans=1.0)
                    return 1.0
                visited = {src}
                queue = deque([(src, 1.0)])
                st['val'][src] = 1.0
                rec('begin', queue, src=src, dst=dst)
                while queue:
                    node, val = queue.popleft()
                    rec('take', queue, src=src, dst=dst, node=node)
                    for nxt, w in graph[node]:
                        if nxt == dst:
                            st['val'][nxt] = val * w
                            rec('found', queue, src=src, dst=dst, node=node, nxt=nxt, before=val, ans=val * w)
                            return val * w
                        if nxt not in visited:
                            visited.add(nxt)
                            queue.append((nxt, val * w))
                            st['val'][nxt] = val * w
                            rec('add', queue, src=src, dst=dst, node=node, nxt=nxt, before=val)
                        else:
                            rec('seen', queue, src=src, dst=dst, node=node, nxt=nxt)
                rec('empty', queue, src=src, dst=dst, ans=-1.0)
                return -1.0

            return [bfs(a, b) for a, b in queries]

    assert close(Solution().calcEquation(equations, values, queries), every_pair(equations, values, queries))
    st['val'] = {}
    rec('done')
    return events


def num(x):
    return f'{x:.4g}'


def step(e, roads):
    """How the caption describes one road: with the arrow or against it."""
    a, b = e['node'], e['nxt']
    v = roads.get((a, b))
    return f"{num(e['before'])} times {num(v)} is {num(e['val'][b])}" if v is not None else f"{num(e['before'])} divided by {num(roads[b, a])} is {num(e['val'][b])}"


def words(e, roads, note, seen):
    k = e['kind']
    first = k not in seen
    seen.add(k)
    if k == 'road':
        return (f"{e['a']} divided by {e['b']} is {num(e['v'])}: draw a road from {e['a']} to {e['b']}.",
                "With the arrow you multiply by the number. Against it, you divide." if first else '', 2.4 if first else 1.2)
    if k == 'unknown':
        return f"{e['src']} divided by {e['dst']}: {e['who']} isn't on the map, so the answer is minus 1.", note or ("Even x divided by x. We know nothing about x." if e['src'] == e['dst'] else "No equation mentions it."), KEY if e['src'] == e['dst'] else 1.9
    if k == 'same':
        return f"{e['src']} divided by {e['dst']}: we're there already, so the answer is 1.", note, 1.7
    if k == 'begin':
        return f"{e['src']} divided by {e['dst']}? Look for a way from {e['src']} to {e['dst']}.", note or f"Start at {e['src']} with 1, because {e['src']} divided by itself is 1.", 1.9
    if k == 'take':
        return f"Take {e['node']} from the queue and look at its roads.", note, 1.0
    if k == 'add':
        return f"{e['nxt']} is new: {step(e, roads)}. Put it in the queue.", note or (f"That's {e['src']} divided by {e['nxt']}. The number at a dot always means that." if first else ''), KEY if note else 2.4 if first else 1.4
    if k == 'seen':
        return f"The road to {e['nxt']}: we've been there, so skip it.", note or ("Every road goes both ways. Without this, we'd walk in circles." if first else ''), KEY if note else 1.8 if first else 0.8
    if k == 'found':
        back = roads.get((e['node'], e['nxt'])) is None
        return f"{e['nxt']} is the goal: {step(e, roads)}. That's the answer.", note or (f"The {e['node']} in the middle cancels out." if e['before'] != 1 else "Against the arrow, so we divide." if back else ''), KEY if note or first else 2.0
    if k == 'empty':
        return f"The queue is empty, and we never saw {e['dst']}. The answer is minus 1.", note or "There's no way from one to the other.", KEY
    return "All the queries are answered.", "The map was built once. Each query was one walk.", END


def build(data, at, subtitle, notes=None):
    equations, values, queries = data
    sc = Scene('#399 Evaluate Division: every equation is a road', subtitle, side_width=270)
    legend = [(ACTIVE, 'looking from here'), (style('window')[1], 'product known'), (style('good')[1], 'the goal')]
    roads = {(a, b): v for (a, b), v in zip(equations, values)}
    seen = set()
    for e in trace(equations, values, queries):
        k, val = e['kind'], e['val']
        shown = equations[:e['roads']]
        nodes = {x: at[x] for p in shown for x in p}
        styles = {x: 'window' for x in val}
        es = {}
        if k == 'road':
            styles.update({e['a']: 'active', e['b']: 'active'})
            es[e['a'], e['b']] = 'active'
        if k in ('take', 'add', 'seen', 'found'):
            styles[e['node']] = 'active'
        if k in ('add', 'seen', 'found'):
            pair = (e['node'], e['nxt']) if (e['node'], e['nxt']) in roads else (e['nxt'], e['node'])
            es[pair] = {'add': 'window', 'seen': 'bad', 'found': 'good'}[k]
        if k in ('found', 'same'):
            styles[e['dst']] = 'good'
        labels = {x: f"{e['src']}/{x} = {num(v)}" for x, v in val.items()}
        graph = GraphView(nodes, [(a, b, num(v)) for (a, b), v in zip(shown, values)], directed=True, styles=styles,
                          edge_styles=es, labels=labels, height=230)
        queue = QueueView([(f"{x}: {num(v)}", 'window') for x, v in e['queue']], title='Queue', empty='(empty)')
        rows = []
        for i, (a, b) in enumerate(queries):
            done = i < len(e['answers'])
            rows.append((f'{a} / {b}', num(e['answers'][i]) if done else '?', 'active' if i == e['q'] and k != 'done' else 'good' if done and e['answers'][i] != -1 else 'plain'))
        keys = [(e['q'], k, e.get('node'), e.get('nxt')), (e['q'], k)]
        note = next((notes[x] for x in keys if x in (notes or {})), '')
        cap, sub, hold = words(e, roads, note, seen)
        sc.frame([graph, queue], cap, sub, hold, side=MapView(rows, 'Queries', headers=('question', 'answer')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for data, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert close(every_pair(*data), want) and close(no_memory(*data), want) and close(first_road(*data), want)
    assert close(every_pair(*HARD_CIRCLE), [-1, 0.25]) and no_memory(*HARD_CIRCLE, limit=16)[0] is None
    assert close(every_pair(*HARD_DEAD_END), [20, 10 / 3]) and first_road(*HARD_DEAD_END)[0] == -6
    return [
        (build(HARD_CIRCLE, CIRCLE_AT, 'Hard example: a, b and c form a circle, and d is somewhere else. a / d is -1.', NOTES_CIRCLE),
         "There's no way from a to d. In LeetCode's examples, two variables that are both known are always connected, so a search that "
         "doesn't remember where it's been passes. Here it runs round the circle for ever. The answer is minus 1."),
        (build(HARD_DEAD_END, DEAD_END_AT, 'Hard example: the first road from a is a dead end. a / e is 20.', NOTES_DEAD_END),
         "From a there are two roads, and the first one ends at c. If you follow one road and return whatever comes back, you get minus 1 "
         "times 3 times 2, which is minus 6. The answer is 20, along the other road."),
    ]


def main():
    args = cli()
    sc = build(MAIN, MAIN_AT, 'a / b = 2, b / c = 3. Queries: a / c, b / a, a / e, a / a, x / x')
    finish(sc, 399, "Watch the first query: from a to b is 2, from b to c is 3, and the product along the way, 6, is a divided by c.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
