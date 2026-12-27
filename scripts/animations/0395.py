#!/usr/bin/env python3
"""#395 Longest Substring with At Least K Repeating Characters: cut at the rare letters.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The letters in play are the part that
the current call looks at.
"""
import os
import sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('ababbc', 2)                                  # LeetCode example 2: 5
SAMPLES = [(('aaabb', 3), 3), (MAIN, 5)]

# Hard examples (interactive page only). The first attempts pass both of LeetCode's examples.
# Notes are keyed by (part, kind of step); they replace the second caption line and hold the frame.
# 1) Cutting only once, with the counts of the whole string.
HARD_ONCE = ('aaacbbadccbcb', 2)
NOTES_ONCE = {
    ('aaacbba', 'count'): "In the whole string, there were four of the letter c. In here, there's only one. That's why we count again.",
    ('aaacbba', 'wall'): "If you cut only once, you'd take this part as it is, and answer 7.",
    ('bba', 'count'): "The same thing again. The a was fine one level up, and now it's alone.",
    ('ccbcb', 'good'): "It's shorter than the part on the left was, but it's good all the way through.",
}
# 2) Going on only with the longest part.
HARD_LONGEST = ('bbcccbdaacabaa', 3)
NOTES_LONGEST = {
    ('bbcccbdaacabaa', 'wall'): "On the left are 6 letters, and on the right are 7. You might think that only the longer part matters.",
    ('bbcccb', 'good'): "This was the shorter part.",
    ('aacabaa', 'count'): "This is the longer part, and it has two rare letters.",
    ('aacabaa', 'last'): "Nothing is left of it. If you'd followed only the longer part, you'd answer 0.",
}


def split(part, rare):
    return ''.join(' ' if c in rare else c for c in part).split(' ')


def cut_once(s, k):
    """First attempt 1: cut at the letters that are rare in the whole string, and take the longest part."""
    return max(map(len, split(s, {c for c, v in Counter(s).items() if v < k})))


def only_longest(s, k):
    """First attempt 2: cut and count again, but follow only the longest part."""
    while s:
        rare = {c for c, v in Counter(s).items() if v < k}
        if not rare:
            return len(s)
        s = max(split(s, rare), key=len)
    return 0


def by_trying(s, k):
    """The certain answer for the check: every start and every end."""
    return max((j - i for i in range(len(s)) for j in range(i + 1, len(s) + 1)
                if min(Counter(s[i:j]).values()) >= k), default=0)


