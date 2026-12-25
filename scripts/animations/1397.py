#!/usr/bin/env python3
"""#1397 Find All Good Strings: count endings, and remember three facts about the beginning.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. Letters in a row that lead to the same place share one step.
"""
import os
import sys
from functools import lru_cache
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (2, 'aa', 'da', 'b')                                      # LeetCode example 1
SAMPLES = [(MAIN, 51), ((8, 'leetcode', 'leetgoes', 'leet'), 0), ((2, 'gx', 'gz', 'x'), 2)]

# Hard examples (interactive page only), each breaking a first attempt.
# Notes are keyed by (kind, letters so far), for 'add' also the letter, or by 'start' / 'done', and hold the frame.
# 1) Going back to zero when a match breaks. That passes all three of LeetCode's examples.
HARD_ZERO = (4, 'aaaa', 'aaaz', 'aab')
NOTES_ZERO = {
    'start': "The range has 26 strings, from aaaa to aaaz. Which of them contain aab?",
    ('enter', 'aaa'): "The third a isn't a b, so the match is broken. But the last two letters are a a again. We don't start from zero!",
    ('evil', 'aaa'): "aaab contains aab, at the end. If you go back to zero when a match breaks, you miss it.",
    'done': "Go back to zero at each broken match, and you'd count aaab as good and return 26.",
}
# 2) Being on the edge again after the letter z. Only LeetCode's second example catches it, with a number that doesn't help to find it.
HARD_EDGE = (3, 'aaa', 'baa', 'c')
NOTES_EDGE = {
    'start': "Every string with an a at the front is below b a a. The two letters after it can be anything but c.",
    ('add', 'a', 'd'): "z is the last letter there is, but that doesn't put us back on the edge. We've been below the limit since the first letter.",
    'done': "Check only whether the letter equals its limit, and z would put you on the edge again. You'd return 602.",
}


def by_listing(n, s1, s2, evil):
    """The slow, certain answer: write down every string in the range."""
    good, s = 0, s1
    while True:
        good += evil not in s
        if s == s2:
            return good
        cut = s.rstrip('z')                                      # the next string in the dictionary
        s = cut[:-1] + chr(ord(cut[-1]) + 1) + 'a' * (n - len(cut))


def first_attempt(n, s1, s2, evil, edge=False):
    """The same count with one of two mistakes: a broken match goes back to zero, or a free string that picks z is on the edge again."""
    m, fail, j = len(evil), [0] * len(evil), 0
    for i in range(1, m):
        while j and evil[j] != evil[i]:
            j = fail[j - 1]
        j += evil[j] == evil[i]
        fail[i] = j

    def after(es, c):
        while es and evil[es] != c:
            es = fail[es - 1] if edge else 0
        return es + 1 if evil[es] == c else 0

    @lru_cache(None)
    def endings(s, pos, es, tight):
        if es == m or pos == n:
            return int(es < m)
        limit = s[pos] if tight else 'z'
        return sum(endings(s, pos + 1, after(es, chr(c)), (tight or edge) and chr(c) == limit) for c in range(97, ord(limit) + 1))

    es, good = 0, 1
    for c in s1:
        es = after(es, c)
        if es == m:
            good = 0
            break
    return endings(s2, 0, 0, True) - endings(s1, 0, 0, True) + good


