#!/usr/bin/env python3
"""#1419 Minimum Number of Frogs Croaking: how many frogs are in the middle of a croak?

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The solution only counts letters. The frogs in the side panel
are worked out for the picture: a free frog takes the next c, and the first one that waits for
a letter says it.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

CROAK = 'croak'
MAIN = 'crcoakroak'                                              # LeetCode example 2
SAMPLES = [('croakcroak', 1), (MAIN, 2), ('croakcrook', -1)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by the position in the text, or by 'start' / 'done' / 'bad', and hold the frame.
# 1) Comparing the five totals at the end only.
HARD_ORDER = 'crcroakoka'
NOTES_ORDER = {
    'start': "Two of each letter. Is that enough to be sure that it's two croaks?",
    6: "The first croak is complete, so that frog is free again. The other one waits for its o.",
    'bad': "Every letter comes twice, so the totals at the end would be fine. But no frog can say k before a.",
}
# 2) A new frog for every croak that starts while another one is going on.
HARD_REUSE = 'crcoakrcoakroak'
NOTES_REUSE = {
    'start': "Three croaks this time, and they overlap. Do we need three frogs?",
    5: "Frog 1 is done. From now on, it can start again.",
    7: "A croak starts while another one is going on. But that's no reason for a third frog: the first one is free.",
    'done': "Add a frog for each croak that starts during another one, and you'd return 3.",
}


def with_frogs(text):
    """The slow, certain answer: keep a list of frogs, and let a free one take each new croak."""
    frogs = []                                                   # how many letters each frog has said (5 = free)
    for ch in text:
        p = CROAK.index(ch)
        who = next((f for f, said in enumerate(frogs) if said % 5 == p), None)
        if who is None and p > 0:
            return -1, frogs
        if who is None:
            frogs.append(1)
        else:
            frogs[who] = p + 1
    return (len(frogs) if all(said == 5 for said in frogs) else -1), frogs


def totals_only(text):
    """First attempt 1: compare the five totals at the end, and never look at the order."""
    most = max(text[:x + 1].count('c') - text[:x + 1].count('k') for x in range(len(text)))
    return most if len({text.count(ch) for ch in CROAK}) == 1 else -1


def never_reused(text):
    """First attempt 2: one more frog whenever a croak starts during another one."""
    if with_frogs(text)[0] < 0:
        return -1
    return 1 + sum(ch == 'c' and text[:x].count('c') > text[:x].count('k') for x, ch in enumerate(text))


def trace(text):
    events, st = [], dict(at=-1)

    def rec(kind, counts, most):
        events.append(dict(kind=kind, at=st['at'], counts=counts, most=most, frogs=with_frogs(text[:st['at'] + 1])[1]))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minNumberOfFrogs(self, croakOfFrogs: str) -> int:
            c = r = o = a = k = max_frogs = 0
            rec('start', (c, r, o, a, k), max_frogs)
            for ch in croakOfFrogs:
                st['at'] += 1                                   # display only
                if   ch == 'c': c += 1
                elif ch == 'r': r += 1
                elif ch == 'o': o += 1
                elif ch == 'a': a += 1
                else:           k += 1
                if ch in 'roa' and not (c < r or r < o or o < a):   # display only: these don't change the maximum
                    rec('letter', (c, r, o, a, k), max_frogs)
                if c < r or r < o or o < a or a < k:
                    rec('bad', (c, r, o, a, k), max_frogs)
                    return -1
                before = max_frogs                              # display only
                max_frogs = max(max_frogs, c - k)
                if ch in 'ck':                                  # display only
                    rec('more' if max_frogs > before else 'busy', (c, r, o, a, k), max_frogs)
            try:                                                # so the step is tied to the return line
                return max_frogs if c == r == o == a == k else -1
            finally:
                rec('done', (c, r, o, a, k), max_frogs)

    assert Solution().minNumberOfFrogs(text) == with_frogs(text)[0]
    return events


def frogs_are(x):
    return f"{x} frog{' is' if x == 1 else 's are'}"


def words(e, text, note, seen):
    kind, (c, r, o, a, k) = e['kind'], e['counts']
    ch = text[e['at']] if e['at'] >= 0 else ''
    first = (kind, ch) not in seen
    seen.add((kind, ch))
    if kind == 'start':
        return ("Many frogs croak at once, and all the letters end up in one text. How many frogs does it take?",
                note or "Count the letters. A frog is busy from its c to its k.", KEY if note else 2.4)
    if kind == 'done':
        return (f"All five counts are {c}, so every croak was finished. The answer is {e['most']}.",
                note or "That's the largest number of frogs that were busy at the same time.", END)
    if kind == 'bad':
        x = next(x for x in range(4) if e['counts'][x] < e['counts'][x + 1])
        return (f"Now there are more {CROAK[x + 1]}'s than {CROAK[x]}'s. No frog could have said that, so return -1.",
                note or f"Each {CROAK[x + 1]} needs a frog that has said {CROAK[x]} before.", END)
    if kind == 'more':
        return (f"A c: somebody starts to croak. {c} minus {k}, so {frogs_are(c - k)} busy. That's a new maximum.",
                note or ("The first frog isn't finished, so this has to be another one." if c - k > 1 else ''), KEY if note or c - k > 1 else 1.8)
    if kind == 'busy':
        if ch == 'c':
            return f"A c: somebody starts to croak. {c} minus {k}, so {frogs_are(c - k)} busy. We've had that many before.", note, KEY if note else 1.8
        return (f"A k: one croak is complete. {c} minus {k}, so {frogs_are(c - k)} still busy." if c > k else "A k: this croak is complete, and nobody is busy.",
                note or ("The frog that's finished can start again later." if first else ''), KEY if note else 1.8)
    prev = CROAK[CROAK.index(ch) - 1]
    return (f"An {ch}: a frog that has said {prev} goes on.",
            note or (f"There are at least as many {prev}'s as {ch}'s, so such a frog exists." if first else ''), KEY if note else 1.3)


def build(text, subtitle, notes=None):
    sc = Scene('#1419 Minimum Number of Frogs Croaking', subtitle, side_width=230)
    legend = [(ACTIVE, 'this letter, and who says it'), (style('good')[1], 'free, or complete'), (style('bad')[1], 'out of order')]
    seen = set()
    for e in trace(text):
        kind, at = e['kind'], e['at']
        note = (notes or {}).get(kind if kind in ('start', 'done', 'bad') else at, '')
        cells = {x: 'muted' for x in range(at)}
        looks = {}
        if kind == 'done':
            cells, looks = {x: 'good' for x in range(len(text))}, {(0, x): 'good' for x in range(5)}
        elif at >= 0:
            p = CROAK.index(text[at])
            cells[at] = 'bad' if kind == 'bad' else 'active'
            looks = {(0, p): cells[at]}
            if kind == 'bad':
                looks[(0, p - 1)] = 'bad'
            if kind in ('more', 'busy'):
                looks = {(0, 0): 'active', (0, 4): 'active'}
        old = with_frogs(text[:at])[1] if at > 0 else []
        rows = [(f'frog {f + 1}', 'croak, free' if said == 5 else CROAK[:said] + '...',
                 'active' if kind not in ('bad', 'done') and old[f:f + 1] != [said] else 'good' if said == 5 else 'window') for f, said in enumerate(e['frogs'])]
        cap, sub, hold = words(e, text, note, seen)
        sc.frame([ArrayView(list(text), cells, title='', indices=False, cell=min(48, int((960 - 104 - 254) / len(text)) - 6)),
                  DPTableView([list(e['counts'])], row_labels=['count'], col_labels=list(CROAK), styles=looks, max_cell=58, gap=12, title='How often each letter has come so far')],
                 cap, sub, hold, side=MapView(rows, 'The frogs', headers=('', 'said so far'), empty='(nobody yet)'),
                 counters={'busy': '?' if kind == 'bad' else e['counts'][0] - e['counts'][4], 'most': e['most']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for text, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert with_frogs(text)[0] == totals_only(text) == never_reused(text) == want
    assert with_frogs(HARD_ORDER)[0] == -1 and totals_only(HARD_ORDER) == 2
    assert with_frogs(HARD_REUSE)[0] == 2 and never_reused(HARD_REUSE) == 3
    return [
        (build(HARD_ORDER, 'Hard example: croakOfFrogs = "crcroakoka". Answer: -1.', NOTES_ORDER),
         "Count the letters, and at the end check that all five totals are the same. That passes all three of LeetCode's examples. Here every letter comes "
         "twice, so you'd return 2. But the second croak ends in k and then a, and no frog says it that way. The order has to be checked at every letter."),
        (build(HARD_REUSE, 'Hard example: croakOfFrogs = "crcoakrcoakroak". Answer: 2.', NOTES_REUSE),
         "Whenever a croak starts while another one is going on, add a frog. That passes all three examples too. Here it happens twice, so you'd return 3. "
         "But by the second time, the first frog has finished and can go again. Two are enough."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: croakOfFrogs = "crcoakroak"')
    finish(sc, 1419, "Watch the second c: the first frog has only said c and r, so somebody else must have started.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
