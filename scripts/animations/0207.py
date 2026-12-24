#!/usr/bin/env python3
"""#207 Course Schedule: take whatever is free; courses in a loop never get free.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import deque, defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'          # the input isn't one of LeetCode's examples, or adds to one

# A diamond (0 -> 1, 2 -> 3) whose last course is also part of the loop 3 -> 4 -> 5 -> 3.
N_COURSES = 6
PREREQS = [[1, 0], [2, 0], [3, 1], [3, 2], [4, 3], [5, 4], [3, 5]]
POS = {0: (0.0, 0.5), 1: (0.3, 0.05), 2: (0.3, 0.95), 3: (0.58, 0.5), 4: (1.0, 0.05), 5: (1.0, 0.95)}

# Hard examples (interactive page only). Notes are keyed by ('dec', course, course it
# unlocks), ('pop', course) or 'start' / 'seed' / 'done' and replace that frame's second
# caption line, or both lines if it's a pair (held as a KEY moment).
# 1) No loop at all, but three courses are each reached by two routes. A depth-first search
#    with one visited set calls that a loop, and queueing a course every time its count
#    drops takes courses twice. Both pass LeetCode's samples and say false. Answer: true.
HARD1 = (6, [[1, 0], [2, 0], [3, 1], [3, 2], [4, 2], [4, 3], [5, 3], [5, 4]],
         {0: (0.0, 0.5), 1: (0.27, 0.05), 2: (0.27, 0.95), 3: (0.55, 0.3), 4: (0.75, 0.95), 5: (1.0, 0.3)})
HARD1_NOTES = {
    'start': "Courses 3, 4 and 5 can each be reached by two different routes. Does that make a loop?",
    ('dec', 1, 3): "Queue it now and it would be taken again after course 2. Only the last prerequisite should let it in.",
    ('dec', 2, 3): "This is the second time an arrow has led to course 3. That's two routes meeting, not a loop.",
    ('dec', 3, 5): "Course 5 needs 3 and 4, and only 3 is done.",
    'done': ("Queue empty after 6 of 6 courses. Answer: true.",
             "Treating a course reached twice as a loop would have said false."),
}
# 2) The loop can't be reached from course 0, and course 2 is stuck behind it without being
#    part of it. Asking whether any course is free, or looking for a loop from course 0
#    only, passes both of LeetCode's samples and says true. Answer: false.
HARD2 = (6, [[1, 0], [2, 1], [4, 3], [5, 4], [3, 5], [2, 5]],
         {0: (0.0, 0.05), 1: (0.35, 0.05), 2: (1.0, 0.3), 3: (0.2, 0.95), 4: (0.95, 0.95), 5: (0.55, 0.5)})
HARD2_NOTES = {
    'start': "The loop is off to one side this time. No arrow leads into it from course 0.",
    'seed': "One course is free, so the answer looks like yes. A free course doesn't say anything about the others.",
    ('dec', 1, 2): "It's waiting on course 5, which is in the loop. Following arrows from 0 ends here without finding anything wrong.",
    'done': ("Queue empty after 2 of 6 courses. Answer: false.",
             "3, 4 and 5 wait on each other, and 2 waits on the loop. Counting catches them all without searching for it."),
}


def trace(numCourses, prerequisites):
    events = []
    st = {'taken': [], 'done_edges': set()}

    def rec(kind, in_degree, queue, count, **kw):
        events.append(dict(kind=kind, deg=list(in_degree), queue=list(queue), count=count,
                           taken=list(st['taken']), done_edges=set(st['done_edges']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    adj = defaultdict(list)
    in_degree = [0] * numCourses
    rec('start', in_degree, [], 0)

    for course, prereq in prerequisites:
        adj[prereq].append(course)
        in_degree[course] += 1

    queue = deque(i for i in range(numCourses) if in_degree[i] == 0)
    count = 0
    rec('seed', in_degree, queue, count)

    while queue:
        node = queue.popleft()
        count += 1
        st['taken'].append(node)
        rec('pop', in_degree, queue, count, node=node)
        for neighbor in adj[node]:
            in_degree[neighbor] -= 1
            st['done_edges'].add((node, neighbor))
            if in_degree[neighbor] == 0:
                queue.append(neighbor)
            rec('dec', in_degree, queue, count, node=node, nb=neighbor)

    rec('done', in_degree, queue, count, answer=count == numCourses)
    return events


def words(e, seen, N_COURSES, notes=None):
    k = e['kind']
    if notes is None:
        return _words(e, seen, N_COURSES)
    if k == 'dec' and e['deg'][e['nb']]:
        cap = f"Course {e['nb']} drops to {e['deg'][e['nb']]}: still waiting, so it stays out of the queue."
        sub, hold = "", STEP
    else:
        cap, sub, hold = _words(e, seen, N_COURSES)
    note = notes.get((k, e['node'], e['nb']) if k == 'dec' else ((k, e['node']) if k == 'pop' else k))
    if note:
        cap, sub = note if isinstance(note, tuple) else (cap, note)
        hold = END if k == 'done' else KEY
    return cap, sub, hold


def _words(e, seen, N_COURSES):
    k = e['kind']
    if k == 'start':
        return ("Each pair [a, b] is an arrow b → a: take b before a.",
                f"Can all {N_COURSES} courses be taken? Only a loop of arrows can stop us.", STEP)
    if k == 'seed':
        return ("Count each course's prerequisites (its in-degree). Only course 0 is at 0.",
                "Courses at 0 can be taken right now, so they start in the queue.", KEY)
    if k == 'pop':
        if not seen.get('pop'):
            seen['pop'] = True
            return (f"Take course {e['node']} from the queue. Taken so far: {e['count']}.",
                    "Every course it unlocks now has one prerequisite fewer.", KEY)
        return (f"Take course {e['node']}. Taken so far: {e['count']}.", "", STEP)
    if k == 'dec':
        d, nb = e['deg'][e['nb']], e['nb']
        if d == 0:
            return (f"Course {nb} drops to 0: its last prerequisite is done, so it joins the queue.",
                    "", STEP)
        if nb == 3 and d == 1:
            return (f"Course 3 drops to 1, not 0. It's still waiting on course 5.",
                    "But 5 waits on 4, and 4 waits on 3: none of them can ever be first.", KEY)
        return (f"Course {nb} drops to {d}: still waiting, so it stays out of the queue.",
                "Joining on every decrement would take it more than once.", STEP)
    stuck = [v for v in range(N_COURSES) if v not in e['taken']]
    return (f"Queue empty after {e['count']} of {N_COURSES} courses. Answer: false.",
            f"Courses {', '.join(map(str, stuck))} never reached 0: they're the loop. We never had to search for it.",
            END)


def build(N_COURSES, PREREQS, POS, notes=None):
    events = trace(N_COURSES, PREREQS)
    sc = Scene('#207 Course Schedule: take whatever is free',
               f'numCourses = {N_COURSES}, prerequisites = {str(PREREQS).replace(" ", "")}. Arrow b → a: take b first.')
    edges = [(p, c) for c, p in PREREQS]
    legend = [(style('good')[1], 'taken'), (ACTIVE, 'just taken'), (style('bad')[1], 'stuck in the loop')]
    seen = {}
    for e in events:
        k = e['kind']
        styles = {v: 'good' for v in e['taken']}
        if k in ('pop', 'dec'):
            styles[e['node']] = 'active'
        if k == 'done':
            styles.update({v: 'bad' for v in range(N_COURSES) if v not in e['taken']})
        estyles = {ed: 'muted' for ed in e['done_edges']}
        rings = []
        if k == 'dec':
            estyles[(e['node'], e['nb'])] = 'active'
            rings.append((e['nb'], CURSOR))
        labels = {} if k == 'start' else {v: f'needs {d}' for v, d in enumerate(e['deg']) if v not in e['taken']}
        graph = GraphView(POS, edges, directed=True, styles=styles, edge_styles=estyles,
                          labels=labels, rings=rings, height=300)
        q = QueueView([str(v) for v in e['queue']], 'Queue (courses at 0)')
        rows = [] if k == 'start' else [(f'course {v}', str(d), 'good' if v in e['taken'] else ('bad' if k == 'done' else None))
                for v, d in enumerate(e['deg'])]
        cap, sub, hold = words(e, seen, N_COURSES, notes)
        sc.frame([graph, q], cap, sub, hold,
                 side=MapView(rows, 'Prerequisites left', headers=('course', 'in-degree')),
                 counters={'taken': f"{e['count']} / {N_COURSES}"}, legend=legend)
    return sc


def arrows(prereqs):
    adj = defaultdict(list)
    for course, prereq in prereqs:
        adj[prereq].append(course)
    return adj


def any_free(n, prereqs):
    """First attempt: it's fine as long as some course needs nothing."""
    return len({course for course, _ in prereqs}) < n


