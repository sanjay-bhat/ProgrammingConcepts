#!/usr/bin/env python3
"""#1125 Smallest Sufficient Team: one box for each set of skills, with the smallest team in it.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. Teams that the current person can't help are not shown.
"""
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (['java', 'nodejs', 'reactjs'], [['java'], ['nodejs'], ['nodejs', 'reactjs']])     # LeetCode example 1
SAMPLE2 = (['algorithms', 'math', 'java', 'reactjs', 'csharp', 'aws'],
           [['algorithms', 'math', 'java'], ['algorithms', 'math', 'reactjs'], ['java', 'csharp', 'aws'], ['reactjs', 'csharp'], ['csharp', 'math'], ['aws', 'java']])

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by ('person', i), by (mask, i) for a try, or by 'start' / 'done', and hold the frame.
# 1) Greedy: always take the person with the most skills that are still missing.
HARD_GREEDY = (list('abcd'), [list('ad'), list('cd'), list('ab'), list('ac')])
NOTES_GREEDY = {
    'start': "Everybody has two skills. So who should be first? There's no way to tell from the numbers.",
    (0b1100, 2): "They fit together perfectly. But if you'd taken person 0 first, you'd never see this team.",
    'done': "Take the person with the most missing skills, and it's a four-way tie. Start with person 0 or 3, and you need three people.",
}
# 2) Keeping the first team that reaches a set.
HARD_FIRST = (list('abc'), [['a'], ['b'], ['c'], ['b', 'c']])
NOTES_FIRST = {
    'start': "Three people with one skill each come first. The one with two skills comes last.",
    (0b011, 2): "That's everything, but with three people. Don't stop yet: there's one more person to look at.",
    (0b001, 3): "Two people instead of three. The old team was correct, only not the smallest.",
    'done': "Keep the first team that covers everything, and you'd answer with three people.",
}


def by_trying(skills, people):
    """The slow, certain answer: all teams of 1, then all teams of 2, and so on. Returns every smallest team."""
    for size in range(1, len(people) + 1):
        teams = [list(t) for t in combinations(range(len(people)), size) if set(skills) <= {s for i in t for s in people[i]}]
        if teams:
            return teams


def most_missing(skills, people, last=False):
    """First attempt 1: the person with the most missing skills. With a tie, the first one or the last one."""
    need, team, order = set(skills), [], range(len(people))
    while need:
        i = max(reversed(order) if last else order, key=lambda i: len(need & set(people[i])))
        team.append(i)
        need -= set(people[i])
    return sorted(team)


def first_stays(skills, people):
    """First attempt 2: the right table, but a team that's written down never gets replaced."""
    bit = {s: 1 << i for i, s in enumerate(skills)}
    dp = {0: []}
    for i, person in enumerate(people):
        mine = sum(bit[s] for s in person)
        for mask in sorted(dp):
            dp.setdefault(mask | mine, dp[mask] + [i])
    return dp[(1 << len(skills)) - 1]


def trace(skills, people):
    events = []

    def rec(kind, dp, i=None, mask=None, new=None, old=None):
        events.append(dict(kind=kind, dp=list(dp), i=i, mask=mask, new=new, old=old))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def smallestSufficientTeam(self, req_skills: list[str], people: list[list[str]]) -> list[int]:
            skill_idx = {s: i for i, s in enumerate(req_skills)}
            m = len(req_skills)
            full = (1 << m) - 1
            dp = [None] * (full + 1)
            dp[0] = []
            rec('start', dp)

            for i, person in enumerate(people):
                person_mask = sum(1 << skill_idx[s] for s in person if s in skill_idx)
                rec('person', dp, i)
                for mask in range(full + 1):
                    if dp[mask] is None:
                        continue
                    new_mask = mask | person_mask
                    old = dp[new_mask]
                    if new_mask != mask and old is not None and len(old) <= len(dp[mask]) + 1:
                        rec('worse', dp, i, mask, new_mask, old)
                    if dp[new_mask] is None or len(dp[new_mask]) > len(dp[mask]) + 1:
                        dp[new_mask] = dp[mask] + [i]
                        rec('new' if old is None else 'better', dp, i, mask, new_mask, old)

            try:                                                 # so the step is tied to the return line
                return dp[full]
            finally:
                rec('done', dp)

    assert Solution().smallestSufficientTeam(skills, people) in by_trying(skills, people)
    return events


def listed(xs):
    xs = [str(x) for x in xs]
    return ' and '.join([', '.join(xs[:-1]), xs[-1]] if len(xs) > 1 else xs)


def words(e, skills, people, notes, seen):
    k, i, mask, new, dp = e['kind'], e['i'], e['mask'], e['new'], e['dp']
    m = len(skills)
    have = lambda s: listed([x for b, x in enumerate(skills) if s >> b & 1])
    note = (notes or {}).get(k if i is None else ('person', i) if k == 'person' else (mask, i), '')
    first = k not in seen
    seen.add(k)
    count = {1: 'one person', 2: 'two people', 3: 'three people', 4: 'four people'}
    if k == 'start':
        return (f"The team needs {listed(skills)}. How few people are enough?",
                note or "There's one box for each set of skills. It holds the smallest team for that set.", KEY if note else 2.8)
    if k == 'person':
        return (f"Person {i} has {listed(people[i])}.", note or ("Add this person to each team that's in the table." if first else ''), KEY if note else 2.2 if first else 1.4)
    if k == 'done':
        return (f"The smallest team is {listed(dp[-1])}.", note or f"The table had {1 << m} boxes, one for each set of skills. More people wouldn't make it bigger.", END)
    team = dp[mask] + [i]
    full = new == (1 << m) - 1
    got = 'all the skills' if full else have(new)
    head = f"Person {i} alone covers {got}." if len(team) == 1 else f"People {listed(team)} together cover {got}."
    if k == 'new':
        why = f"That's everything, with {count[len(team)]}." if full else "This box was empty, so write the team down." if first else ''
        return head, note or why, KEY if note or full else 2.4 if first else 1.6
    if k == 'better':
        return head, note or f"That takes {count[len(team)]} instead of {count[len(e['old'])]}, so replace the old team.", KEY
    a, b = count[len(e['old'])], len(e['old'])
    return head, note or (f"But that box has a team of {b} already." if b < len(team) else f"There's a team of {b} for that already, so nothing changes."), KEY if note or first else 1.7


