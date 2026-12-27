#!/usr/bin/env python3
"""#382 Linked List Random Node: the k-th node takes over with a chance of 1 in k.

The trace comes from running the notebook's Python class with a recorder added; the algorithm
lines are unchanged. The rolls are seeded, so every run gives the same animation. The chances
in the side panel are exact: they come from trying every combination of rolls.
"""
import itertools
import os
import random as dice
import sys
from collections import Counter
from fractions import Fraction
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# LeetCode's example. With this seed, the five draws are the ones in the statement.
MAIN = [1, 2, 3]
MAIN_SEED, MAIN_DRAWS = 233, [1, 3, 2, 2, 3]

# Hard examples (interactive page only). Notes are keyed by the number of the node, or 'count', and hold the frame.
HARD_COIN = [10, 20, 30, 40, 50]                                # 1) a coin flip at every node
COIN_SEED = 2
NOTES_COIN = {
    2: "For the second node, a coin flip is exactly right. That's why the mistake is so easy to miss.",
    3: "One in three now, not one in two. A coin would give this node too much, and take it from the first two.",
    5: "The last node gets one in five. A coin would let it win half of all draws.",
    'count': "Next to it is the version with a coin at every node. The 10 hardly ever wins there, and the 50 wins half of all draws.",
}
HARD_SAME = [7, 7, 7, 2]                                        # 2) one of the different values
SAME_SEED = 8
NOTES_SAME = {
    2: "It's the same number, but it's another node. So it gets its own share.",
    4: "The 2 is one node of four. That there are only two different values doesn't matter.",
    'count': "Next to it is the version that draws from the different values. It gives the 2 half of all draws.",
}
COUNTED = 60000


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


def make(a):
    head = None
    for v in reversed(a):
        head = ListNode(v, head)
    return head


def pick(a, take):
    """Walk over a and let node k take over if take(k) says so."""
    chosen = None
    for k, v in enumerate(range(len(a)), 1):
        if take(k):
            chosen = v
    return chosen


def fair_odds(n):
    """Exact chance of each node: every combination of rolls is equally likely."""
    won = Counter(pick(range(n), lambda k, r=rolls: r[k - 1] == 0) for rolls in itertools.product(*(range(k) for k in range(1, n + 1))))
    total = sum(won.values())
    return [Fraction(won[i], total) for i in range(n)]


def coin_odds(n):
    """First attempt 1: the first node is taken, and every later one takes over with 1 in 2."""
    won = Counter(pick(range(n), lambda k, f=flips: k == 1 or f[k - 2]) for flips in itertools.product((0, 1), repeat=n - 1))
    return [Fraction(won[i], 2 ** (n - 1)) for i in range(n)]


def trace(a, seed, draws):
    events = []
    st = {'call': 0, 'roll': None}
    place = {}                                                  # display only: node -> position

    def rec(kind, **kw):
        events.append(dict(kind=kind, **st, **kw))

    class Rolls:
        """Stands in for the random module, and remembers the roll so the step can show it."""
        def random(self):
            st['roll'] = dice.random()
            return st['roll']
    random = Rolls()

    # ---- the notebook's class, with rec() calls added ----
    class Solution:

        def __init__(self, head):
            self.head = head

        def getRandom(self) -> int:
            chosen = 0
            seen = 0
            node = self.head
            at = None                                           # display only: where the pick stands
            rec('call', seen=0, at=None)
            while node:
                seen += 1
                if random.random() * seen < 1:
                    chosen = node.val
                    old, at = at, place[id(node)]               # display only
                    rec('take', seen=seen, at=at, old=old)
                else:                                           # display only
                    rec('keep', seen=seen, at=at)
                node = node.next
            rec('end', seen=seen, at=at)
            return chosen

    head = node = make(a)
    while node:
        place[id(node)] = len(place)
        node = node.next
    dice.seed(seed)
    obj, out = Solution(head), []
    for _ in range(draws):
        st['call'] += 1
        out.append(obj.getRandom())
    return events, out


def ordinal(k):
    return {1: 'first', 2: 'second', 3: 'third', 4: 'fourth', 5: 'fifth'}[k]


def words(e, a, draws, note, out):
    k, n, first = e['kind'], e['seen'], e['call'] == 1
    if k == 'call':
        if first:
            return "Draw a node. We don't know how long the list is, so we walk and always hold one pick.", "After each node, the pick has to be fair for all the nodes so far.", KEY
        return f"Draw number {e['call']}. We start at the head again.", "", 1.0
    if k == 'end':
        v = a[e['at']]
        return f"The list is over. We return the {v}.", f"Each node had the same chance, 1 in {n}." if first else "", KEY if first else 1.2
    v, roll = a[n - 1], f"{e['roll']:.2f}"
    if n == 1:
        return f"The first node is a {v}. Its chance is 1 in 1, so we always take it.", note, KEY if note else STEP if first else 1.0
    limit = f"{1 / n:.2f}"
    if k == 'take':
        cap = f"The {ordinal(n)} node may take over with a chance of 1 in {n}. We roll {roll}, that's below {limit}, so now we hold this {v}."
    else:
        cap = f"The {ordinal(n)} node may take over with a chance of 1 in {n}. We roll {roll}, not below {limit}, so we keep the {a[e['at']]}."
    sub = {2: "Both nodes have a chance of one half now.", 3: "The first two had 1/2, and keep it in 2 of 3 cases. That's 1/3, the same as for the new one."}.get(n, '') if first else ''
    return cap, note or sub, KEY if note or sub else STEP