def one_visited_set(n, prereqs):
    """First attempt: depth-first, and reaching any visited course again counts as a loop."""
    adj, visited, clean = arrows(prereqs), set(), True

    def dfs(v):
        nonlocal clean
        visited.add(v)
        for w in adj[v]:
            if w in visited:
                clean = False
            else:
                dfs(w)
    for v in range(n):
        if v not in visited and all(course != v for course, _ in prereqs):
            dfs(v)
    return clean and len(visited) == n


def loop_from_zero(n, prereqs):
    """First attempt: a correct loop check, but only started at course 0."""
    adj = arrows(prereqs)

    def clean(v, path):
        return v not in path and all(clean(w, path | {v}) for w in adj[v])
    return clean(0, frozenset())


def queue_every_time(n, prereqs):
    """First attempt: queue a course every time its count drops, not only at 0."""
    adj, count = arrows(prereqs), 0
    needs = [sum(course == v for course, _ in prereqs) for v in range(n)]
    queue = deque(v for v in range(n) if needs[v] == 0)
    while queue and count < 100:
        count += 1
        queue.extend(adj[queue.popleft()])
    return count == n


def prove():
    """The first attempts pass LeetCode's samples and get the hard examples wrong."""
    answer = lambda n, prereqs: trace(n, prereqs)[-1]['answer']
    for prereqs, ans in (([[1, 0]], True), ([[1, 0], [0, 1]], False)):
        for attempt in (answer, any_free, one_visited_set, loop_from_zero, queue_every_time):
            assert attempt(2, prereqs) is ans
    assert answer(*HARD1[:2]) is True
    assert one_visited_set(*HARD1[:2]) is False and queue_every_time(*HARD1[:2]) is False
    assert answer(*HARD2[:2]) is False
    assert any_free(*HARD2[:2]) is True and loop_from_zero(*HARD2[:2]) is True


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(*HARD1, HARD1_NOTES),
             "Three courses are each reached by two routes, but nothing goes round in a circle. A search with a "
             "single visited set passes both LeetCode samples, then calls this a loop and says false. The answer is true."),
            (build(*HARD2, HARD2_NOTES),
             "The loop can't be reached from course 0. Checking that some course is free, or searching for a loop "
             "from course 0 only, passes both LeetCode samples and says true here. The answer is false.")]


def main():
    args = cli()
    sc = build(N_COURSES, PREREQS, POS)
    finish(sc, 207, "Watch course 3 drop to 1 instead of 0: its last prerequisite is course 5, which is "
                    "waiting on 3 itself, so the loop never gets free and the count stops at 3 of 6.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
