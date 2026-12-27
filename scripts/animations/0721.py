#!/usr/bin/env python3
"""#721 Accounts Merge: each email remembers its first account, and a second one joins the two.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403


def full(rows, end):
    return [[row[0]] + [x + end for x in row[1:]] for row in rows]


# LeetCode's examples; the pictures leave out the part of the emails that is the same everywhere
MAIN = full([['John', 'johnsmith', 'john_newyork'], ['John', 'johnsmith', 'john00'], ['Mary', 'mary'], ['John', 'johnnybravo']], '@mail.com')
SECOND = full([['Gabe', 'Gabe0', 'Gabe3', 'Gabe1'], ['Kevin', 'Kevin3', 'Kevin5', 'Kevin0'], ['Ethan', 'Ethan5', 'Ethan4', 'Ethan0'],
               ['Hanzo', 'Hanzo3', 'Hanzo1', 'Hanzo0'], ['Fern', 'Fern5', 'Fern1', 'Fern0']], '@m.co')

# The hard example (interactive page only). Both first attempts pass both of LeetCode's examples:
# putting an account into the first group that fits, and moving only the account but not its leader.
# Notes are keyed by (kind of step, account) or (kind, account, email), or by the kind alone, and hold the frame.
HARD = full([['Ana', 'anna', 'a.lee'], ['Ana', 'lee77'], ['Ana', 'ana_b', 'work'], ['Ana', 'work', 'lee77'], ['Ana', 'a.lee', 'ana_b'], ['Ana', 'ana99']], '@x.co')
NOTES = {
    'start': "Everybody here is called Ana. That doesn't tell us anything. Only the emails count.",
    ('join', 3, 'work'): "Account 3 belongs to account 2. So far, that's what the simple version does, too.",
    ('join', 3, 'lee77'): "Account 3 fits into two groups. Put it into the first one that fits and move on, and accounts 1 and 2 stay apart.",
    ('join', 4, 'ana_b'): "Again, one account pulls two groups together. If only account 4 moved, it'd lose the connection that it made a moment ago.",
    ('collect', 0): "Five accounts, and no two of the first three have anything in common.",
    'done': "The other Ana has the same name, but none of these emails. She stays on her own.",
}


def by_comparing(accounts):
    """The slow, certain answer: merge any two that share an email, until there are no such two left."""
    people = [(a[0], set(a[1:])) for a in accounts]
    while True:
        hit = next(((i, j) for i in range(len(people)) for j in range(i) if people[i][1] & people[j][1]), None)
        if hit is None:
            return sorted([name] + sorted(emails) for name, emails in people)
        i, j = hit
        people[j][1].update(people[i][1])
        del people[i]


def first_that_fits(accounts):
    """First attempt 1: add each account to the first group that shares an email with it."""
    people = []
    for name, *emails in accounts:
        home = next((p for p in people if p[1] & set(emails)), None)
        if home:
            home[1].update(emails)
        else:
            people.append((name, set(emails)))
    return sorted([name] + sorted(emails) for name, emails in people)


def only_the_account(accounts):
    """First attempt 2: union-find, but the account itself gets the new pointer, and not its leader."""
    parent, owner = list(range(len(accounts))), {}

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for i, account in enumerate(accounts):
        for email in account[1:]:
            if email in owner:
                if find(i) != find(owner[email]):
                    parent[i] = find(owner[email])
            else:
                owner[email] = i
    merged = {}
    for email, i in owner.items():
        merged.setdefault(find(i), []).append(email)
    return sorted([accounts[i][0]] + sorted(emails) for i, emails in merged.items())


def trace(accounts):
    events = []
    st = dict(parent=list(range(len(accounts))), owner={}, merged=[])

    def rec(kind, i=None, email=None, **kw):
        events.append(dict(kind=kind, i=i, email=email, parent=list(st['parent']), owner=dict(st['owner']), merged=[list(x) for x in st['merged']], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def accountsMerge(self, accounts: list[list[str]]) -> list[list[str]]:
            n = len(accounts)
            parent = list(range(n))
            st['parent'] = parent                                # display only
            rec('start')

            def find(x):
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x

            owner = {}
            st['owner'] = owner                                  # display only
            for i, account in enumerate(accounts):
                for email in account[1:]:
                    if email in owner:
                        old = find(i), find(owner[email])        # display only
                        parent[find(i)] = find(owner[email])
                        rec('join' if old[0] != old[1] else 'again', i, email, old=old)
                    else:
                        owner[email] = i
                        rec('new', i, email)

            merged = [[] for _ in range(n)]
            st['merged'] = merged                                # display only
            for email, i in owner.items():
                merged[find(i)].append(email)
            for i in range(n):                                   # display only
                if merged[i]:                                    # display only
                    rec('collect', i)

            try:                                                 # so the last step is tied to the return line
                return [[accounts[i][0]] + sorted(merged[i]) for i in range(n) if merged[i]]
            finally:
                rec('done')

    answer = Solution().accountsMerge(accounts)
    assert sorted(answer) == by_comparing(accounts)
    events[-1]['answer'] = answer
    return events


def leader(parent, x):
    while parent[x] != x:
        x = parent[x]
    return x


def listed(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def depth(parent, x):
    return 0 if parent[x] == x else 1 + depth(parent, parent[x])


def words(e, accounts, note, seen):
    kind, i, n = e['kind'], e['i'], len(accounts)
    mail = e['email'] and e['email'].split('@')[0]
    if kind == 'start':
        return f"There are {n} accounts. At first, each one is a group of its own.", note or "Three of them are called John. The name alone doesn't prove anything.", KEY
    if kind == 'new':
        return (f"Account {i}, {accounts[i][0]}: the email {mail} is new. Write down that we saw it in account {i}.",
                note or ("If it comes up again, we'll know at once who it belongs to." if 'new' not in seen else ''), KEY if note or 'new' not in seen else STEP)
    if kind == 'join':
        a, b = e['old']
        home = e['owner'][e['email']]
        group = [x for x in range(n) if leader(e['parent'], x) == b]
        return (f"Account {i} has {mail}, too. Account {home} had it first, so {listed(group)} are one group now.",
                note or ("One look at the notes was enough. We didn't compare the accounts with each other." if 'join' not in seen else ''), KEY)
    if kind == 'again':
        return f"Account {i} has {mail}, too. Account {e['owner'][e['email']]} had it first, but they're in the same group already.", note, KEY if note else STEP
    if kind == 'collect':
        k = len(e['merged'][i])
        return (f"Account {i} leads a group, and {'one email belongs' if k == 1 else f'{k} emails belong'} to it.",
                note or ("Each email goes to the leader of its account. In the notes, every email occurs only once." if 'collect' not in seen else ''), KEY if note or 'collect' not in seen else STEP)
    k = len(e['answer'])
    return f"Sort the emails of each group, and put the name in front. The answer has {k} accounts.", note or "The third John shares no email with the others, so he stays on his own.", END


def build(accounts, subtitle, notes=None, order=None):
    n = len(accounts)
    order = order or list(range(n))                              # the accounts from left to right in the picture
    short = lambda x: x.split('@')[0]
    emails = len({x for a in accounts for x in a[1:]})
    events = trace(accounts)
    deep = max(depth(e['parent'], x) for e in events for x in range(n))
    tall = 80 + 75 * deep
    sc = Scene('#721 Accounts Merge: the emails find the matches', subtitle, height=290 + max(170 + tall, 80 + 36 * emails), side_width=290)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'looked at now'), (style('region0')[1], 'same colour = same person')]
    f = lambda x: f'a{x}'
    for e in events:
        kind, i, parent = e['kind'], e['i'], e['parent']
        note = notes.get(kind) or notes.get((kind, i)) or notes.get((kind, i, e['email'] and short(e['email'])), '')
        heads = [leader(parent, x) for x in range(n)]
        colour = [f'region{h}' for h in heads]
        rows = [(short(m), f'account {a}', 'active' if m == e['email'] else None if kind != 'collect' or heads[a] != i else colour[i]) for m, a in e['owner'].items()]
        if kind in ('start', 'new', 'join', 'again'):
            shown = ChipsView([(short(m), 'active' if m == e['email'] else colour[i]) for m in accounts[i][1:]] if i is not None else [],
                              f'Emails in account {i}' if i is not None else 'Emails in this account')
        elif kind == 'collect':
            shown = ChipsView([(short(m), colour[i]) for m in e['merged'][i]], f"All emails of group {i}")
        else:
            shown = TextView([', '.join([a[0]] + [short(m) for m in a[1:]]) for a in e['answer']], 'The answer')
        hot = {(f(e['old'][0]), f(e['old'][1])): 'active'} if kind == 'join' else {}
        cap, sub, hold = words(e, accounts, note, seen)
        seen.add(kind)
        sc.frame([GraphView({f(x): ((order.index(x) + 0.5) / n, depth(parent, x) / deep) for x in range(n)}, [(f(x), f(p)) for x, p in enumerate(parent) if p != x], directed=True,
                            styles={f(x): colour[x] for x in range(n)}, edge_styles=hot, text={f(x): x for x in range(n)},
                            labels={f(x): accounts[x][0] for x in range(n)}, rings=[(f(i), ACTIVE)] if i is not None else [], height=tall), shown],
                 cap, sub, hold, legend=legend, side=MapView(rows, 'First seen in', headers=('email', 'account')),
                 counters={'groups': len(set(heads))})
    return sc


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    for accounts in (MAIN, SECOND):                              # both first attempts pass LeetCode's examples
        assert by_comparing(accounts) == first_that_fits(accounts) == only_the_account(accounts)
    assert [len(by_comparing(HARD)), len(first_that_fits(HARD)), len(only_the_account(HARD))] == [2, 4, 4]
    return (build(HARD, 'Hard example: six accounts, all called Ana. Every email ends in @x.co. Answer: two people.', NOTES, [4, 0, 1, 2, 3, 5]),
            "Put each account into the first group that shares an email with it. That passes both of LeetCode's examples. Here, two accounts fit into two groups each, and "
            "you'd return four people instead of two. The same happens if you join only the account itself, and not the leader of its group.")


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1. Every email ends in @mail.com, and the picture leaves that out.')
    finish(sc, 721, "Watch the table of emails. When one comes up for the second time, two accounts belong to the same person.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
