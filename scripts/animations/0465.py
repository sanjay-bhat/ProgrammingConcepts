#!/usr/bin/env python3
"""#465 Optimal Account Balancing: line people up, and count how often the sum is 0.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[0, 1, 10], [2, 0, 5]]                                      # LeetCode example 1
SECOND = [[0, 1, 10], [1, 0, 1], [1, 2, 5], [2, 0, 5]]              # LeetCode example 2
# Notes are keyed by the set of people, or by the kind of step, and hold the frame.
NOTES_MAIN = {
    (0, 1, 2): "All three together are even. So they can settle among themselves, and that takes one payment less than there are people.",
}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# 1) The one who owes most pays the one who gets most.
HARD_LARGEST = [[0, 2, 2], [0, 3, 1], [1, 3, 1], [1, 4, 3]]
NOTES_LARGEST = {
    'ready': "The largest claim is the 4 of person 1, and the largest debt is the 3 of person 4. Should they settle first?",
    (0, 4): "Persons 0 and 4 cancel out exactly. If person 4 paid person 1 instead, this group would be torn apart.",
    (1, 2, 3): "And the 4 of person 1 is exactly what persons 2 and 3 owe together. That's a second group.",
    'done': "If the largest debt pays the largest claim, person 4 pays person 1, and 1 is left over. You'd need 4 payments.",
}
# 2) One long line through all the people: always one payment less than there are people.
HARD_LINE = [[0, 2, 2], [0, 4, 2], [1, 4, 1], [1, 3, 2], [1, 5, 3]]
NOTES_LINE = {
    'ready': "No two of them cancel out exactly. So it looks as if they all belong together.",
    (0, 2, 3): "Three people who are even. There may be more groups like this one.",
    (0, 1, 2, 3, 4, 5): "The line hits 0 twice: once after the first three people, and once at the end.",
    'done': "If you put everybody in one group, you'd say 6 minus 1, and return 5.",
}


def balances(transactions):
    out = {}
    for giver, taker, amount in transactions:
        out[giver] = out.get(giver, 0) + amount
        out[taker] = out.get(taker, 0) - amount
    return [out[p] for p in sorted(out) if out[p]]


def by_every_partner(debts):
    """The slow, certain answer: settle the first person with each possible partner."""
    if not debts:
        return 0
    first, rest = debts[0], debts[1:]
    return 1 + min(by_every_partner([d for d in rest[:k] + [rest[k] + first] + rest[k + 1:] if d])
                   for k in range(len(rest)) if rest[k] * first < 0)


def largest_pays_largest(debts):
    """First attempt 1: the largest debt pays the largest claim, again and again."""
    debts, payments = list(debts), 0
    while any(debts):
        high, low = debts.index(max(debts)), debts.index(min(debts))
        amount = min(debts[high], -debts[low])
        debts[high] -= amount
        debts[low] += amount
        payments += 1
    return payments


def one_long_line(debts):
    """First attempt 2: everybody passes on what's left to the next one."""
    return max(0, len(debts) - 1)


def trace(transactions):
    events, st = [], dict(balance=[0] * 12, people=None, table={}, line=[])
    lines = {0: []}

    def rec(kind, **kw):
        events.append({**st, 'balance': list(st['balance']), 'table': dict(st['table']), 'kind': kind, **kw})

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minTransfers(self, transactions: list[list[int]]) -> int:
            balance = [0] * 12
            rec('start')
            for giver, taker, amount in transactions:
                balance[giver] += amount
                balance[taker] -= amount
                st['balance'] = balance                                           # display only
                rec('gave', giver=giver, taker=taker, amount=amount)
            debts = [b for b in balance if b != 0]
            n = len(debts)
            ids = [p for p, b in enumerate(balance) if b != 0]                    # display only
            rec('ready')

            total = [0] * (1 << n)
            groups = [0] * (1 << n)
            for people in range(1, 1 << n):
                last = None                                                       # display only
                for i in range(n):
                    if people & (1 << i):
                        before = people ^ (1 << i)
                        total[people] = total[before] + debts[i]
                        if last is None or groups[before] > groups[last[0]]:      # display only
                            last = (before, i)                                    # display only
                        groups[people] = max(groups[people], groups[before])
                if total[people] == 0:
                    groups[people] += 1
                lines[people] = lines[last[0]] + [ids[last[1]]]                   # display only
                who = tuple(ids[i] for i in range(n) if people & (1 << i))        # display only
                st['table'][who] = (total[people], groups[people])                # display only
                st.update(people=who, line=lines[people])                         # display only
                rec('set', total=total[people], groups=groups[people])

            st['people'] = None                                                   # display only
            try:                                                                  # so the last step is tied to the return line
                return n - groups[-1]
            finally:
                rec('done', groups=groups[-1], n=n)

    got = Solution().minTransfers([list(t) for t in transactions])
    assert got == by_every_partner(balances(transactions)) == events[-1]['n'] - events[-1]['groups']
    return events


def signed(n):
    return f'+{n}' if n > 0 else str(n)


def say(n):
    return f'minus {-n}' if n < 0 else f'plus {n}' if n else '0'


def names(who):
    return f'Person {who[0]}' if len(who) == 1 else 'Persons ' + ', '.join(map(str, who[:-1])) + f' and {who[-1]}'


