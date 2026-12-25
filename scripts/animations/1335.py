#!/usr/bin/env python3
"""#1335 Minimum Difficulty of a Job Schedule: only decide where the last day starts.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([6, 5, 4, 3, 2, 1], 2)                                   # LeetCode example 1
SAMPLES = [(MAIN, 7), (([9, 9, 9], 4), -1), (([1, 1, 1], 3), 3)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (day, jobs done) for the end of an entry, (day, jobs done, first job) for a try,
# or by 'start' / 'done', and hold the frame.
# 1) The hardest job, plus the easiest ones for the other days.
HARD_EASIEST = ([1, 6, 1, 2, 7], 3)
NOTES_EASIEST = {
    'start': "The hardest job is 7, and there are two jobs with a 1. Can the two 1s be the other two days?",
    (2, 2): "The first 1 has a day of its own. Behind it comes the 6.",
    (3, 5, 3): "Here both 6 and 7 are paid. The second 1 disappears on the last day.",
    (3, 5): "If the second 1 had a day of its own, the 6 would stand between the two 1s and need a day too. That'd be four days.",
    'done': "Add the two easiest jobs to the hardest one, and you'd return 9. No schedule is that cheap.",
}
# 2) Peeling off the easier end.
HARD_ENDS = ([6, 1, 2, 7, 6], 3)
NOTES_ENDS = {
    'start': "Both ends are a 6. The cheap jobs are inside, behind the first one.",
    (2, 2): "The first 6 has a day, and the 1 has a day. That's only 7 so far.",
    (3, 5, 3): "That 7 is used now. The rest of the list costs only as much as its hardest job, and the last 6 is hidden behind the 7.",
    'done': "Always give the easier end its own day, and you'd pay both 6s and the 7. That's 19.",
}


def by_cutting(jobs, d):
    """The slow, certain answer: (cost, first job of each day) over all ways to cut the list."""
    n = len(jobs)
    if n < d:
        return -1, ()
    return min((sum(max(jobs[a:b]) for a, b in zip((0,) + c, c + (n,))), (0,) + c) for c in itertools.combinations(range(1, n), d - 1))


def easiest(jobs, d):
    """First attempt 1: the hardest job, plus the easiest ones."""
    return -1 if len(jobs) < d else max(jobs) + sum(sorted(jobs)[:d - 1])


def ends(jobs, d):
    """First attempt 2: give the easier one of the two ends its own day, again and again."""
    if len(jobs) < d:
        return -1
    left, cost = list(jobs), 0
    for _ in range(d - 1):
        cost += left.pop(0) if left[0] < left[-1] else left.pop()
    return cost + max(left)


def trace(job_difficulty, d):
    events = []
    st = dict(rows={}, day=1)

    def rec(kind, **kw):
        events.append(dict(kind=kind, day=st['day'], rows={k: list(v) for k, v in st['rows'].items()}, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minDifficulty(self, job_difficulty: list[int], d: int) -> int:
            n = len(job_difficulty)
            if n < d:
                return -1

            INF = float('inf')
            prev = [INF] * (n + 1)
            prev[0] = 0
            st['rows'][1] = prev                                # display only
            rec('start')

            run_max = 0
            for i in range(1, n + 1):
                run_max = max(run_max, job_difficulty[i - 1])
                prev[i] = run_max
                rec('first', i=i)

            for day in range(2, d + 1):
                dp = [INF] * (n + 1)
                st['rows'][day], st['day'] = dp, day            # display only

                for i in range(day, n + 1):
                    day_max = 0
                    tries = []                                  # display only
                    for j in range(i, day - 1, -1):
                        day_max = max(day_max, job_difficulty[j - 1])
                        if prev[j - 1] < INF:
                            dp[i] = min(dp[i], prev[j - 1] + day_max)
                        tries.append((j, prev[j - 1], day_max))     # display only
                        rec('try', i=i, j=j, tries=list(tries))
                    rec('best', i=i, tries=list(tries))

                prev = dp

            try:                                                # so the step is tied to the return line
                return -1 if prev[n] == INF else prev[n]
            finally:
                rec('done')

    assert Solution().minDifficulty(job_difficulty, d) == by_cutting(job_difficulty, d)[0]
    return events


def plural(x, what='job'):
    return f'{x} {what}' + ('' if x == 1 else 's')


def words(e, jobs, d, note):
    k, day, n = e['kind'], e['day'], len(jobs)
    if k == 'start':
        return (f"Cut the list into {d} days. Each day costs as much as its hardest job.",
                note or "First pretend that there's only one day. Then add the others, one at a time.", KEY if note else 2.6)
    if k == 'done':
        cost, cuts = by_cutting(jobs, d)
        parts = [jobs[a:b] for a, b in zip(cuts, cuts[1:] + (n,))]
        return f"The days cost {' plus '.join(str(max(p)) for p in parts)}, so the answer is {cost}.", note or 'Each row of the table was built from the row above it.', END
    i = e['i']
    if k == 'first':
        v = e['rows'][1][i]
        return (f"The first {plural(i)} in one day: that costs {v}." if i > 1 else f"Only the first job in one day: that costs {v}.",
                "One day costs as much as its hardest job." if i == 1 else '', STEP if i < 3 else 0.7)
    options = [a + b for _, a, b in e['tries']]
    if k == 'try':
        j, before, top = e['tries'][-1]
        today = i - j + 1
        cap = (f"Day {day} does {'only job ' + str(i) if today == 1 else f'jobs {j} and {i}' if today == 2 else f'jobs {j} to {i}'}. "
               f"{before} for the {'day' if day == 2 else 'days'} before, plus {top}, is {before + top}.")
        last = i == n and day == d
        return cap, note or ("Then the hardest job of this day decides, as it did for one day." if today == 2 and day == 2 and i == 3 else ''), KEY if note else 1.8 if last else 1.1
    low = min(options)
    j = next(t[0] for t, o in zip(e['tries'], options) if o == low)
    if len(options) == 1:
        return f"That's the only way to do {plural(i)} in {day} days, so write down {low}.", note, KEY if note else 1.2
    last = i == n and day == d
    return (f"The best way to do {plural(i)} in {day} days costs {low}. Day {day} starts at job {j}.",
            note or ('All jobs are done, and all days are used. That\'s the number we wanted.' if last else ''), KEY if note or last else 1.4)


def build(case, subtitle, notes=None):
    jobs, d = case
    n = len(jobs)
    sc = Scene('#1335 Minimum Difficulty of a Job Schedule', subtitle, side_width=260)
    legend = [(ACTIVE, 'this day'), (style('window')[1], 'days before'), (style('good')[1], 'best')]
    for e in trace(*case):
        k, day = e['kind'], e['day']
        i, tries = e.get('i'), e.get('tries', [])
        note = (notes or {}).get({'try': (day, i, tries[-1][0] if tries else 0), 'best': (day, i)}.get(k, k), '')
        cells, looks, rows, cuts = {}, {}, [], []
        if k == 'first':
            cells = {x: 'active' for x in range(i)}
            looks = {(0, i - 1): 'active'}
        if tries:
            options = [a + b for _, a, b in tries]
            pick = tries[-1] if k == 'try' else tries[options.index(min(options))]
            j = pick[0]
            cells = {x: 'window' for x in range(j - 1)} | {x: 'active' if k == 'try' else 'good' for x in range(j - 1, i)}
            looks = {(day - 1, i - 1): 'active' if k == 'try' else 'good', (day - 2, j - 2): 'window'}
            cuts = [j - 1]
            rows = [(f'job {a}' if a == i else f'jobs {a}-{i}', f'{b} + {c} = {b + c}',
                     *(['good'] if k == 'best' and b + c == min(options) else ['active'] if k == 'try' and a == j else [])) for a, b, c in tries]
        if k == 'done':
            starts = by_cutting(jobs, d)[1]
            for t, (a, b) in enumerate(zip(starts, starts[1:] + (n,))):
                cells.update({x: f'region{t}' for x in range(a, b)})
                rows.append((f'day {t + 1}', f'costs {max(jobs[a:b])}', f'region{t}'))
            cuts = list(starts[1:])
            looks = {(d - 1, n - 1): 'good'}
        inf = float('inf')
        shown = [[(lambda v: None if v is None or v == inf else v)(e['rows'].get(r, [None] * (n + 1))[c]) for c in range(1, n + 1)] for r in range(1, d + 1)]
        cap, sub, hold = words(e, jobs, d, note)
        sc.frame([ArrayView(jobs, cells, title='jobs', indices=False, cell=50, cuts=cuts),
                  DPTableView(shown, row_labels=[plural(r, 'day') for r in range(1, d + 1)], col_labels=[f'1-{c}' if c > 1 else '1' for c in range(1, n + 1)],
                              styles=looks, max_cell=50, gap=6, title='Lowest cost, if these jobs are done')],
                 cap, sub, hold, side=MapView(rows, 'The days' if k == 'done' else f'Day {day} could be' if tries else f'Day {day}', headers=('', '') if not tries else ('today', 'before + today'), empty='(nothing to choose)'),
                 legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_cutting(*case)[0] == easiest(*case) == ends(*case) == want
    assert by_cutting(*HARD_EASIEST)[0] == 14 and easiest(*HARD_EASIEST) == 9
    assert by_cutting(*HARD_ENDS)[0] == 14 and ends(*HARD_ENDS) == 19
    return [
        (build(HARD_EASIEST, 'Hard example: jobDifficulty = [1,6,1,2,7], d = 3. Answer: 14.', NOTES_EASIEST),
         "The hardest job has to be paid anyway, so give the easiest jobs to the other days. That passes all three of LeetCode's examples. Here it says "
         "7 plus 1 plus 1. But the 6 stands between the two 1s, and it has to be done on some day as well. The answer is 14."),
        (build(HARD_ENDS, 'Hard example: jobDifficulty = [6,1,2,7,6], d = 3. Answer: 14.', NOTES_ENDS),
         "Look at both ends, give the easier one a day of its own, and repeat. That passes all three examples too. Here you'd pay both 6s and the 7, so 19. "
         "It's better to pay the first 6, because behind it there's a very cheap day. The answer is 14."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: jobDifficulty = [6,5,4,3,2,1], d = 2')
    finish(sc, 1335, "Watch the last entry: day 2 grows backward, one job at a time, and the numbers it needs from day 1 are all there already.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
