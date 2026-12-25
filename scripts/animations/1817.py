#!/usr/bin/env python3
"""#1817 Finding the Users Active Minutes: one set of minutes for each user, then count the sizes.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import Counter, defaultdict
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([[0, 5], [1, 2], [0, 2], [0, 5], [1, 3]], 5)             # LeetCode example 1
SAMPLES = [(MAIN, [0, 2, 0, 0, 0]), (([[1, 1], [2, 2], [2, 3]], 4), [1, 1, 0, 0])]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by the number of the log, by ('user', id), or by 'start' / 'done', and hold the frame.
# 1) One set for everybody, with user and minute glued together as text.
HARD_GLUE = ([[1, 12], [11, 2], [1, 13], [11, 3], [11, 4]], 3)
NOTES_GLUE = {
    'start': "Look at the first two logs. Write user and minute one behind the other, and both give 112.",
    1: "Glued together, that's 11 and 2, so 112. User 1 at minute 12 gives 112 as well. But it's another user, so it has to count.",
    3: "The same thing again. User 1 at minute 13 and user 11 at minute 3 would both be 113.",
    'done': "Glue the numbers together, and user 11 would be left with a single minute. You'd return 1, 1, 0.",
}
# 2) Sort the logs, and skip a minute that's equal to the last one, without looking at the user.
HARD_LAST = ([[6, 9], [4, 7], [6, 12], [4, 9], [6, 9]], 3)
NOTES_LAST = {
    'start': "Two users share minute 9. Sorted by user, those logs would stand side by side.",
    3: "Minute 9 is in the other user's set, too. That doesn't matter here, because each user has their own set.",
    4: "This one is a real repeat: the same minute, and the same user.",
    'done': "Sort and only compare the minutes, and user 6 would lose minute 9. You'd return 1, 1, 0.",
}


def by_reading_again(logs, k):
    """The slow, certain answer: for each user, read all the logs again."""
    sizes = [len({t for v, t in logs if v == u}) for u in {u for u, _ in logs}]
    return [sizes.count(j) for j in range(1, k + 1)]


def histogram(minutes_per_user, k):
    return [sum(c == j for c in minutes_per_user.values()) for j in range(1, k + 1)]


def glued(logs, k):
    """First attempt 1: one set for all, and each entry is str(user) + str(time)."""
    seen, count = set(), Counter()
    for u, t in logs:
        if str(u) + str(t) not in seen:
            seen.add(str(u) + str(t))
            count[u] += 1
    return histogram(count, k)


def last_minute(logs, k):
    """First attempt 2: sort, and skip a log if its minute is the same as the one before."""
    count, last = Counter(), None
    for u, t in sorted(logs):
        count[u] += t != last
        last = t
    return histogram(count, k)


def trace(logs, k):
    events = []

    def rec(kind, sets, answer=None, **kw):
        events.append(dict(kind=kind, sets={u: sorted(s) for u, s in sets.items()}, answer=list(answer or [None] * k), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findingUsersActiveMinutes(self, logs: List[List[int]], k: int) -> List[int]:
            user_minutes = defaultdict(set)
            rec('start', user_minutes)
            at = -1                                             # display only
            for user, time in logs:
                at += 1                                         # display only
                new, known = user not in user_minutes, time in user_minutes.get(user, ())      # display only
                user_minutes[user].add(time)
                rec('again' if known else 'log', user_minutes, at=at, user=user, time=time, new=new)

            answer = [0] * k
            rec('zeros', user_minutes, answer)
            users = iter(user_minutes)                          # display only
            for minutes in user_minutes.values():
                uam = len(minutes)
                answer[uam - 1] += 1
                rec('user', user_minutes, answer, user=next(users), uam=uam)
            try:                                                # so the step is tied to the return line
                return answer
            finally:
                rec('done', user_minutes, answer)

    assert Solution().findingUsersActiveMinutes(logs, k) == by_reading_again(logs, k)
    return events


def plural(x, what='minute'):
    return f'{x} {what}' + ('' if x == 1 else 's')


def words(e, note):
    k = e['kind']
    if k == 'start':
        return "How many different minutes was each user active in? Then: how many users have each number?", note or "Look for the log that's there twice.", KEY
    if k == 'log':
        size = len(e['sets'][e['user']])
        if e['new']:
            return f"User {e['user']} is new, so they get a set of their own. Put minute {e['time']} into it.", note, KEY if note else 1.8
        return f"User {e['user']} was active at minute {e['time']}. That's new for them, so their set has {plural(size)} now.", note, KEY if note else 1.8
    if k == 'again':
        return (f"User {e['user']} at minute {e['time']}, once more. That minute is in the set already, so nothing changes.",
                note or "That's what the set is good for. A simple counter would go up here.", KEY)
    if k == 'zeros':
        return "All the logs are read. Now count the users. We start with a zero in each place.", note or "From here on, only the sizes of the sets matter.", 2.0
    if k == 'user':
        return f"The set of user {e['user']} has {plural(e['uam'])}. So there's one more user with {plural(e['uam'])}.", note, KEY if note or e['answer'][e['uam'] - 1] == 2 else 2.0
    told = [f"{plural(c, 'user')} with {plural(j + 1)}" for j, c in enumerate(e['answer']) if c]
    return f"That's all: {' and '.join(told)}.", note or "The other places stay 0. The IDs of the users aren't in the answer at all.", END


def build(case, subtitle, notes=None):
    logs, k = case
    sc = Scene('#1817 Finding the Users Active Minutes', subtitle, side_width=270)
    legend = [(ACTIVE, 'this log'), (style('good')[1], 'new'), (REJECT, 'there already')]
    for e in trace(*case):
        kind = e['kind']
        done = e['at'] if 'at' in e else -1 if kind == 'start' else len(logs)
        looks = {(r, c): 'muted' for r in (0, 1) for c in range(done)}
        if 'at' in e:
            looks.update({(0, e['at']): 'active', (1, e['at']): 'bad' if kind == 'again' else 'active'})
        rows = [(f'user {u}', ', '.join(map(str, s)),
                 *([('bad' if kind == 'again' else 'good')] if e.get('user') == u else [])) for u, s in e['sets'].items()]
        main = [TableView([[u for u, _ in logs], [t for _, t in logs]], row_labels=['user', 'minute'], col_labels=[f'log {i + 1}' for i in range(len(logs))], styles=looks)]
        if kind in ('zeros', 'user', 'done'):
            main.append(TableView([e['answer']], row_labels=['users'], col_labels=[f'{j} min' for j in range(1, k + 1)], title='The answer',
                                  styles={(0, e['uam'] - 1): 'good'} if kind == 'user' else {(0, j): 'good' for j in range(k) if e['answer'][j]}))
        key = kind if kind in ('start', 'done', 'zeros') else ('user', e['user']) if kind == 'user' else e['at']
        cap, sub, hold = words(e, (notes or {}).get(key, ''))
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Sets', headers=('', 'minutes'), empty='(no logs yet)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_reading_again(*case) == glued(*case) == last_minute(*case) == want
    assert by_reading_again(*HARD_GLUE) == [0, 1, 1] and glued(*HARD_GLUE) == [1, 1, 0]
    assert by_reading_again(*HARD_LAST) == [0, 2, 0] and last_minute(*HARD_LAST) == [1, 1, 0]
    return [
        (build(HARD_GLUE, 'Hard example: logs = [[1,12],[11,2],[1,13],[11,3],[11,4]], k = 3. Answer: [0,1,1].', NOTES_GLUE),
         "Keep one set for everybody, and glue user and minute together as text. That passes both of LeetCode's examples. But 1 and 12 give the same "
         "text as 11 and 2. Two of the logs get lost here, and you'd return [1,1,0]. The answer is [0,1,1]."),
        (build(HARD_LAST, 'Hard example: logs = [[6,9],[4,7],[6,12],[4,9],[6,9]], k = 3. Answer: [0,2,0].', NOTES_LAST),
         "Sort the logs by user and minute, and skip a log if its minute is the same as the one before. That passes both of LeetCode's examples, too. "
         "Here, user 4 ends with minute 9, and user 6 begins with it. You'd skip it, and return [1,1,0]. The answer is [0,2,0]."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: logs = [[0,5],[1,2],[0,2],[0,5],[1,3]], k = 5')
    finish(sc, 1817, "Watch the fourth log. User 0 was active at minute 5 before, so the set doesn't change. Later, only the sizes of the sets are counted.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