def build(skills, people, subtitle, notes=None):
    sc = Scene('#1125 Smallest Sufficient Team', subtitle, side_width=250)
    legend = [(style('window')[1], 'a team is known'), (ACTIVE, 'used now'), (style('good')[1], 'written down'), (REJECT, 'has a team that is as small or smaller')]
    m, n, seen, tries = len(skills), len(people), set(), []
    short = [s.replace('js', '') for s in skills]
    names = lambda bits, off: '+'.join(short[off + b] for b in range(2) if bits >> b & 1)
    cols = ['none', short[0], short[1], names(3, 0) if len(names(3, 0)) < 6 else 'both']
    rows = [('+' + names(r, 2) if r else '') for r in range(1 << (m - 2))]
    spot = lambda mask: (mask >> 2, mask & 3)
    for e in trace(skills, people):
        k, i, mask, new, dp = e['kind'], e['i'], e['mask'], e['new'], e['dp']
        if k in ('person', 'done'):
            tries = []
        if new is not None:
            team = dp[mask] + [i]
            tries.append((','.join(map(str, team)), len(team), 'bad' if k == 'worse' else 'good'))
        on = set(dp[-1]) if k == 'done' else set(dp[mask]) | {i} if new is not None else {i}
        has = [['yes' if s in p else None for s in skills] for p in people]
        pst = {(q, c): ('good' if k == 'done' else 'active' if q == i else 'window') if q in on and has[q][c] else 'plain'
               for q in range(n) for c in range(m)}
        cells = [[None] * 4 for _ in rows]
        cst, rings = {}, []
        for s, t in enumerate(dp):
            r, c = spot(s)
            cells[r][c] = '-' if t == [] else ','.join(map(str, t)) if t else None
            cst[(r, c)] = 'plain' if t is None else 'window'
        if new is not None:
            cst[spot(mask)] = 'active'
            cst[spot(new)] = 'bad' if k == 'worse' else 'good'
        if k == 'done':
            cst = {s: 'muted' if cells[s[0]][s[1]] else 'plain' for s in cst}
            cst[spot(len(dp) - 1)] = 'good'
        cap, sub, hold = words(e, skills, people, notes, seen)
        sc.frame([DPTableView(has, row_labels=[f'person {q}' for q in range(n)], col_labels=short, styles=pst, max_cell=46, font=13, gap=4),
                  DPTableView(cells, row_labels=rows, col_labels=cols, styles=cst, rings=rings, max_cell=62, font=17, gap=6, title='Smallest team for each set of skills')],
                 cap, sub, hold, side=MapView(tries, 'Teams tried' if i is None else f'With person {i}', headers=('team', 'people'), empty='(none yet)' if k != 'done' else '(done)'),
                 counters={'best': len(dp[-1])} if dp[-1] else None, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert by_trying(*MAIN) == [[0, 2]] and by_trying(*SAMPLE2) == [[1, 2]]
    for case in (MAIN, SAMPLE2):                                # the first attempts pass LeetCode's examples
        assert most_missing(*case, last=True) == first_stays(*case) == by_trying(*case)[0]
    assert most_missing(*SAMPLE2) == [0, 1, 2]                  # with a tie, taking the first one already fails example 2
    assert by_trying(*HARD_GREEDY) == [[1, 2]]
    assert most_missing(*HARD_GREEDY) == [0, 1, 2] and most_missing(*HARD_GREEDY, last=True) == [1, 2, 3]
    assert by_trying(*HARD_FIRST) == [[0, 3]] and first_stays(*HARD_FIRST) == [0, 1, 2]
    return [
        (build(*HARD_GREEDY, 'Hard example: req_skills = ["a","b","c","d"], people = [["a","d"],["c","d"],["a","b"],["a","c"]]. Answer: [1,2].', NOTES_GREEDY),
         "Always take the person with the most missing skills, and with a tie, the last one. That passes both of LeetCode's examples. Here, it gives three people, "
         "and so does taking the first one. The two people who fit together are in the middle."),
        (build(*HARD_FIRST, 'Hard example: req_skills = ["a","b","c"], people = [["a"],["b"],["c"],["b","c"]]. Answer: [0,3].', NOTES_FIRST),
         "Use the right table, but only write into empty boxes. That passes both of LeetCode's examples too, because the first complete team is the smallest one there. "
         "Here, the first complete team is [0,1,2], and the last person makes a smaller one possible."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'LeetCode example 1: req_skills = ["java","nodejs","reactjs"], people = [["java"],["nodejs"],["nodejs","reactjs"]]')
    finish(sc, 1125, "Watch the last box, the one for all three skills. It gets its team from the box for java, and not from the biggest team.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
