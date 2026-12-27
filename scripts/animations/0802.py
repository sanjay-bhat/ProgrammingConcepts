#!/usr/bin/env python3
"""#802 Find Eventual Safe States: start at the dead ends, and pass the news back along the arrows.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[1, 2], [2, 3], [5], [0], [5], [], []]                   # LeetCode example 1
SAMPLES = [(MAIN, [2, 4, 5, 6]), ([[1, 2, 3, 4], [1, 2], [3, 4], [0, 4], []], [4])]
SPOT_MAIN = [(0.05, 0.5), (0.35, 0.05), (0.62, 0.05), (0.35, 0.95), (0.62, 0.95), (0.95, 0.05), (0.95, 0.95)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, node) or (kind, node, safe node), or by the kind alone, and hold the frame.
# 1) Several ways lead to the same node. With one visited mark per start, that looks like a loop.
HARD_MEET = [[1, 2], [3], [3], [4, 5], [5], [], [7], [6]]
SPOT_MEET = [(0.03, 0.4), (0.27, 0.0), (0.27, 0.8), (0.5, 0.4), (0.74, 0.0), (0.97, 0.4), (0.62, 1.0), (0.97, 1.0)]
NOTES_MEET = {
    'start': "From 0, two ways lead to 3, and from 3, two ways lead to 5. The only loop is at the bottom right, between 6 and 7.",
    ('wait', 3, 5): "The arrow to 5 is fine. The one to 4 is still open, so 3 has to wait for a moment.",
    ('safe', 3, 4): "Both ways out of 3 end well. That they meet again in 5 doesn't matter.",
    ('safe', 0, 2): "Two ways lead from 0 to 3. They meet, but none of them comes back to where it was.",
    'done': "Mark what you've visited, and call it a loop when you meet a mark again, and you'd lose 0, 1, 2 and 3.",
}
# 2) Only the nodes in a loop are thrown out.
HARD_INTO = [[1], [2], [3], [1], [0, 5], [6], []]
SPOT_INTO = [(0.05, 0.05), (0.35, 0.05), (0.65, 0.05), (0.5, 0.6), (0.05, 0.95), (0.8, 0.95), (0.98, 0.3)]
NOTES_INTO = {
    'start': "1, 2 and 3 are a loop. 0 and 4 aren't in it, but there are ways that lead them into it.",
    ('wait', 4, 5): "4 has one good way out. The other one goes to 0, and from there into the loop.",
    'done': "0 and 4 aren't in the loop, but they can walk into it and never get out. Throw out only the loop itself, and you'd return them, too.",
}


def by_walking(graph):
    """The slow, certain answer: a walk that's still going after n steps has met a node twice, so it can go on forever."""
    safe = []
    for start in range(len(graph)):
        here = {start}
        for _ in graph:
            here = {b for a in here for b in graph[a]}
        if not here:
            safe.append(start)
    return safe


def met_twice(graph):
    """First attempt 1: search from each node, and call it unsafe if any node comes up a second time."""
    def fine(node, seen):
        if node in seen:
            return False
        seen.add(node)
        return all(fine(b, seen) for b in graph[node])
    return [x for x in range(len(graph)) if fine(x, set())]


def not_in_a_loop(graph):
    """First attempt 2: everybody is safe who can't get back to themselves."""
    def reach(start):
        seen, todo = set(), list(graph[start])
        while todo:
            a = todo.pop()
            if a not in seen:
                seen.add(a)
                todo.extend(graph[a])
        return seen
    return [x for x in range(len(graph)) if x not in reach(x)]


