#!/usr/bin/env python3
"""#159 At Most Two Distinct: drop letters from the left until one kind has completely gone.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

S = 'eceba'                                           # LeetCode example 1: answer 3
SAMPLES = [(S, 3), ('ccaabbb', 5)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, left, right) as they stand after the step, replace the second
# caption line and hold the frame.
# 1) Throwing out the letter the window starts with drops every a. Answer 4, should be 5.
HARD_FRONT = 'abacaccb'
NOTES_FRONT = {
    ('third', 0, 3): "The window starts with a, so it's tempting to throw out a. Watch which letter really goes.",
    ('drop', 2, 3): "It was b that ran out first, not a. So the window keeps an a, and that's worth one more letter.",
    'done': "Throw out every a when the first c arrives, and the best you'd find is cacc, only 4 long.",
}
# 2) Remembering where each letter was last seen, and never taking the old one out. Answer 8, should be 4.
HARD_STALE = 'aabbcbddcd'
NOTES_STALE = {
    ('drop', 2, 4): "Now a is gone, so it has to leave the map as well. An entry left behind would be picked as the oldest letter again and again.",
    ('third', 2, 6): "This is where an old entry does damage. With a still in the map, the window would jump to just after a, where it already is.",
    'done': "No run with two letters is longer than 4. With old entries left in the map, the answer would have been 8.",
}


def drop_front_letter(s):
    """First attempt 1: when a third letter arrives, throw out the letter the window starts with."""
    left = best = 0
    for right in range(len(s)):
        if len(set(s[left:right + 1])) > 2:
            left = s.rindex(s[left], left, right) + 1
        best = max(best, right - left + 1)
    return best


def never_forget(s):
    """First attempt 2: jump past the letter seen longest ago, but leave it in the map."""
    last, left, best = {}, 0, 0
    for right, ch in enumerate(s):
        last[ch] = right
        if len(last) > 2:
            left = max(left, min(last.values()) + 1)
        best = max(best, right - left + 1)
    return best


def brute(s):
    n = len(s)
    return max(j - i for i in range(n) for j in range(i + 1, n + 1) if len(set(s[i:j])) <= 2)


def trace(s):
    events = []
    st = {'best_at': None}

    def rec(kind, **kw):
        events.append(dict(kind=kind, left=left, right=right, count=dict(count), max_len=max_len, best_at=st['best_at'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    right = -1                                                 # display only: nothing added yet
    count = defaultdict(int)
    left = 0
    max_len = 0
    rec('start')
    for right in range(len(s)):
        count[s[right]] += 1
        full = len(count) > 2                                  # display only
        if full:
            rec('third')
        while len(count) > 2:
            count[s[left]] -= 1
            stays = count[s[left]]                             # display only
            if count[s[left]] == 0:
                del count[s[left]]
            left += 1
            rec('drop', ch=s[left - 1], stays=stays)
        old = max_len                                          # display only
        max_len = max(max_len, right - left + 1)
        if max_len > old:
            st['best_at'] = (left, right)
        rec('fit' if full else 'grow', better=max_len > old)
    rec('done')
    assert max_len == brute(s)
    return events


def words(e, s, notes, seen):
    k, lo, hi = e['kind'], e['left'], e['right']
    note = (notes or {}).get('done' if k == 'done' else (k, lo, hi))
    first = k + ('+' if e.get('stays') else '') not in seen
    seen.add(k + ('+' if e.get('stays') else ''))
    size = hi - lo + 1
    if k == 'start':
        return ("Grow a window to the right, and count the letters inside it.",
                "It may hold two different letters, as many times as they like. A third one is too many.", STEP)
    if k == 'grow':
        return (f"Add {s[hi]}. The window {s[lo:hi + 1]} is fine, and it's {size} long" + (": the best so far." if e['better'] else "."),
                note or '', KEY if note else STEP)
    if k == 'third':
        return (f"Add {s[hi]}. That makes three different letters, so something has to go.",
                note or ("Drop letters from the left until one kind has completely gone. Which one will it be?" if first and not notes else ''),
                KEY if note or (first and not notes) else STEP)
    if k == 'drop':
        c, n = e['ch'], e['stays']
        if n:
            return (f"Drop {c} from the left. There's still {'another ' + c if n == 1 else f'{n} more of them'} inside, so nothing has gone yet.",
                    note or ("A set would only say that e is in here. The count is what tells us it isn't the last one." if first and not notes else ''),
                    KEY if note or (first and not notes) else STEP)
        return (f"Drop {c}. That was the only one left, so {c} leaves the map too." + (" Two kinds again." if len(e['count']) == 2 else ''),
                note or '', KEY if note else STEP)
    if k == 'fit':
        return (f"The window is {s[lo:hi + 1]}, {size} long. " + ("That's the best so far." if e['better'] else f"The best is still {e['max_len']}."),
                note or '', KEY if note else STEP)
    a, b = e['best_at']
    return (f"The string is finished. The longest run is {s[a:b + 1]}, so the answer is {e['max_len']}.",
            note or "Every letter was added once and dropped at most once: O(n) time, and never more than three letters in the map.", END)


def build(s, subtitle, notes=None):
    sc = Scene('#159 At Most Two Distinct: shrink until one kind is gone', subtitle, side_width=270)
    legend = [(style('window')[1], 'window'), (ACTIVE, 'just added'), (style('bad')[1], 'just dropped'), (style('good')[1], 'best run')]
    seen = set()
    for e in trace(s):
        k, lo, hi = e['kind'], e['left'], e['right']
        styles = {i: 'muted' for i in range(lo)}
        if k == 'done':
            a, b = e['best_at']
            styles = {i: 'good' if a <= i <= b else 'muted' for i in range(len(s))}
            view = ArrayView(list(s), styles, window=(a, b), title='s', cell=60 if len(s) < 7 else 44)
        else:
            styles.update({i: 'window' for i in range(lo, hi + 1)})
            if hi >= 0 and k != 'fit':
                styles[hi] = 'active'
            if k == 'drop':
                styles[lo - 1] = 'bad'
            view = ArrayView(list(s), styles, pointers={'left': lo, 'right': hi} if hi >= 0 else {'left': 0},
                             window=(lo, hi) if hi >= lo else None, title='s', cell=60 if len(s) < 7 else 44)
        best = '' if e['best_at'] is None else s[e['best_at'][0]:e['best_at'][1] + 1]
        win = s[lo:hi + 1]
        lines = [(f'window  {win or "(empty)"}', None if len(e['count']) < 3 else 'bad'), (f'best    {best or "(none yet)"}', 'good')]
        if k == 'done':
            lines = lines[1:]
        rows = [(c, n, 'bad' if len(e['count']) > 2 else 'window') for c, n in e['count'].items()]
        if k == 'drop' and not e['stays']:
            rows.append((e['ch'], 'gone', 'muted'))
        cap, sub, hold = words(e, s, notes, seen)
        sc.frame([view, TextView(lines, size=20)], cap, sub, hold,
                 side=MapView(rows, 'In the window', headers=('letter', 'how many'), empty='(nothing yet)'),
                 counters={'best': e['max_len']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                    # both shortcuts pass both samples
        assert trace(s)[-1]['max_len'] == drop_front_letter(s) == never_forget(s) == want
    assert trace(HARD_FRONT)[-1]['max_len'] == 5 and drop_front_letter(HARD_FRONT) == 4
    assert trace(HARD_STALE)[-1]['max_len'] == 4 and never_forget(HARD_STALE) == 8
    return [
        (build(HARD_FRONT, f'Hard example: s = "{HARD_FRONT}". The window starts with a, but it is b that has to go. Answer 5.', NOTES_FRONT),
         "The window starts with a, but b is the one that runs out first. Throw out the letter the window starts with and both "
         "samples pass, but here you'd get 4. The answer is 5."),
        (build(HARD_STALE, f'Hard example: s = "{HARD_STALE}". Letters that have left must leave the map too. Answer 4.', NOTES_STALE),
         "Another common version remembers where each letter was last seen, and jumps past the oldest. Forget to take that letter "
         "out of the map and both samples pass, but here you'd get 8. The answer is 4."),
    ]


def main():
    args = cli()
    sc = build(S, f's = "{S}"')
    assert trace(S)[-1]['max_len'] == 3
    finish(sc, 159, "Watch what happens when b arrives: dropping one e isn't enough, because another e is still inside. It's c that runs out.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
