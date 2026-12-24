#!/usr/bin/env python3
"""#1136 Parallel Courses: count what's still missing, and take everything that's ready.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# (n, relations, where each course is drawn)
MAIN = (3, [[1, 3], [2, 3]], {1: (0.1, 0.0), 2: (0.1, 1.0), 3: (0.85, 0.5)})                 # LeetCode example 1
SAMPLES = [((3, [[1, 3], [2, 3]]), 2), ((3, [[1, 2], [2, 3], [3, 1]]), -1)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by the arrow being followed, or by the kind of step, and hold the frame.
# 1) A plain breadth-first search, which lets a course in with its first prerequisite.
HARD_SHORTCUT = (5, [[1, 2], [2, 3], [3, 4], [1, 4], [5, 4]],
                 {1: (0.0, 0.0), 2: (0.5, 0.0), 3: (1.0, 0.0), 4: (0.6, 1.0), 5: (0.0, 1.0)})
NOTES_SHORTCUT = {
    'start': "Course 4 needs three others. Two of them are ready right away, but the third is at the end of a chain.",
    (1, 4): "A plain breadth-first search would put 4 into semester 2 now, because it has been reached.",
    (3, 4): "This was the slowest one of the three, and it's the one that decides.",
    'done': "If course 4 went in with its first prerequisite, you'd count only 3 semesters.",
}
# 2) Looking for a circle only at the start.
HARD_CIRCLE = (5, [[1, 2], [1, 5], [2, 3], [3, 4], [4, 2]],
               {1: (0.0, 0.0), 5: (0.3, 1.0), 2: (0.35, 0.0), 3: (1.0, 0.0), 4: (0.68, 1.0)})
NOTES_CIRCLE = {
    'start': "Course 1 needs nothing, so we can begin. That doesn't mean that we'll get to the end.",
    (1, 2): "Course 2 also needs 4, and 4 needs 3, and 3 needs 2. That's a circle.",
    'done': "If you'd only checked that some course is ready at the start, you'd say 2 semesters.",
}


def round_by_round(n, relations):
    """The slow, certain answer: in each semester, check every course against every relation."""
    done, semesters = set(), 0
    while len(done) < n:
        ready = {c for c in range(1, n + 1) if c not in done and all(a in done for a, b in relations if b == c)}
        if not ready:
            return -1
        done |= ready
        semesters += 1
    return semesters


def first_attempt(n, relations, at_first_sight=False, circle_at_start=False):
    """The notebook's loop with one common slip switched on."""
    missing = [sum(b == c for _, b in relations) for c in range(n + 1)]
    layer = [c for c in range(1, n + 1) if not missing[c]]
    seen, semesters, taken = set(layer), 0, 0
    if not layer:
        return -1
    while layer:
        semesters, taken, new = semesters + 1, taken + len(layer), []
        for c in layer:
            for a, b in relations:
                if a == c:
                    missing[b] -= 1
                    if b not in seen and (at_first_sight or not missing[b]):
                        seen.add(b)
                        new.append(b)
        layer = new
    return semesters if circle_at_start or taken == n else -1


