#!/usr/bin/env python3
"""#332 Reconstruct Itinerary: fly greedily, but write an airport down only when stuck there.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'          # the input isn't one of LeetCode's examples, or adds to one

# The smallest input where "always fly to the smallest airport" gets stuck early.
TICKETS = [["JFK", "KUL"], ["JFK", "NRT"], ["NRT", "JFK"]]
POS = {'JFK': (0.15, 0.5), 'KUL': (0.95, 0.5), 'NRT': (0.55, 0.0)}

# Hard examples (interactive page only). Notes are keyed by (kind, airport, how many tickets
# used so far) or 'start' / 'done' and replace that frame's second caption line, or both
# lines if it's a pair (held as a KEY moment).
# 1) The smallest first flight goes to ATL, which does have a ticket out, but only to a dead
#    end. Checking that the next airport isn't a dead end passes LeetCode's samples (and the
#    example above) and still strands two tickets. Answer: JFK, SFO, JFK, ATL, BOS.
HARD1 = ([["JFK", "ATL"], ["ATL", "BOS"], ["JFK", "SFO"], ["SFO", "JFK"]],
         {'JFK': (0.5, 0.5), 'ATL': (0.95, 0.05), 'BOS': (0.95, 0.95), 'SFO': (0.05, 0.5)})
HARD1_NOTES = {
    'start': "ATL isn't a dead end itself, since it has a ticket out. The trouble is one flight further on.",
    ('fly', 'JFK', 1): "ATL has a ticket out, so checking one flight ahead sees nothing wrong with it.",
    ('stuck', 'BOS', 2): "Two tickets are still unused. That's fine, because BOS is only being written down as the last stop.",
    ('stuck', 'ATL', 2): "ATL is used up too, so it goes just before BOS. The end of the trip is being built backwards.",
    ('fly', 'JFK', 3): "Back at JFK there's still a ticket to SFO. This round trip will land before ATL and BOS in the answer.",
    'done': "Looking one flight ahead would have flown JFK, ATL, BOS and stopped with two tickets left over.",
}
# 2) Two identical tickets from JFK to ATL. Keeping the tickets in a set passes LeetCode's
#    samples, but here it throws one away and returns 5 airports instead of 6.
HARD2 = ([["JFK", "ATL"], ["JFK", "ATL"], ["ATL", "JFK"], ["ATL", "SFO"], ["SFO", "ATL"]],
         {'JFK': (0.05, 0.5), 'ATL': (0.5, 0.5), 'SFO': (0.95, 0.5)})
HARD2_NOTES = {
    'start': "There are two separate tickets from JFK to ATL, and both have to be used.",
    ('fly', 'JFK', 1): "One copy is torn up. The other one stays in the list.",
    ('fly', 'JFK', 3): "Same flight again, on the second ticket. Tickets run out, but airports can repeat as often as needed.",
    ('stuck', 'ATL', 5): "This is the third visit to ATL and the first time there's nothing left to fly on.",
    'done': "Keeping the tickets in a set would have lost one JFK to ATL flight and returned only 5 airports.",
}


def trace(tickets):
    events, calls, used = [], [], []

    def rec(kind, graph, result, **kw):
        events.append(dict(kind=kind, left={k: list(v) for k, v in graph.items()}, result=list(result),
                           calls=list(calls), used=list(used), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    graph = defaultdict(list)
    for src, dst in sorted(tickets, reverse=True):
        graph[src].append(dst)

    result = []
    rec('start', graph, result)

    def dfs(airport):
        calls.append(airport)
        rec('arrive', graph, result, at=airport)
        while graph[airport]:
            nxt = graph[airport][-1]
            used.append((airport, nxt))
            rec('fly', graph, result, at=airport, to=nxt)
            dfs(graph[airport].pop())
            rec('back', graph, result, at=airport)
        result.append(airport)
        rec('stuck', graph, result, at=airport)
        calls.pop()

    dfs('JFK')
    rec('done', graph, result, answer=result[::-1])
    return events


def words(e, seen, notes=None):
    k = e['kind']
    if notes is None:
        return _words(e, seen)
    left = e['left'].get(e.get('at')) or []
    if k == 'start':
        cap, hold = "Group the tickets by departure, smallest destination last so pop() takes it.", KEY
    elif k == 'arrive':
        cap, hold = f"Arrive at {e['at']}. " + (f"Its unused tickets go to {', '.join(reversed(left))}." if left
                                                else "It has no unused tickets."), QUICK * 2.4
    elif k == 'fly':
        cap, hold = f"{e['at']} takes its smallest ticket: fly to {e['to']}.", STEP
    elif k == 'stuck':
        cap, hold = f"No tickets left at {e['at']}: write it down. Written so far: {', '.join(e['result'])}.", STEP
    elif k == 'back':
        cap, hold = f"Back at {e['at']}. " + (f"It still has a ticket to {left[-1]}, so the loop keeps going." if left
                                              else "Nothing left to fly on here either."), STEP if left else QUICK * 2.4
    else:
        cap, hold = f"Reverse the written-down list: {' → '.join(e['answer'])}.", END
    sub = ""
    note = notes.pop((k, e['at'], len(e['used'])) if 'at' in e else k, None)       # each note shows once
    if note:
        cap, sub = note if isinstance(note, tuple) else (cap, note)
        hold = END if k == 'done' else KEY
    return cap, sub, hold


def _words(e, seen):
    k = e['kind']
    if k == 'start':
        return ("Group the tickets by departure, smallest destination last so pop() takes it.",
                "JFK's list is [NRT, KUL]: KUL comes out first.", STEP)
    if k == 'arrive':
        return (f"dfs({e['at']}): arrive at {e['at']}.", "", QUICK * 2)
    if k == 'fly':
        if e['at'] == 'JFK' and e['to'] == 'KUL':
            return ("JFK takes its smallest ticket: fly to KUL and tear the ticket up.",
                    "A plain greedy walk would write JFK, KUL now and be stuck with 2 tickets left.", KEY)
        return (f"{e['at']} still has a ticket: fly {e['at']} → {e['to']}.", "", STEP)
    if k == 'stuck':
        if not seen.get('stuck'):
            seen['stuck'] = True
            return (f"KUL has no tickets out: we're stuck, so write KUL down.",
                    "A dead end can only be the LAST stop. The list is built from the end backwards.", KEY)
        return (f"No tickets left at {e['at']}: write it down. Written so far: {', '.join(e['result'])}.", "", STEP)
    if k == 'back':
        if e['at'] == 'JFK' and e['left'].get('JFK'):
            return ("Back at JFK, and it still has the NRT ticket, so the loop keeps going.",
                    "That's why it's `while`, not `if`: the detour to KUL is already placed at the end.", KEY)
        return (f"Back at {e['at']}.", "", QUICK * 2)
    return (f"Reverse the written-down list: {' → '.join(e['answer'])}.",
            "Every ticket used once, and the dead end KUL landed last on its own.", END)


def build(TICKETS, POS, notes=None):
    notes = dict(notes) if notes else None
    events = trace(TICKETS)
    sc = Scene('#332 Reconstruct Itinerary: write it down when stuck',
               'tickets = [' + ','.join(f'["{a}","{b}"]' for a, b in TICKETS) + ']. Start at JFK; smallest name first.')
    legend = [(ACTIVE, 'current airport'), (style('muted')[1], 'ticket used'), (style('good')[1], 'written down')]
    seen = {}
    for e in events:
        k = e['kind']
        styles = {a: 'good' for a in e['result']}
        if e['calls']:
            styles[e['calls'][-1]] = 'active'
        copies, flown = Counter(map(tuple, TICKETS)), Counter(e['used'])
        edges = [(a, b) if n == 1 else (a, b, f'{n - flown[a, b]} left') for (a, b), n in copies.items()]
        estyles = {ed: 'muted' for ed in e['used'] if flown[ed] == copies[ed]}
        if k == 'fly':
            estyles[(e['at'], e['to'])] = 'active'
        graph = GraphView(POS, edges, directed=True, styles=styles, edge_styles=estyles, height=200, split=True)
        res = e['result']
        written = ArrayView(res + [''] * (len(TICKETS) + 1 - len(res)), styles={i: 'good' for i in range(len(res))},
                            title='written down', cell=58, indices=False)
        final = e.get('answer') or []
        itin = ArrayView(final + [''] * (len(TICKETS) + 1 - len(final)), styles={i: 'window' for i in range(len(final))},
                         title='reversed    ', cell=58, indices=False)
        stack = StackView([f'dfs({a})' for a in e['calls']], 'Call stack')
        tickets_left = len(TICKETS) - len(e['used'])
        cap, sub, hold = words(e, seen, notes)
        sc.frame([graph, written, itin], cap, sub, hold, side=stack,
                 counters={'tickets left': tickets_left}, legend=legend)
    return sc


def look_ahead(tickets):
    """First attempt: fly to the smallest airport that isn't a dead end, unless it's the last ticket."""
    graph = defaultdict(list)
    for a, b in sorted(tickets):
        graph[a].append(b)
    route, left = ['JFK'], len(tickets)
    while graph[route[-1]]:
        here = graph[route[-1]]
        good = [b for b in here if graph[b] or left == 1] or here[:1]
        here.remove(good[0])
        route.append(good[0])
        left -= 1
    return route


def prove():
    """The first attempts pass LeetCode's samples and get the hard examples wrong."""
    answer = lambda tickets: trace(tickets)[-1]['answer']
    as_set = lambda tickets: answer([list(t) for t in {tuple(t) for t in tickets}])
    one = [["MUC", "LHR"], ["JFK", "MUC"], ["SFO", "SJC"], ["LHR", "SFO"]]
    two = [["JFK", "SFO"], ["JFK", "ATL"], ["SFO", "ATL"], ["ATL", "JFK"], ["ATL", "SFO"]]
    for tickets, ans in ((one, "JFK MUC LHR SFO SJC"), (two, "JFK ATL JFK SFO ATL SFO"), (TICKETS, "JFK NRT JFK KUL")):
        assert answer(tickets) == look_ahead(tickets) == as_set(tickets) == ans.split()
    assert answer(HARD1[0]) == "JFK SFO JFK ATL BOS".split() and look_ahead(HARD1[0]) == "JFK ATL BOS".split()
    assert answer(HARD2[0]) == "JFK ATL JFK ATL SFO ATL".split() and len(as_set(HARD2[0])) == 5


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(*HARD1, HARD1_NOTES),
             "ATL has a ticket out, but it only leads to a dead end. Checking one flight ahead passes both LeetCode "
             "samples and strands two tickets here. The answer is JFK, SFO, JFK, ATL, BOS."),
            (build(*HARD2, HARD2_NOTES),
             "There are two identical tickets from JFK to ATL. Keep the tickets in a set and both LeetCode samples "
             "pass, but here one flight disappears and the answer comes out one airport short.")]


def main():
    args = cli()
    sc = build(TICKETS, POS)
    finish(sc, 332, "Watch the walk reach KUL first: it's a dead end, so KUL is written down first, which makes it "
                    "the last stop once the list is reversed, while JFK goes on to use the NRT tickets.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
