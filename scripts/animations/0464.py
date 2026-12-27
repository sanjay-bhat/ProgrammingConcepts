#!/usr/bin/env python3
"""#464 Can I Win: play the game out, and write down for each set of free numbers who wins.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. Ann is the player who starts, Ben is the other one.
LeetCode's examples end after one round, so the main example is a smaller pool with a larger total.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = (4, 9)
SAMPLES = [((10, 11), False), ((10, 0), True), ((10, 1), True)]
NAMES = ('Ann', 'Ben')

# Notes are keyed by (kind, free numbers), or by the kind, and hold the frame.
NOTES_MAIN = {
    ('ask', (1, 2, 3, 4)): "So we try each number for her, and ask the same question for Ben with what's left.",
    ('win', (1, 2, 3)): "One good pick is enough. We don't have to try the others.",
    ('known', (1, 2)): "Different order, same free numbers, so the same amount is left. We don't play it again.",
    ('lose', (2, 3)): "Lost means: whoever has to pick from 2 and 3 now can't win.",
    'done': "Whatever she takes first, Ben has a good answer.",
}
# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
HARD_RULE = (5, 12)                                     # 1) the rule for the game where numbers can be used again
NOTES_RULE = {
    ('ask', (1, 2, 3, 4, 5)): "If numbers could be used again, 12 would be lost for her: Ben could always fill up to 6.",
    ('lose', (1, 2, 4, 5)): "Ben would love to answer with a 3 and get to 6. But the 3 is gone.",
    'done': "The rule with multiples of 6 says false. It needs numbers that can be used twice.",
}
HARD_LEFT = (5, 11)                                     # 2) remember the result for the amount that's left, not for the set
NOTES_LEFT = {
    ('win', (1, 2, 3, 4)): "Remember this one: 6 to go, and the player whose turn it is wins.",
    ('ask', (1, 4, 5)): "6 to go once more. Last time, that was a win, but there were other numbers.",
    ('lose', (1, 4, 5)): "If you only remember that 6 to go is a win, you get this one wrong.",
    'done': "If you store results by the amount that's left, you think that she wins with a 3.",
}
WORDS = {1: 'wins', 2: 'loses'}


def by_rule(m, total):
    """First attempt: multiples of m + 1 are lost, as in the 100 game."""
    return total == 0 or (m * (m + 1) // 2 >= total and total % (m + 1) != 0)


def by_left(m, total):
    """First attempt: the results are stored by the amount that's left."""
    known = {}

    def wins(free, left):
        if left not in known:
            known[left] = any(x >= left or not wins(free - {x}, left - x) for x in sorted(free, reverse=True))
        return known[left]
    return m * (m + 1) // 2 >= total and wins(frozenset(range(1, m + 1)), total)


def by_playing(m, total):
    """Every game, nothing remembered. 1: the player to move wins, -1: loses, 0: nobody gets there."""
    def play(free, left):
        return max([1 if x >= left else -play(free - {x}, left - x) for x in free], default=0)
    return play(frozenset(range(1, m + 1)), total) == 1


