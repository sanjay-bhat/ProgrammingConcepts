#!/usr/bin/env python3
"""#249 Group Shifted Strings: the steps between letters don't change when a string is shifted, so use them as the key.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ['abc', 'bcd', 'acef', 'xyz', 'az', 'ba', 'a', 'z']          # LeetCode example 1
SAMPLES = [(MAIN, 4), (['a'], 1)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, string) or 'done', and hold the frame.
# 1) The steps written as text with nothing between them: 1,12 and 11,2 both read "112".
HARD_GLUED = ['abn', 'aln', 'bco', 'bmo']
NOTES_GLUED = {
    ('key', 'aln'): "Write the steps with nothing between them, and this is 112. The first word, with 1 and 12, is 112 as well.",
    ('new', 'aln'): "As separate numbers, 11 and 2 is not the same as 1 and 12. You can't shift aln into abn.",
    'done': "Glue the numbers together, and all four words would land in one group.",
}
# 2) Only the distance from the first letter to the last.
HARD_ENDS = ['abd', 'acd', 'bce', 'yzb', 'bde']
NOTES_ENDS = {
    ('key', 'acd'): "From first to last it's 3 steps, the same as abd. But it gets there in a different way.",
    ('key', 'yzb'): "The last part goes past z: from z to b is 2 steps.",
    'done': "Compare only the first and last letters, and all five would be in one group. They're all 3 apart.",
}


def group_by(strings, name):
    groups = defaultdict(list)
    for s in strings:
        groups[name(s)].append(s)
    return list(groups.values())


def gaps(s):
    return [(ord(b) - ord(a)) % 26 for a, b in zip(s, s[1:])]


def really_group(strings):
    """The slow, certain answer: try all 26 shifts against one string from each group."""
    shift = lambda s, d: ''.join(chr((ord(c) - 97 + d) % 26 + 97) for c in s)
    out = []
    for s in strings:
        for g in out:
            if any(shift(g[0], d) == s for d in range(26)):
                g.append(s)
                break
        else:
            out.append([s])
    return out


def glued(strings):
    """First attempt 1: the steps joined into one piece of text with no separator (plus the length)."""
    return group_by(strings, lambda s: (len(s), ''.join(map(str, gaps(s)))))


def ends_only(strings):
    """First attempt 2: the length, and the distance from the first letter to the last."""
    return group_by(strings, lambda s: (len(s), (ord(s[-1]) - ord(s[0])) % 26))


def trace(strings):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, groups=[(k, list(v)) for k, v in groups.items()], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    groups = defaultdict(list)

    for s in strings:
        key = tuple((ord(s[i]) - ord(s[i-1])) % 26 for i in range(1, len(s)))
        rec('key', s=s, key=key)
        new = key not in groups                                # display only
        groups[key].append(s)
        rec('new' if new else 'join', s=s, key=key)

    rec('done', s=None, key=None)
    assert list(groups.values()) == really_group(strings)
    return events


def listing(xs):
    xs = list(map(str, xs))
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def words(e, notes, seen):
    k, s, key = e['kind'], e['s'], e['key']
    note = (notes or {}).get('done' if k == 'done' else (k, s))
    if k == 'key':
        if not key:
            first = 'empty' not in seen
            seen.add('empty')
            return (f"{s} is a single letter, so there are no steps. Its key is empty.",
                    note or ("That's fine. Any letter can be shifted into any other, so they should all share a key." if first else ''), STEP)
        back = [(a, b) for a, b in zip(s, s[1:]) if b < a]
        cap = f"The steps in {s} are {listing(key)}." if len(key) > 1 else f"In {s} there's one step, of {key[0]}."
        why = ''
        if 'start' not in seen:
            seen.add('start')
            why = "Shifting moves every letter by the same amount, so these steps stay the same."
        elif back and 'back' not in seen and notes is None:
            seen.add('back')
            a, b = back[0]
            return cap, f"From {a} to {b} we go forwards, past z and round again. Plain subtraction would say minus 1.", KEY
        return cap, note or why, KEY if note else STEP
    if k == 'new':
        return f"Nobody has that key yet. {s} starts a new group.", note or '', KEY if note else STEP
    if k == 'join':
        mates = [v for kk, v in e['groups'] if kk == key][0][:-1]
        first = 'join' not in seen
        seen.add('join')
        return (f"That key is already there. {s} joins {listing(mates)}.",
                note or ("We never compared the two strings. The key did it." if first else ''), KEY if note or first and notes is None else STEP)
    m = len(e['groups'])
    return f"Every string has a home. {m} group{'' if m == 1 else 's'}.", note or "Each letter was read once to make the keys, and nothing was compared in pairs.", END


def build(strings, subtitle, notes=None):
    sc = Scene('#249 Group Shifted Strings: the steps never change', subtitle, side_width=360)
    legend = [(style('window')[1], 'letter'), (ACTIVE, 'steps to the next letter')]
    seen = set()
    n = 0
    for e in trace(strings):
        k, s, key = e['kind'], e['s'], e['key']
        if k == 'key':
            n += 1
        chips = ChipsView([(x, 'good' if k == 'done' else 'active' if i == n - 1 else 'muted' if i < n else 'plain') for i, x in enumerate(strings)], 'The list')
        views = [chips]
        if s:
            row, st = [], {}
            for i, ch in enumerate(s):
                if i:
                    st[len(row)] = 'active'
                    row.append(f'+{key[i - 1]}')
                st[len(row)] = 'window'
                row.append(ch)
            views.append(ArrayView(row, st, indices=False, cell=56))
            views.append(TextView(['key: ' + (', '.join(map(str, key)) or 'empty')], size=18))
        rows = [(', '.join(map(str, kk)) or 'empty', ' '.join(v), 'good' if k == 'done' or (k in ('new', 'join') and kk == key) else None) for kk, v in e['groups']]
        cap, sub, hold = words(e, notes, seen)
        sc.frame(views, cap, sub, hold, side=MapView(rows, 'groups', headers=('key', 'strings')),
                 counters={'groups': len(e['groups'])}, legend=legend if s else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for ex, m in SAMPLES:                                      # both shortcuts pass both samples
        assert really_group(ex) == glued(ex) == ends_only(ex) and len(really_group(ex)) == m
    assert really_group(HARD_GLUED) == [['abn', 'bco'], ['aln', 'bmo']] and len(glued(HARD_GLUED)) == 1
    assert really_group(HARD_ENDS) == [['abd', 'bce', 'yzb'], ['acd', 'bde']] and len(ends_only(HARD_ENDS)) == 1
    return [
        (build(HARD_GLUED, 'Hard example: steps of 1 and 12, and steps of 11 and 2. Answer: 2 groups.', NOTES_GLUED),
         "Steps of 1 and 12, against steps of 11 and 2. Writing the steps as text with nothing between them passes both samples, but "
         "here both come out as 112, and all four words land in one group. The answer has 2 groups."),
        (build(HARD_ENDS, 'Hard example: every word goes up by 3 from its first letter to its last. Answer: 2 groups.', NOTES_ENDS),
         "Every word here goes up by 3 from its first letter to its last. Using only that distance and the length passes both samples, "
         "but here it makes one group. The letters in the middle split them into 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: put the strings that can be shifted into each other in one group.')
    finish(sc, 249, "Watch ba: going from b to a means going past z, so it's 25 steps, and that puts it with az.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
