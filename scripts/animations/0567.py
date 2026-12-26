#!/usr/bin/env python3
"""#567 Permutation in String: a window as long as s1, and one number for what's still missing.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('ab', 'eidbaooo')                                        # LeetCode example 1
SAMPLES = [(MAIN, True), (('ab', 'eidboaoo'), False)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, position of the new letter), or by the kind alone, and hold the frame.
# 1) Comparing which letters there are, and not how many.
HARD_KINDS = ('aab', 'abbabbcba')
NOTES_KINDS = {
    'start': "We need the a twice. That's what a set of letters can't tell you.",
    ('in', 2): "The window is abb. It has only the letters a and b, but one b too many, and one a is still missing.",
    ('out', 4): "Another b takes the place of a b. So nothing changes, and one a is still missing.",
    'done': "Compare only the kinds of letters, and you'd say yes to the very first window, abb.",
}
# 2) Throwing the whole window away when a letter is one too many.
HARD_RESTART = ('aabc', 'abdcacab')
NOTES_RESTART = {
    'start': "Four letters are missing: two a, one b and one c.",
    ('in', 2): "Nobody needs a d. The list says that it's one too many, and it will be until the d leaves.",
    ('in', 5): "This is the second c, so it's one too many. It's tempting to throw everything away and begin again here.",
    ('out', 6): "Now the d is gone. The a between the two c was never thrown away, and it's part of the answer.",
    ('out', 7): "The older c has left, and the newer one takes its place. So c isn't one too many any more.",
    'found': "Begin again at the second c, and you'd only have c, a, b at the end. You'd return false.",
}


def by_sorting(s1, s2):
    """The slow, certain answer: sort every piece."""
    return any(sorted(s2[i:i + len(s1)]) == sorted(s1) for i in range(len(s2) - len(s1) + 1))


def same_kinds(s1, s2):
    """First attempt 1: compare the sets of letters."""
    return any(set(s2[i:i + len(s1)]) == set(s1) for i in range(len(s2) - len(s1) + 1))


def begin_again(s1, s2):
    """First attempt 2: if a letter doesn't fit, start with an empty window at that letter."""
    left = list(s1)
    for letter in s2:
        if letter not in left:
            left = list(s1)
        if letter in left:
            left.remove(letter)
        if not left:
            return True
    return False


