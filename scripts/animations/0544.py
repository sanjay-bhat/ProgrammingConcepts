#!/usr/bin/env python3
"""#544 Output Contest Matches: pair the first with the last, round by round, and use each pair as a longer name.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The hard example also runs the wrong first attempt.
"""
import os
import re
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 8                                                        # LeetCode example 2
NOTES_MAIN = {
    (2, 0): "The list is still in order of strength, so it's first with last again, and not two neighbours.",
    'done': "Teams 1 and 2 are in different halves. So they can meet only in the final.",
}

# Hard example (interactive page only). Notes are keyed by (round, match), or by the kind of step, and hold the frame.
# Pair the neighbours after the first round. That's right for LeetCode's first example, n = 4.
HARD = 16
NOTES_HARD = {
    (2, 0): "Its neighbour is (2,15). Pair those two, and teams 1 and 2 would meet in round 2 already.",
    (3, 0): "The same again, now with longer names. We never have to look inside them.",
    'done': "Pair neighbours after the first round, and the text would begin with ((((1,16),(2,15)). The two best teams would meet in round 2.",
}


def from_the_final(n):
    """An independent answer, written from the final down: among s teams, the opponent of team t is s + 1 - t."""
    def place(t, s):
        return str(t) if s > n else f'({place(t, 2 * s)},{place(s + 1 - t, 2 * s)})'
    return place(1, 2)


def neighbours(n):
    """The first attempt: first with last in round 1, and then always two neighbours."""
    teams = [f'({i},{n + 1 - i})' for i in range(1, n // 2 + 1)]
    while len(teams) > 1:
        teams = [f'({a},{b})' for a, b in zip(teams[::2], teams[1::2])]
    return teams[0]


def trace(n):
    events = []
    st = dict(round=0, made=[])                                      # made: every match so far, as (front, back)

    def rec(kind, teams, pairs=(), **kw):
        events.append(dict(kind=kind, teams=list(teams), pairs=list(pairs), round=st['round'], made=list(st['made']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findContestMatch(self, n: int) -> str:
            teams = [str(team) for team in range(1, n + 1)]
            rec('start', teams)
            while len(teams) > 1:
                pairs = []
                st['round'] += 1                                     # display only
                for i in range(len(teams) // 2):
                    pairs.append(f'({teams[i]},{teams[-1 - i]})')
                    st['made'].append((teams[i], teams[-1 - i]))     # display only
                    rec('match', teams, pairs, i=i)
                teams = pairs
                if len(teams) > 1:                                   # display only
                    rec('next', teams)
            try:                                                     # so the last step is tied to the return line
                return teams[0]
            finally:
                rec('done', teams)

    assert Solution().findContestMatch(n) == from_the_final(n)
    return events


def words(e, n, notes, seen):
    k = e['kind']
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return f"{n} teams, from the strongest to the weakest. Fold the list, so that the first one meets the last one.", "Each match is written as one text, and becomes an entry of the next round.", STEP
    if k == 'next':
        s = len(e['teams'])
        return f"Round {e['round']} is complete. Its {s} matches are the entries for the next round.", "The first one has team 1 in it, the second one team 2. So they're in order already." if first else '', KEY if first else STEP
    if k == 'done':
        return "One entry is left, and that's the whole tournament.", notes['done'], END
    i, teams = e['i'], e['teams']
    a, b = teams[i], teams[-1 - i]
    note = notes.get((e['round'], i), '')
    what = 'team ' if a.isdigit() else ''
    if len(teams) == 2:
        return f"Only two entries are left. {'They' if not a.isdigit() else 'The two teams'} meet in the final.", note, STEP
    which = ['The first one meets the last one', 'The second one meets the second to last', 'The third one meets the third to last'][i] if i < 3 else 'And the next two, further inside'
    return f"{which}: {what}{a} against {what}{b}.", note, KEY if note else STEP if e['round'] < 2 or i == 0 else 1.0


def build(n, subtitle, notes):
    final = from_the_final(n)
    order = re.findall(r'\d+', final)                                # the teams from left to right in the finished plan
    depth = n.bit_length() - 1
    sc = Scene('#544 Contest Matches: first with last, in every round', subtitle, width=960, height=330 + 62 * depth + 160)
    legend = [(ACTIVE, 'this match'), (style('window')[1], 'the two that meet'), (style('good')[1], 'finished matches')]

    def spot(name):
        at = [order.index(t) for t in re.findall(r'\d+', name)]
        d = name.count('(') and max(len(m) for m in re.findall(r'\(+', name))
        return (sum(at) / len(at) + 0.5) / n, 1 - d / depth, d

    def best(name):
        return min(map(int, re.findall(r'\d+', name)))
    seen = set()
    for e in trace(n):
        k = e['kind']
        nodes, text, looks, edges, estyles = {}, {}, {}, [], {}
        for t in order:
            nodes[t], text[t], looks[t] = spot(t)[:2], t, 'plain'
        for a, b in e['made']:
            m = f'({a},{b})'
            nodes[m], text[m], looks[m] = spot(m)[:2], f'{best(a)}-{best(b)}', 'good'
            edges += [(m, a), (m, b)]
        now = ()
        if k == 'match':
            now = (e['teams'][e['i']], e['teams'][-1 - e['i']])
            m = f'({now[0]},{now[1]})'
            looks[m] = 'active'
            for t in now:
                looks[t] = 'window'
                estyles[m, t] = 'active'
        half = len(e['pairs'])
        top = [(t, 'window' if t in now else 'muted' if k == 'match' and (j < half or j >= len(e['teams']) - half) else 'plain' if k != 'done' else 'good') for j, t in enumerate(e['teams'])]
        views = [GraphView(nodes, edges, styles=looks, edge_styles=estyles, text=text, height=62 * depth + 50),
                 ChipsView(top, title='The list now' if k != 'done' else 'The result', size=13)]
        if k == 'match':
            views.append(ChipsView([(p, 'active' if j == half - 1 else 'good') for j, p in enumerate(e['pairs'])], title='The next list', size=13))
        cap, sub, hold = words(e, n, notes, seen)
        sc.frame(views, cap, sub, hold, legend=legend, counters={'round': e['round'], 'matches': len(e['made'])})
    return sc


def hard():
    """A harder input for the interactive page (scripts/motion_build.py)."""
    assert neighbours(4) == from_the_final(4) == '((1,4),(2,3))' and from_the_final(8) == '(((1,8),(4,5)),((2,7),(3,6)))'
    assert neighbours(HARD).startswith('((((1,16),(2,15)),') and from_the_final(HARD).startswith('((((1,16),(8,9)),((4,13),(5,12))),')
    return [
        (build(HARD, 'Hard example: 16 teams, four rounds.', NOTES_HARD),
         "Pair the first with the last in round 1, and then join two neighbours in each later round. For LeetCode's first example with 4 teams, that's right, "
         "because only two matches are left. With 16 teams, (1,16) would meet (2,15) in round 2, and the two best teams wouldn't both reach the final."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: n = 8. Each match shows the strongest team from both sides.', NOTES_MAIN)
    finish(sc, 544, "Watch the start of round 2. The match (1,8) meets the last one in the list, (4,5), and not its neighbour (2,7).",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
