#!/usr/bin/env python3
"""#1311 Get Watched Videos by Your Friends: walk level by level, count the videos, sort.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import defaultdict, deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# (watchedVideos, friends, id, level)
VIDEOS, FRIENDS = [["A", "B"], ["C"], ["B", "C"], ["D"]], [[1, 2], [0, 3], [0, 3], [1, 2]]
MAIN = (VIDEOS, FRIENDS, 0, 2)                                   # LeetCode example 2
SAMPLES = [((VIDEOS, FRIENDS, 0, 1), ["B", "C"]), (MAIN, ["D"])]
SPOTS = {0: (0.08, 0.5), 1: (0.45, 0.05), 2: (0.45, 0.95), 3: (0.82, 0.5)}

# Hard examples (interactive page only). The first attempts below pass both of LeetCode's examples.
# Notes are keyed by (kind, person, friend or video) or by 'start' / 'done', and hold the frame.
# 1) Taking all friends of friends, and leaving out only yourself.
HARD_CLOSE = ([["A"], ["B"], ["C"], ["D", "E"], ["D"]], [[1, 2], [0, 2, 3], [0, 1, 4], [1], [2]], 0, 2)
SPOTS_CLOSE = {0: (0.45, 0.02), 1: (0.25, 0.5), 2: (0.65, 0.5), 3: (0.05, 0.95), 4: (0.85, 0.95)}
NOTES_CLOSE = {
    'start': "Look at 1 and 2. They know each other, and both of them are friends of person 0.",
    ('known', 1, 2): "2 is a friend of a friend. But 2 is also a direct friend, so the shortest way is 1 step, not 2.",
    'done': "If you only leave out yourself, 1 and 2 are counted as well. You'd return B, C, E, D.",
}
# 2) Marking people when they leave the queue, not when they enter it.
HARD_TWICE = ([["C"], ["C"], ["C"], ["A"], ["B"]], [[1, 2], [0, 3, 4], [0, 3], [1, 2], [1]], 0, 2)
SPOTS_TWICE = {0: (0.05, 0.6), 1: (0.45, 0.05), 2: (0.45, 0.95), 3: (0.85, 0.7), 4: (0.85, 0.05)}
NOTES_TWICE = {
    ('known', 2, 3): "3 is still waiting in the queue, but it's marked already. Without that mark, 3 would get in twice.",
    'done': "With person 3 in the queue twice, A counts 2 times. You'd return B, A, in the wrong order.",
}


def by_all_distances(watched, friends, id, level):
    """The slow, certain answer: the shortest way between all pairs of people."""
    n = len(friends)
    dist = [[0 if i == j else 1 if j in friends[i] else 10 ** 9 for j in range(n)] for i in range(n)]
    for k in range(n):
        for i in range(n):
            for j in range(n):
                dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])
    seen = [v for p in range(n) if dist[id][p] == level for v in watched[p]]
    return sorted(set(seen), key=lambda v: (seen.count(v), v))


def count_and_sort(watched, people):
    seen = [v for p in people for v in watched[p]]
    return sorted(set(seen), key=lambda v: (seen.count(v), v))


def only_not_me(watched, friends, id, level):
    """First attempt 1: friends of friends, without yourself, and nobody else is left out."""
    people = {id}
    for _ in range(level):
        people = {f for p in people for f in friends[p]} - {id}
    return count_and_sort(watched, people)


def marked_late(watched, friends, id, level):
    """First attempt 2: people are marked when they leave the queue."""
    visited, queue = set(), [id]
    for _ in range(level):
        visited.update(queue)
        queue = [f for p in queue for f in friends[p] if f not in visited]
    return count_and_sort(watched, queue)


def trace(watchedVideos, friends, id, level):
    events = []

    def rec(kind, person=None, to=None, at=0):
        if kind == 'known' and to == came.get(person):
            kind = 'back'
        if kind == 'new':
            came[to] = person
        events.append(dict(kind=kind, person=person, to=to, at=at, level=dict(steps), queue=list(st['q']), freq=dict(st['freq']), order=st.get('order')))
    st, came, steps = {'freq': {}}, {}, {id: 0}

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def watchedVideosByFriends(self, watchedVideos: list[list[str]], friends: list[list[int]], id: int, level: int) -> list[str]:
            visited = {id}
            q = deque([id])
            st['q'] = q                                          # display only
            rec('start')
            for _ in range(level):
                now = steps[q[0]] + 1 if q else 0                # display only
                for _ in range(len(q)):
                    person = q.popleft()
                    for f in friends[person]:
                        if f not in visited:
                            visited.add(f)
                            q.append(f)
                            steps[f] = now                       # display only
                            rec('new', person, f, now)
                        else:                                    # display only
                            rec('known', person, f, now)
                rec('level', at=now)

            freq: dict[str, int] = defaultdict(int)
            st['freq'] = freq                                    # display only
            for person in q:
                for video in watchedVideos[person]:
                    freq[video] += 1
                    rec('count', person, video)

            try:                                                 # so the step is tied to the return line
                return sorted(freq, key=lambda v: (freq[v], v))
            finally:
                st['order'] = sorted(freq, key=lambda v: (freq[v], v))
                rec('done')

    assert Solution().watchedVideosByFriends(watchedVideos, friends, id, level) == by_all_distances(watchedVideos, friends, id, level)
    return events


def people(ids):
    ids = [str(x) for x in ids]
    return ids[0] if len(ids) == 1 else ', '.join(ids[:-1]) + ' and ' + ids[-1]


def words(e, case, notes, seen):
    watched, friends, me, level = case
    k, p, to = e['kind'], e['person'], e['to']
    note = (notes or {}).get(k if p is None else (k, p, to), '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return (f"You are person {me}. We want everybody who is exactly {level} steps away.",
                note or "So start at person 0, and walk outward, one level at a time.", KEY)
    if k == 'new':
        return (f"Person {p} knows person {to}. {to} is new, so {to} is {e['at']} step{'s' if e['at'] > 1 else ''} away.",
                note or ("Mark each person right away, and put them into the queue." if first else ''), KEY if note or first else 1.7)
    if k == 'back':
        return f"Person {p} also knows person {to}. That's where we came from, so skip {to}.", note, KEY if note else 1.5
    if k == 'known':
        return (f"Person {p} also knows person {to}. But {to} is marked already, so skip {to}.",
                note or ("There's a way to get here that's just as short, or shorter." if first else ''), KEY if note or first else 1.5)
    if k == 'level':
        q = e['queue']
        who = 'nobody' if not q else f"person {q[0]}" if len(q) == 1 else people(q)
        if e['at'] < level:
            return f"Level {e['at']} is done. The queue holds exactly the people of this level: {who}.", note or "Now their friends, for the next level.", 2.4
        return f"Level {e['at']} is done, and that's the one we want. So it's {who}.", note or "Everybody else is closer, or farther away. Now count what they've watched.", KEY
    if k == 'count':
        return f"Person {p} has watched {to}. That makes {e['freq'][to]}.", note, KEY if note else 1.6
    o = e['order']
    why = "Only one video, so there's nothing to sort." if len(o) == 1 else "The rarest video comes first. For the same count, it goes by the alphabet."
    return f"Sort by count, then by title: {', '.join(o)}.", note or why, END


def build(case, spots, subtitle, notes=None):
    watched, friends, me, level = case
    sc = Scene("#1311 Get Watched Videos by Your Friends: level by level", subtitle, side_width=240)
    legend = [(ACTIVE, 'we look at this one'), (style('window')[1], 'marked'), (style('good')[1], 'the level we want')]
    edges = sorted({(min(a, b), max(a, b)) for a in range(len(friends)) for b in friends[a]})
    seen = set()
    for e in trace(*case):
        k, p, to = e['kind'], e['person'], e['to']
        styles = {v: 'good' if e['level'].get(v) == level else 'window' if v in e['level'] else 'plain' for v in spots}
        est, rings = {}, []
        if k in ('new', 'known', 'back'):
            styles[p] = 'active'
            est[min(p, to), max(p, to)] = 'active' if k == 'new' else 'muted'
            rings = [(to, ACTIVE if k == 'new' else MUTED)]
        if k == 'count':
            rings = [(p, ACTIVE)]
        labels = {v: ('you' if v == me else 'saw ' + ', '.join(watched[v])) for v in spots}
        rows = [(v, str(c), 'active') if k == 'count' and v == to else (v, str(c)) for v, c in
                (e['freq'].items() if k != 'done' else [(v, e['freq'][v]) for v in e['order']])]
        cap, sub, hold = words(e, case, notes, seen)
        sc.frame([GraphView(spots, edges, styles=styles, edge_styles=est, rings=rings, height=235, labels=labels),
                  QueueView([f'person {x}' for x in e['queue']], 'Queue')],
                 cap, sub, hold, side=MapView(rows, 'Videos', ('title', 'count')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_all_distances(*case) == only_not_me(*case) == marked_late(*case) == want
    assert by_all_distances(*HARD_CLOSE) == ["E", "D"] and only_not_me(*HARD_CLOSE) == ["B", "C", "E", "D"]
    assert by_all_distances(*HARD_TWICE) == ["A", "B"] and marked_late(*HARD_TWICE) == ["B", "A"]
    return [
        (build(HARD_CLOSE, SPOTS_CLOSE, 'Hard example: two friends who know each other, level = 2. Answer: ["E","D"].', NOTES_CLOSE),
         "Take the friends of your friends, and leave out yourself. That passes both of LeetCode's examples. But here, two of your friends know each other. They're friends of "
         "friends as well, but they're only 1 step away. You'd return [\"B\",\"C\",\"E\",\"D\"], and the right answer is [\"E\",\"D\"]."),
        (build(HARD_TWICE, SPOTS_TWICE, 'Hard example: a person with two ways to reach them, level = 2. Answer: ["A","B"].', NOTES_TWICE),
         "Mark people only when they leave the queue. Both of LeetCode's examples still pass, although person 3 gets in twice there as well. Here, that makes a difference: "
         "person 3's video counts double and moves behind the other one. You'd return [\"B\",\"A\"], not [\"A\",\"B\"]."),
    ]


def main():
    args = cli()
    sc = build(MAIN, SPOTS, 'LeetCode example 2: id = 0, level = 2')
    finish(sc, 1311, "Watch person 3. Two people lead there, but 3 is marked the first time and gets into the queue only once.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
