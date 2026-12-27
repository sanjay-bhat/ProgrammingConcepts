#!/usr/bin/env python3
"""#1423 Maximum Points You Can Obtain from Cards: swap left cards for right cards.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 2, 3, 4, 5, 6, 1], 3)                                # LeetCode example 1
SAMPLES = [(MAIN, 12), (([2, 2, 2], 2), 4), (([9, 7, 7, 9, 7, 7, 9], 7), 55)]
# Notes are keyed by (kind of step, number of the swap), or by 'left' / 'done', and hold the frame.
NOTES_MAIN = {
    ('swap', 2): "The 6 was hidden behind the 1. To reach it, we had to take the 1 first.",
}
# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# 1) Always taking the larger end card.
HARD_GREEDY = ([2, 90, 1, 1, 3, 4], 3)
NOTES_GREEDY = {
    'left': "The 90 is in there, but only because we took the 2 first. Look at the two ends only, and a 2 is all you see.",
    ('swap', 1): "Two from the left, one from the right: the 90 and the 4 are both in.",
    'done': "Always take the larger end card, and you'd take 4, 3 and 2. You'd return 9.",
}
# 2) Comparing only the two sides.
HARD_SIDES = ([9, 1, 1, 1, 2, 8, 7], 4)
NOTES_SIDES = {
    ('swap', 3): "One from the left, three from the right. This hand has the 9, and everything that's good on the right.",
    ('swap', 4): "All four from the right. To take one more 1, we had to give up the 9.",
    'done': "Compare only all left with all right, 12 with 18, and you'd return 18.",
}


def by_playing(cards, k):
    """The slow, certain answer: try left and right at every step."""
    if k == 0:
        return 0
    return max(cards[0] + by_playing(cards[1:], k - 1), cards[-1] + by_playing(cards[:-1], k - 1))


def larger_end(cards, k):
    """First attempt 1: always take the larger end card, the right one if they're equal."""
    cards, score = list(cards), 0
    for _ in range(k):
        score += cards.pop(0) if cards[0] > cards[-1] else cards.pop()
    return score


def one_side(cards, k):
    """First attempt 2: all from the left, or all from the right."""
    return max(sum(cards[:k]), sum(cards[len(cards) - k:]))


def trace(cardPoints, k):
    events = []
    st = dict(score=0, best=None, left=0, right=0, results=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, **{**st, 'results': st['results'][:]}, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxScore(self, cardPoints: List[int], k: int) -> int:
            n = len(cardPoints)
            score = 0
            rec('start')
            for i in range(k):
                score += cardPoints[i]
                st.update(score=score, left=i + 1)               # display only
                rec('take', card=cardPoints[i])
            best = score
            st.update(best=best, results=[score])                # display only
            rec('left')

            for i in range(1, k + 1):
                rec('back', i=i, out=k - i, card=cardPoints[k - i])
                score += cardPoints[n - i] - cardPoints[k - i]
                old = best                                       # display only
                best = max(best, score)
                st.update(score=score, best=best, left=k - i, right=i)  # display only
                st['results'].append(score)                      # display only
                rec('swap', i=i, came=n - i, card=cardPoints[n - i], better=best > old)
            try:                                                 # so the step is tied to the return line
                return best
            finally:
                rec('done')

    assert Solution().maxScore(cardPoints, k) == by_playing(cardPoints, k)
    return events


def words(e, k, note, seen):
    kind = e['kind']
    first_time = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return (f"Take {k} cards from the two ends. The order doesn't matter, only how many come from each side.",
                note or f"So there are just {k + 1} hands to compare. We begin with all {k} from the left.", KEY)
    if kind == 'take':
        return f"Take the {e['card']} from the left. That makes {e['score']} points.", note, 1.0
    if kind == 'left':
        return f"All {k} cards are from the left, and they're worth {e['score']} points. That's the best so far.", note or "Now we move over to the right side, one card at a time.", KEY if note else 2.2
    if kind == 'back':
        return (f"The last card we took on the left, the {e['card']}, goes back.",
                note or ("It has to be the last one. We couldn't have reached it without the cards in front of it." if first_time else ''), KEY if first_time else 1.3)
    if kind == 'swap':
        return (f"Take the {e['card']} from the right instead. {e['left']} left and {e['right']} right gives {e['score']} points{', the best so far' if e['better'] else ''}.",
                note, KEY if note else 1.8)
    return f"All {k + 1} hands are compared. The best one has {e['best']} points.", note or "Two steps for each card we take. The cards in the middle were never looked at.", END


def build(case, subtitle, notes=None):
    cards, k = case
    n = len(cards)
    sc = Scene('#1423 Maximum Points from Cards: only the split counts', subtitle, height=520, side_width=230)
    legend = [(style('good')[1], 'taken'), (ACTIVE, 'just moved'), (style('muted')[1], 'still on the table')]
    seen = set()
    for e in trace(cards, k):
        kind = e['kind']
        note = (notes or {}).get((kind, e['i']) if 'i' in e else kind, '')
        left, right = e['left'], e['right']
        if kind == 'done':
            i = e['results'].index(e['best'])
            left, right = k - i, i
        looks = {j: 'good' if j < left or j >= n - right else 'plain' if kind == 'start' else 'muted' for j in range(n)}
        if kind == 'take':
            looks[left - 1] = 'active'
        elif kind == 'back':
            looks[e['out']] = 'bad'
        elif kind == 'swap':
            looks[e['came']] = 'active'
        hand = [str(c) for j, c in enumerate(cards) if (j < left or j >= n - right) and not (kind == 'back' and j == e['out'])]
        rows = []
        for i in range(k + 1):
            known = i < len(e['results'])
            best = known and kind in ('done',) and e['results'][i] == e['best']
            look = 'good' if best else 'active' if known and i == len(e['results']) - 1 and kind in ('left', 'swap') else None
            rows.append((f'{k - i} + {i}', str(e['results'][i]) if known else '', look))
        cap, sub, hold = words(e, k, note, seen)
        views = [ArrayView(list(cards), looks, title='cards', cell=60), TextView(['hand: ' + (' + '.join(hand) if hand else 'empty')], size=20)]
        sc.frame(views, cap, sub, hold, side=MapView(rows, 'Hands', headers=('left + right', 'points')),
                 counters={'k': k, **({'best': e['best']} if e['best'] is not None else {})}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_playing(*case) == larger_end(*case) == one_side(*case) == want
    assert by_playing(*HARD_GREEDY) == 96 and larger_end(*HARD_GREEDY) == 9
    assert by_playing(*HARD_SIDES) == 26 and one_side(*HARD_SIDES) == 18
    return [
        (build(HARD_GREEDY, 'Hard example: cardPoints = [2,90,1,1,3,4], k = 3. A big card behind a small one. Answer: 96.', NOTES_GREEDY),
         "Always take the larger of the two end cards. That passes all of LeetCode's examples, if you go right on a tie. Here, the 90 is hidden behind "
         "a 2. You'd return 9. The right answer is 96."),
        (build(HARD_SIDES, 'Hard example: cardPoints = [9,1,1,1,2,8,7], k = 4. Good cards on both sides. Answer: 26.', NOTES_SIDES),
         "Compare all cards from the left with all cards from the right. That passes all of LeetCode's examples, too. Here, the best hand is a mix. "
         "You'd return 18. The right answer is 26."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: cardPoints = [1,2,3,4,5,6,1], k = 3', NOTES_MAIN)
    finish(sc, 1423, "Watch each swap: the last card from the left goes back, and one more comes in from the right. That's how all four hands get compared.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