def trace(n, s1, s2, evil):
    events, calls, memo, st = [], [], {}, dict(s=s2, up_to=[])

    def rec(kind, **kw):
        top = {k: [list(r) for r in v] if k == 'runs' else v for k, v in (calls[-1] if calls else {}).items()}
        events.append(dict(kind=kind, s=st['s'], up_to=list(st['up_to']), memo=list(memo.items()), **top, **kw))

    def same_again(c, gain, es, tight, fresh):
        """Letters in a row with the same result share a step: stretch the last one."""
        runs, last = calls[-1]['runs'], events[-1]
        if last['kind'] == 'add' and not fresh and not last['fresh'] and runs[-1][2:] == [gain, es, tight]:
            runs[-1][1] = c
            last.update(runs=[list(r) for r in runs], total=calls[-1]['total'])
            return True
        runs.append([c, c, gain, es, tight])

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findGoodStrings(self, n: int, s1: str, s2: str, evil: str) -> int:
            MOD = 10**9 + 7
            m = len(evil)

            fail = [0] * m
            j = 0
            for i in range(1, m):
                while j > 0 and evil[j] != evil[i]:
                    j = fail[j - 1]
                if evil[j] == evil[i]:
                    j += 1
                fail[i] = j
            rec('start', fail=list(fail))

            def kmp_next(es: int, c: str) -> int:
                while es > 0 and evil[es] != c:
                    es = fail[es - 1]
                return es + 1 if evil[es] == c else 0

            def count(s: str) -> int:
                st['s'] = s
                memo.clear()

                @lru_cache(maxsize=None)
                def dp(pos, es, tight):
                    if pos == n:
                        return 1
                    limit = s[pos] if tight else 'z'
                    up = calls[-1] if calls else dict(text='', now='', es=0)
                    calls.append(dict(pos=pos, es=es, tight=tight, runs=[], total=0, was=up['es'], text=up['text'] + up['now'], now=''))
                    rec('enter', limit=limit)
                    total = 0
                    for c in map(chr, range(ord('a'), ord(limit) + 1)):
                        nes = kmp_next(es, c)
                        calls[-1]['now'] = c
                        if nes == m:
                            calls[-1]['runs'].append([c, c, 0, m, False])
                            rec('evil')
                            continue
                        ntight = tight and (c == limit)
                        fresh, before = pos + 1 < n and (pos + 1, nes, ntight) not in memo, total
                        total += dp(pos + 1, nes, ntight)
                        calls[-1]['total'] = total
                        if not same_again(c, total - before, nes, ntight and pos + 1 < n, fresh):
                            rec('add', fresh=fresh)
                    memo[pos, es, tight] = total % MOD
                    if pos == 0:
                        st['up_to'].append(total % MOD)
                    try:                                         # so the step is tied to the return line
                        return total % MOD
                    finally:
                        rec('leave')
                        calls.pop()

                return dp(0, 0, True)

            def is_good(s: str) -> bool:
                es = 0
                for c in s:
                    es = kmp_next(es, c)
                    if es == m:
                        return False
                return True

            ans = (count(s2) - count(s1) + MOD) % MOD
            if is_good(s1):
                ans = (ans + 1) % MOD
                rec('back', ans=ans)
            else:
                rec('stay', ans=ans)
            try:                                                 # so the step is tied to the return line
                return ans
            finally:
                rec('done', ans=ans)

    assert Solution().findGoodStrings(n, s1, s2, evil) == by_listing(n, s1, s2, evil)
    for i in range(len(events) - 1, 0, -1):                      # with a single letter to try, one step is enough
        if events[i]['kind'] == 'leave' and events[i - 1]['kind'] == 'add' and events[i - 1]['fresh'] and len(events[i]['runs']) == 1:
            del events[i - 1]
    return events


def spaced(s):
    return ' '.join(s)


