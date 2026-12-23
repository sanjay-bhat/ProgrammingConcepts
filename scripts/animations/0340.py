#!/usr/bin/env python3
"""#340 Longest Substring with At Most K Distinct Characters: drop letters until one kind is gone.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLES = [(("eceba", 2), 3), (("aa", 1), 2)]         # LeetCode examples 1 and 2

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, right, left) or by kind, replace the second caption line and hold the frame.
# 1) Throwing out every copy of the letter the window starts with.
HARD_FIRST = ("dcbaacdddac", 3)
NOTES_FIRST = {
    ('still', 6, 1): "The window started with c, but another c is further along. Throwing them all out would lose the a's as well.",
    ('gone', 6, 2): "It's b that has gone, not c. The rest of the window, a, a and c, is kept.",
    'done': "Throw out every copy of the first letter and you'd get 5. This window kept its a's and its c, and reached 8.",
}
# 2) Starting a new window at the new character.
HARD_RESTART = ("aabbccccdddd", 3)
NOTES_RESTART = {
    ('over', 8, 0): "It's tempting to start again from this d. But the b's and c's are still useful.",
    ('gone', 8, 1): "Both a's have gone, and that's enough. Six letters stay in the window.",
    'done': "Start again at the d and your best would be 8, from before the d. Keeping the b's and c's gives 10.",
}


def every_run(s, k):
    """The definition: the longest of all the runs with at most k different characters."""
    return max([0] + [j - i for i in range(len(s)) for j in range(i + 1, len(s) + 1) if len(set(s[i:j])) <= k])


def drop_first_kind(s, k):
    """The first attempt that throws out every copy of the letter the window starts with."""
    window, best = '', 0
    for c in s:
        window += c
        while len(set(window)) > k:
            window = window[window.rindex(window[0]) + 1:]
        best = max(best, len(window))
    return best


def start_again(s, k):
    """The first attempt that starts a new window at the character that was one too many."""
    window, best = '', 0
    for c in s:
        window = window + c if len(set(window + c)) <= k else c
        best = max(best, len(window))
    return best


def trace(s, k):
    events = []
    now = {'best': (0, -1)}

    def rec(kind, right=None, left=0, count=(), max_len=0):
        events.append(dict(kind=kind, right=right, left=left, count=dict(count), max_len=max_len, **now))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def lengthOfLongestSubstringKDistinct(self, s: str, k: int) -> int:
            count = defaultdict(int)
            left = max_len = 0
            for right, c in enumerate(s):
                count[c] += 1
                if len(count) <= k:                             # display only
                    rec('add', right, left, count, max_len)
                else:                                           # display only
                    rec('over', right, left, count, max_len)
                while len(count) > k:
                    count[s[left]] -= 1
                    if count[s[left]]:                          # display only
                        rec('still', right, left, count, max_len)
                    if count[s[left]] == 0:
                        del count[s[left]]
                        rec('gone', right, left, count, max_len)
                    left += 1
                longer = right - left + 1 > max_len             # display only
                if longer:                                      # display only
                    now['best'] = (left, right)
                max_len = max(max_len, right - left + 1)
                rec('longer' if longer else 'same', right, left, count, max_len)
            try:                                                # so the step is tied to the return line
                return max_len
            finally:
                rec('done', None, left, count, max_len)

    assert Solution().lengthOfLongestSubstringKDistinct(s, k) == every_run(s, k)
    return events


def words(e, s, k, notes):
    kind, r, l = e['kind'], e['right'], e['left']
    note = (notes or {}).get(kind if kind == 'done' else (kind, r, l))
    kinds = len(e['count'])
    if kind == 'done':
        a, b = e['best']
        return (f"The longest run is {s[a:b + 1]}, with {e['max_len']} characters.",
                note or "The left edge never moved back, so each letter went in once and out at most once.", END)
    c = s[r]
    if kind == 'add':
        n = e['count'][c]
        return (f"Add {c}. " + ("It's new, and there's room for it." if n == 1 else f"There are {n} of them now."), "", 0.7)
    if kind == 'over':
        return (f"Add {c}. That makes {kinds} different letters, and only {k} are allowed.",
                note or "Something has to go, and we can only drop letters from the left.", KEY if note else STEP)
    if kind == 'still':
        n = e['count'][s[l]]
        return (f"Drop the {s[l]} on the left. There {'is' if n == 1 else 'are'} still {n} more {s[l]} inside, so nothing has gone yet.",
                note or f"There are still {kinds} different letters.", KEY if note or notes is None else STEP)
    if kind == 'gone':
        return (f"Drop the {s[l]} on the left. That was the last one, so {s[l]} has gone.",
                note or f"{kinds} different letters are left, and that's allowed.", KEY if note or notes is None and l == 1 else STEP)
    n = r - l + 1
    return (f"The window is {s[l:r + 1]}, {n} long." + (" That's the best so far." if kind == 'longer' else f" The best is still {e['max_len']}."), "", 0.8)


def build(s, k, subtitle, notes=None):
    sc = Scene('#340 At Most K Distinct: drop letters until one kind is gone', subtitle, side_width=260)
    legend = [(style('window')[1], 'the window'), (ACTIVE, 'just added'), (REJECT, 'being dropped'), (style('good')[1], 'the longest run')]
    for e in trace(s, k):
        kind, r, l = e['kind'], e['right'], e['left']
        n, st, win, ptr = len(s), {}, None, {}
        if kind == 'done':
            st = {i: 'good' if e['best'][0] <= i <= e['best'][1] else 'muted' for i in range(n)}
            win = e['best']
        else:
            st = {i: 'muted' for i in range(l)} | {i: 'window' for i in range(l, r + 1)}
            if kind in ('add', 'over'):
                st[r] = 'active'
            if kind in ('still', 'gone'):
                st[l] = 'bad'
            win, ptr = (l, r), {'left': l, 'right': r}
        rows = [(c, q, 'active' if r is not None and c == s[r] and kind in ('add', 'over') else
                 'bad' if kind == 'still' and c == s[l] else None) for c, q in e['count'].items()]
        a, b = e['best']
        main = [ArrayView(list(s), styles=st, pointers=ptr, window=win if win[0] <= win[1] else None, cell=min(62, 520 // n - 6)),
                TextView([f'different letters: {len(e["count"])}   allowed: {k}'], size=16),
                ChipsView([(s[a:b + 1], 'good')] if b >= a else [], 'longest run so far', empty='(none yet)')]
        cap, sub, hold = words(e, s, k, notes)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Inside the window', headers=('letter', 'how many')),
                 counters={'best': e['max_len']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for args, want in SAMPLES:                                 # both shortcuts pass both samples
        assert every_run(*args) == drop_first_kind(*args) == start_again(*args) == want
    assert every_run(*HARD_FIRST) == 8 and drop_first_kind(*HARD_FIRST) == 5
    assert every_run(*HARD_RESTART) == 10 and start_again(*HARD_RESTART) == 8
    return [
        (build(*HARD_FIRST, 's = "dcbaacdddac", k = 3. Hard example: the letter that goes isn\'t the one the window starts with.', NOTES_FIRST),
         "The window starts with c, but it's b that runs out first. Throwing out every copy of the first letter passes both samples, but "
         "here it gives 5. The answer is 8."),
        (build(*HARD_RESTART, 's = "aabbccccdddd", k = 3. Hard example: most of the old window is still useful.', NOTES_RESTART),
         "When d arrives, only the a's have to go. Starting again at the d passes both samples, but here it gives 8. The answer is 10."),
    ]


def main():
    args = cli()
    (s, k), _ = SAMPLES[0]
    sc = build(s, k, f's = "{s}", k = {k}. Find the longest run with at most {k} different letters.')
    finish(sc, 340, "Watch b arrive: dropping one e isn't enough, because another e is still inside. It's c that goes.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
