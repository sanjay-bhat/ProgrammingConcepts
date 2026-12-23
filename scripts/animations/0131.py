#!/usr/bin/env python3
"""#131 Palindrome Partitioning: cut off a palindrome, partition the rest, undo the cut.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

S = "aab"          # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, start, piece) or
# 'begin' / 'done' and replace that frame's second caption line, or both lines if it's a
# pair (held as a KEY moment).
# 1) "ab" fails but the longer "aba" and "ababa" work. Leaving the loop at the first piece
#    that isn't a palindrome passes both LeetCode samples and finds 1 partition. Answer: 5.
HARD1 = "ababa"
HARD1_NOTES = {
    'begin': "The palindromes here sit inside each other: aba, bab, and the whole string.",
    ('reject', 3, 'ba'): '"ba" is no good, but that says nothing about longer pieces. Keep the loop going.',
    ('reject', 2, 'ab'): "Leave the loop here and the next piece, aba, is never tried. That loses a partition.",
    ('choose', 2, 'aba'): 'It comes right after "ab" failed. That\'s why a failed piece is skipped and the loop carries on.',
    ('choose', 1, 'bab'): 'Again, "ba" failed first and the longer piece works.',
    ('choose', 0, 'ababa'): 'The whole string is one piece, and two shorter pieces failed on the way to it.',
    'done': ("Done: 5 partitions.",
             "Leaving the loop at the first failed piece finds only the one made of single letters."),
}
# 2) "abca" and "abcaa" start and end with the same letter but don't read the same
#    backwards. Comparing only the two end letters passes both LeetCode samples and finds 4
#    partitions here. Answer: 2.
HARD2 = "abcaa"
HARD2_NOTES = {
    'begin': "Watch the pieces that start and end with the same letter.",
    ('reject', 0, 'abca'): "The two ends match, but the middle reads bc one way and cb the other. Comparing only the ends would keep it.",
    ('reject', 0, 'abcaa'): "Another pair of matching ends with a middle that doesn't match. The whole piece has to be compared.",
    'done': ("Done: 2 partitions, one with a and a apart and one with aa together.",
             "Comparing only the first and last letters would have found 4, and two of them would be wrong."),
}


def fmt(parts):
    return '[' + ','.join(f'"{p}"' for p in parts) + ']'


def trace(s):
    events, calls = [], []

    def rec(kind, path, result, **kw):
        events.append(dict(kind=kind, path=list(path), result=[list(r) for r in result],
                           calls=list(calls), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    result = []

    def backtrack(start, path):
        calls.append(start)
        if start == len(s):
            result.append(path[:])
            rec('record', path, result, start=start)
            calls.pop()
            return
        rec('enter', path, result, start=start)
        for end in range(start + 1, len(s) + 1):
            sub = s[start:end]
            if sub == sub[::-1]:
                path.append(sub)
                rec('choose', path, result, start=start, end=end, sub=sub)
                backtrack(end, path)
                path.pop()
                rec('undo', path, result, start=start, end=end, sub=sub)
            else:
                rec('reject', path, result, start=start, end=end, sub=sub)
        calls.pop()
        rec('return', path, result, start=start)

    rec('begin', [], result, start=0)
    backtrack(0, [])
    rec('done', [], result, start=None)
    return events


def words(e, first, S, notes=None):
    k = e['kind']
    cap, sub, hold = _words(e, first, S)
    if notes is None:
        return cap, sub, hold
    note = notes.pop((k, e['start'], e.get('sub')), None) or notes.get(k)      # each note shows once
    if note:
        cap, sub = note if isinstance(note, tuple) else (cap, note)
        return cap, sub, (END if k == 'done' else KEY)
    if k == 'record':
        return cap, "", STEP
    return cap, sub, hold


def _words(e, first, S):
    k = e['kind']
    if k == 'begin':
        return (f'Split "{S}" into pieces that are all palindromes (read the same both ways).',
                "Plan: cut off a first piece that's a palindrome, then split whatever is left the same way.", KEY)
    if k == 'enter':
        if e['start'] == 0:
            return ("Try every possible first piece, shortest first.", "", STEP)
        return (f'Pieces so far {fmt(e["path"])}. Now split the rest, "{S[e["start"]:]}".', "", STEP)
    if k == 'choose':
        if first.get('choose') == id(e):
            return (f'"{e["sub"]}" is a palindrome too: a longer first piece, starting a new set of partitions.',
                    f'Keep it and split what\'s after it, "{S[e["end"]:]}".', KEY)
        return (f'"{e["sub"]}" reads the same backwards: keep it as a piece and split what\'s after it.', "", STEP)
    if k == 'reject':
        if first.get('reject') == id(e):
            return (f'"{e["sub"]}" backwards is "{e["sub"][::-1]}": not a palindrome. Don\'t go any deeper.',
                    "Nothing that starts with this piece can be an answer, so the whole branch is skipped.", KEY)
        return (f'"{e["sub"]}" isn\'t a palindrome. Skip it.', "", STEP)
    if k == 'record':
        return (f"Reached the end of the string: {fmt(e['path'])} is a full partition. Record a copy.",
                "Every piece was checked when it was cut, so there's nothing left to verify.", KEY)
    if k == 'undo':
        if first.get('undo') == id(e):
            return (f'Back up: remove "{e["sub"]}" so the loop can try a longer piece from the same spot.',
                    "Undoing the cut is what lets one list of pieces be reused for every partition.", KEY)
        return (f'Remove "{e["sub"]}" and try the next length.', "", QUICK * 1.6)
    if k == 'return':
        return ("Every length from here has been tried, so this call returns.", "", QUICK * 1.4)
    return (f"Done: {len(e['result'])} partitions, " + ' and '.join(fmt(r) for r in e['result']) + '.', "", END)


def build(S, notes=None):
    notes = dict(notes) if notes else None
    events = trace(S)
    first = {}
    for e in events:
        for k in ('reject', 'undo'):
            if e['kind'] == k and k not in first:
                first[k] = id(e)
        if notes is None and e['kind'] == 'choose' and len(e['sub']) > 1 and 'choose' not in first:
            first['choose'] = id(e)
    sc = Scene('#131 Palindrome Partitioning: cut, recurse, undo',
               f's = "{S}". Orange cuts mark the pieces kept so far.')
    legend = [(style('good')[1], 'pieces kept'), (ACTIVE, 'piece being tested'),
              (style('bad')[1], 'not a palindrome')]
    for e in events:
        k = e['kind']
        styles, cuts, pos = {}, [], 0
        for piece in e['path']:
            for j in range(pos, pos + len(piece)):
                styles[j] = 'good'
            pos += len(piece)
            cuts.append(pos)
        if k in ('choose', 'reject'):
            for j in range(e['start'], e['end']):
                styles[j] = 'bad' if k == 'reject' else 'active'
        ptrs, window = {}, None
        if k in ('choose', 'reject', 'undo'):
            ptrs = {'start': e['start'], 'end-1': e['end'] - 1}
            window = (e['start'], e['end'] - 1)
        elif e['start'] is not None and e['start'] < len(S):
            ptrs = {'start': e['start']}
        cuts = [c for c in cuts if 0 < c < len(S)]
        sv = ArrayView(list(S), styles, pointers=ptrs, window=window, title='s', cell=62, cuts=cuts)
        pieces = ChipsView([(f'"{p}"', 'good') for p in e['path']], 'Pieces so far (path)', empty='(none)')
        got = [(fmt(r), 'good' if k in ('record', 'done') else None) for r in e['result']]
        chips = ChipsView(got, 'Partitions found')
        stack = [f'backtrack(start={st})' for st in e['calls']]
        cap, sub, hold = words(e, first, S, notes)
        sc.frame([sv, pieces, chips], cap, sub, hold,
                 side=StackView(stack, 'Call stack', base='partition'),
                 counters={'found': len(e['result'])}, legend=legend)
    return sc


def partitions(s, keep=lambda p: p == p[::-1], leave_loop=False):
    """The notebook's search, with a different palindrome check or an early exit."""
    result = []

    def backtrack(start, path):
        if start == len(s):
            result.append(path[:])
            return
        for end in range(start + 1, len(s) + 1):
            if keep(s[start:end]):
                backtrack(end, path + [s[start:end]])
            elif leave_loop:
                break
    backtrack(0, [])
    return result


