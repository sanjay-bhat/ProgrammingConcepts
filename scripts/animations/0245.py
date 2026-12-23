#!/usr/bin/env python3
"""#245 Shortest Word Distance III: one pass, the latest position of each word, and a shift when both words are the same.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

WORDS = ['practice', 'makes', 'perfect', 'coding', 'makes']
MAIN = (WORDS, 'makes', 'makes')                      # LeetCode example 2: the same word twice
SAMPLES = [((WORDS, 'makes', 'coding'), 1), ((WORDS, 'makes', 'makes'), 3)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, position) or 'done', replace the second caption line and hold the frame.
# 1) Measuring every copy from the FIRST one: right with two copies, wrong with three.
HARD_FIRST = (['go', 'sun', 'sky', 'sun', 'go', 'go', 'sky', 'go'], 'go', 'go')
NOTES_FIRST = {
    ('shift', 4): "Position 0 has done its job. No later copy can be closer to it than this one is.",
    ('gap', 5): "Measured from the first copy instead, this would be 5, and we'd still be stuck on 4.",
    'done': "Measure every copy from the first one, and you'd answer 4.",
}
# 2) Measuring once, after the loop.
HARD_END = (['red', 'sun', 'blue', 'red', 'sun', 'sky', 'blue', 'sky'], 'red', 'blue')
NOTES_END = {
    ('gap', 3): "This is the closest pair, and we're not even halfway. That's why we measure every time.",
    ('gap', 6): "The two slots now hold 3 and 6. The good pair, 3 and 2, is gone, but we've kept its distance.",
    'done': "Measure once at the end, and all you'd have is 3 and 6. You'd answer 3.",
}


def every_pair(words, a, b):
    """The slow, certain answer."""
    return min(abs(i - j) for i, x in enumerate(words) for j, y in enumerate(words) if x == a and y == b and i != j)


def from_the_first(words, a, b):
    """First attempt 1: for the same word twice, keeps the first copy and measures the others from it."""
    if a != b:
        return every_pair(words, a, b)
    first, best = -1, float('inf')
    for i, w in enumerate(words):
        if w == a:
            if first < 0:
                first = i
            else:
                best = min(best, i - first)
    return best


def once_at_the_end(words, a, b):
    """First attempt 2: updates both positions correctly, but only measures after the loop."""
    i1 = i2 = -1
    for i, w in enumerate(words):
        if w == a:
            if a == b:
                i2 = i1
            i1 = i
        elif w == b:
            i2 = i
    return abs(i1 - i2)


def trace(wordsDict, word1, word2):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, at=i, idx1=idx1, idx2=idx2, best=min_dist, **kw))

    i = -1
    # ---- the notebook's solution, with rec() calls added ----
    idx1 = idx2 = -1
    min_dist = float('inf')
    same = word1 == word2
    rec('start')

    for i, word in enumerate(wordsDict):
        hit = False                                            # display only
        if word == word1:
            hit = True
            if same:
                idx2 = idx1
                rec('shift', slot=2)
            idx1 = i
            rec('save', slot=1)
        elif word == word2:
            hit = True
            idx2 = i
            rec('save', slot=2)
        if not hit:
            rec('skip')

        if idx1 >= 0 and idx2 >= 0:
            was = min_dist                                     # display only
            min_dist = min(min_dist, abs(idx1 - idx2))
            if hit:
                rec('gap', better=min_dist < was)

    rec('done')
    assert min_dist == every_pair(wordsDict, word1, word2)
    return events


def words(e, ws, a, b, notes, seen):
    k, i = e['kind'], e['at']
    own = notes is None
    note = (notes or {}).get('done' if k == 'done' else (k, i))
    hold = KEY if note else STEP
    if k == 'start':
        if a == b:
            return (f"Both words are {a}. We want the closest two different copies of it.",
                    "Two slots: one for the latest copy, one for the copy before that. Minus 1 means nothing's there yet.", STEP)
        return f"How close do {a} and {b} get? One slot for the latest position of each.", "Minus 1 means we haven't seen that word yet.", STEP
    if k == 'skip':
        return f"{ws[i]}, at position {i}. Not a word we're looking for.", '', 0.7
    if k == 'shift':
        if e['idx2'] < 0:
            return f"{a}, at position {i}. There's no earlier copy, so the slot stays empty.", note or '', hold
        first = 'shift' not in seen
        seen.add('shift')
        return (f"{a} again, at position {i}. First, move the old position, {e['idx2']}, into the other slot.",
                note or ("Skip this and the old position is lost: both slots would say the same, and the gap would be 0." if first else ''),
                KEY if note or first else STEP)
    if k == 'save':
        if a == b:
            return f"Now save position {i} as the latest copy.", note or '', KEY if note else 0.9
        return f"{ws[i]}, at position {i}. Save it.", note or '', KEY if note else 0.9
    if k == 'gap':
        p, q = e['idx1'], e['idx2']
        beat = "the best so far" if e['better'] else f"not better than {e['best']}"
        first = 'gap' not in seen
        seen.add('gap')
        why = "Older copies could only be further away, so this is the only gap worth checking." if first else ''
        return f"Positions {min(p, q)} and {max(p, q)} are {abs(p - q)} apart, {beat}.", note or why, KEY if note else STEP
    return f"That's the end of the list. The answer is {e['best']}.", note or "One pass, and three numbers to remember.", END


def build(ws, a, b, subtitle, notes=None):
    sc = Scene('#245 Shortest Word Distance III: remember the latest one', subtitle, side_width=250)
    same = a == b
    legend = [(ACTIVE, 'reading'), (style('window')[1], 'latest copy' if same else a), (style('gold')[1], 'the copy before it' if same else b)]
    seen = set()
    for e in trace(ws, a, b):
        k = e['kind']
        st = {i: 'muted' for i in range(len(ws)) if i <= e['at']}
        ptr = {}
        if e['idx1'] >= 0:
            st[e['idx1']] = 'window'
            ptr['idx1'] = e['idx1']
        if e['idx2'] >= 0:
            st[e['idx2']] = 'gold'
            ptr['idx2'] = e['idx2']
        if k in ('shift', 'skip') or k == 'save':
            st[e['at']] = 'active'
        window = (min(e['idx1'], e['idx2']), max(e['idx1'], e['idx2'])) if k == 'gap' else None
        cell = min(80, 560 // len(ws))
        slots = ArrayView([e['idx1'], e['idx2']], {0: 'active' if e.get('slot') == 1 else 'window' if e['idx1'] >= 0 else 'muted',
                                                   1: 'active' if e.get('slot') == 2 else 'gold' if e['idx2'] >= 0 else 'muted'},
                          title='idx1, idx2', indices=False, cell=52)
        cap, sub, hold = words(e, ws, a, b, notes, seen)
        best = e['best']
        rows = [('word1', a, 'window'), ('word2', b, 'gold'), ('the same?', 'yes' if same else 'no')]
        sc.frame([ArrayView(ws, st, pointers=ptr, window=window, cell=cell), slots], cap, sub, hold,
                 side=MapView(rows, 'Looking for', headers=('', '')),
                 counters={'best': '?' if best == float('inf') else best}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for args, want in SAMPLES:                                 # both shortcuts pass both samples
        assert every_pair(*args) == from_the_first(*args) == once_at_the_end(*args) == want
    assert every_pair(*HARD_FIRST) == 1 and from_the_first(*HARD_FIRST) == 4
    assert every_pair(*HARD_END) == 1 and once_at_the_end(*HARD_END) == 3
    return [
        (build(*HARD_FIRST, 'Hard example: the same word, four copies, and the closest two are in the middle. Answer 1.', NOTES_FIRST),
         "The same word, with four copies. Measuring every copy from the first one passes both samples, where there are only two. "
         "Here it answers 4. The closest pair is at 4 and 5, so the answer is 1."),
        (build(*HARD_END, 'Hard example: the closest pair is early in the list. Answer 1.', NOTES_END),
         "The closest pair comes early. Updating the two positions and measuring once at the end passes both samples, because there "
         "the last pair is the closest. Here it answers 3. The right answer is 1."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'LeetCode example 2: word1 and word2 are both makes.')
    finish(sc, 245, "Watch the second makes arrive: the old position moves into the spare slot before the new one is saved.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
