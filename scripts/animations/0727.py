#!/usr/bin/env python3
"""#727 Minimum Window Subsequence: walk forward to find where a window ends, then back to find its start.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

WORDS = ('abcdebdde', 'bde')                                  # LeetCode example 1
SAMPLES = [(WORDS, 'bcde'), (('jmeqksfrsdcmsiwvaovztaqenprpvnbstl', 'u'), '')]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, position) or by kind, replace the second caption line and hold the frame.
# 1) Leaving out the walk back.
HARD_BACK = ('abdabc', 'abc')
NOTES_BACK = {
    ('end', 5): "Stop here, and you'd cut from the first a to the c, which is the whole string. But there's an a and a b much closer to the c.",
    ('window', 3): "The way back has cut the window from six letters to three.",
    'done': "Without the walk back, the answer would have been the whole string, all six letters.",
}
# 2) Going on behind the window instead of inside it.
HARD_OVERLAP = ('abxxaba', 'aba')
NOTES_OVERLAP = {
    ('again', 1): "The a at position 4 was the last letter of the first window. Can it be the first letter of another one?",
    ('window', 4): "This window starts with the letter that the first one ended with.",
    'done': "Go on behind the first window, at position 5, and you'd never see it. You'd answer with a b x x a.",
}


def from_every_start(s1, s2):
    """The definition: the shortest window for each start, and the leftmost of the shortest."""
    best = ""
    for i in range(len(s1)):
        j = 0
        for k in range(i, len(s1)):
            j += s1[k] == s2[j]
            if j == len(s2):
                if not best or k + 1 - i < len(best):
                    best = s1[i:k + 1]
                break
    return best


def first_attempt(s1, s2, walk_back):
    """Jumps behind each window. With walk_back=False it also cuts at the first letter it found."""
    best, i = "", 0
    while True:
        found = []
        for k in range(i, len(s1)):
            if len(found) < len(s2) and s1[k] == s2[len(found)]:
                found.append(k)
        if len(found) < len(s2):
            return best
        k = found[-1]
        for c in reversed(s2[:-1]) if walk_back else ():
            k = s1.rindex(c, 0, k)
        start = k if walk_back else found[0]
        if not best or found[-1] + 1 - start < len(best):
            best = s1[start:found[-1] + 1]
        i = found[-1] + 1


def trace(s1, s2):
    events, hits, windows = [], [], []

    def rec(kind, i, k, j, best, end=None):
        events.append(dict(kind=kind, i=i, k=k, j=j, best=best, end=end, hits=list(hits), windows=list(windows)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minWindow(self, s1: str, s2: str) -> str:
            m, n = len(s1), len(s2)
            best = ""
            rec('start', 0, None, 0, best)
            i = 0
            while i < m:
                j = 0
                k = i
                while k < m and j < n:
                    if s1[k] == s2[j]:
                        j += 1
                        hits.append(k)                          # display only
                        rec('end' if j == n else 'hit', i, k, j, best)
                    else:                                       # display only
                        rec('skip', i, k, j, best)
                    k += 1
                if j < n:
                    rec('stuck', i, None, j, best)
                    break
                end = k
                j = n - 1
                k -= 1
                hits.clear()                                    # display only
                while j >= 0:
                    if s1[k] == s2[j]:
                        j -= 1
                        hits.append(k)                          # display only
                        rec('back hit', i, k, j, best, end)
                    else:                                       # display only
                        rec('back skip', i, k, j, best, end)
                    k -= 1
                k += 1
                old = best                                      # display only
                if not best or end - k < len(best):
                    best = s1[k:end]
                    windows.append((s1[k:end], 'good'))         # display only
                    rec('window', i, k, j, best, end)
                if best is old:                                 # display only
                    windows.append((s1[k:end], 'muted'))
                    rec('longer', i, k, j, best, end)
                i = k + 1
                hits.clear()                                    # display only
                rec('again', i, k, 0, best, end)
            try:                                                # so the step is tied to the return line
                return best
            finally:
                rec('done', i, None, 0, best)

    assert Solution().minWindow(s1, s2) == from_every_start(s1, s2)
    return events


def say(word):
    """Spell a short piece, so that it's read out letter by letter."""
    return ' '.join(word)