def trace(n, relations):
    events = []
    want = round_by_round(n, relations)
    st = dict(q=[], missing=[], done=[], plan=[[]])

    def rec(kind, **kw):
        events.append(dict(kind=kind, q=list(st['q']), missing=list(st['missing']), done=list(st['done']),
                           plan=[list(p) for p in st['plan']], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minimumSemesters(self, n, relations):
            adj = [[] for _ in range(n + 1)]
            indegree = [0] * (n + 1)
            for pre, next_course in relations:
                adj[pre].append(next_course)
                indegree[next_course] += 1
            st['missing'] = indegree                            # display only
            rec('start')
            q = deque(i for i in range(1, n + 1) if indegree[i] == 0)
            st['q'] = q                                         # display only
            rec('first')
            semesters = 0
            taken = 0

            while q:
                for _ in range(len(q)):
                    course = q.popleft()
                    taken += 1
                    st['done'].append(course)                   # display only
                    st['plan'][-1].append(course)               # display only
                    rec('take', at=course)
                    for nxt in adj[course]:
                        indegree[nxt] -= 1
                        if indegree[nxt] > 0:                   # display only
                            rec('lower', at=course, to=nxt)
                        if indegree[nxt] == 0:
                            q.append(nxt)
                            rec('ready', at=course, to=nxt)
                semesters += 1
                rec('semester', count=semesters)
                st['plan'].append([])                           # display only

            ans = semesters if taken == n else -1
            rec('done', ans=ans)
            return ans

    assert Solution().minimumSemesters(n, relations) == want
    return events


def listed(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def words(e, n, note):
    k = e['kind']
    if k == 'start':
        return ("An arrow means \"comes before\". For each course, count how many prerequisites it's still missing.",
                note or 'The number stands below the course. How many semesters do we need?', KEY)
    if k == 'first':
        q = e['q']
        if len(q) == 1:
            return f"Course {q[0]} isn't missing anything. So it's ready for the first semester.", 'It goes into the queue.', STEP
        return f"Courses {listed(q)} aren't missing anything. So they're ready for the first semester.", 'They go into the queue.', STEP
    if k == 'take':
        return f"Semester {len(e['plan'])}: take course {e['at']}.", "Next, look at the courses that need it." if e['more'] else 'No other course needs it.', 1.2
    if k == 'lower':
        a, b, left = e['at'], e['to'], e['missing'][e['to']]
        return (f"Course {b} needs {a}, so it's missing one less now. That leaves {left}, and it still has to wait.",
                note or 'It takes the last prerequisite to make a course ready, not the first one.', KEY)
    if k == 'ready':
        a, b = e['at'], e['to']
        return (f"Course {b} needs {a}, and that was the last one missing. Now it's ready.",
                note or "But this semester has started already. So it has to wait for the next one.", KEY)
    if k == 'semester':
        return f"Semester {e['count']} is over.", f"{len(e['done'])} of {n} courses are done.", STEP
    if e['ans'] < 0:
        left = [c for c in range(1, n + 1) if c not in e['done']]
        return f"Nothing is ready, but courses {listed(left)} are left. They wait for each other. The answer is -1.", note, END
    return f"All {n} courses are done, after {e['ans']} semesters.", note or 'Every course was taken as early as it could be.', END


def build(problem, subtitle, notes=None):
    n, relations, pos = problem
    sc = Scene('#1136 Parallel Courses: take everything that is ready', subtitle, side_width=250)
    legend = [(style('gold')[1], 'ready'), (ACTIVE, 'taking now'), (style('good')[1], 'done'), (REJECT, 'stuck')]
    for e in trace(n, [list(r) for r in relations]):
        k, at, to = e['kind'], e.get('at'), e.get('to')
        e['more'] = k == 'take' and any(a == at for a, _ in relations)
        note = (notes or {}).get((at, to) if to else k, '')
        styles, labels = {}, {}
        for c in range(1, n + 1):
            if c == at:
                styles[c] = 'active'
            elif c in e['done']:
                styles[c] = 'good'
            elif c in e['q']:
                styles[c] = 'gold'
            elif k == 'done':
                styles[c] = 'bad'
            if c not in e['done']:
                labels[c] = f"missing {e['missing'][c]}"
        arrows = {(a, b): 'muted' for a, b in relations if a in e['done']}
        if to:
            arrows[at, to] = 'active'
        graph = GraphView(pos, [tuple(r) for r in relations], directed=True, styles=styles, labels=labels,
                          edge_styles=arrows, rings=[(to, ACTIVE)] if to else [], height=250)
        rows = [(f'semester {i}', listed(p), 'good' if i < len(e['plan']) or k in ('semester', 'done') else 'active')
                for i, p in enumerate(e['plan'], 1) if p]
        cap, sub, hold = words(e, n, note)
        sc.frame([graph, QueueView([(str(c), 'gold') for c in e['q']], 'Ready', empty='(nobody)')], cap, sub, hold,
                 side=MapView(rows, 'The plan', headers=('when', 'courses'), empty='(nothing yet)'),
                 counters={'done': f"{len(e['done'])} of {n}"}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert round_by_round(*a) == first_attempt(*a) == want
        assert first_attempt(*a, at_first_sight=True) == first_attempt(*a, circle_at_start=True) == want
    assert round_by_round(*HARD_SHORTCUT[:2]) == 4 and first_attempt(*HARD_SHORTCUT[:2], at_first_sight=True) == 3
    assert round_by_round(*HARD_CIRCLE[:2]) == -1 and first_attempt(*HARD_CIRCLE[:2], circle_at_start=True) == 2
    return [
        (build(HARD_SHORTCUT, 'Hard example: course 4 has a quick prerequisite and a slow one. Answer: 4.', NOTES_SHORTCUT),
         "Walk through the courses with a plain breadth-first search, and count the layers. That passes both of LeetCode's examples. Here it reaches "
         "course 4 from course 1, and puts it into semester 2. But 4 also needs 3, which can't be done before semester 3. The answer is 4, not 3."),
        (build(HARD_CIRCLE, 'Hard example: the circle comes after the first course. Answer: -1.', NOTES_CIRCLE),
         "Return -1 only if no course is ready at the start. That passes both examples too. Here courses 1 and 5 are no problem, and then it gets stuck: "
         "2, 3 and 4 wait for each other. You'd return 2. To notice it, you have to count the courses you took."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: n = 3, relations = [[1,3],[2,3]]')
    finish(sc, 1136, "Watch the number below course 3: it's ready only when the last prerequisite is done, and then it still has to wait for the next semester.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