def trace(s1, s2):
    events = []
    st = dict(need={}, missing=0, right=None, left=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, need=dict(st['need']), missing=st['missing'], right=st['right'], left=st['left'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def checkInclusion(self, s1: str, s2: str) -> bool:
            need = Counter(s1)
            st['need'] = need                                    # display only
            missing = len(s1)
            st['missing'] = missing                              # display only
            rec('start')

            for right, letter in enumerate(s2):
                helps = need[letter] > 0                         # display only
                if need[letter] > 0:
                    missing -= 1
                need[letter] -= 1
                st.update(missing=missing, right=right)          # display only
                rec('in', helps=helps)

                if right >= len(s1):
                    gone = s2[right - len(s1)]
                    need[gone] += 1
                    st['left'] += 1                              # display only
                    if need[gone] <= 0:                          # display only
                        rec('out', gone=gone, missed=False)
                    if need[gone] > 0:
                        missing += 1
                        st['missing'] = missing                  # display only
                        rec('out', gone=gone, missed=True)

                if missing == 0:
                    try:                                         # so the last step is tied to the return line
                        return True
                    finally:
                        rec('found')
            try:                                                 # so the last step is tied to the return line
                return False
            finally:
                rec('done')

    assert Solution().checkInclusion(s1, s2) == by_sorting(s1, s2)
    return events


def letters(n):
    return f"{n} letter{'s are' if n != 1 else ' is'} missing"


def words(e, s1, s2, note, seen):
    kind, right = e['kind'], e['right']
    if kind == 'start':
        return (f"We need the letters of {s1}, in any order. So {letters(e['missing'])}.",
                note or f"A window of {len(s1)} letters will move over the string.", KEY)
    if kind == 'found':
        piece = s2[right - len(s1) + 1:right + 1]
        return (f"Nothing is missing any more. {piece} has exactly the letters of {s1}, so the answer is true.",
                note or f"The window is only {len(s1)} letters long. If nothing is missing, there can't be a letter too many.", END)
    if kind == 'done':
        return (f"That was the last window of {len(s1)} letters, and something was missing in each of them. The answer is false.", note, END)
    if kind == 'in':
        ch = s2[right]
        if e['helps']:
            return (f"{ch} comes in. We still need one, so cross it off. Now {letters(e['missing'])}.", note, KEY if note or 'helps' not in seen else STEP)
        spare = -e['need'][ch]
        why = f"We don't need any {ch}" if ch not in s1 else f"We have enough of them already"
        return (f"{ch} comes in. {why}, so that's {spare} too many. Still, {letters(e['missing'])}.", note, KEY if note else STEP)
    gone = e['gone']
    if e['missed']:
        return f"The window is one too long, so the first letter leaves. We needed that {gone}, so {letters(e['missing'])} now.", note, KEY if note else STEP
    return (f"The window is one too long, so the first letter leaves. That {gone} was one too many, so nobody misses it.",
            note, KEY if note or 'spare' not in seen else STEP)


def build(case, subtitle, notes=None):
    s1, s2 = case
    sc = Scene('#567 Permutation in String: what is still missing?', subtitle, height=480)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'new letter'), (style('window')[1], 'window'), (style('good')[1], 'complete'), (style('bad')[1], 'too many')]
    for e in trace(s1, s2):
        kind, left, right = e['kind'], e['left'], e['right']
        note = notes.get(kind) or notes.get((kind, right), '')
        cells = {i: 'muted' for i in range(left)}
        span = None
        if right is not None and kind != 'done':
            span = (left, right)
            cells.update({i: 'good' if kind == 'found' else 'window' for i in range(left, right + 1)})
            if kind != 'found':
                cells[right] = 'active'
        if kind == 'done':
            cells = {i: 'muted' for i in range(len(s2))}
        chips = []
        for ch in sorted(e['need']):
            n = e['need'][ch]
            if ch in s1 or n:
                chips.append((f'{ch}: need {n}' if n > 0 else f'{ch}: complete' if n == 0 else f'{ch}: {-n} too many',
                              'plain' if n > 0 else 'good' if n == 0 else 'bad'))
        cap, sub, hold = words(e, s1, s2, note, seen)
        seen.add(kind)
        if kind == 'in' and e['helps']:
            seen.add('helps')
        if kind == 'out' and not e['missed']:
            seen.add('spare')
        sc.frame([ArrayView(list(s2), cells, window=span, title='s2'), ChipsView(chips, title=f'The list for {s1}')],
                 cap, sub, hold, legend=legend, counters={'missing': e['missing']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_sorting(*case) == same_kinds(*case) == begin_again(*case) == want
    assert not by_sorting(*HARD_KINDS) and same_kinds(*HARD_KINDS)
    assert by_sorting(*HARD_RESTART) and not begin_again(*HARD_RESTART)
    return [
        (build(HARD_KINDS, 'Hard example: s1 = "aab", s2 = "abbabbcba". The a is needed twice. Answer: false.', NOTES_KINDS),
         "Check which letters are in the window, for example with a set. That passes both of LeetCode's examples, because no letter comes twice in ab. "
         "Here, the first window has the right kinds of letters, but the wrong numbers. You'd return true. The right answer is false."),
        (build(HARD_RESTART, 'Hard example: s1 = "aabc", s2 = "abdcacab". One c too many. Answer: true.', NOTES_RESTART),
         "Throw the whole window away when a letter doesn't fit, and begin again there. That also passes both of LeetCode's examples. Here, you'd lose an a "
         "that you still need, and return false. Only the oldest letter has to go. The right answer is true."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: s1 = "ab", s2 = "eidbaooo"')
    finish(sc, 567, "Watch the number of missing letters. It only changes for a letter that's really needed, and when it's 0, the window is the answer.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