def prove():
    """The first attempts pass LeetCode's samples and get the hard examples wrong."""
    ends = lambda p: p[0] == p[-1]
    for s in (S, "a"):
        assert trace(s)[-1]['result'] == partitions(s, leave_loop=True) == partitions(s, keep=ends)
    assert len(trace(HARD1)[-1]['result']) == 5
    assert partitions(HARD1, leave_loop=True) == [list(HARD1)]
    assert trace(HARD2)[-1]['result'] == [['a', 'b', 'c', 'a', 'a'], ['a', 'b', 'c', 'aa']]
    assert len(partitions(HARD2, keep=ends)) == 4


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(HARD1, HARD1_NOTES),
             'A short piece can fail while a longer one works: "ab" fails, "aba" is fine. Leave the loop at the '
             'first failed piece and both LeetCode samples pass, but here you find 1 partition instead of 5.'),
            (build(HARD2, HARD2_NOTES),
             '"abca" starts and ends with the same letter but isn\'t a palindrome. Compare only the end letters '
             'and both LeetCode samples pass, but here you find 4 partitions instead of 2.')]


def main():
    args = cli()
    sc = build(S)
    finish(sc, 131, 'Watch "ab" get rejected: it isn\'t a palindrome, so nothing that starts with it is ever '
                    'explored, and the undo after each recorded partition frees the list for the next.',
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
