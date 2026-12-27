#!/usr/bin/env python3
"""#486 Predict the Winner: the lead of the player to move, for each part of the row.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 5, 233, 7], True)
SAMPLES = [([1, 5, 2], False), ([1, 5, 233, 7], True)]

# Notes are keyed by (lo, hi) for a cell, or by 'single' and 'end'.
NOTES_MAIN = {
    'single': "Each cell stands for a part of the row, from its row's number to its column's number.",
    (0, 1): "After our move, the other player gets ahead by what's left. So we subtract their lead.",
    (1, 3): "Below zero: whoever has to move here uncovers the 233 for the other player.",
    (0, 3): "Taking the 1 looks modest. But it leaves the bad part, 5, 233, 7, to the other player.",
}
# Hard examples (interactive page only).
HARD_AHEAD = ([1, 3, 2, 5, 4], False)                 # 1) an opponent who always takes the larger end
NOTES_AHEAD = {
    (1, 4): "The player to move takes the 3 here, and not the larger 4. With the 4, the lead would only be -1.",
    'end': "If the other player always took the larger end, you'd win 8 to 7. But they look ahead, too, and win 8 to 7.",
}
HARD_TIE = ([1, 2, 3, 6, 4], True)                    # 2) > 0 in place of >= 0, or "odd means player 1 loses"
NOTES_TIE = {
    (0, 4): "Both moves lead to the same result. The two players get 8 points each.",
    'end': "With > 0, you'd return False. And the guess that player 1 loses with an odd number of cards fails, too.",
}


def play(a, turn=0, scores=(0, 0)):
    """Play all games with real scores. Each player wants as many points as possible."""
    if not a:
        return scores
    out = []
    for v, rest in ((a[0], a[1:]), (a[-1], a[:-1])):
        new = list(scores)
        new[turn] += v
        out.append(play(rest, 1 - turn, tuple(new)))
    return max(out, key=lambda t: t[turn])


def greedy_opponent(a):
    """The first attempt in which player 2 always takes the larger end. Returns player 1's best scores."""
    if not a:
        return 0, 0
    out = []
    for v, rest in ((a[0], a[1:]), (a[-1], a[:-1])):
        if not rest:
            out.append((v, 0))
            continue
        w, rest = (rest[0], rest[1:]) if rest[0] >= rest[-1] else (rest[-1], rest[:-1])
        x, y = greedy_opponent(rest)
        out.append((v + x, w + y))
    return max(out, key=lambda t: t[0] - t[1])


