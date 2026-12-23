#!/usr/bin/env python3
"""#210 Course Schedule II: write courses down in the order they become free.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import deque, defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

N_COURSES = 4
PREREQS = [[1, 0], [2, 0], [3, 1], [3, 2]]          # LeetCode example 2: the diamond
POS = {0: (0.0, 0.5), 1: (0.5, 0.05), 2: (0.5, 0.95), 3: (1.0, 0.5)}

# Hard examples (interactive page only). Notes are keyed by ('dec', course, course it
# unlocks), ('pop', course) or 'start' / 'seed' / 'done' and replace that frame's second
# caption line, or both lines if it's a pair (held as a KEY moment).
# 1) Half the courses can be taken and the other half wait on each other. Returning the list
#    without checking its length passes all three LeetCode samples and gives [0,4,5] here.
#    Answer: [].
HARD1 = (6, [[1, 0], [2, 1], [3, 2], [1, 3], [4, 0], [5, 4]],
         {0: (0.0, 0.5), 1: (0.35, 0.05), 2: (0.68, 0.05), 3: (0.52, 0.5), 4: (0.25, 0.98), 5: (0.75, 0.98)})
HARD1_NOTES = {
    'start': "Courses 1, 2 and 3 go round in a circle. Courses 4 and 5 are nowhere near it.",
    'seed': "Course 1 needs two things: course 0, which is free, and course 3, which comes after it.",
    ('dec', 0, 1): "Its other prerequisite is course 3, and 3 needs 2, and 2 needs 1. That can never be finished.",
    ('dec', 4, 5): "The courses outside the circle all go through normally, so nothing looks wrong yet.",
    'done': ("The queue is empty with only 3 of 6 courses written down. Return [], not [0, 4, 5].",
             "Without the length check, this half-finished list would be returned as if it were an answer."),
}
# 2) Course 3 is one step from course 0, but also at the end of a longer chain. Writing a
#    course down the first time an arrow reaches it puts 3 before 2, and sorting by number
#    of prerequisites puts 4 before 3. Both pass LeetCode's samples. Answer: [0,5,1,2,3,4].
HARD2 = (6, [[3, 0], [1, 0], [2, 1], [3, 2], [4, 3]],
         {0: (0.0, 0.5), 1: (0.25, 0.03), 2: (0.55, 0.03), 3: (0.7, 0.6), 4: (1.0, 0.6), 5: (0.25, 0.98)})
HARD2_NOTES = {
    'start': "Course 3 can be reached straight from 0, and also the long way round through 1 and 2.",
    'seed': "Course 5 has no arrows at all. It still has to appear in the answer, so it starts in the queue too.",
    ('dec', 0, 3): "Write 3 down the first time an arrow reaches it and it lands before course 2, which it needs.",
    ('dec', 2, 3): "The long way round has caught up, so 3 can finally be taken.",
    ('pop', 4): "Course 4 has only one prerequisite and 3 has two, yet 3 has to come first. Counting prerequisites doesn't give an order.",
    'done': ("All 6 courses written down, so the order is valid: [0, 5, 1, 2, 3, 4].",
             "Writing courses down when first reached would have put 3 before 2, which breaks an arrow."),
}


def trace(numCourses, prerequisites):
    events = []
    st = {'done_edges': set()}

    def rec(kind, in_degree, queue, order, **kw):
        events.append(dict(kind=kind, deg=list(in_degree), queue=list(queue), order=list(order),
                           done_edges=set(st['done_edges']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    adj = defaultdict(list)
    in_degree = [0] * numCourses
    rec('start', in_degree, [], [])

    for course, prereq in prerequisites:
        adj[prereq].append(course)
        in_degree[course] += 1

    queue = deque(i for i in range(numCourses) if in_degree[i] == 0)
    order = []
    rec('seed', in_degree, queue, order)

    while queue:
        node = queue.popleft()
        order.append(node)
        rec('pop', in_degree, queue, order, node=node)
        for neighbor in adj[node]:
            in_degree[neighbor] -= 1
            st['done_edges'].add((node, neighbor))
            if in_degree[neighbor] == 0:
                queue.append(neighbor)
            rec('dec', in_degree, queue, order, node=node, nb=neighbor)

    result = order if len(order) == numCourses else []
    rec('done', in_degree, queue, order, result=result)
    return events


def words(e, seen, N_COURSES, notes=None):
    k = e['kind']
    if notes is None:
        return _words(e, seen)
    if k == 'start':
        cap, sub, hold = f"Each pair [a, b] is an arrow b → a. Find an order for all {N_COURSES} courses.", "", KEY
    elif k == 'seed':
        free = [str(v) for v in e['queue']]
        cap = ("Count each course's prerequisites. " + (f"Only course {free[0]} needs" if len(free) == 1 else
               f"Courses {' and '.join(free)} need") + " nothing, so the queue starts there.")
        sub, hold = "", KEY
    elif k == 'dec' and e['deg'][e['nb']]:
        cap, sub, hold = f"Course {e['nb']} drops to {e['deg'][e['nb']]}, not 0, so it waits.", "", STEP
    else:
        cap, sub, hold = _words(e, seen)
    note = notes.get((k, e['node'], e['nb']) if k == 'dec' else ((k, e['node']) if k == 'pop' else k))
    if note:
        cap, sub = note if isinstance(note, tuple) else (cap, note)
        hold = END if k == 'done' else KEY
    return cap, sub, hold


def _words(e, seen):
    k = e['kind']
    if k == 'start':
        return ("Each pair [a, b] is an arrow b → a: take b before a.",
                "We want an order for all 4 courses that never breaks an arrow.", STEP)
    if k == 'seed':
        return ("Count each course's prerequisites. Course 3 needs two: 1 and 2.",
                "Only course 0 needs nothing, so it starts in the queue.", KEY)
    if k == 'pop':
        if not seen.get('pop'):
            seen['pop'] = True
            return (f"Take course {e['node']} and write it down: order = {e['order']}.",
                    "Every course it unlocks now has one prerequisite fewer.", KEY)
        return (f"Take course {e['node']} and write it down: order = {e['order']}.", "", STEP)
    if k == 'dec':
        d, nb = e['deg'][e['nb']], e['nb']
        if d == 0:
            return (f"Course {nb} drops to 0: everything it needs is written down, so it joins the queue.",
                    "", STEP)
        return (f"Course {nb} drops to {d}, not 0. It still needs course 2, so it waits.",
                "Writing 3 down now would put it before one of its prerequisites.", KEY)
    return (f"All {len(e['order'])} courses written down, so the order is valid: {e['result']}.",
            "LeetCode shows [0,2,1,3]; any order that respects every arrow is accepted.", END)


def build(N_COURSES, PREREQS, POS, notes=None):
    events = trace(N_COURSES, PREREQS)
    sc = Scene('#210 Course Schedule II: the order you take them in',
               f'numCourses = {N_COURSES}, prerequisites = {str(PREREQS).replace(" ", "")}. Arrow b → a: take b first.')
    edges = [(p, c) for c, p in PREREQS]
    legend = [(style('good')[1], 'written down'), (ACTIVE, 'just taken'), (CURSOR, 'count being lowered')]
    seen = {}
    for e in events:
        k = e['kind']
        styles = {v: 'good' for v in e['order']}
        if k == 'done' and not e['result']:
            styles.update({v: 'bad' for v in range(N_COURSES) if v not in e['order']})
        if k in ('pop', 'dec'):
            styles[e['node']] = 'active'
        estyles = {ed: 'muted' for ed in e['done_edges']}
        rings = []
        if k == 'dec':
            estyles[(e['node'], e['nb'])] = 'active'
            rings.append((e['nb'], CURSOR))
        labels = {} if k == 'start' else {v: f'needs {d}' for v, d in enumerate(e['deg']) if v not in e['order']}
        graph = GraphView(POS, edges, directed=True, styles=styles, edge_styles=estyles,
                          labels=labels, rings=rings, height=205)
        q = QueueView([str(v) for v in e['queue']], 'Queue (courses at 0)')
        order = ArrayView([str(v) for v in e['order']] + [''] * (N_COURSES - len(e['order'])),
                          styles={i: 'good' for i in range(len(e['order']))}, title='order', cell=44, indices=False)
        rows = [] if k == 'start' else [(f'course {v}', str(d), 'good' if v in e['order'] else None)
                                         for v, d in enumerate(e['deg'])]
        cap, sub, hold = words(e, seen, N_COURSES, notes)
        sc.frame([graph, q, order], cap, sub, hold,
                 side=MapView(rows, 'Prerequisites left', headers=('course', 'in-degree')),
                 counters={'written': f"{len(e['order'])} / {N_COURSES}"}, legend=legend)
    return sc


def first_reached(n, prereqs):
    """First attempt: spread out from the free courses, writing each one down when first reached."""
    adj, needs = defaultdict(list), [0] * n
    for course, prereq in prereqs:
        adj[prereq].append(course)
        needs[course] += 1
    order = [v for v in range(n) if not needs[v]]
    for v in order:
        order += [w for w in adj[v] if w not in order]
    return order


def fewest_first(n, prereqs):
    """First attempt: sort the courses by how many prerequisites they have."""
    return sorted(range(n), key=lambda v: sum(course == v for course, _ in prereqs))


def valid(order, n, prereqs):
    return sorted(order) == list(range(n)) and all(order.index(b) < order.index(a) for a, b in prereqs)


def prove():
    """The first attempts pass LeetCode's samples and get the hard examples wrong."""
    last = lambda n, prereqs: trace(n, prereqs)[-1]
    for n, prereqs in ((2, [[1, 0]]), (N_COURSES, PREREQS), (1, [])):
        assert last(n, prereqs)['order'] == last(n, prereqs)['result']           # no length check: same answer
        for attempt in (first_reached, fewest_first):
            assert valid(attempt(n, prereqs), n, prereqs)
    assert last(*HARD1[:2])['result'] == [] and last(*HARD1[:2])['order'] == [0, 4, 5]
    assert last(*HARD2[:2])['result'] == [0, 5, 1, 2, 3, 4] and valid([0, 5, 1, 2, 3, 4], *HARD2[:2])
    assert not valid(first_reached(*HARD2[:2]), *HARD2[:2]) and not valid(fewest_first(*HARD2[:2]), *HARD2[:2])


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(*HARD1, HARD1_NOTES),
             "Three courses go round in a circle while the other three go through normally. Return the list without "
             "checking its length and every LeetCode sample passes, but here you get [0,4,5]. The answer is []."),
            (build(*HARD2, HARD2_NOTES),
             "Course 3 is one step from course 0 and also at the end of a longer chain. Writing courses down when "
             "they're first reached passes every LeetCode sample, but here it puts 3 before 2, which 3 needs.")]


def main():
    args = cli()
    sc = build(N_COURSES, PREREQS, POS)
    finish(sc, 210, "Watch course 3 after course 1 is taken: its count drops to 1, not 0, so it waits "
                    "until course 2 is written down too, and only then joins the order.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
