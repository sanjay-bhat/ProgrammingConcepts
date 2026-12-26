#!/usr/bin/env python3
"""#424 Longest Repeating Character Replacement: only a new record makes the window longer.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('AABABBA', 1)                                            # LeetCode example 2
SAMPLES = [(('ABAB', 2), 4), (MAIN, 4)]
# Notes are keyed by (kind of step, position of the new letter), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    ('leave', 4): "This window has only two A, not three. The 3 is an old record. But we only look for something longer, and that takes a new record.",
}

# Hard examples (interactive page only). The first attempts pass both of LeetCode's examples.
# 1) Changing only letters to the right of the start. Starting an empty window fails here, too.
HARD_FRONT = ('AAABCDBBBB', 1)
NOTES_FRONT = {
    'start': "There are four B at the end, and nothing comes after them. Where should the one change go?",
    ('leave', 6): "There are only two B in this window, so it would need two changes. It isn't allowed. But it's no longer than AAAB, and that one was.",
    ('fits', 9): "The D in front of the four B gets changed. That's where the change has to go.",
    'done': "Start at a letter and only change what comes after it, and you'd find BBBB with nothing left to change. You'd return 4.",
}
# 2) Aiming for the letter that's most common in the whole string.
HARD_COMMON = ('ABADAEACCC', 1)
NOTES_COMMON = {
    'start': "The string has four A and three C. Is the A the better choice?",
    ('leave', 6): "The fourth A is in. But the A are so far apart that there are never more than two in the window.",
    ('fits', 9): "Three C in one window: that's more than the A ever had. The A in front of them gets changed.",
    'done': "Aim for A, because it's the most common letter, and the best piece is ABA. You'd return 3.",
}


def by_every_piece(s, k):
    """The slow, certain answer: check every piece."""
    return max(j - i for i in range(len(s)) for j in range(i + 1, len(s) + 1)
               if j - i - max(Counter(s[i:j]).values()) <= k)


def only_to_the_right(s, k):
    """First attempt 1: start at each letter, and change what comes after it until the changes are used up."""
    best = 0
    for i, letter in enumerate(s):
        j, left = i, k
        while j < len(s) and (s[j] == letter or left):
            left -= s[j] != letter
            j += 1
        best = max(best, j - i)
    return best


def most_common_letter(s, k):
    """First attempt 2: aim for the letter that's most common in the whole string."""
    letter, left, others, best = Counter(s).most_common(1)[0][0], 0, 0, 0
    for right, ch in enumerate(s):
        others += ch != letter
        while others > k:
            others -= s[left] != letter
            left += 1
        best = max(best, right - left + 1)
    return best


