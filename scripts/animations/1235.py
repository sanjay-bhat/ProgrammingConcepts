#!/usr/bin/env python3
"""#1235 Maximum Profit in Job Scheduling: leave the job, or take it on top of the best before it.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. Only the binary search itself (a library call) is one step.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 2, 3, 3], [3, 4, 5, 6], [50, 10, 40, 70])            # LeetCode's first example
SAMPLES = [(MAIN, 120), (([1, 2, 3, 4, 6], [3, 5, 10, 6, 9], [20, 20, 100, 70, 60]), 150), (([1, 1, 1], [2, 3, 4], [5, 6, 4]), 6)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by the kind of step or by (job number, kind), and hold the frame.
# 1) Only "take it": the best of the earlier jobs is not carried along.
HARD_LEAVE = ([1, 2, 4, 5], [3, 4, 7, 8], [50, 10, 40, 30])
NOTES_LEAVE = {
    'start': 'The second job pays almost nothing. But it will be the last one that is over when the third one starts.',
    (2, 'leave'): "This is the line that's easy to forget. Without it, the table would say 10 here, and the 50 would be gone.",
    (3, 'look'): "dp[2] is 50, not 10, because it holds the best of both jobs, not the second one alone.",
    'done': 'Without the choice to leave a job, the third one would only get 40 + 10, and you would return 50.',
}
# 2) One current plan, and swapping whenever the new job pays more than those it overlaps with.
HARD_SWAP = ([1, 2, 3, 6], [3, 5, 6, 8], [50, 60, 40, 10])
NOTES_SWAP = {
    'start': 'The second job pays more than the first one, and overlaps with it. So would you swap them, and forget the first?',
    (2, 'take'): 'The best is 60 now, but the 50 is still there, in dp[1]. Nothing gets thrown away.',
    (3, 'take'): "This job overlaps with the 60, but not with the 50. So it goes back to dp[1], and that's better than the 60 alone.",
    'done': 'Whoever swapped has the 60 and the 10, and stops at 70.',
}


def by_trying(start, end, profit):
    """The slow, certain answer: every selection of jobs."""
    jobs, best = sorted(zip(start, end, profit)), 0
    for r in range(1, len(jobs) + 1):
        for some in itertools.combinations(jobs, r):
            if all(a[1] <= b[0] for a, b in zip(some, some[1:])):
                best = max(best, sum(j[2] for j in some))
    return best


def only_take(start, end, profit):
    jobs, dp = sorted(zip(end, start, profit)), [0]
    for e, s, p in jobs:
        dp.append(p + dp[sum(1 for j in jobs if j[0] <= s)])
    return max(dp)


def swapping(start, end, profit):
    plan = []
    for e, s, p in sorted(zip(end, start, profit)):
        clash = [j for j in plan if j[1] > s]
        if p > sum(j[2] for j in clash):
            plan = [j for j in plan if j[1] <= s] + [(s, e, p)]
    return sum(j[2] for j in plan)


def trace(start, end, pay):
    import bisect
    events = []
    jobs, dp, looks = [], [0], []

    def rec(kind, **kw):
        events.append(dict(kind=kind, dp=dp[:], looks=looks[:], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def jobScheduling(self, startTime, endTime, profit):
            nonlocal jobs, dp                                    # display only
            jobs = sorted(zip(endTime, startTime, profit))
            rec('start', i=None)
            end_times = [j[0] for j in jobs]

            dp = [0] * (len(jobs) + 1)
            rec('table', i=None)
            for i, (e, s, p) in enumerate(jobs):
                rec('job', i=i)
                j = bisect.bisect_right(end_times, s, 0, i)
                looks.append(j)                                  # display only
                rec('look', i=i, j=j)
                dp[i + 1] = max(dp[i], p + dp[j])
                rec('take' if p + dp[j] > dp[i] else 'leave', i=i, j=j)
            try:                                                 # so the step is tied to the return line
                return dp[-1]
            finally:
                rec('done', i=None)

    assert Solution().jobScheduling(start, end, pay) == by_trying(start, end, pay)
    return events, jobs


def chosen(jobs, dp, looks):
    """The jobs behind the answer, found by going backwards through the table."""
    out, i = [], len(jobs)
    while i:
        if dp[i] == dp[i - 1]:
            i -= 1
        else:
            out.append(i - 1)
            i = looks[i - 1]
    return out[::-1]


def join(parts):
    return ' and '.join(parts) if len(parts) < 3 else ', '.join(parts[:-1]) + ' and ' + parts[-1]


def words(ev, jobs, note, seen):
    k, i, dp = ev['kind'], ev['i'], ev['dp']
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return 'Here are the jobs, sorted by their end. The number in each bar is the profit.', note or 'Two of them may touch, but not overlap.', KEY if note else 2.4
    if k == 'table':
        return 'dp says how much you can earn at most if only the first few jobs exist. Without any job, that is 0.', '', 2.4
    if k == 'done':
        got = join([str(jobs[c][2]) for c in chosen(jobs, dp, ev['looks'])])
        return f'The last entry counts all the jobs, and it says {dp[-1]}. The profits are {got}.', note, END
    e, s, p = jobs[i]
    if k == 'job':
        return f'Job {i + 1} goes from {s} to {e} and pays {p}. Leave it, or take it?', f'If you leave it, the best stays at {dp[i]}.' if i else '', STEP
    j = ev['j']
    if k == 'look':
        n = 'No job is' if j == 0 else 'Only job 1 is' if j == 1 else 'Jobs 1 and 2 are' if j == 2 else f'Jobs 1 to {j} are'
        return (f"{n} over when it starts at {s}. So we look at dp[{j}], which is {dp[j]}.",
                note or ('Ending at that very moment is fine.' if any(b[0] == s for b in jobs[:i]) else ''), KEY if note or i == 2 else STEP)
    if k == 'take':
        return (f"Take it: {p} plus {dp[j]} is {p + dp[j]}{f', more than {dp[i]}' if i else ''}.", note or '', KEY if note or i == len(jobs) - 1 else 1.8)
    return (f'Leave it. Taking it would only give {p} plus {dp[j]}, and we already have {dp[i]}.' if p + dp[j] < dp[i]
            else f'Taking it gives {p + dp[j]} too, so nothing changes.',
            note or (f'We copy the {dp[i]}. So each entry holds the best of all the jobs up to here.' if first else ''), KEY if note or first else 1.8)


def build(run, subtitle, notes=None):
    notes = notes or {}
    start, end, pay = run
    sc = Scene('#1235 Job Scheduling: leave it, or take it', subtitle, side_width=250)
    legend = [(ACTIVE, 'this job'), (style('window')[1], 'over when it starts'), (style('good')[1], 'taken in the end')]
    seen = set()
    events, jobs = trace(start, end, pay)
    n = len(jobs)
    for ev in events:
        k, i, dp = ev['kind'], ev['i'], ev['dp']
        num = None if i is None else i + 1
        cap, sub, hold = words(ev, jobs, notes.get((num, k), notes.get(k, '')), seen)
        won = chosen(jobs, dp, ev['looks']) if k == 'done' else []
        over = ev.get('j', 0)
        bars = [(s, e, f'{x + 1}: {p}', 'good' if x in won else 'active' if x == i else 'window' if x < over else 'muted' if k == 'done' or i is not None and x < i else 'plain')
                for x, (e, s, p) in enumerate(jobs)]
        written = {'start': -1, 'table': 0, 'done': n}.get(k, i if k in ('job', 'look') else (i or 0) + 1)
        main = [IntervalView(bars, lo=min(start), hi=max(end), marker=jobs[i][1] if i is not None else None)]
        if k != 'start':
            cells = {(0, x): 'muted' for x in range(written + 1, n + 1)}
            links = []
            if k in ('look', 'take', 'leave'):
                cells[0, over] = 'window'
            if k in ('take', 'leave'):
                cells[0, i + 1] = 'active'
                src = over if k == 'take' else i
                links = [dict(src=(0, src), dst=(0, i + 1), lift=-40, label=f'+ {jobs[i][2]}' if k == 'take' else 'copy')]
            if k == 'done':
                cells[0, n] = 'good'
            main += [TextView([], title='dp: the best with the first ... jobs'),
                     DPTableView([[dp[x] if x <= written else '' for x in range(n + 1)]], col_labels=[str(x) for x in range(n + 1)], styles=cells, links=links,
                                 max_cell=56, font=17, gap=30)]
        rows = []
        if i is not None:
            rows.append(('leave it', f'{dp[i]}', 'good' if k == 'leave' else 'plain'))
            if k != 'job':
                rows.append(('take it', f'{jobs[i][2]} + {dp[over]} = {jobs[i][2] + dp[over]}', 'good' if k == 'take' else 'plain'))
        sc.frame(main, cap, sub, hold, side=MapView(rows, f'Job {num}' if num else 'Two choices', headers=('', 'profit'), empty='(for each job)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for run, want in SAMPLES:                                    # both first attempts pass LeetCode's examples
        assert only_take(*run) == swapping(*run) == by_trying(*run) == want
    assert by_trying(*HARD_LEAVE) == 90 and only_take(*HARD_LEAVE) == 50
    assert by_trying(*HARD_SWAP) == 100 and swapping(*HARD_SWAP) == 70
    return [
        (build(HARD_LEAVE, 'Hard example: a badly paid job comes in between. Answer: 90.', NOTES_LEAVE),
         "Store only what you get when you take a job, and return the largest entry at the end. All three of LeetCode's examples come out right. "
         "Here the third job looks back at the second one, which pays 10, and never hears about the 50 before it. You'd return 50, and the right answer is 90."),
        (build(HARD_SWAP, 'Hard example: a swap that you regret later. Answer: 100.', NOTES_SWAP),
         "Keep one plan. When a new job pays more than the ones it overlaps with, throw those out and take it. That passes all three examples. "
         "Here you swap the 50 for the 60, and then you can't take the 40 any more. You'd end up with 70, and the right answer is 100."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'startTime = [1, 2, 3, 3], endTime = [3, 4, 5, 6], profit = [50, 10, 40, 70]')
    finish(sc, 1235, "Watch the arrow under the table: either the last value is copied, or the job adds its profit to an older one.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