def words(e, case, note, seen):
    n, s1, s2, evil = case
    k = e['kind']
    if k == 'start':
        return (f"Count the strings from {spaced(s1)} to {spaced(s2)} that don't contain {spaced(evil)}.",
                note or "We count everything up to the end of the range, and then take away everything up to its start.", KEY)
    if k == 'back':
        a, b = e['up_to']
        return f"{a} minus {b} is {a - b}. But that took {spaced(s1)} away too, and it's a good string.", "It belongs to the range, so put it back: plus 1.", KEY
    if k == 'stay':
        a, b = e['up_to']
        return f"{a} minus {b} is {a - b}. And {spaced(s1)} isn't good, so there's nothing to put back.", note, STEP
    if k == 'done':
        return f"The answer is {e['ans']}.", note or "We never wrote down a list. We only counted endings, and each situation only once.", END
    s, pos, text, es = e['s'], e['pos'], e['text'], e['es']
    if k == 'enter':
        if pos == 0:
            other = 'Now the other end.' if e['up_to'] else 'First'
            head = f"{other} {'Count' if e['up_to'] else 'count'} the good strings up to {spaced(s)}."
            return head, note or f"The first letter can't go past {e['limit']}, or we'd leave the range.", KEY if note else 2.0
        head = (f"{spaced(text)}: still equal to the start of the limit. So the next letter can't go past {e['limit']}." if e['tight'] else
                f"{spaced(text)}: that's below the limit already. So now any letter may follow.")
        if es:
            sub = f"The end matches the first {'letter' if es == 1 else f'{es} letters'} of evil." if es > e['was'] else f"The longer match broke, but {'one letter' if es == 1 else f'{es} letters'} still match."
        else:
            sub = "And nothing of evil is matched."
        sub = sub.replace('one letter still match.', 'one letter still matches.')
        return head, note or sub, KEY if note or ('edge', e['tight']) not in seen and not seen.add(('edge', e['tight'])) else 1.7
    if k == 'evil':
        return f"With {e['now']}, the evil word would be complete. This string is out.", note, KEY if note else 1.6
    if k == 'leave':
        what = 'good string' if pos == 0 else 'good ending'
        what += '' if e['total'] == 1 else 's'
        if pos == 0:
            return f"Up to {spaced(s)}, there {'is' if e['total'] == 1 else 'are'} {e['total']} {what}.", '', 2.0
        if len(e['runs']) == 1 and pos < n - 1:
            return f"Back to {spaced(text)}: with {e['now']}, there {'is' if e['total'] == 1 else 'are'} {e['total']}. Write that down too.", '', 1.3
        return f"So from here, there {'is' if e['total'] == 1 else 'are'} {e['total']} {what}. Write that down.", '', 1.5
    a, b, gain, _, _ = e['runs'][-1]
    many = ord(b) - ord(a) + 1
    who = a if a == b else f'{a} to {b}'
    if pos == n - 1:
        return (f"{who} {'finishes the string' if many == 1 else 'all finish the string'}. That's {gain * many} good {'one' if many == 1 else 'ones'}.", note, KEY if note else 1.4)
    if e['fresh']:
        return f"Back to {spaced(text) or 'the first letter'}: with {who}, there {'is' if gain == 1 else 'are'} {gain}.", note, 1.4
    return (f"{who}: {'this leads' if many == 1 else 'these all lead'} to a situation we know. It's worth {gain}, without counting again.",
            note or "The beginning is different, but the three facts are the same.", KEY)