def trace(graph):
    events = []
    st = dict(count=[], queue=(), told=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, count=list(st['count']), queue=list(st['queue']), told=list(st['told']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def eventualSafeNodes(self, graph: list[list[int]]) -> list[int]:
            n = len(graph)
            open_arrows = [0] * n
            came_from = [[] for _ in range(n)]
            for node in range(n):
                open_arrows[node] = len(graph[node])
                st['count'] = open_arrows                        # display only
                if node == n - 1:                                # display only
                    rec('start')
                for target in graph[node]:
                    came_from[target].append(node)

            queue = deque(node for node in range(n) if open_arrows[node] == 0)
            st['queue'] = queue                                  # display only
            rec('ends')

            while queue:
                safe = queue.popleft()
                rec('take', node=safe, who=list(came_from[safe]))
                for node in came_from[safe]:
                    open_arrows[node] -= 1
                    st['told'].append((node, safe))              # display only
                    if open_arrows[node]:                        # display only
                        rec('wait', node=node, safe=safe)
                    if open_arrows[node] == 0:
                        queue.append(node)
                        rec('safe', node=node, safe=safe)
            try:                                                 # so the last step is tied to the return line
                return [node for node in range(n) if open_arrows[node] == 0]
            finally:
                rec('done')

    answer = Solution().eventualSafeNodes(graph)
    assert answer == by_walking(graph)
    events[-1]['answer'] = answer
    return events


def listed(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def words(e, graph, note, seen):
    kind, a, s, n = e['kind'], e.get('node'), e.get('safe'), len(graph)
    if kind == 'start':
        return ("Count the arrows that go out of each node.", note or "An arrow is open as long as we don't know that it leads to a safe node.", KEY)
    if kind == 'ends':
        q = e['queue']
        return (f"{listed(q)} {'has' if len(q) == 1 else 'have'} no arrows at all. A walk ends there, so {'it is' if len(q) == 1 else 'they are both' if len(q) == 2 else 'they are all'} safe.",
                note or "Those are the only nodes that we know anything about. So we start there, and work backwards.", KEY)
    if kind == 'take':
        w = e['who']
        return (f"Take {a} from the queue. " + (f"{listed(w)} {'has an arrow' if len(w) == 1 else 'have arrows'} to it." if w else "Nobody has an arrow to it."), note, KEY if note else STEP)
    if kind == 'wait':
        k = e['count'][a]
        return (f"The arrow from {a} to {s} is settled. {a} still has {k} open arrow{'s' if k > 1 else ''}, so it has to wait.",
                note or ("One good way out isn't enough. All of them have to be good." if 'wait' not in seen else ''), KEY if note or 'wait' not in seen else STEP)
    if kind == 'safe':
        return (f"The arrow from {a} to {s} is settled, and it was the last open one. So {a} is safe, too.",
                note or ("It joins the queue, so that it can pass on the news." if 'safe' not in seen else ''), KEY if note or 'safe' not in seen else STEP)
    left = [x for x in range(n) if x not in e['answer']]
    end = f"The queue is empty. The answer is [{', '.join(map(str, e['answer']))}]."
    return end, note or f"{listed(left)} wait for each other in a circle, so their counts never get to 0.", END


def build(graph, spots, subtitle, notes=None):
    n = len(graph)
    sc = Scene('#802 Find Eventual Safe States: start at the end', subtitle, height=300 + max(320, 90 + 36 * n), side_width=240)
    notes, seen = notes or {}, set()
    f = lambda x: f'n{x}'
    arrows = [(f(a), f(b)) for a in range(n) for b in graph[a]]
    legend = [(ACTIVE, 'looked at now'), (style('good')[1], 'safe'), (style('bad')[1], 'unsafe')]
    for e in trace(graph):
        kind, a, s = e['kind'], e.get('node'), e.get('safe')
        note = notes.get(kind) or notes.get((kind, a)) or notes.get((kind, a, s), '')
        known = {x for x in range(n) if e['count'][x] == 0} if kind != 'start' else set()
        look = {f(x): 'good' for x in known}
        if kind == 'done':
            look.update({f(x): 'bad' for x in range(n) if x not in known})
        paint = {(f(x), f(y)): 'good' for x, y in e['told']}
        if s is not None:
            paint[(f(a), f(s))] = 'active'
        rows = [(str(x), 'safe' if x in known else str(e['count'][x]), look.get(f(x), 'active' if x == a else None)) for x in range(n)]
        cap, sub, hold = words(e, graph, note, seen)
        seen.add(kind)
        sc.frame([GraphView({f(x): p for x, p in enumerate(spots)}, arrows, directed=True, split=True, styles=look, edge_styles=paint,
                            text={f(x): x for x in range(n)}, rings=[(f(a), ACTIVE)] if a is not None else [], height=230),
                  QueueView([(str(x), 'good') for x in e['queue']], 'Safe, but nobody told')],
                 cap, sub, hold, legend=legend, side=MapView(rows, 'Open arrows', headers=('node', 'open')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for graph, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_walking(graph) == met_twice(graph) == not_in_a_loop(graph) == want
    assert by_walking(HARD_MEET) == [0, 1, 2, 3, 4, 5] and met_twice(HARD_MEET) == [4, 5]
    assert by_walking(HARD_INTO) == [5, 6] and not_in_a_loop(HARD_INTO) == [0, 4, 5, 6]
    return [
        (build(HARD_MEET, SPOT_MEET, 'Hard example: graph = [[1,2],[3],[3],[4,5],[5],[],[7],[6]]. Answer: [0,1,2,3,4,5].', NOTES_MEET),
         "Search from each node, mark what you've visited, and call it a loop when you meet a mark again. That passes both of LeetCode's examples. Here, two ways "
         "meet in 3 and again in 5, and you'd only return 4 and 5. Meeting isn't a loop."),
        (build(HARD_INTO, SPOT_INTO, 'Hard example: graph = [[1],[2],[3],[1],[0,5],[6],[]]. Answer: [5,6].', NOTES_INTO),
         "Throw out every node that's in a loop, and return the rest. That passes both of LeetCode's examples, too. Here, two nodes lead into the loop without being "
         "in it, and you'd return 0 and 4 as well."),
    ]


def main():
    args = cli()
    sc = build(MAIN, SPOT_MAIN, 'LeetCode example 1: graph = [[1,2],[2,3],[5],[0],[5],[],[]]')
    finish(sc, 802, "Watch the open arrows. A node is safe when its last one is settled, and the nodes in the loop never get that far.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
