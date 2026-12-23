#!/usr/bin/env python3
"""#752 Open the Lock: breadth-first search, one round per click.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The search reaches hundreds of codes, so the picture shows
a small window of them (the ones around the way to the target) and counts the rest.
"""
import heapq
import os
import sys
from collections import deque
from itertools import count
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

GAP = None
# LeetCode example 1. Left: first wheel on 0. Right: first wheel on 1. Third wheel always on 0.
MAIN = (["0201", "0101", "0102", "1212", "2002"], "0202",
        [[f'0{b}0{c}' for c in range(3)] + [GAP] + [f'1{b}0{c}' for c in range(3)] for b in range(3)])
SAMPLES = [(MAIN[0], MAIN[1], 6), (["8888"], "0009", 1),
           (["8887", "8889", "8878", "8898", "8788", "8988", "7888", "9888"], "8888", -1)]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's three examples.
# Notes are keyed by (kind, code) or (kind, turns) or 'start' / 'found', and hold the frame.
# 1) Leaving the wheels alone that are already right.
HARD_LEAVE = (["0002"], "0003", [[f'{a}00{c}' for c in range(4)] for a in range(2)])
NOTES_LEAVE = {
    'start': "Only the last wheel is wrong. So why would you touch the first one?",
    ('dead', '0002'): "The direct way is closed. If only the last wheel may turn, you'd have to go all the way round: 9, 8, 7 and so on.",
    ('new', '1002'): "This is right next to the deadend. With the first wheel on 1, it's a different code, and it's allowed.",
    'found': "The first wheel turned away and came back. That costs 2 clicks. Leave it alone, and you'd need 7.",
}
# 2) Always going on from the code that looks closest to the target.
HARD_CLOSEST = (["0011", "0022"], "0023", [[f'00{b}{c}' for c in range(4)] for b in range(3)])
NOTES_CLOSEST = {
    'start': "It's tempting to always go on from the code that looks closest to the target, and forget about the others.",
    ('dead', '0022'): "It's right next to the target, but it's closed. A search that rushed up to here now has to squeeze around it.",
    ('new', '0013'): "The search in rounds finds this one in round 4, because it kept every other way open too.",
    'found': "All 5 clicks went towards the target. Follow the closest code each time, and you'd come out with 7.",
}


def step(c, w, delta):
    return c[:w] + str((int(c[w]) + delta) % 10) + c[w + 1:]


def only_wrong_wheels(deadends, target):
    """First attempt 1: the same search, but wheels that are right at the start never turn."""
    dead, dist, q = set(deadends), {'0000': 0}, deque(['0000'])
    while q and '0000' not in dead:
        c = q.popleft()
        if c == target:
            return dist[c]
        for w in range(4):
            if target[w] != '0':
                for delta in (1, -1):
                    n = step(c, w, delta)
                    if n not in dead and n not in dist:
                        dist[n] = dist[c] + 1
                        q.append(n)
    return -1


def closest_first(deadends, target):
    """First attempt 2: always go on from the code with the fewest clicks left to the target."""
    left = lambda c: sum(min((int(a) - int(b)) % 10, (int(b) - int(a)) % 10) for a, b in zip(c, target))
    dead, seen, k = set(deadends), {'0000'}, count()
    q = [(left('0000'), next(k), 0, '0000')]
    while q and '0000' not in dead:
        _, _, n, c = heapq.heappop(q)
        if c == target:
            return n
        for w in range(4):
            for delta in (1, -1):
                x = step(c, w, delta)
                if x not in dead and x not in seen:
                    seen.add(x)
                    heapq.heappush(q, (left(x), next(k), n + 1, x))
    return -1