def trace(nums):
    events = []

    def rec(kind, lead, **kw):
        events.append(dict(kind=kind, lead=[row[:] for row in lead], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def predictTheWinner(self, nums: list[int]) -> bool:
            n = len(nums)
            lead = [[0] * n for _ in range(n)]
            for i in range(n):
                lead[i][i] = nums[i]
            rec('single', lead, length=1)
            for length in range(2, n + 1):
                for lo in range(n - length + 1):
                    hi = lo + length - 1
                    take_left = nums[lo] - lead[lo + 1][hi]
                    take_right = nums[hi] - lead[lo][hi - 1]
                    lead[lo][hi] = max(take_left, take_right)
                    rec('cell', lead, length=length, lo=lo, hi=hi, left=take_left, right=take_right)
            rec('end', lead, length=n)
            return lead[0][n - 1] >= 0

    answer = Solution().predictTheWinner(nums)
    x, y = play(nums)
    assert answer == (x >= y) and events[-1]['lead'][0][-1] == x - y
    return events, answer


def words(e, nums, answer, notes):
    k = e['kind']
    if k == 'single':
        return "With one number left, you take it, and that's your lead.", notes.get('single', ''), KEY if 'single' in notes else STEP
    if k == 'end':
        value, x, y = e['lead'][0][-1], *play(nums)
        how = f'ahead by {value}' if value > 0 else f'behind by {-value}' if value < 0 else 'level with player 2'
        return f"Player 1 ends {how}, so we return {answer}.", \
            notes.get('end', f"That's {x} points to {y}. The table has about n²/2 cells with one step each: O(n²) time and space."), END
    lo, hi, left, right = e['lo'], e['hi'], e['left'], e['right']
    note = notes.get((lo, hi), '')
    part = ', '.join(map(str, nums[lo:hi + 1]))
    if left == right:
        best = f"Both ends give a lead of {left}."
    else:
        side, v = ('left', nums[lo]) if left > right else ('right', nums[hi])
        best = f"The best move is the {v} on the {side}, for a lead of {max(left, right)}."
    return f"The row {part}. {best}", note, KEY if note else STEP


def build(case, subtitle, notes):
    nums, want = case
    n = len(nums)
    sc = Scene('#486 Predict the Winner: how far ahead is the player to move?', subtitle, side_width=310, height=620 if n == 4 else 640)
    events, answer = trace(nums)
    assert answer == want
    legend = [(ACTIVE, 'worked out now'), (style('window')[1], 'part of the row, and the leads it needs'), (style('good')[1], 'better move, or result')]
    done = {(i, i) for i in range(n)}
    for e in events:
        k, lead = e['kind'], e['lead']
        cap, sub, hold = words(e, nums, answer, notes)
        rows, row, looks = [], {}, {}
        if k == 'single':
            looks = {(i, i): 'active' for i in range(n)}
        elif k == 'cell':
            lo, hi = e['lo'], e['hi']
            done.add((lo, hi))
            row = {i: 'window' for i in range(lo, hi + 1)}
            looks = {(lo, hi): 'active', (lo + 1, hi): 'window', (lo, hi - 1): 'window'}
            minus = lambda a, b, c: f'{a} - {b} = {c}' if b >= 0 else f'{a} + {-b} = {c}'
            rows = [(f'take {nums[lo]}', minus(nums[lo], lead[lo + 1][hi], e['left']), 'good' if e['left'] >= e['right'] else 'plain'),
                    (f'take {nums[hi]}', minus(nums[hi], lead[lo][hi - 1], e['right']), 'good' if e['right'] >= e['left'] else 'plain')]
        else:
            row = {i: 'window' for i in range(n)}
            looks = {(0, n - 1): 'good' if answer else 'bad'}
            rows = [('player 1', play(nums)[0], 'plain'), ('player 2', play(nums)[1], 'plain'), ('lead', lead[0][-1], 'good' if answer else 'bad')]
        cells = [[lead[r][c] if (r, c) in done else None for c in range(n)] for r in range(n)]
        looks |= {(r, c): 'muted' for r in range(n) for c in range(r)}
        sc.frame([ArrayView(nums, row, title='nums', indices=False, cell=56),
                  DPTableView(cells, [str(v) for v in nums], [str(v) for v in nums], looks, title='Lead of the player to move', max_cell=56, font=17)],
                 cap, sub, hold, side=MapView(rows, 'The two moves' if k != 'end' else 'The result', headers=('', ''), empty='(no choice yet)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                    # the first attempts are right for LeetCode's examples
        x, y = greedy_opponent(nums)
        assert (x >= y) == want == (len(nums) % 2 == 0) == (trace(nums)[0][-1]['lead'][0][-1] > 0)
    assert greedy_opponent(HARD_AHEAD[0]) == (8, 7) and play(HARD_AHEAD[0]) == (7, 8)
    a = HARD_AHEAD[0]
    lead = trace(a)[0][-1]['lead']
    assert a[1] - lead[2][4] == 2 and a[4] - lead[1][3] == 0
    assert play(HARD_TIE[0]) == (8, 8)
    return [
        (build(HARD_AHEAD, 'Hard example: nums = [1, 3, 2, 5, 4]. The other player looks ahead, too.', NOTES_AHEAD),
         "It's easy to let the other player simply take the larger end. Then you'd win 8 to 7 here. But a good opponent takes the 3 and leaves "
         "the 4, because that brings the 5 to them. So player 1 loses."),
        (build(HARD_TIE, 'Hard example: nums = [1, 2, 3, 6, 4]. It ends in a tie.', NOTES_TIE),
         "Both players get 8 points, and a tie counts as a win for player 1. The last line has to be >= 0. "
         "LeetCode's examples have no tie, so > 0 passes both."),
    ]


def main():
    args = cli()
    for nums, want in SAMPLES:
        assert trace(nums)[1] == want
    sc = build(MAIN, 'nums = [1, 5, 233, 7]. Can player 1 get at least as many points as player 2?', NOTES_MAIN)
    finish(sc, 486, "Each cell is the number you take, minus the lead that the other player then has on the rest. The larger of the two choices counts.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