def trace(s, k):
    events = []
    st = dict(count={}, record=0, left=0, longest=0, right=None, best=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, count=dict(st['count']), record=st['record'], left=st['left'], longest=st['longest'],
                           right=st['right'], best=st['best'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def characterReplacement(self, s: str, k: int) -> int:
            count = {}
            record = 0
            left = longest = 0
            st['count'] = count                                  # display only
            rec('start')

            for right, letter in enumerate(s):
                old = record                                     # display only
                count[letter] = count.get(letter, 0) + 1
                record = max(record, count[letter])
                st.update(record=record, right=right)            # display only
                slid = False                                     # display only
                if right - left + 1 - record > k:
                    slid = True                                  # display only
                    rec('over', new=record > old)
                    count[s[left]] -= 1
                    left += 1
                    st['left'] = left                            # display only
                    rec('leave', out=s[left - 1])
                if right - left + 1 > longest:                   # display only
                    st['best'] = (left, right)                   # display only
                longest = max(longest, right - left + 1)
                st['longest'] = longest                          # display only
                if not slid:                                     # display only
                    rec('fits', new=record > old)
            try:                                                 # so the last step is tied to the return line
                return longest
            finally:
                rec('done')

    assert Solution().characterReplacement(s, k) == by_every_piece(s, k)
    return events


def changes(n):
    return 'no change' if n == 0 else f"{n} change{'s' if n > 1 else ''}"


def words(e, s, k, note, seen):
    kind, right = e['kind'], e['right']
    if kind == 'start':
        return (f"We may change {k} letter{'s' if k != 1 else ''}. The window is still empty.",
                note or "A window needs its length minus its largest count: those are the letters that don't fit.", KEY)
    if kind == 'done':
        return (f"That's the whole string. The longest window was {e['longest']} letters.",
                note or "Once letters begin to drop out, only a new record can make the window longer.", END)
    ch, size = s[right] if right is not None else '', right - e['left'] + 1
    if kind == 'fits':
        need = size - e['record']
        how = f"{ch} comes in. That's a new record of {e['record']}." if e['new'] else f"{ch} comes in. The record is still {e['record']}."
        return (f"{how} The window has {size} letter{'s' if size > 1 else ''}, so it needs {changes(need)}. That's allowed.",
                note or ("We keep the letter that's there most often, and change the rest." if need and 'need' not in seen else ''),
                KEY if note or (need and 'need' not in seen) else STEP)
    if kind == 'over':
        return (f"{ch} comes in. {size} letters minus the record of {e['record']} is {size - e['record']}, and we may only change {k}. That's too many.",
                note, KEY if note or 'over' not in seen else STEP)
    true = max(e['count'].values())
    sub = f"The largest count in here is only {true}, but the record stays." if true < e['record'] and 'old' not in seen else ''
    return (f"So the first letter, {e['out']}, drops out. The window moves on, and stays {size} letter{'s' if size > 1 else ''} long.",
            note or sub, KEY if note or sub else STEP)


def build(case, subtitle, notes=None):
    s, k = case
    sc = Scene('#424 Longest Repeating Character Replacement: break the record', subtitle, height=470)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'new letter'), (style('window')[1], 'window'), (style('good')[1], 'new record, or the answer')]
    for e in trace(s, k):
        kind, left, right = e['kind'], e['left'], e['right']
        note = notes.get(kind) or notes.get((kind, right), '')
        cells = {i: 'muted' for i in range(left)}
        span, marks = None, {}
        if right is not None and kind != 'done':
            cells.update({i: 'window' for i in range(left, right + 1)})
            cells[right] = 'active'
            span, marks = (left, right), {'left': left, 'right': right}
            if kind == 'over':
                cells[left] = 'bad'
        if kind == 'done':
            cells = {i: 'good' if e['best'][0] <= i <= e['best'][1] else 'muted' for i in range(len(s))}
            span = e['best']
        chips = []
        for ch in sorted(e['count']):
            new = kind in ('fits', 'over') and e['new'] and ch == s[right]
            chips.append((f"{ch}: {e['count'][ch]}", 'good' if new else 'plain' if e['count'][ch] else 'muted'))
        cap, sub, hold = words(e, s, k, note, seen)
        seen.add(kind)
        if 'We keep the letter' in sub:
            seen.add('need')
        if kind == 'leave' and max(e['count'].values()) < e['record']:
            seen.add('old')
        views = [ArrayView(list(s), cells, pointers=marks, window=span)]
        if kind != 'done':
            views.append(ChipsView(chips, title='Letters in the window', empty='(none yet)'))
        sc.frame(views, cap, sub, hold, legend=legend, counters={'record': e['record'], 'longest': e['longest']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_every_piece(*case) == only_to_the_right(*case) == most_common_letter(*case) == want
    assert by_every_piece(*HARD_FRONT) == 5 and only_to_the_right(*HARD_FRONT) == 4
    assert by_every_piece(*HARD_COMMON) == 4 and most_common_letter(*HARD_COMMON) == 3
    return [
        (build(HARD_FRONT, 'Hard example: s = "AAABCDBBBB", k = 1. The change goes in front. Answer: 5.', NOTES_FRONT),
         "Start at each letter, and change what comes after it until the changes are used up. That passes both of LeetCode's examples. Here, the best run "
         "is at the very end, and its change has to go in front of it. You'd return 4. The right answer is 5."),
        (build(HARD_COMMON, 'Hard example: s = "ABADAEACCC", k = 1. Four A, three C. Answer: 4.', NOTES_COMMON),
         "Find the letter that's most common in the string, and only try that one. That also passes both of LeetCode's examples. Here, the A occurs most often, "
         "but it's scattered. You'd return 3. The three C stand together, and the right answer is 4."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: s = "AABABBA", k = 1', NOTES_MAIN)
    finish(sc, 424, "Watch the record, the largest count so far. When it isn't broken any more, the window stops growing and only moves along.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
