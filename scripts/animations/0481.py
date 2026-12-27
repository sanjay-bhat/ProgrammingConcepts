#!/usr/bin/env python3
"""#481 Magical String: one finger reads the group lengths, and the string grows at its end.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. LeetCode's example, n = 6, ends after two rounds, so the
main example goes on up to 12, as far as the statement shows the groups.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = (12, 5)
SAMPLES = [(6, 3), (1, 1)]

# Notes are keyed by (place that's read, kind of step), or by the kind alone.
NOTES_MAIN = {
    (2, 'read'): "The groups 1 and 22 are given, and they belong to the first two digits. So we begin with the third one.",
    (2, 'write'): "The groups take turns, so after the 2s come 1s.",
    (3, 'read'): "We wrote this 1 a moment ago. The string tells us how it goes on.",
}
# Hard examples (interactive page only).
HARD_END = (13, 6)                                    # 1) counting everything that was written
NOTES_END = {
    (8, 'write'): "Only one digit was missing, but the group has two. So the string is longer than 13 now.",
    'count': "The 14th digit is a 1, too. If you count the whole string, you get 7.",
}
HARD_START = (16, 8)                                  # 2) starting to read one place too early
NOTES_START = {
    (2, 'read'): "You might start one place earlier, at the first 2. But its group, 22, is there already.",
    (4, 'write'): "This is the seventh digit. If you'd started one place too early, there would be a 2 here.",
    'count': "Starting one place too early gives only 7 here. For n = 6 and n = 1, it gives the right answers.",
}


def from_definition(n):
    """Add a digit at a time, and take the first one that fits the definition."""
    s = [1, 2, 2]
    while len(s) < n:
        for d in (1, 2):
            sizes = [len(list(g)) for _, g in itertools.groupby(s + [d])]
            if sizes[:-1] == (s + [d])[:len(sizes) - 1] and sizes[-1] <= (s + [d])[len(sizes) - 1]:
                s.append(d)
                break
    return s[:n]


def written(n, read=2):
    """The string as the loop writes it, with any start for reading."""
    s, digit = [1, 2, 2], 1
    while len(s) < n:
        s += [digit] * s[read]
        read += 1
        digit = 3 - digit
    return s


def trace(n):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def magicalString(self, n: int) -> int:
            s = [1, 2, 2]
            rec('start', s=s[:], read=None, new=0)
            read = 2
            digit = 1
            while len(s) < n:
                length = s[read]
                rec('read', s=s[:], read=read, length=length, digit=digit, new=0)
                s.extend([digit] * length)
                rec('write', s=s[:], read=read, length=length, digit=digit, new=length)
                read += 1
                digit = 3 - digit
            rec('count', s=s[:], read=None, new=0)
            return s[:n].count(1)

    answer = Solution().magicalString(n)
    assert answer == from_definition(n).count(1)
    return events, answer


def words(e, n, answer, notes, seen):
    k, read = e['kind'], e['read']
    note, first = notes.get((read, k)) or notes.get(k, ''), k not in seen
    seen.add(k)
    if k == 'start':
        return "The string starts with 1, 2, 2. That's a group with one digit, and a group with two.", \
            "The lengths of the groups are 1 and 2, and those are the first two digits.", KEY
    if k == 'read':
        many = 'two digits' if e['length'] == 2 else 'one digit'
        return f"We read the {e['length']} at position {read}. So the next group has {many}.", note, KEY if note else STEP
    if k == 'write':
        what = f"two {e['digit']}s" if e['length'] == 2 else f"one {e['digit']}"
        return f"We write {what} at the end. The string has {len(e['s'])} digits now.", note, KEY if note else STEP
    return f"We have enough. Among the first {n} digits, {answer} are 1s, so we return {answer}.", \
        note or "Each digit was written once and read at most once. That's O(n) time, and the string takes O(n) space.", END


def build(case, subtitle, notes):
    n, want = case
    sc = Scene('#481 Magical String: read a length, write a group', subtitle, height=570)
    events, answer = trace(n)
    assert answer == want
    legend = [(ACTIVE, 'read or just written'), (style('window')[1], 'group of 1s'), (style('gold')[1], 'group of 2s'), (style('good')[1], 'counted')]
    seen, total = set(), len(events[-1]['s'])
    for e in events:
        k, s, read = e['kind'], e['s'], e['read']
        cap, sub, hold = words(e, n, answer, notes, seen)
        look = {i: 'window' if d == 1 else 'gold' for i, d in enumerate(s)} | {i: 'muted' for i in range(len(s), total)}
        if k == 'read':
            look[read] = 'active'
        elif k == 'write':
            look |= {i: 'active' for i in range(len(s) - e['new'], len(s))}
        elif k == 'count':
            look = {i: 'muted' if i >= n else 'good' if d == 1 else 'plain' for i, d in enumerate(s)}
        sizes = [(str(d) * len(list(g)), d) for d, g in itertools.groupby(s)]
        chips = [(t, 'active' if k == 'write' and j == len(sizes) - 1 else 'window' if d == 1 else 'gold') for j, (t, d) in enumerate(sizes)]
        views = [ArrayView(s + [None] * (total - len(s)), look, {'read': read} if read is not None else {}, title='s', cell=44, cuts=[n] if k == 'count' and n < total else ()),
                 ChipsView(chips, title='The same string, cut into groups'),
                 ChipsView([(str(len(t)), 'active' if k in ('read', 'write') and j == read else 'plain') for j, (t, _) in enumerate(sizes)] +
                           ([(str(e['length']), 'active')] if k == 'read' else []), title='Lengths of the groups')]
        sc.frame(views, cap, sub, hold, counters={'digits': len(s), '1s': s[:n].count(1)} if k == 'count' else {'digits': len(s)}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n, want in SAMPLES:                                      # both first attempts are right for LeetCode's examples
        assert written(n)[:n].count(1) == written(n).count(1) == written(n, 1)[:n].count(1) == want
    assert written(HARD_END[0]).count(1) == 7
    assert written(HARD_START[0], 1)[:HARD_START[0]].count(1) == 7 and written(7, 1)[6] == 2 and written(7)[6] == 1
    return [
        (build(HARD_END, 'Hard example: n = 13. The last group is one digit too long.', NOTES_END),
         "The last group is always written completely, even if only one digit is missing. Here, that adds a 1 behind the end. "
         "Counting the whole string gives 7, and only 6 of the first 13 digits are 1s."),
        (build(HARD_START, 'Hard example: n = 16. Where the reading has to start.', NOTES_START),
         "If you start to read at position 1, the group for the first 2 is written twice. The first six digits are still right, so "
         "LeetCode's examples pass. From the seventh digit on, the string is wrong."),
    ]


def main():
    args = cli()
    for n, want in SAMPLES:
        assert trace(n)[1] == want
    sc = build(MAIN, 'n = 12. How many of the first 12 digits are 1s?', NOTES_MAIN)
    finish(sc, 481, "Watch the reading position: each digit there says how long the next group is, and that group is written at the end of the same string.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