def trace(m, total):
    events, stack, seen = [], [], []
    numbers = lambda free: tuple(x for x in range(1, m + 1) if free >> (x - 1) & 1)

    def rec(kind, **kw):
        free, left = stack[-1] if stack else ((1 << m) - 1, total)
        path = [numbers(a ^ b)[0] for (a, _), (b, _) in zip(stack, stack[1:])]
        events.append(dict(dict(kind=kind, free=numbers(free), left=left, path=path, seen=seen[:]), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def canIWin(self, maxChoosableInteger: int, desiredTotal: int) -> bool:
            m = maxChoosableInteger
            if m * (m + 1) // 2 < desiredTotal:
                return False
            rec('start')
            known = bytearray(1 << m)
            picks = [(x, 1 << (x - 1)) for x in range(m, 0, -1)]

            def wins(free: int, left: int) -> bool:
                stack.append((free, left))                                      # display only
                if known[free]:
                    rec('known', result=known[free])
                    stack.pop()                                                 # display only
                    return known[free] == 1
                if max(numbers(free)) < left:                                   # display only
                    rec('ask')
                for x, bit in picks:
                    if not free & bit:
                        continue
                    if x >= left or not wins(free ^ bit, left - x):
                        known[free] = 1
                        seen.append((numbers(free), 1))
                        rec('finish' if x >= left else 'win', pick=x)
                        stack.pop()                                             # display only
                        return True
                known[free] = 2
                seen.append((numbers(free), 2))
                rec('lose')
                stack.pop()                                                     # display only
                return False

            answer = wins((1 << m) - 1, desiredTotal)
            rec('done', result=answer)
            return answer

    assert Solution().canIWin(m, total) == by_playing(m, total)
    return events


def listed(a):
    a = [str(x) for x in a]
    return a[0] if len(a) == 1 else ', '.join(a[:-1]) + ' and ' + a[-1]


def words(e, notes, m, total):
    k, free, left = e['kind'], e['free'], e['left']
    me, other = NAMES[len(e['path']) % 2], NAMES[1 - len(e['path']) % 2]
    note = notes.get((k, free), notes.get(k, ''))
    hold = KEY if note else STEP + .4
    took = f"{other} takes {e['path'][-1]}. " if e['path'] else ''
    are = 'is' if len(free) == 1 else 'are'
    if k == 'start':
        return f"All numbers together make {m * (m + 1) // 2}, so the total of {total} can be reached.", note or "Ann starts, and both play perfectly. Can she be sure to win?", KEY
    if k == 'done':
        return f"Ann {'can force a win, so the answer is true' if e['result'] else 'loses if Ben plays well, so the answer is false'}.", note, END
    if k == 'ask':
        end = f"no number gets {me} there yet" if took else "no number finishes the game right away"
        return f"{took}{listed(free)} {are} free, with {left} to go, and {end}.", note, hold
    if k == 'finish':
        return f"{took}{listed(free)} {are} free, with {left} to go. {me} takes the {e['pick']} and wins.", note, hold if note else STEP
    if k == 'known':
        return f"{took}{listed(free)} {are} free, and we've written that down: {me} {WORDS[e['result']]}.", note, KEY if note else STEP + .3
    if k == 'win':
        return f"Taking {e['pick']} leaves {other} lost. So with {listed(free)} free, {me} wins. Write it down.", note, KEY if note else STEP + .6
    return f"{me} has tried {listed(free) if len(free) > 1 else 'the ' + str(free[0])}, and {other} wins every time. So this set is lost.", note, KEY if note or len(free) == m else STEP + .8


def build(args, subtitle, notes):
    m, total = args
    sc = Scene('#464 Can I Win: remember each set', subtitle, height=640, side_width=230)
    legend = [(style('window')[1], 'Ann took it'), (style('gold')[1], 'Ben took it'), (ACTIVE, 'winning pick, new result')]
    for e in trace(m, total):
        k = e['kind']
        cap, sub, hold = words(e, notes, m, total)
        looks, subs = {}, {}
        for i, x in enumerate(e['path']):
            looks[x - 1], subs[x - 1] = ('window', 'gold')[i % 2], NAMES[i % 2]
        if k in ('finish', 'win'):
            looks[e['pick'] - 1], subs[e['pick'] - 1] = 'active', NAMES[len(e['path']) % 2]
        chips = [(f"{' '.join(map(str, s))}: {WORDS[r]}", 'active' if s == e['free'] and k in ('known', 'win', 'lose', 'finish') else 'good' if r == 1 else 'bad') for s, r in e['seen']]
        picks = [(f'{NAMES[i % 2]} takes {x}', ('window', 'gold')[i % 2]) for i, x in enumerate(e['path'])]
        sc.frame([ArrayView(list(range(1, m + 1)), styles=looks, subs=subs, indices=False, cell=62, title='numbers'),
                  ChipsView(chips, 'Free numbers: whoever\'s turn it is ...', '(nothing written down yet)', max_rows=6)],
                 cap, sub, hold, side=StackView(picks, 'Picks so far', '', base=f'total to reach: {total}', empty=''), counters={'to go': e['left']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert by_rule(*a) == by_left(*a) == want
    assert by_playing(*HARD_RULE) and not by_rule(*HARD_RULE)
    assert not by_playing(*HARD_LEFT) and by_left(*HARD_LEFT)
    return [
        (build(HARD_RULE, 'Hard example: the rule from the 100 game. Numbers 1 to 5, total 12. Answer: true.', NOTES_RULE),
         "If numbers can be used again, multiples of m + 1 are lost for the starter. A program with that rule passes all three of LeetCode's examples. "
         "Here, it says false for 12, because 12 is twice 6. But Ann can win."),
        (build(HARD_LEFT, 'Hard example: same amount, other numbers. Numbers 1 to 5, total 11. Answer: false.', NOTES_LEFT),
         "It looks as if it's enough to remember who wins with a certain amount left. That passes all three of LeetCode's examples. "
         "But which numbers are still free matters, too. Here, you'd return true, and the right answer is false."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'Numbers 1 to 4, each only once. Whoever brings the total to 9 wins.', NOTES_MAIN)
    finish(sc, 464, "Ann starts, Ben answers. Watch how a result for a set of free numbers gets written down, and is used again when the same numbers are left in another order.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
