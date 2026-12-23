#!/usr/bin/env python3
"""#277 Find the Celebrity: every question rules out one person, then check the one who's left.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[1, 1, 0], [0, 1, 0], [1, 1, 1]]                        # LeetCode example 1
SAMPLES = [(MAIN, 1), ([[1, 0, 1], [1, 1, 0], [0, 1, 1]], -1)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by the question (a, b) or by 'left' / 'done', and hold the frame.
# 1) "The candidate knows nobody, so that's the celebrity."
HARD_STRANGER = [[1, 0, 1, 0, 1], [1, 1, 1, 0, 1], [0, 0, 1, 0, 1], [0, 1, 0, 1, 0], [0, 0, 0, 0, 1]]
NOTES_STRANGER = {
    'left': "4 knows nobody at all, as you'll see. That's half of what a celebrity needs.",
    (4, 3): "That was the last person 4 could have known. So 4 knows nobody. Would you stop here?",
    (3, 4): "3 has never heard of 4. When 2 was the candidate, 3 was ruled out, and nobody asked what 3 thinks of 4.",
    'done': "Only check that the candidate knows nobody, and you'd answer 4.",
}
# 2) "Everybody knows the candidate, so that's the celebrity."
HARD_FAN = [[1, 1, 0, 0, 1], [0, 1, 0, 1, 1], [0, 1, 1, 0, 1], [1, 0, 0, 1, 1], [0, 0, 1, 0, 1]]
NOTES_FAN = {
    (1, 2): "2 is out, and it was 1 who was asked. Nobody has asked 4 about 2.",
    'left': "4 came last in line, so 4 hasn't been asked a single question yet.",
    (4, 2): "2 was ruled out long ago, but 4 can still know them. The first pass never asks the candidate about people from earlier in the line.",
    'done': "All the others know 4, so if that's all you check, you'd answer 4.",
}


def celebrity(graph):
    """The slow, certain answer: look at every pair."""
    n = len(graph)
    for c in range(n):
        if all(graph[i][c] and not graph[c][i] for i in range(n) if i != c):
            return c
    return -1


def survivor(graph):
    c = 0
    for i in range(1, len(graph)):
        if graph[c][i]:
            c = i
    return c


def knows_nobody(graph):
    """First attempt 1: check only that the candidate knows nobody."""
    c = survivor(graph)
    return -1 if any(graph[c][i] for i in range(len(graph)) if i != c) else c


def known_by_all(graph):
    """First attempt 2: check only that everybody knows the candidate."""
    c = survivor(graph)
    return c if all(row[c] for row in graph) else -1


def trace(graph):
    events, asked = [], {}
    st = {'cand': 0, 'out': [], 'phase': 1}

    def rec(kind, **kw):
        events.append(dict(kind=kind, cand=st['cand'], out=list(st['out']), asked=dict(asked), phase=st['phase'], **kw))

    def knows(a, b):
        reply = bool(graph[a][b])
        asked[(a, b)] = reply
        if st['phase'] == 1:
            st['out'].append(a if reply else b)
        rec('ask', q=(a, b), reply=reply)
        return reply

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def findCelebrity(self, n: int) -> int:
            candidate = 0
            rec('start')
            for i in range(1, n):
                if knows(candidate, i):
                    candidate = i
                    st['cand'] = i
                    rec('switch')
            rec('left')
            st['phase'] = 2
            for i in range(n):
                if i == candidate:
                    continue
                if knows(candidate, i) or not knows(i, candidate):
                    try:                                       # so the step is tied to the return line
                        return -1
                    finally:
                        rec('done', answer=-1)
            try:                                               # so the step is tied to the return line
                return candidate
            finally:
                rec('done', answer=candidate)

    assert Solution().findCelebrity(len(graph)) == celebrity(graph)
    return events


class Panel(View):
    """A titled panel around another view (the answers so far in the side area)."""

    def __init__(self, title, inner, note=''):
        self.title, self.inner, self.note = title, inner, note

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        p.box(box, PANEL, PANEL_BORDER, 2, 12)
        p.text((x0 + 16, y0 + 14), self.title, 'bold', 18)
        if self.note:
            p.text((x0 + 16, y0 + 40), self.note, 'sans', 13, MUTED)
        self.inner.draw(p, (x0 + 20, y0 + 72, x1 - 20, y1 - 20))
        self.used = y1 - y0


def words(e, n, notes, seen):
    k, c, own = e['kind'], e['cand'], notes is None
    key = e.get('q', k)
    note = (notes or {}).get(key)
    if k == 'start':
        return (f"{n} people, and nobody has been asked anything. Person 0 is the first candidate.",
                "A celebrity knows nobody, and everybody else knows the celebrity.", STEP if not own else 2.0)
    if k == 'switch':
        return f"{c} takes over as the candidate.", '', STEP
    if k == 'left':
        return (f"{n - 1} questions, {n - 1} people out. Only {c} is left.",
                note or f"That makes {c} the only suspect, not the celebrity. Now check both rules against everybody.", KEY)
    if k == 'done':
        if e['answer'] < 0:
            return "One wrong answer is enough. There's no celebrity here, so the answer is -1.", note or '', END
        return (f"{c} knows nobody, and everybody knows {c}. The answer is {c}.",
                note or f"{len(e['asked'])} questions for {n} people. That's 3 times {n - 1}, the most it can ever take.", END)
    a, b = e['q']
    head = f"Does {a} know {b}? {'Yes' if e['reply'] else 'No'}."
    if e['phase'] == 1:
        first = own and e['reply'] not in seen
        seen.add(e['reply'])
        if e['reply']:
            return f"{head} So {a} is out: a celebrity knows nobody.", note or '', KEY if first or note else 1.6
        return (f"{head} So {b} is out: everybody knows a celebrity.",
                note or ("A yes rules out the one we asked, and a no rules out the one we asked about." if first else ''), KEY if first or note else 1.6)
    bad = e['reply'] == (a == c)
    if bad:
        why = f"A celebrity knows nobody, so {c} isn't one." if a == c else f"Everybody has to know a celebrity, so {c} isn't one."
        return f"{head} {why}", note or '', KEY
    return f"{head} That's what we'd expect if {c} is the celebrity.", note or '', KEY if note else STEP


def build(graph, subtitle, notes=None):
    n = len(graph)
    sc = Scene('#277 Find the Celebrity: one question, one person out', subtitle, side_width=300)
    legend = [(style('good')[1], 'the answer is yes'), (REJECT, 'the answer is no'), (CURSOR, 'candidate'), (style('muted')[1], 'ruled out')]
    seen = set()
    for e in trace(graph):
        k, c, q = e['kind'], e['cand'], e.get('q')
        st = {v: 'muted' if v in e['out'] else 'plain' for v in range(n)}
        if k == 'ask' and e['phase'] == 1 and e['out'][-1] == c:
            st[c] = 'bad'
        elif k == 'ask' and e['phase'] == 1:
            st[q[1]] = 'bad'
            st[c] = 'active'
        elif k == 'done':
            st[c] = 'good' if e['answer'] >= 0 else 'bad'
        else:
            st[c] = 'active'
        edges = [(a, b) for (a, b), yes in e['asked'].items() if yes and (a, b) != q]
        es = {}
        if q:
            edges.append((*q, 'yes' if e['reply'] else 'no'))
            es[q] = 'good' if e['reply'] else 'bad'
        people = GraphView(list(range(n)), edges, directed=True, styles=st, edge_styles=es, split=True,
                           rings=[(c, CURSOR)] if k != 'done' else [], height=350)
        cells = [['' if a == b else {None: '?', True: '1', False: '0'}[e['asked'].get((a, b))] for b in range(n)] for a in range(n)]
        cs = {}
        for a in range(n):
            for b in range(n):
                known = (a, b) in e['asked']
                cs[(a, b)] = 'muted' if not known else 'plain'
                if known and (k == 'done' or e['phase'] == 2 or k == 'left') and c in (a, b):
                    cs[(a, b)] = 'good' if e['asked'][(a, b)] == (b == c) else 'bad'
        table = TableView(cells, row_labels=list(range(n)), col_labels=list(range(n)), styles=cs, rings=[(q, ACTIVE)] if q else [])
        cap, sub, hold = words(e, n, notes, seen)
        sc.frame(people, cap, sub, hold, side=Panel('What we know so far', table, 'row knows column: 1 = yes, 0 = no'),
                 counters={'questions': len(e['asked'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for graph, want in SAMPLES:                                # both first attempts pass both samples
        assert celebrity(graph) == knows_nobody(graph) == known_by_all(graph) == want
    assert celebrity(HARD_STRANGER) == -1 and knows_nobody(HARD_STRANGER) == 4
    assert celebrity(HARD_FAN) == -1 and known_by_all(HARD_FAN) == 4
    return [
        (build(HARD_STRANGER, 'Hard example: person 4 knows nobody at all. Answer -1.', NOTES_STRANGER),
         "Person 4 is the last one standing and knows nobody. Checking only that passes both samples, but here it answers 4. "
         "Person 3 doesn't know 4, so there's no celebrity, and the answer is -1."),
        (build(HARD_FAN, 'Hard example: everybody knows person 4. Answer -1.', NOTES_FAN),
         "Everybody knows person 4. Checking only that passes both samples, but here it answers 4. Person 4 knows somebody who was "
         "ruled out earlier, so the answer is -1."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'graph = [[1,1,0],[0,1,0],[1,1,1]]. The code can only ask questions, one at a time.')
    finish(sc, 277, "Watch what each answer does in the first pass: a yes rules out the person we asked, and a no rules out the person we asked about. Either way, one is gone.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