def trace(s, k):
    events, calls, good = [], [], []

    def rec(kind, **kw):
        events.append(dict(kind=kind, calls=[dict(c, walls=list(c['walls'])) for c in calls], good=list(good), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def longestSubstring(self, s: str, k: int) -> int:
            def longest(lo: int, hi: int) -> int:
                me = dict(lo=lo, hi=hi, best=0, walls=[], count=None)                # display only
                if hi - lo < k:
                    calls.append(me)                                                 # display only
                    rec('short')
                    calls.pop()                                                      # display only
                    return 0
                calls.append(me)                                                     # display only

                count = {}
                for i in range(lo, hi):
                    count[s[i]] = count.get(s[i], 0) + 1
                me['count'] = count                                                  # display only
                rec('count')

                best, start = 0, lo
                for i in range(lo, hi):
                    if count[s[i]] < k:
                        me['walls'].append(i)                                        # display only
                        rec('wall', at=i, since=start)
                        best = max(best, longest(start, i))
                        me['best'] = best                                            # display only
                        start = i + 1
                if start == lo:
                    good.append((lo, hi))                                            # display only
                    rec('good')
                    calls.pop()                                                      # display only
                    return hi - lo
                rec('last', since=start)
                last = longest(start, hi)                                            # display only
                me['best'] = max(best, last)                                         # display only
                try:                                                                 # so the step is tied to the return line
                    return max(best, last)
                finally:
                    rec('back', best=max(best, last))
                    calls.pop()                                                      # display only

            return longest(0, len(s))

    rec('start')
    answer = Solution().longestSubstring(s, k)
    assert answer == by_trying(s, k)
    rec('done', answer=answer)
    return events


NUMBER = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']


def words(e, s, k, notes, seen):
    kind = e['kind']
    if kind == 'start':
        return (f"Which is the longest piece where every letter in it comes at least {k} times?",
                "We don't look for good pieces. We look for letters that can't be in one.", KEY)
    if kind == 'done':
        return (f"The longest good piece has {e['answer']} letters.",
                "Each level gets rid of at least one letter of the alphabet, so there are at most 26. That's O(26 × n) time.", END)
    me = e['calls'][-1]
    part = s[me['lo']:me['hi']]
    note = notes.get((part, kind)) if not (kind == 'wall' and len(me['walls']) > 1) else None
    hold = KEY if note else STEP
    if kind == 'short':
        if not part:
            return "There's nothing on this side of the wall. That gives 0.", '', QUICK * 2
        return f"\"{part}\" has fewer than {k} letters, so no letter can come {k} times. That gives 0.", note or '', hold
    if kind == 'count':
        rare = sorted(c for c, v in me['count'].items() if v < k)
        text = "Every letter comes often enough." if not rare else f"Too rare: {' and '.join(rare)}. Each letter needs {k}."
        start = "Count the whole string." if len(e['calls']) == 1 else f"Count again, only in \"{part}\"."
        return f"{start} {text}", note or '', KEY if note or 'count' not in seen else STEP
    if kind == 'wall':
        c = s[e['at']]
        n = me['count'][c]
        first = 'wall' not in seen
        return (f"The {c} at position {e['at']} comes only {['', 'once', 'twice'][n]} in this part. It's a wall, so we cut here and solve what's on its left.",
                note or ("A good piece with this letter in it would need more of them, and there aren't any." if first else ''), KEY if note or first else STEP)
    if kind == 'good':
        return f"No wall in \"{part}\". The whole part is good, and that's {len(part)} letters.", note or '', KEY
    if kind == 'last':
        return "That was the last wall in this part. Now we solve what's on its right.", note if e['since'] >= me['hi'] - 2 else '', KEY if note else STEP
    return f"\"{part}\" is done. The best piece in it has {e['best']} letters." if e['best'] else f"\"{part}\" is done. There's no good piece in it.", '', STEP


def build(case, subtitle, notes=None):
    s, k = case
    sc = Scene('#395 At Least K Repeating Characters: cut at the rare letters', subtitle, side_width=270)
    seen = set()
    for e in trace(s, k):
        cap, sub, hold = words(e, s, k, notes or {}, seen)
        seen.add(e['kind'])
        me = e['calls'][-1] if e['calls'] else dict(lo=0, hi=len(s), walls=[], count={})
        styles = {i: 'window' if me['lo'] <= i < me['hi'] else 'muted' for i in range(len(s))} if e['kind'] != 'start' else {}
        for c in e['calls']:
            for i in c['walls']:
                styles[i] = 'bad'
        if e['kind'] == 'done':
            styles = {i: 'muted' for i in range(len(s))}
        best = max(e['good'], key=lambda g: g[1] - g[0], default=(0, 0))
        for lo, hi in e['good']:
            if (lo, hi) == best or e['kind'] != 'done':
                for i in range(lo, hi):
                    styles[i] = 'good'
        rows = [ArrayView(list(s), styles, window=(me['lo'], me['hi'] - 1) if e['calls'] else None, cell=min(58, 540 // len(s) - 5))]
        if me['count']:
            rows.append(ChipsView([(f'{c}: {v}', 'bad' if v < k else 'plain') for c, v in sorted(me['count'].items())],
                                  f'Count in this part (each needs {k})'))
        stack = [f"{s[c['lo']:c['hi']] or '(empty)'}  best {c['best']}" for c in e['calls']]
        sc.frame(rows, cap, sub, hold, side=StackView(stack, 'Calls', note='each one solves a part', empty='(none)'),
                 counters={'k': k}, legend=[(style('window')[1], 'this part'), (REJECT, 'wall'), (style('good')[1], 'good piece')])
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    def last(case):
        return trace(*case)[-1]['answer']
    for case, want in SAMPLES:                              # the first attempts pass both samples
        assert last(case) == cut_once(*case) == only_longest(*case) == want
    assert last(HARD_ONCE) == 5 and cut_once(*HARD_ONCE) == 7
    assert last(HARD_LONGEST) == 6 and only_longest(*HARD_LONGEST) == 0
    return [
        (build(HARD_ONCE, 'Hard example: a letter that was frequent is rare after the cut. Answer 5.', NOTES_ONCE),
         "After the first cut, the left part has 7 letters, but one of them is rare in there now. Cut only once, and you pass "
         "both of LeetCode's examples, but here you'd say 7. The answer is 5."),
        (build(HARD_LONGEST, 'Hard example: the longer part falls to pieces. Answer 6.', NOTES_LONGEST),
         "The first cut gives a part with 6 letters and one with 7. Follow only the longer one, and you pass both of LeetCode's "
         "examples, but here you'd say 0. The shorter part is good as it is, and the answer is 6."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'k = 2: every letter in the piece has to come at least twice in it.')
    finish(sc, 395, "Watch the c: it comes only once, so no good piece can contain it, and the string is cut there.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