def words(e, s1, s2, notes):
    kind, i, k, j, best, end = (e[x] for x in ('kind', 'i', 'k', 'j', 'best', 'end'))
    note = (notes or {}).get('done' if kind == 'done' else (kind, i if kind == 'again' else k))
    hold = KEY if note else None
    if kind == 'start':
        return f"Find the shortest piece with {say(s2)} in it, in this order.", "Other letters may stand in between.", STEP
    if kind == 'skip':
        return f"Forward: position {k} is {s1[k]}, but we need {s2[j]}. Skip it.", "", 0.6
    if kind == 'hit':
        return f"Forward: position {k} is {s1[k]}, just what we need.", f"The next one is {s2[j]}.", 0.9
    if kind == 'end':
        return (f"Forward: position {k} is {s1[k]}, the last letter. So a window can end here.",
                note or "Now turn around: what's the best start for this end?", KEY if notes is None and not e['windows'] else hold or STEP)
    if kind == 'back skip':
        return f"Back: position {k} is {s1[k]}, but we need {s2[j]}. Skip it.", "", 0.6
    if kind == 'back hit':
        first = f"Back: position {k} is the {s1[k]} where the window ends." if k == end - 1 else f"Back: position {k} is {s1[k]}, the closest one."
        return first, f"Now look for {s2[j]}." if j >= 0 else "That was the first letter, so the window starts here.", 0.9
    if kind == 'window':
        return f"The window is {say(best)}, {end - k} letters. That's the best one so far.", note or "It's the shortest one that ends here.", hold or STEP
    if kind == 'longer':
        w = s1[k:end]
        return (f"The window is {say(w)}, {end - k} letters. " + ("That's just as long as the best one." if len(w) == len(best) else "That's longer than the best one."),
                "If two are equally short, the one on the left wins." if len(w) == len(best) else "So we keep the one we have.", KEY if notes is None else STEP)
    if kind == 'again':
        return f"Go on at position {i}, one after the start of this window.", note or "Not after its end, because the next window may overlap with it.", hold or STEP
    if kind == 'stuck':
        return f"There's no {s2[j]} any more, so {say(s2)} can't be finished.", "It can't be finished from any later start either, so we stop.", STEP
    return f"The answer is {say(best)}.", note or f"It has {len(best)} letters, and no window is shorter.", END


def build(strings, subtitle, notes=None):
    s1, s2 = strings
    n = len(s2)
    sc = Scene('#727 Minimum Window Subsequence', subtitle, side_width=200)
    legend = [(ACTIVE, 'looking here'), (style('good')[1], 'found in order'), (style('window')[1], 'the window')]
    for e in trace(s1, s2):
        kind, i, k, j, best, end, hits = (e[x] for x in ('kind', 'i', 'k', 'j', 'best', 'end', 'hits'))
        back = kind.startswith('back')
        st = {x: 'muted' if x < i else 'plain' for x in range(len(s1))}
        if back:
            st = {x: 'muted' if x < i or x >= end else 'plain' for x in range(len(s1))}
        st.update({x: 'good' for x in hits})
        if kind in ('skip', 'back skip'):
            st[k] = 'active'
        elif kind in ('window', 'longer'):
            st = {x: ('good' if x in hits else 'window') if k <= x < end else 'muted' for x in range(len(s1))}
        elif kind == 'done':
            at = s1.index(best)
            st = {x: 'good' if at <= x < at + len(best) else 'muted' for x in range(len(s1))}
        need = {}
        if kind in ('skip', 'hit', 'end', 'stuck'):
            need = {x: 'good' if x < j else 'plain' for x in range(n)}
            if j < n:
                need[j] = 'bad' if kind == 'stuck' else 'active'
        elif back:
            need = {x: 'good' if x > j else 'active' if x == j else 'plain' for x in range(n)}
        elif kind in ('window', 'longer'):
            need = {x: 'good' for x in range(n)}
        ptr = {'k': k} if kind in ('skip', 'hit', 'end', 'back skip', 'back hit') else {'i': i} if kind == 'again' and i < len(s1) else {}
        cap, sub, hold = words(e, s1, s2, notes)
        views = [ArrayView(list(s1), styles=st, pointers=ptr, cell=46)]
        if kind != 'done':
            views.append(ArrayView(list(s2), styles=need, title='Letters we need, in order', cell=46, indices=False))
        sc.frame(views, cap, sub, hold, side=MapView([(w, len(w), style_) for w, style_ in e['windows']], 'Windows found',
                                                          headers=('window', 'length'), empty='(none yet)'),
                 counters={'best': len(best)} if best else {}, legend=legend)
    return sc


def hard():
    """Harder strings for the interactive page (scripts/motion_build.py)."""
    for args, want in SAMPLES:                                 # both first attempts pass both samples
        assert from_every_start(*args) == first_attempt(*args, walk_back=False) == first_attempt(*args, walk_back=True) == want
    assert from_every_start(*HARD_BACK) == 'abc' and first_attempt(*HARD_BACK, walk_back=False) == 'abdabc'
    assert from_every_start(*HARD_OVERLAP) == 'aba' and first_attempt(*HARD_OVERLAP, walk_back=True) == 'abxxa'
    return [
        (build(HARD_BACK, 's1 = "abdabc", s2 = "abc". Hard example: the first letters found aren\'t the best ones.', NOTES_BACK),
         "Forward takes the first a and the first b, and then has to walk to the very end for the c. Without the walk back, you'd answer "
         "with all six letters. The right answer has three. Both of LeetCode's examples pass without it."),
        (build(HARD_OVERLAP, 's1 = "abxxaba", s2 = "aba". Hard example: the best window shares a letter with the first one.', NOTES_OVERLAP),
         "The first window has five letters, and the best one begins with its last letter. If you go on behind the first window, you miss "
         "it. Both of LeetCode's examples pass anyway."),
    ]


def main():
    args = cli()
    sc = build(WORDS, 's1 = "abcdebdde", s2 = "bde". Find the shortest piece of s1 with b, d, e in this order.')
    finish(sc, 727, "Watch where the walk turns around: forward finds the end of a window, and the way back finds its best start.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
