#!/usr/bin/env python3
"""#763 Partition Labels: every letter pulls the end of the part to its last position.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 'ababcbacadefegdehijhklij'                                # LeetCode example 1
SAMPLES = [(MAIN, [9, 7, 8]), ('eccbbbbdec', [10])]

# Hard example (interactive page only). The first attempt passes both of LeetCode's examples.
# Notes are keyed by (kind of step, position), or by the kind alone, and hold the frame.
HARD = 'abacbdcdeef'
NOTES = {
    'start': "The first letter is an a, and its last position is 2. So is the first part just \"aba\"?",
    ('far', 1): "There's a b in between. It must be complete as well, so the end moves for the first time.",
    ('far', 3): "This c wasn't between the two a's. It's in the piece that the b has added. It still counts.",
    ('far', 5): "And again. Every letter up to the end has to be checked, however the end got there.",
    ('cut', 7): "The a would have been complete at 2, but one letter after the other made the part longer.",
    'done': "Move the end only once, for the letters between the two a's, and you'd cut after position 4. That gives [5, 3, 2, 1], with a c on both sides of the cut.",
}


def by_every_cut(s):
    """The slow, certain answer: cut wherever no letter occurs on both sides."""
    parts, start = [], 0
    for i in range(1, len(s) + 1):
        if not set(s[:i]) & set(s[i:]):
            parts.append(i - start)
            start = i
    return parts


def moved_once(s):
    """First attempt: look only at the letters up to the first letter's last position, and move the end once."""
    parts, start = [], 0
    while start < len(s):
        first = s.rindex(s[start])
        end = max(s.rindex(ch) for ch in s[start:first + 1])
        parts.append(end - start + 1)
        start = end + 1
    return parts


def trace(s):
    events = []
    st = dict(start=0, end=0, result=[], cuts=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, start=st['start'], end=st['end'], result=list(st['result']), cuts=list(st['cuts']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def partitionLabels(self, s: str) -> list[int]:
            last = {}
            for i, ch in enumerate(s):
                last[ch] = i
            rec('start', i=None, last=dict(last))

            result = []
            start = end = 0
            for i, ch in enumerate(s):
                before = end                                     # display only
                end = max(end, last[ch])
                st['end'] = end                                  # display only
                rec('far' if end > before or i == start else 'in', i=i, last=last[ch])
                if i == end:
                    result.append(end - start + 1)
                    st.update(result=result)                     # display only
                    st['cuts'].append(i + 1)                     # display only
                    rec('cut', i=i)
                    start = i + 1
                    st['start'] = start                          # display only
            try:                                                 # so the last step is tied to the return line
                return result
            finally:
                rec('done', i=None)

    assert Solution().partitionLabels(s) == by_every_cut(s)
    return events


def words(e, s, note, seen):
    kind, i = e['kind'], e['i']
    if kind == 'start':
        return ("First pass: write down the last position of each letter.",
                note or "Each letter has to be complete in one part. So its last position tells us how far the part must reach.", KEY)
    ch = s[i] if i is not None else ''
    if kind == 'far' and i == e['start']:
        if e['last'] == i:
            return (f"Position {i}: a new part starts with {ch}. It doesn't occur again, so the part may end right here.", note, KEY if note else STEP)
        return (f"Position {i}: a new part starts with {ch}. Its last position is {e['last']}, so the part reaches at least to {e['end']}.",
                note, KEY if note or 'far' not in seen else STEP + .6)
    if kind == 'far':
        return (f"Position {i}: {ch}. Its last position is {e['last']}, so the end moves to {e['end']}.",
                note or ("It's in this part now, so it has to be complete, too." if 'moved' not in seen else ''), KEY if note or 'moved' not in seen else STEP + .3)
    if kind == 'in' and ch in s[e['start']:i]:
        return (f"Position {i}: {ch} again. We've looked at it before, and the part still reaches to {e['end']}.", note, KEY if note else 0.8)
    if kind == 'in':
        return (f"Position {i}: {ch}. Its last position is {e['last']}, and the part reaches to {e['end']} anyway.", note, KEY if note else 0.8)
    if kind == 'cut':
        k = e['result'][-1]
        return (f"We've reached the end, and nobody moved it any further. Cut here: {k} letter{'s' if k > 1 else ''}.",
                note or ("All letters of this part are complete, so none of them occurs again on the right." if 'cut' not in seen else ''), KEY)
    return (f"That's the whole string. The answer is {e['result']}.", note or "Each cut came at the first possible place, so there can't be more parts.", END)


def build(s, subtitle, notes=None):
    sc = Scene('#763 Partition Labels: how far must it reach?', subtitle)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this letter'), (style('window')[1], 'part so far'), (style('good')[1], 'finished parts')]
    for e in trace(s):
        kind, i, start, end = e['kind'], e['i'], e['start'], e['end']
        note = notes.get(kind) or notes.get((kind, i), '')
        styles = {j: ('good', 'gold', 'region4', 'region5')[sum(c <= j for c in e['cuts']) % 4] for j in range(e['cuts'][-1] if e['cuts'] else 0)}
        now = kind in ('far', 'in')
        if now:
            styles.update({j: 'window' for j in range(start, end + 1)})
            styles[i] = 'active'
        if kind in ('start', 'done'):
            shown = ''
        elif kind == 'cut':
            shown = s[start:end + 1]
        else:
            shown = s[start:i + 1]
        bars = [(s.index(ch), s.rindex(ch), ch, 'active' if now and ch == s[i] else 'window') for ch in dict.fromkeys(shown)]
        cap, sub, hold = words(e, s, note, seen)
        seen.add(kind)
        if kind == 'far' and i != start:
            seen.add('moved')
        views = [ArrayView(list(s), styles, pointers={'end': end} if now else None, cuts=[c for c in e['cuts'] if c < len(s)],
                           cell=33 if len(s) > 20 else None)]
        if kind != 'done':
            views.append(IntervalView(bars, lo=0, hi=len(s) - 1, title='Letters in this part, from their first to their last position'))
        views.append(ChipsView([(str(k), 'good') for k in e['result']], title='Lengths of the finished parts'))
        sc.frame(views, cap, sub, hold, legend=legend)
    return sc


def hard():
    """A harder input for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                      # the first attempt passes LeetCode's examples
        assert by_every_cut(s) == moved_once(s) == want
    assert by_every_cut(HARD) == [8, 2, 1] and moved_once(HARD) == [5, 3, 2, 1]
    return [
        (build(HARD, f'Hard example: s = "{HARD}". Answer: [8, 2, 1].', NOTES),
         "Find the first letter's last position, look at the letters up to there, and move the end once to the farthest one. That passes both of LeetCode's "
         "examples. Here, the added piece has letters that reach even further. You'd return [5, 3, 2, 1]. The right answer is [8, 2, 1]."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'LeetCode example 1: s = "{MAIN}"')
    finish(sc, 763, "Watch the end of the current part. Every letter can move it to the right, and the cut comes when you arrive there.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