def words(e, note, seen):
    kind = e['kind']
    if kind == 'start':
        return "First, we add up what each person gave and got. The single entries don't matter after that.", note or "More than 0 means that this person gets money back.", KEY
    if kind == 'gave':
        g, t, a = e['giver'], e['taker'], e['amount']
        return f"Person {g} gave {a} to person {t}. So {g} is at {say(e['balance'][g])} now, and {t} at {say(e['balance'][t])}.", note, STEP + .4
    if kind == 'ready':
        return "Everybody who isn't at 0 has to settle. Now we look for groups that cancel out.", note or "We go through all the sets of people, the smaller ones before the larger ones.", KEY
    if kind == 'done':
        n, k = e['n'], e['groups']
        text = f"With {k} group{'s' if k != 1 else ''}, {n} people need {n} minus {k} payments. That's {n - k}."
        return text, note or "In each group, everyone passes on what's left to the next one, and the last one is even.", END
    who, total, k = e['people'], e['total'], e['groups']
    if total == 0:
        return (f"{names(who)} come to 0 together. So one more group is complete: {k} group{'s' if k > 1 else ''}.",
                note, KEY if note or 'zero' not in seen else STEP + .6)
    if len(who) == 1:
        return f"{names(who)} alone: {say(total)}. That isn't 0, so there's no group.", note, KEY if note else QUICK + .3
    text = f"{names(who)} come to {say(total)}. "
    return text + ("There's no group." if k == 0 else f"The best line has {k} group{'s' if k > 1 else ''}."), note, KEY if note else QUICK + .5


def build(transactions, subtitle, notes=None):
    sc = Scene('#465 Optimal Account Balancing: who cancels out?', subtitle, height=640)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'in this set'), (style('good')[1], 'comes to 0')]
    everyone = sorted({p for t in transactions for p in t[:2]})
    for e in trace(transactions):
        kind, bal = e['kind'], e['balance']
        note = notes.get(e['people']) if kind == 'set' else notes.get(kind)
        looks = {}
        for k, p in enumerate(everyone):
            if kind == 'gave':
                looks[k] = 'active' if p in (e['giver'], e['taker']) else 'plain'
            elif kind != 'start' and bal[p] == 0:
                looks[k] = 'muted'
            elif kind == 'set' and p in e['people']:
                looks[k] = 'good' if e['total'] == 0 else 'active'
        views = [TextView([], 'Balance of each person'),
                 ArrayView([signed(bal[p]) for p in everyone], looks, subs={k: f'person {p}' for k, p in enumerate(everyone)}, indices=False, cell=62)]
        if kind in ('set', 'done'):
            line, run, sums = e['line'], 0, []
            for p in line:
                run += bal[p]
                sums.append(run)
            zero = {k: 'good' for k, v in enumerate(sums) if v == 0}
            views += [TextView([], 'The best line'),
                      ArrayView([signed(bal[p]) for p in line], zero, title='line', subs={k: f'person {p}' for k, p in enumerate(line)}, indices=False, cell=62),
                      ArrayView(sums, zero, title='sum ', indices=False, cell=62)]
        rows = [(', '.join(map(str, who)), f"{signed(t)}, {g} group{'s' if g != 1 else ''}", 'good' if t == 0 else None) for who, (t, g) in e['table'].items()]
        cap, sub, hold = words(e, note or '', seen)
        if kind == 'set' and e['total'] == 0:
            seen.add('zero')
        sc.frame(views, cap, sub, hold, legend=legend,
                 side=MapView(rows, 'Table', headers=('people', 'sum and groups'), empty='(one entry per set)'),
                 counters={'groups': e['groups'] if 'groups' in e else 0})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for transactions, want in ((MAIN, 2), (SECOND, 1)):          # both first attempts pass LeetCode's examples
        debts = balances(transactions)
        assert by_every_partner(debts) == largest_pays_largest(debts) == one_long_line(debts) == want
    assert balances(HARD_LARGEST) == [3, 4, -2, -2, -3] and by_every_partner([3, 4, -2, -2, -3]) == 3 and largest_pays_largest([3, 4, -2, -2, -3]) == 4
    assert balances(HARD_LINE) == [4, 6, -2, -2, -3, -3] and by_every_partner([4, 6, -2, -2, -3, -3]) == 4 and one_long_line([4, 6, -2, -2, -3, -3]) == 5
    return [
        (build(HARD_LARGEST, 'Hard example: the balances are +3, +4, -2, -2 and -3. Answer: 3.', NOTES_LARGEST),
         "Let the one who owes most pay the one who gets most, again and again. That passes both of LeetCode's examples. Here, it matches the 3 with the 4 and tears "
         "two good groups apart. You'd need 4 payments, and the right answer is 3."),
        (build(HARD_LINE, 'Hard example: the balances are +4, +6, -2, -2, -3 and -3. Answer: 4.', NOTES_LINE),
         "Always return the number of people minus 1. That's right for both of LeetCode's examples, because there's only one group in each. Here, six people form "
         "two groups of three, and nobody would guess it from the pairs. You'd return 5, and the right answer is 4."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: transactions = [[0,1,10],[2,0,5]]', NOTES_MAIN)
    finish(sc, 465, "Watch for a sum of 0: each time a group cancels out, you need one payment less.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