def build(a, seed, draws, subtitle, notes=None, rival=None):
    """rival: (name, exact odds by node, function that draws one position) for the count at the end."""
    sc = Scene('#382 Random Node: fair at every moment', subtitle, side_width=270, height=620 if rival else 500)
    legend = [(ACTIVE, 'this node'), (style('good')[1], 'our pick'), (style('muted')[1], 'not seen yet')]
    events, out = trace(a, seed, draws)
    notes = notes or {}
    for i, e in enumerate(events):
        k, n, at = e['kind'], e['seen'], e['at']
        note = notes.get(n, '') if k in ('take', 'keep') else ''
        cap, sub, hold = words(e, a, draws, note, out)
        looks = {j: 'plain' if j < n else 'muted' for j in range(len(a))}
        if k in ('take', 'keep'):
            looks[n - 1] = 'active'
        if at is not None:
            looks[at] = 'good'
        ptr = {}
        if k == 'keep':
            ptr['node'] = n - 1
        if k == 'call':
            ptr['head'] = 0
        if at is not None:
            ptr['pick'] = at
        odds = fair_odds(n) if n else []
        rows = [(f'node {j + 1}: {a[j]}', str(odds[j]) if j < n else '-', *(['good'] if j == at else [])) for j in range(len(a))]
        views = [ListView(a, styles=looks, pointers=ptr, room=20)]
        done = e['call'] if k == 'end' else e['call'] - 1
        if draws > 1:
            views.append(ChipsView([(str(x), 'active' if j == done - 1 and k == 'end' else 'plain') for j, x in enumerate(out[:done])], title='Draws so far'))
        last = i == len(events) - 1 and not rival
        sc.frame(views, cap, sub, END if last else hold, side=MapView(rows, 'Chance to be the pick', headers=('', 'right now')), legend=legend)
    if rival:
        name, odds, draw = rival
        head, right, wrong = make(a), Counter(), Counter()
        dice.seed(seed)
        for _ in range(COUNTED):
            right[pick(a, lambda k: dice.random() * k < 1)] += 1
            wrong[draw()] += 1
        n = len(a)
        fair = fair_odds(n)
        for j in range(n):                                      # the counts fit the exact odds, for both versions
            for got, p in ((right[j], fair[j]), (wrong[j], odds[j])):
                assert abs(got - COUNTED * p) <= 4.5 * (COUNTED * p * (1 - p)) ** .5
        table = [[f'{right[j]:,}', f'{wrong[j]:,}'] for j in range(n)]
        cap = f"Now draw {COUNTED:,} times and count. Every node wins about {COUNTED // n:,} times."
        sc.frame([ListView(a, styles={j: 'good' for j in range(n)}, room=20),
                  TextView([f"node {j + 1}: {a[j]:>3}   {t[0]:>7}   {t[1]:>7}" for j, t in enumerate(table)], title=f'How often it won: 1 in k, and next to it {name}', size=17)],
                 cap, notes['count'], END, side=MapView([(f'node {j + 1}: {a[j]}', f'{fair[j]} | {odds[j]}') for j in range(n)], 'Exact chances', headers=('', 'right | wrong')), legend=legend)
    return sc


def one_of_the_values(a):
    """First attempt 2: every different value gets the same chance. Shown as the node where the value stands first."""
    firsts = [a.index(v) for v in dict.fromkeys(a)]
    return [Fraction(int(j in firsts), len(firsts)) for j in range(len(a))], lambda: dice.choice(firsts)


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n in range(1, 7):
        assert fair_odds(n) == [Fraction(1, n)] * n
    assert coin_odds(2) == fair_odds(2) and coin_odds(5) == [Fraction(1, 16), Fraction(1, 16), Fraction(1, 8), Fraction(1, 4), Fraction(1, 2)]
    odds, draw = one_of_the_values(HARD_SAME)
    assert odds == [Fraction(1, 2), 0, 0, Fraction(1, 2)] and sum(fair_odds(4)[:3]) == Fraction(3, 4)
    coin = ('a coin', coin_odds(5), lambda: pick(HARD_COIN, lambda k: k == 1 or dice.random() < .5))
    return [
        (build(HARD_COIN, COIN_SEED, 1, 'Hard example: five nodes. What if every node just flips a coin?', NOTES_COIN, coin),
         "A coin flip at every node looks fair, and for two nodes it is. With five nodes, the last one wins half of all draws, and the "
         "first one only 1 in 16. The numbers all look random, so only counting shows it."),
        (build(HARD_SAME, SAME_SEED, 1, 'Hard example: 7, 7, 7, 2. Every node counts, not every value.', NOTES_SAME, ('one of the values', odds, draw)),
         "Three nodes hold a 7. If you draw one of the different values, the 2 wins every second time. It should win one time in four, because it's one node of four."),
    ]


def main():
    args = cli()
    assert trace(MAIN, MAIN_SEED, 5)[1] == MAIN_DRAWS
    sc = build(MAIN, MAIN_SEED, 5, 'The list 1, 2, 3 and five draws')
    finish(sc, 382, "Watch the chances on the right: with each new node, they get smaller, but they're always the same for every node seen so far.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