def trace(deadends, target, watch=()):
    events = []
    st = {'round': {'0000': 0}, 'came': {}, 'per': [], 'dead': set()}

    def rec(kind, turns, **kw):
        events.append(dict(kind=kind, turns=turns, round=dict(st['round']), per=list(st['per']),
                           dead=set(st['dead']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def openLock(self, deadends: list[str], target: str) -> int:
            dead = set(deadends)
            if "0000" in dead:
                return -1
            if target in dead:
                return -1
            if target == "0000":
                return 0

            queue = deque(["0000"])
            visited = {"0000"}
            rec('start', 0)
            turns = 0

            while queue:
                turns += 1
                st['per'].append(0)
                rec('turn', turns, size=len(queue))
                for _ in range(len(queue)):
                    cur = queue.popleft()
                    for w in range(4):
                        for delta in (1, -1):
                            d = list(cur)
                            d[w] = str((int(d[w]) + delta) % 10)
                            nxt = "".join(d)
                            if nxt == target:
                                way = [nxt, cur]
                                while way[-1] in st['came']:
                                    way.append(st['came'][way[-1]])
                                rec('found', turns, cur=cur, nxt=nxt, way=way[::-1], total=len(visited))
                                return turns
                            if nxt not in visited and nxt not in dead:
                                visited.add(nxt)
                                queue.append(nxt)
                                st['came'][nxt] = cur
                                st['per'][-1] += 1
                                if nxt in watch:
                                    st['round'][nxt] = turns
                                    rec('new', turns, cur=cur, nxt=nxt, w=w)
                            elif nxt in dead and nxt in watch and cur in watch and nxt not in st['dead']:
                                st['dead'].add(nxt)
                                rec('dead', turns, cur=cur, nxt=nxt)
            return -1

    got = Solution().openLock(deadends, target)
    return got, events


WHEELS = ['first', 'second', 'third', 'last']


def words(e, target, notes, seen):
    k, n = e['kind'], e['turns']
    own = notes is None
    note = (notes or {}).get(k) or (notes or {}).get((k, e.get('nxt', n)))
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return (f"The lock shows 0000. Find the fewest clicks to {target}.",
                note or "Each code has 8 neighbours. We only draw a few of the 10,000 codes.", KEY if note else 2.2)
    if k == 'turn':
        what = "0000" if e['size'] == 1 else f"each of the {e['size']} codes of round {n - 1}"
        return (f"Round {n}: try every click from {what}.",
                "Whatever is new after this round takes exactly 1 click." if own and n == 1 else '', 1.8 if n == 1 else STEP)
    if k == 'dead':
        why = "The lock would be stuck there, so we never step on it." if first else ''
        return f"{e['nxt']} is a deadend. No way through from {e['cur']}.", note or why, KEY if note or own and first else 1.7
    if k == 'new':
        why = ''
        if own and e['nxt'] == '1000':
            why = "The first wheel was right already. We try this too, because a detour may need it."
        return (f"From {e['cur']} to {e['nxt']}: new, {n} click{'s' if n > 1 else ''} from the start.", note or why,
                KEY if note or why else 0.95)
    return (f"From {e['cur']} to {target}: that's the target, in round {n}. The answer is {n}.",
            note or "Every shorter way was tried in an earlier round, so nothing can beat it.", END)


def build(data, subtitle, notes=None):
    deadends, target, window = data
    watch = {c for row in window for c in row if c}
    pos = {c: (r, k) for r, row in enumerate(window) for k, c in enumerate(row) if c}
    sc = Scene('#752 Open the Lock: one round per click', subtitle, side_width=250)
    legend = [(ACTIVE, 'turning from'), (CURSOR, 'code we get'), (style('bad')[1], 'deadend')]
    got, events = trace(deadends, target, watch)
    seen = set()
    for e in events:
        k = e['kind']
        styles = {pos[c]: f'region{n}' for c, n in e['round'].items()}
        styles.update({pos[c]: 'bad' for c in deadends if c in pos})
        styles.update({(r, c): 'muted' for r, row in enumerate(window) for c, v in enumerate(row) if v is None})
        rings, links = [], []
        if k in ('new', 'dead', 'found'):
            if e['cur'] in pos:
                rings.append((pos[e['cur']], ACTIVE))
            rings.append((pos[e['nxt']], CURSOR))
        if k == 'found':
            assert all(c in pos for c in e['way']) and len(e['way']) == got + 1
            rings = []
            for a, b in zip(e['way'], e['way'][1:]):
                styles[pos[b]] = 'good'
                (ra, ca), (rb, cb) = pos[a], pos[b]
                links.append(dict(src=pos[a], dst=pos[b], lift=(34 if ra == 0 else -34) if abs(ca - cb) > 1 else 0))
            styles[pos['0000']] = 'good'
        table = DPTableView(window, styles=styles, rings=rings, links=links, max_cell=74, gap=9, font=17)
        rows = [('0', '1 code', 'region0')] + [(f'{i}', f"{n} new" if i < e['turns'] or k == 'found' else '...', f'region{i}') for i, n in enumerate(e['per'], 1)]
        if k == 'found':
            rows[-1] = (f"{e['turns']}", 'the target', 'good')
        cap, sub, hold = words(e, target, notes, seen)
        sc.frame([TextView([], title=f'Some of the codes (the target is {target})'), table], cap, sub, hold, side=MapView(rows, 'All codes, by round', headers=('clicks', 'codes')),
                 counters={'round': e['turns']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for deadends, target, want in SAMPLES:                      # both first attempts pass LeetCode's examples
        assert trace(deadends, target)[0] == only_wrong_wheels(deadends, target) == closest_first(deadends, target) == want
    assert trace(*HARD_LEAVE)[0] == 5 and only_wrong_wheels(*HARD_LEAVE[:2]) == 7
    assert trace(*HARD_CLOSEST)[0] == 5 and closest_first(*HARD_CLOSEST[:2]) == 7
    return [
        (build(HARD_LEAVE, 'Hard example: deadends = ["0002"], target = "0003". Three wheels are right already. Answer: 5.', NOTES_LEAVE),
         "Why turn a wheel that's already right? Leaving those alone passes all of LeetCode's examples. Here the only way left would then be "
         "backwards, through 9, 8, 7 and so on, and that takes 7 clicks. The answer is 5, because the first wheel can step aside and come back."),
        (build(HARD_CLOSEST, 'Hard example: deadends = ["0011","0022"], target = "0023". Answer: 5.', NOTES_CLOSEST),
         "Always going on from the code that's closest to the target finds a way quickly, and it passes all of LeetCode's examples. Here it "
         "runs into a dead end, squeezes around it, and answers 7. The answer is 5."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'deadends = ["0201","0101","0102","1212","2002"], target = "0202"')
    finish(sc, 752, "Watch the first wheel: it's right from the start, but it turns away and comes back, because that's the only short way around the deadends.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