def build(case, subtitle, notes=None):
    n, s1, s2, evil = case
    m = len(evil)
    sc = Scene('#1397 Find All Good Strings: remember three facts', subtitle, side_width=290)
    legend = [(style('gold')[1], 'evil: matched so far'), (style('active')[1], 'next letter'), (REJECT, 'evil is complete')]
    seen = set()
    for e in trace(*case):
        k = e['kind']
        key = (k, e['text'], e['runs'][-1][0]) if k == 'add' else (k, e['text']) if k in ('enter', 'evil', 'leave') else k
        note = (notes or {}).get(key, '') if not (e['up_to'] and isinstance(key, tuple)) else ''
        cap, sub, hold = words(e, case, note, seen)
        cnt = {f'up to {s}': v for s, v in zip((s2, s1), e['up_to'])} if n < 5 else {name: v for name, v in zip(('up to s2', 'up to s1'), e['up_to'])}
        if k in ('start', 'back', 'stay', 'done'):
            good = k in ('back', 'done') and evil not in s1
            at = s1.find(evil)
            marks = {(0, c): 'good' if good else 'bad' if k != 'start' and at <= c < at + m else 'plain' for c in range(n)}
            top = DPTableView([list(s1), list(s2)], row_labels=['s1', 's2'], styles=marks, max_cell=50, font=22, gap=6)
            if k == 'start':
                low = DPTableView([list(evil), e['fail']], row_labels=['evil', 'fail'], styles={(0, c): 'gold' for c in range(m)}, max_cell=50, font=22, gap=6)
            else:
                a, b = e['up_to']
                low = ChipsView([(f'{a}', 'window'), (f'- {b}', 'window'), ('+ 1' if evil not in s1 else '+ 0', 'good' if evil not in s1 else 'muted'), (f"= {e['ans']}", 'good')], title='The answer', size=20)
            sc.frame([top, low], cap, sub, hold, legend=legend, counters=cnt or None)
            continue
        pos, es, text = e['pos'], e['es'], e['text']
        ours, end = list(text), pos
        if k in ('evil', 'add'):
            ours, end, es = ours + [e['now']], pos + 1, e['runs'][-1][3]
        elif k == 'enter':
            ours.append('?')
        row = [evil[c - (end - es)] if 0 <= c - (end - es) < m else None for c in range(n)]
        marks = {(1, c): 'window' for c in range(end)}
        marks.update({(0, c): 'muted' for c in range(n) if not e['tight'] or c > pos})
        if k != 'leave':
            marks[1, pos] = 'active' if k == 'enter' else 'bad' if k == 'evil' else 'good'
        marks.update({(2, c): 'bad' if k == 'evil' else 'gold' for c in range(end - es, end)})
        marks.update({(2, c): 'muted' for c in range(n) if row[c] is None})
        chips = [(f"{a if a == b else f'{a} to {b}'}: {'evil' if got == m else f'+{gain}' if a == b else f'+{gain} each'}", 'bad' if got == m else 'good') for a, b, gain, got, _ in e['runs']]
        sc.frame([DPTableView([list(e['s']), ours + [None] * (n - len(ours)), row], row_labels=['limit', 'ours', 'evil'], styles=marks, max_cell=50, font=22, gap=6),
                  ChipsView(chips, title=f"Letter {pos + 1}: {e['total']} so far", size=16)],
                 cap, sub, hold, side=MapView([(f"{p} | {q} | {'edge' if t else 'free'}", v, 'good' if k == 'leave' and i == len(e['memo']) - 1 else None) for i, ((p, q, t), v) in enumerate(e['memo'])],
                                              'Known endings', ('placed | evil', 'endings')),
                 legend=legend, counters=cnt or None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert all(first_attempt(*case) == want for case, want in SAMPLES)          # the first mistake passes LeetCode's examples
    assert [first_attempt(*case, edge=True) == want for case, want in SAMPLES] == [True, False, True]
    assert by_listing(*HARD_ZERO) == 25 and first_attempt(*HARD_ZERO) == 26
    assert by_listing(*HARD_EDGE) == 626 and first_attempt(*HARD_EDGE, edge=True) == 602
    return [
        (build(HARD_ZERO, 'Hard example: n = 4, s1 = "aaaa", s2 = "aaaz", evil = "aab". Answer: 25.', NOTES_ZERO),
         "When a letter doesn't fit the evil word, start again from zero. That passes all three of LeetCode's examples. Here, it misses that aaab contains aab, "
         "and returns 26 instead of 25. A broken match can leave a shorter one."),
        (build(HARD_EDGE, 'Hard example: n = 3, s1 = "aaa", s2 = "baa", evil = "c". Answer: 626.', NOTES_EDGE),
         "Write tight = (c == limit), without asking whether we were on the edge before. LeetCode's second example catches it, but with a huge number that doesn't tell you why. For a free string, the "
         "limit is z, so whoever picks z is back on the edge. The strings a z b to a z z get lost, and you'd return 602 instead of 626."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: n = 2, s1 = "aa", s2 = "da", evil = "b"')
    finish(sc, 1397, "Watch the letter c. It leads to the same situation as the letter a, so its 25 endings are looked up and not counted again.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
