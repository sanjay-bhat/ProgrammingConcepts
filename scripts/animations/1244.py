#!/usr/bin/env python3
"""#1244 Design A Leaderboard: one number per player, and sort only when somebody asks.

The trace comes from running the notebook's Python solution with a recorder added; the algorithm lines are
unchanged. `sorted` and `sum` are stand-ins that do the same as the built-in ones and report it.
"""
import builtins
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# LeetCode example 1
MAIN = [('addScore', 1, 73), ('addScore', 2, 56), ('addScore', 3, 39), ('addScore', 4, 51), ('addScore', 5, 4), ('top', 1),
        ('reset', 1), ('reset', 2), ('addScore', 2, 51), ('top', 3)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's example, where nobody gets points twice.
# Notes are keyed by the number of the call, or by 'start' / 'done', and hold the frame.
# 1) Storing the new points instead of adding them.
HARD_ADD = [('addScore', 1, 50), ('addScore', 2, 70), ('addScore', 1, 40), ('top', 1), ('addScore', 3, 60), ('addScore', 2, 10), ('top', 2)]
NOTES_ADD = {
    'start': "In LeetCode's example, nobody gets points a second time without a reset. Here, two players do.",
    2: 'Simply storing the 40 would take points away from player 1, who has just won some.',
    5: 'Another 10 for player 2. Only 10 points, but added to the 70, they count.',
    'done': "Store the new points without adding, and the two answers would be 70 and 100.",
}
# 2) A sorted list next to the map, and the old total stays in it.
HARD_OLD = [('addScore', 1, 50), ('addScore', 2, 40), ('addScore', 1, 30), ('top', 2), ('reset', 1), ('top', 1)]
NOTES_OLD = {
    'start': 'Suppose you also keep a list of all the scores, always sorted, so that top is quick.',
    2: "In that sorted list, the 80 would be added. But the old 50 has to go, and that's easy to forget.",
    4: 'The list would lose the 80 now. The forgotten 50 would still be in there, and nobody owns it.',
    'done': 'With the old 50 still in the list, the two answers would be 130 and 50.',
}


def answers(calls, how='right'):
    """What top returns, by the slow and certain way, or by one of the two first attempts."""
    score, everything, out = {}, [], []
    for name, *args in calls:
        if name == 'addScore':
            p, s = args
            score[p] = s if how == 'store' else score.get(p, 0) + s
            everything.append(score[p])                          # 'old': the total from before stays in the list
        elif name == 'reset':
            everything.remove(score.pop(args[0]))
        else:
            pool = list(everything if how == 'old' else score.values())
            total = 0
            for _ in range(args[0]):
                best = max(pool)
                pool.remove(best)
                total += best
            out.append(total)
    return out


def trace(calls):
    events, st = [], dict(call=-1, out=[], scores={})

    def rec(kind, **kw):
        events.append(dict(kind=kind, call=st['call'], out=list(st['out']), scores=dict(st['scores']), **kw))

    def sorted(values, reverse):
        r = builtins.sorted(values, reverse=reverse)
        rec('sorted', values=r)
        return r

    def sum(values):
        r = builtins.sum(values)
        st['out'].append(r)
        rec('sum', values=list(values), total=r)
        return r

    # ---- the notebook's solution, with rec() calls added ----
    class Leaderboard:
        def __init__(self):
            self.scores: dict[int, int] = {}
            st['scores'] = self.scores                           # display only
            rec('start')

        def addScore(self, player_id: int, score: int) -> None:
            before = self.scores.get(player_id)                  # display only
            self.scores[player_id] = self.scores.get(player_id, 0) + score
            rec('add', player=player_id, score=score, before=before)

        def top(self, k: int) -> int:
            return sum(sorted(self.scores.values(), reverse=True)[:k])

        def reset(self, player_id: int) -> None:
            before = self.scores[player_id]                      # display only
            del self.scores[player_id]
            rec('reset', player=player_id, before=before)

    board = Leaderboard()
    for i, (name, *args) in enumerate(calls):
        st['call'] = i
        getattr(board, name)(*args)
    rec('done')
    assert st['out'] == answers(calls)
    return events


def listed(xs):
    xs = [str(x) for x in xs]
    return ' and '.join([', '.join(xs[:-1]), xs[-1]] if len(xs) > 1 else xs)


def words(e, calls, notes, seen, gone):
    k = e['kind']
    first = k not in seen
    seen.add(k)
    note = notes.get(k if k in ('start', 'done') else e['call'], '') if k != 'sorted' else ''
    if k == 'start':
        return ('The board is empty. We keep one number for each player: all the points so far.',
                note or 'There is no order in the map. We only sort when somebody asks for the best ones.', KEY)
    if k == 'done':
        return (f"All the calls are done. top returned {listed(e['out'])}.", note or 'Adding and resetting took one step each. Only top had to look at everybody.', END)
    if k == 'add':
        p, s, now = e['player'], e['score'], e['scores'][e['player']]
        if e['before'] is not None:
            return (f"Player {p} gets {s} more points. {e['before']} plus {s} is {now}.", note or 'The new points are added to the old ones.', KEY)
        if p in gone:
            return (f"Player {p} is back, with {s} points.", f"There were {gone[p]} before the reset, but those are gone. So player {p} starts again from 0.", KEY)
        return f"Player {p} is new, and starts with {s} points.", note or ('A new player counts as 0 so far. So adding works here, too.' if first else ''), KEY if note else 1.9 if first else 1.1
    if k == 'reset':
        return (f"Player {e['player']} is reset. Out of the map, and the {e['before']} points are gone.",
                note or ('No list has to be repaired, because there is only this one map.' if first else ''), KEY if note or first else 1.6)
    want = calls[e['call']][1]
    if k == 'sorted':
        return (f"Somebody asks for the top {want}. Sort all the scores, the largest one first.",
                'The map stays as it is. We sort a copy.' if first else '', KEY if first else 1.8)
    if want == 1:
        return f"The largest score is {e['total']}. That's the answer.", note, KEY if note else 2.0
    return f"The first {want} are {listed(e['values'])}. Together, that's {e['total']}.", note, KEY


def build(calls, subtitle, notes=None):
    sc = Scene('#1244 Design A Leaderboard', subtitle, side_width=250)
    legend = [(ACTIVE, 'changed now'), (style('window')[1], 'sorted'), (style('good')[1], 'counted')]
    seen, gone = set(), {}
    for e in trace(calls):
        k = e['kind']
        chips = [(f"{name.replace('addScore', 'add')}({','.join(map(str, args))})", 'active' if i == e['call'] and k != 'done' else 'muted' if i < e['call'] or k == 'done' else 'plain') for i, (name, *args) in enumerate(calls)]
        rows = [(f'player {p}', s, *(['active'] if k == 'add' and p == e['player'] else [])) for p, s in e['scores'].items()]
        pairs = list(e['scores'].items())
        looks, title = {}, 'All scores, in no order'
        if k in ('sorted', 'sum'):
            pairs.sort(key=lambda x: -x[1])
            title = 'A sorted copy'
            looks = {i: 'good' if k == 'sum' and i < calls[e['call']][1] else 'window' for i in range(len(pairs))}
        if k == 'add':
            looks = {[p for p, _ in pairs].index(e['player']): 'active'}
        line = ArrayView([s for _, s in pairs] or ['-'], looks, indices=False, subs={i: f'player {p}' for i, (p, _) in enumerate(pairs)}, cell=70)
        cap, sub, hold = words(e, calls, notes or {}, seen, gone)
        if k == 'reset':
            gone[e['player']] = e['before']
        sc.frame([ChipsView(chips, 'Calls', size=15), TextView([], title), line],
                 cap, sub, hold, side=MapView(rows, 'scores', headers=('player', 'points')), legend=legend,
                 counters={'returned': ', '.join(map(str, e['out'])) or '-'})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert answers(MAIN) == answers(MAIN, 'store') == answers(MAIN, 'old') == [73, 141]      # both first attempts pass it
    assert answers(HARD_ADD) == [90, 170] and answers(HARD_ADD, 'store') == [70, 100]
    assert answers(HARD_OLD) == [120, 40] and answers(HARD_OLD, 'old') == [130, 50]
    return [
        (build(HARD_ADD, 'Hard example: players 1 and 2 get points twice. Answers: 90 and 170.', NOTES_ADD),
         "Write scores[player] = score. That passes LeetCode's example, because nobody gets points twice there. Here, the 40 would replace the 50, "
         "and you'd return 70 and 100. The points have to be added to what's there."),
        (build(HARD_OLD, 'Hard example: a player gets more points, and is reset later. Answers: 120 and 40.', NOTES_OLD),
         "Keep a sorted list of all scores next to the map, so that top is quick. Each time, you insert the new total. If you forget to take out the old one, LeetCode's example still "
         "works. Here, player 1 would be in the list twice, with 80 and with 50, and you'd return 130 and 50."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1')
    finish(sc, 1244, "Watch player 2 come back after the reset: the points start from 0 again, so it's 51 now, and not 107.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
