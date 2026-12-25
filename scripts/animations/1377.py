#!/usr/bin/env python3
"""#1377 Frog Position After T Seconds: pour the chance down the tree, one level per second.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import defaultdict, deque
from fractions import Fraction
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

TREE = [[1, 2], [1, 3], [1, 7], [2, 4], [2, 6], [3, 5]]
MAIN = (7, TREE, 2, 4)                                           # LeetCode example 1
SAMPLES = [(MAIN, Fraction(1, 6)), ((7, TREE, 1, 7), Fraction(1, 3))]

# Hard examples (interactive page only). In both of LeetCode's examples, the target is exactly t jumps away,
# so both first attempts pass them. Notes are keyed by (kind, second, vertex) or by 'start' / 'done', and hold the frame.
# 1) "The target has to be exactly t jumps away."
HARD_WAIT = (8, [[1, 2], [1, 3], [2, 4], [2, 5], [2, 6], [3, 7], [7, 8]], 4, 5)
NOTES_WAIT = {
    'start': "Vertex 5 is two jumps away, but we've got 4 seconds. Can the frog still be there at the end?",
    ('stay', 3, 5): "There's nowhere to go, so it jumps on the spot. The chance of 1/6 stays here until the end.",
    'done': "If you insist on exactly 4 jumps, you'd return 0.",
}
# 2) "The target only has to be reached in time."
HARD_LEAVE = (6, [[6, 1], [4, 1], [2, 4], [4, 3], [5, 6]], 3, 4)
NOTES_LEAVE = {
    'start': "Vertex 4 is one jump away, and we've got 3 seconds. Will the frog still be there?",
    ('moved', 2, 4): "The frog can't wait at vertex 4. It has to jump on, so nothing is left there.",
    'done': "If you only ask whether it gets there in time, you'd return 1/2.",
}


def by_every_second(n, edges, t, target):
    """The slow, certain answer: follow every possible walk, second by second, with exact fractions."""
    now = {(1,): Fraction(1)}
    for _ in range(t):
        after = defaultdict(Fraction)
        for walk, p in now.items():
            out = [b for e in edges for a, b in (e, e[::-1]) if a == walk[-1] and b not in walk]
            for b in out:
                after[walk + (b,)] += p / len(out)
            if not out:
                after[walk] += p
        now = after
    return sum((p for walk, p in now.items() if walk[-1] == target), Fraction(0))


def reach(n, edges, target):
    """(number of jumps to the target, chance of ever getting there)."""
    for jumps in range(n):
        p = by_every_second(n, edges, jumps, target) if jumps else Fraction(int(target == 1))
        if p:
            return jumps, p


def exactly_t(n, edges, t, target):
    """First attempt 1: the chance of getting there, but only if it takes exactly t jumps."""
    jumps, p = reach(n, edges, target)
    return p if jumps == t else Fraction(0)


def in_time(n, edges, t, target):
    """First attempt 2: the chance of getting there within t jumps."""
    jumps, p = reach(n, edges, target)
    return p if jumps <= t else Fraction(0)


def trace(n, edges, t, target):
    events, clock = [], dict(second=0)

    def rec(kind, prob, visited, q, node=None, children=(), share=None):
        events.append(dict(kind=kind, second=clock['second'], prob=list(prob), visited=list(visited), q=list(q), node=node,
                           children=list(children), share=share))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def frogPosition(self, n: int, edges: list[list[int]], t: int, target: int) -> float:
            adj = defaultdict(list)
            for u, v in edges:
                adj[u].append(v)
                adj[v].append(u)

            prob = [0.0] * (n + 1)
            visited = [False] * (n + 1)
            prob[1] = 1.0
            visited[1] = True
            q = deque([1])
            rec('start', prob, visited, q)

            for _ in range(t):
                if not q:
                    break
                clock['second'] += 1                            # display only
                for _ in range(len(q)):
                    node = q.popleft()
                    children = [nb for nb in adj[node] if not visited[nb]]
                    if not children:
                        rec('stay', prob, visited, q, node)
                        continue
                    share = prob[node] / len(children)
                    rec('share', prob, visited, q, node, children, share)
                    prob[node] = 0.0
                    for nb in children:
                        visited[nb] = True
                        prob[nb] = share
                        q.append(nb)
                    rec('moved', prob, visited, q, node, children, share)

            try:                                                # so the step is tied to the return line
                return prob[target]
            finally:
                rec('done', prob, visited, q)

    assert abs(Solution().frogPosition(n, edges, t, target) - float(by_every_second(n, edges, t, target))) < 1e-9
    return events


def frac(p):
    return str(Fraction(p).limit_denominator(5000))


def layout(n, edges):
    """Positions for the tree with vertex 1 on top: {vertex: (x, y)} in 0..1, and the children of each vertex."""
    kids, depth, order, slots = defaultdict(list), {1: 0}, [1], {}
    for v in order:
        for e in edges:
            for a, b in (e, e[::-1]):
                if a == v and b not in depth:
                    depth[b] = depth[v] + 1
                    kids[v].append(b)
                    order.append(b)
    leaves = [0]

    def place(v):
        for c in kids[v]:
            place(c)
        if kids[v]:
            slots[v] = sum(slots[c] for c in kids[v]) / len(kids[v])
        else:
            slots[v] = leaves[0]
            leaves[0] += 1

    place(1)
    wide, deep = max(1, leaves[0] - 1), max(1, max(depth.values()))
    return {v: (0.06 + 0.88 * slots[v] / wide, depth[v] / deep) for v in depth}, kids


def words(e, case, notes, seen):
    n, _, t, target = case
    k, s, v = e['kind'], e['second'], e['node']
    note = (notes or {}).get((k, s, v) if v else k, '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return (f"The frog is at vertex 1 for sure. Where is it after {t} second{'' if t == 1 else 's'}?",
                note or f"We don't guess a path. We keep the chance for every vertex, and look at vertex {target} at the end.", KEY if note else 3.0)
    if k == 'done':
        p = frac(e['prob'][target])
        end = f"Time's up after {t} seconds." if e['q'] else f"Nobody can move any more, and nothing changes until second {t}."
        return f"{end} Vertex {target} has {'a chance of ' + p if p != '0' else 'no chance at all'}.", note or f"All the chances still add up to 1.", END
    if k == 'stay':
        return (f"Second {s}: from vertex {v}, there's no new vertex to jump to.", note or f"So the frog stays, and vertex {v} keeps its {frac(e['prob'][v])}.",
                KEY if first or note else 1.7)
    c = len(e['children'])
    if k == 'share':
        return (f"Second {s}: vertex {v} has {'the whole chance' if frac(e['prob'][v]) == '1' else frac(e['prob'][v])}, and there {'is 1 way' if c == 1 else f'are {c} ways'} on.",
                note or (f"All ways are equally likely, so each one gets {frac(e['share'])}." if c > 1 else "So all of it goes there."), KEY if note else 2.2 if first else 1.6)
    return (f"The chance moves on, and vertex {v} is left with 0.",
            note or ("The frog has to jump. It can't wait here." if first else ''), KEY if first or note else 1.4)


def build(case, subtitle, notes=None):
    n, edges, t, target = case
    sc = Scene('#1377 Frog Position After T Seconds', subtitle, side_width=220)
    spots, kids = layout(n, edges)
    line = [(a, b) if spots[a][1] < spots[b][1] else (b, a) for a, b in edges]
    seen = set()
    for e in trace(*case):
        k, v = e['kind'], e['node']
        st = {u: 'plain' if e['prob'][u] == 0 else 'window' for u in spots}
        for u in spots:
            if e['visited'][u] and e['prob'][u] == 0:
                st[u] = 'muted'
        es = {}
        if v:
            st[v] = 'active' if k != 'stay' else 'good'
            for c in e['children']:
                es[v, c] = 'active'
                if k == 'moved':
                    st[c] = 'good'
        if k == 'done':
            st[target] = 'good' if e['prob'][target] else 'bad'
        cap, sub, hold = words(e, case, notes, seen)
        rows = [(f'vertex {u}', frac(e['prob'][u]), *([st[u]] if st[u] != 'plain' else [])) for u in sorted(spots) if e['visited'][u]]
        sc.frame([GraphView(spots, line, styles=st, edge_styles=es, rings=[(target, STYLES['gold'][1])], height=290),
                  QueueView([str(u) for u in e['q']], 'Next up', '(nobody)')], cap, sub, hold,
                 side=MapView(rows, 'The chances', ('', '')), counters={'second': e['second'] if k != 'done' else t},
                 legend=[(STYLES['gold'][1], 'the target'), (ACTIVE, 'the frog jumps from here'), (style('window')[1], 'the frog may be here')])
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_every_second(*case) == exactly_t(*case) == in_time(*case) == want
    assert by_every_second(*HARD_WAIT) == Fraction(1, 6) and exactly_t(*HARD_WAIT) == 0
    assert by_every_second(*HARD_LEAVE) == 0 and in_time(*HARD_LEAVE) == Fraction(1, 2)
    return [
        (build(HARD_WAIT, 'Hard example: n = 8, edges = [[1,2],[1,3],[2,4],[2,5],[2,6],[3,7],[7,8]], t = 4, target = 5. Answer: 1/6.', NOTES_WAIT),
         "Go down to the target, multiply the chances, and return the result only if it took exactly t jumps. Both of LeetCode's examples pass. Here the frog gets to "
         "vertex 5 after 2 seconds and is stuck there. After 4 seconds, it's still there with a chance of 1/6, and you'd return 0."),
        (build(HARD_LEAVE, 'Hard example: n = 6, edges = [[6,1],[4,1],[2,4],[4,3],[5,6]], t = 3, target = 4. Answer: 0.', NOTES_LEAVE),
         "Now allow fewer than t jumps as well. LeetCode's examples still pass. Here the frog may be at vertex 4 after the first second, but in the second one it has to jump on. "
         "You'd return 1/2, and the answer is 0."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: n = 7, edges = [[1,2],[1,3],[1,7],[2,4],[2,6],[3,5]], t = 2, target = 4')
    finish(sc, 1377, "Watch how a vertex hands all of its chance on to its children. Only a vertex without children keeps what it has.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
