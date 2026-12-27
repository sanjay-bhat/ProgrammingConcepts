#!/usr/bin/env python3
"""#895 Maximum Frequency Stack: one stack for the first copies, one for the second copies, and so on.

The trace comes from running the notebook's Python class with a recorder added; the
algorithm lines are unchanged. The rows on the picture are the real stacks.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = '5 7 5 7 4 5 - - - -'                                        # LeetCode's only example; '-' is a pop
MAIN_ANSWER = [5, 7, 5, 4]

# Hard examples (interactive page only). Both first attempts pass LeetCode's example.
# Notes are keyed by (number of the call, kind of step), and they hold the frame.
# 1) Not lowering the count after a pop.
HARD_AGAIN = '1 1 - 1 2 2 - - -'
NOTES_AGAIN = {
    (3, 'taken'): "The count has to go down as well. If it stays at 2, the next 1 is counted as a third copy.",
    (4, 'stack'): "It's the second copy of 1 again. So we need a second stack again.",
    (6, 'put'): "Now 1 and 2 are tied with two copies each.",
    (7, 'taken'): "The 2 is closer to the top. With a wrong count for the 1, the 1 would have been first.",
}
# 2) Taking the count of the latest number as the highest count.
HARD_NEW = '8 8 6 6 8 3 - - -'
NOTES_NEW = {
    (6, 'put'): "The 3 is the latest number, but its count is only 1. The highest count is still 3.",
    (7, 'taken'): "If you set the highest count to the count of the latest number, you'd take the 3 here.",
    (8, 'taken'): "8 and 6 are tied now. The second 6 came after the second 8, so it's closer to the top.",
}


def search(todo, keep_count=False, last_count=False):
    """The slow, certain answer: one list, searched from the top. The switches turn it into the first attempts."""
    if keep_count or last_count:
        count, piles, high, out = {}, {}, 0, []
        for w in todo.split():
            if w == '-':
                x = piles[high].pop()
                out.append(x)
                count[x] -= 0 if keep_count else 1
                while high > 1 and not piles.get(high):
                    high -= 1
            else:
                x = int(w)
                count[x] = count.get(x, 0) + 1
                piles.setdefault(count[x], []).append(x)
                high = count[x] if last_count else max(high, count[x])
        return out
    a, out = [], []
    for w in todo.split():
        if w == '-':
            top = max(map(a.count, a))
            i = max(j for j, x in enumerate(a) if a.count(x) == top)
            out.append(a.pop(i))
        else:
            a.append(int(w))
    return out


def trace(todo):
    events = []
    st = dict(call=0)

    def rec(kind, **kw):
        f = st['f']
        events.append(dict(kind=kind, call=st['call'], stacks=[list(s) for s in f.stacks], count=dict(f.count), **kw))

    # ---- the notebook's class, with rec() calls added ----
    class FreqStack:

        def __init__(self):
            st['f'] = self                                          # display only
            self.count = {}
            self.stacks = []

        def push(self, val: int) -> None:
            n = self.count.get(val, 0) + 1
            self.count[val] = n
            fresh = n > len(self.stacks)                            # display only
            if n > len(self.stacks):
                self.stacks.append([])
            self.stacks[n - 1].append(val)
            rec('stack' if fresh else 'put', val=val, n=n)

        def pop(self) -> int:
            highest = self.stacks[-1]
            val = highest.pop()
            st['left'] = len(self.stacks)                           # display only
            self.count[val] -= 1
            rec('taken', val=val, n=self.count[val])
            if not highest:
                self.stacks.pop()
                rec('empty', val=val, n=st['left'])
            return val

    f, out = FreqStack(), []
    for st['call'], w in enumerate(todo.split(), 1):
        out.append(f.pop() if w == '-' else f.push(int(w)))
    assert [v for v in out if v is not None] == search(todo)
    return events, out


def nth(n):
    return {1: 'first', 2: 'second', 3: 'third'}[n]


def words(e, note, seen):
    k, v, n = e['kind'], e['val'], e['n']
    new = k not in seen
    if k == 'stack':
        return (f"push({v}): it's the {nth(n)} copy of {v}, and there's no stack {n} yet. We add one.",
                note or ("Stack 1 has the first copies, stack 2 the second copies, and so on." if new else
                         f"The earlier {'copy stays' if n == 2 else 'copies stay'} where {'it is' if n == 2 else 'they are'}."), KEY)
    if k == 'put':
        return f"push({v}): it's the {nth(n)} copy of {v}, so it goes on stack {n}.", note, KEY if note else STEP
    if k == 'taken':
        return (f"pop(): we take the {v} from the top of the highest stack. Its count is {n} now.",
                note or ("The highest stack has the highest count, and the latest one is on top. So we don't have to search." if new else ""), KEY)
    return f"Stack {n} is empty now, so we remove it.", note or f"The highest one is stack {n - 1} now. It can't be empty, because {e['val']} is on it, too.", KEY


def build(todo, subtitle, notes=None):
    events, out = trace(todo)
    notes, seen = notes or {}, set()
    high = max(len(e['stacks']) for e in events)
    sc = Scene('#895 Maximum Frequency Stack: one stack per count', subtitle, height=390 + 80 * high)
    legend = [(ACTIVE, 'just pushed'), (style('good')[1], 'the next one to go (the top is on the right)')]
    for i, e in enumerate(events):
        k = e['kind']
        cap, sub, hold = words(e, notes.get((e['call'], k), ''), seen)
        seen.add(k)
        rows = []
        for j in range(len(e['stacks']) - 1, -1, -1):
            s = e['stacks'][j]
            looks = {}
            if j == len(e['stacks']) - 1 and s:
                looks[len(s) - 1] = 'good'
            if k in ('stack', 'put') and j == e['n'] - 1:
                looks[len(s) - 1] = 'active'
            title = f'Stack {j + 1}'
            rows.append(ArrayView(s, looks, title=title, indices=False, cell=48) if s else ChipsView([], title, empty='(empty)', size=14))
        done = i + 1 == len(events) or events[i + 1]['call'] != e['call']
        log = []
        for j, w in enumerate(todo.split()[:e['call']]):
            now = j == e['call'] - 1
            got = '' if out[j] is None or (now and not done) else f' → {out[j]}'
            log.append((f"pop(){got}" if w == '-' else f'push({w})', 'active' if now else 'plain'))
        side = MapView([(v, n, 'active' if v == e['val'] else 'plain' if n else 'muted') for v, n in e['count'].items()], 'Counts', ('number', 'copies'))
        sc.frame([*rows, ChipsView(log, 'Calls', size=14)], cap, sub, END if i == len(events) - 1 else hold, side=side, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    say = lambda todo: [v for v in trace(todo)[1] if v is not None]
    assert say(MAIN) == MAIN_ANSWER == search(MAIN, keep_count=True) == search(MAIN, last_count=True)     # both pass LeetCode's example
    assert say(HARD_AGAIN) == [1, 2, 1, 2] and search(HARD_AGAIN, keep_count=True)[1] == 1
    assert say(HARD_NEW) == [8, 6, 8] and search(HARD_NEW, last_count=True)[0] == 3
    return [
        (build(HARD_AGAIN, 'Hard example: a push after a pop', NOTES_AGAIN),
         "In LeetCode's example, nothing is pushed after the first pop. So it doesn't notice if you forget to lower the count. "
         "Here, that would put the next 1 on a stack that's too high, and the second pop would return 1 instead of 2."),
        (build(HARD_NEW, 'Hard example: the latest number is a new one', NOTES_NEW),
         "In LeetCode's example, the last number that's pushed is also the most frequent one. Here, it's a new 3, while the 8 is there three times. "
         "The highest count must not drop because of a push."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'push 5, 7, 5, 7, 4, 5, and then pop four times')
    finish(sc, 895, "A number's second copy goes on stack 2, and its first copy stays on stack 1. A pop always takes the top of the highest stack.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
