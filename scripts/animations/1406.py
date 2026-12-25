#!/usr/bin/env python3
"""#1406 Stone Game III: from the last stone to the first, how far can you get ahead?

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. At the end, the game is played once with the moves that the
table says are best.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 2, 3, 7]                                              # LeetCode example 1
SAMPLES = [(MAIN, 'Bob'), ([1, 2, 3, -9], 'Alice'), ([1, 2, 3, 6], 'Tie')]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (position, number of stones) for an option, by ('move', position) or by 'start' / 'done', and hold the frame.
# 1) Always taking what gives the most right now.
HARD_GREEDY = [1, 1, 2, 3, 8]
NOTES_GREEDY = {
    'start': "All values are positive. So isn't it best to always take three?",
    (0, 1): "Only one point, but then Bob can't reach the 8.",
    (0, 3): "Four points right away. But that puts the 8 in front of Bob.",
    'done': "Always take the most you can get, and Alice would take 4 points and lose with 4 to 11.",
}
# 2) Thinking ahead for Alice only.
HARD_BOB = [1, -4, 5, -1, -4]
NOTES_BOB = {
    'start': "Alice would love to get the 5. Bob knows that.",
    (1, 3): "That gives Bob nothing at all. But Alice is stuck with the last stone, and that's why it's his best move.",
    'done': "Let Alice think ahead, but let Bob just grab the most, and you'd say Alice. Bob is smarter than that.",
}


def by_playing(values):
    """The slow, certain answer: play every possible game, with two separate scores."""
    def play(i, a, b, alice):
        if i == len(values):
            return a, b
        ends = [play(i + k, a + sum(values[i:i + k]) * alice, b + sum(values[i:i + k]) * (not alice), not alice) for k in (1, 2, 3) if i + k <= len(values)]
        return (max if alice else min)(ends, key=lambda e: e[0] - e[1])
    a, b = play(0, 0, 0, True)
    return 'Alice' if a > b else 'Bob' if b > a else 'Tie'


def grab(values, i):
    """How many stones give the most right now?"""
    return max((k for k in (1, 2, 3) if i + k <= len(values)), key=lambda k: (sum(values[i:i + k]), -k))


def first_attempt(values, alice_thinks=False):
    """Both players grab the most they can get, or only Bob does and Alice tries everything."""
    def lead(i, alice):
        if i == len(values):
            return 0
        moves = [k for k in (1, 2, 3) if i + k <= len(values)] if alice and alice_thinks else [grab(values, i)]
        ends = [(1 if alice else -1) * sum(values[i:i + k]) + lead(i + k, not alice) for k in moves]
        return max(ends)
    d = lead(0, True)
    return 'Alice' if d > 0 else 'Bob' if d < 0 else 'Tie'


def trace(stoneValue):
    events, st = [], dict(dp=[], known=len(stoneValue), options=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, dp=list(st['dp']), known=st['known'], options=list(st['options']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def stoneGameIII(self, stoneValue: list[int]) -> str:
            n = len(stoneValue)
            dp = [0] * (n + 3)
            st['dp'] = dp
            rec('start')

            for i in range(n - 1, -1, -1):
                best, total = float('-inf'), 0
                st['options'] = []
                for k in range(3):
                    if i + k >= n:
                        break
                    total += stoneValue[i + k]
                    best = max(best, total - dp[i + k + 1])
                    st['options'].append((k + 1, total, dp[i + k + 1]))
                    rec('option', i=i, k=k, total=total, rest=dp[i + k + 1], best=best)
                dp[i] = best
                st['known'] = i
                rec('best', i=i, best=best)

            def play(answer):                                    # play it once, with the best moves
                st['options'] = []
                i, who, score, moves = 0, 0, [0, 0], []
                while i < n:
                    k = next(k for k in (1, 2, 3) if i + k <= n and sum(stoneValue[i:i + k]) - dp[i + k] == dp[i])
                    score[who] += sum(stoneValue[i:i + k])
                    moves = moves + [(i, k, who)]
                    rec('move', i=i, k=k, who=who, score=list(score), moves=moves)
                    i, who = i + k, 1 - who
                rec('done', score=score, moves=moves, answer=answer)

            if dp[0] > 0:
                try:                                             # so the last steps are tied to the return line
                    return "Alice"
                finally:
                    play("Alice")
            if dp[0] < 0:
                try:
                    return "Bob"
                finally:
                    play("Bob")
            try:
                return "Tie"
            finally:
                play("Tie")

    assert Solution().stoneGameIII(list(stoneValue)) == by_playing(stoneValue)
    return events


say = lambda v: f'minus {-v}' if v < 0 else str(v)
stones = lambda k: '1 stone' if k == 1 else f'{k} stones'


def words(e, values, note, seen):
    k, n = e['kind'], len(values)
    if k == 'start':
        return "Who wins, if both play perfectly? They take 1, 2 or 3 stones from the front, and Alice begins.", note or "We start at the end. With no stones left, nobody can get ahead: 0.", KEY
    if k == 'option':
        got, rest, lead = e['total'], e['rest'], e['total'] - e['rest']
        if e['i'] + e['k'] + 1 >= n:
            return (f"Take {'the last stone' if e['k'] == 0 else f'all {e['k'] + 1} that are left'}: {say(got)}. Nothing is left for the other one.",
                    note or ("There's no choice here. You have to take at least one." if e['i'] == n - 1 else ''), KEY if note else 1.8)
        first = 'minus' not in seen
        seen.add('minus')
        after = f"get {rest} ahead" if rest > 0 else f"fall {-rest} behind" if rest < 0 else 'end up level'
        return (f"Take {stones(e['k'] + 1)}: {say(got)}. After that, the other one will {after}. {say(got).capitalize()} minus {say(rest)} is {say(lead)}.",
                note or ("The other player's lead is what we lose. That's why it's a minus." if first else ''), KEY if first or note else 1.8)
    if k == 'best':
        if e['i'] == n - 1:
            return f"So with only the last stone left, the lead is {say(e['best'])}.", note, 1.6
        return f"The best of these is {say(e['best'])}. So with the stones from position {e['i']} on, that's the lead.", note, 1.6 if e['i'] else KEY
    if k == 'move':
        return (f"{('Alice', 'Bob')[e['who']]} takes {stones(e['k'])}, with a value of {say(sum(values[e['i']:e['i'] + e['k']]))}.", note or ("So we know the answer. Let's play it once, with the best moves." if e['i'] == 0 else ''), KEY if note else 1.7)
    a, b = e['score']
    return (f"Alice has {say(a)}, Bob has {say(b)}. {'It is a tie.' if a == b else ('Alice' if a > b else 'Bob') + ' wins!'}", note or f"The first entry already told us: {say(e['dp'][0])} for Alice.", END)


def build(values, subtitle, notes=None):
    n = len(values)
    sc = Scene('#1406 Stone Game III: how far can you get ahead?', subtitle, side_width=250)
    legend = [(ACTIVE, 'take these'), (style('gold')[1], "the other one's lead after that"), (style('good')[1], 'best lead from here')]
    seen = set()
    for e in trace(values):
        k = e['kind']
        key = (e['i'], e['k'] + 1) if k == 'option' else ('move', e['i']) if k == 'move' else k
        cap, sub, hold = words(e, values, (notes or {}).get(key, ''), seen)
        row = [e['dp'][j] if j >= e['known'] else None for j in range(n + 1)]
        marks = {(0, n): 'muted'}
        links = []
        if k == 'option':
            marks.update({(0, j): 'active' for j in range(e['i'], e['i'] + e['k'] + 1)})
            marks[1, e['i'] + e['k'] + 1] = 'gold'
        elif k == 'best':
            marks[1, e['i']] = 'good'
        elif k in ('move', 'done'):
            marks.update({(0, j): 'region9' if who else 'region2' for i, c, who in e['moves'] for j in range(i, i + c)})
            if k == 'done':
                marks[1, 0] = 'good'
        table = DPTableView([values + [None], row], row_labels=['stone', 'lead'], col_labels=[str(j) for j in range(n)] + ['end'], styles=marks, links=links, max_cell=64, font=22, gap=6)
        if 'score' in e:
            views = [table, ChipsView([(f"Alice: {e['score'][0]}", 'region2'), (f"Bob: {e['score'][1]}", 'region9')], title='Play it once', size=20)]
        else:
            best = max((t - r for _, t, r in e['options']), default=None)
            views = [table, ChipsView([(f"{c}: {t} - {f'({r})' if r < 0 else r} = {t - r}", 'good' if k == 'best' and t - r == best else 'plain') for c, t, r in e['options']], title='Take how many? What we get, minus their lead', size=18)]
        sc.frame(views, cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for v, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert first_attempt(v) == first_attempt(v, alice_thinks=True) == want
    assert by_playing(HARD_GREEDY) == 'Alice' and first_attempt(HARD_GREEDY) == 'Bob'
    assert by_playing(HARD_BOB) == 'Bob' and first_attempt(HARD_BOB, alice_thinks=True) == 'Alice'
    return [
        (build(HARD_GREEDY, 'Hard example: stoneValue = [1,1,2,3,8]. Answer: "Alice".', NOTES_GREEDY),
         "Always take what gives the most right now. That passes all three of LeetCode's examples. Here, Alice would take 1, 1 and 2, and Bob gets 3 and 8. "
         "If she takes only the first stone, the 8 is hers. The answer is Alice, and not Bob."),
        (build(HARD_BOB, 'Hard example: stoneValue = [1,-4,5,-1,-4]. Answer: "Bob".', NOTES_BOB),
         "Let Alice try everything, but let Bob take what gives the most right now. That passes LeetCode's examples too. Here, it says that Alice wins. "
         "But Bob thinks ahead as well, and leaves her with the last stone."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: stoneValue = [1,2,3,7]')
    finish(sc, 1406, "Watch the minus. Whatever you take, the other player's best lead comes off it. So the same small calculation works for both of them.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
