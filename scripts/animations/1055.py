#!/usr/bin/env python3
"""#1055 Shortest Way to Form String: jump to the next place of each letter.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('xyz', 'xzyxz')                                          # LeetCode example 3
SAMPLES = [('abc', 'abcbc', 2), ('abc', 'acdbc', -1), (*MAIN, 3)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by the number of the target letter, or by 'start' / 'done', and hold the frame.
# 1) Staying on the letter that was just used.
HARD_TWICE = ('abc', 'abbcc')
NOTES_TWICE = {
    'start': "The target has two b's and two c's in a row. The source has only one of each.",
    1: "Now pos has to go behind the b. If it stayed on it, the next b would be found right there.",
    2: "The b in this copy is used up. The second b needs a copy of its own.",
    4: "It's the same with the c. That's the third copy.",
    'done': "If pos stayed on the letter it had just used, one copy would seem to be enough. You'd answer 1.",
}
# 2) Remembering only the first place of each letter.
HARD_PLACES = ('cabac', 'caccab')
NOTES_PLACES = {
    'start': "The a and the c are each there twice. Is it enough to know the first place of each letter?",
    2: "This is the second c, at place 4. If you only knew the first one, at 0, you'd start a new copy here.",
    3: "Now it's really time for a new copy. Both c's are used up.",
    'done': "If you only knew the first place of each letter, you'd need a new copy for each c: ca, c, cab. That's 3.",
}


def by_pieces(source, target):
    """The slow, certain answer: try every length for every piece."""
    def fits(piece):
        it = iter(source)
        return all(ch in it for ch in piece)
    best = [0] + [None] * len(target)
    for j in range(1, len(target) + 1):
        ways = [best[i] + 1 for i in range(j) if best[i] is not None and fits(target[i:j])]
        best[j] = min(ways) if ways else None
    return -1 if best[-1] is None else best[-1]


def without_plus_one(source, target):
    """First attempt 1: pos stays on the letter that was just used."""
    copies, pos = 1, 0
    for ch in target:
        if ch not in source:
            return -1
        at = source.find(ch, pos)
        if at < 0:
            copies += 1
            at = source.find(ch)
        pos = at
    return copies


def first_place_only(source, target):
    """First attempt 2: one place per letter, the first one."""
    copies, pos = 1, 0
    for ch in target:
        at = source.find(ch)
        if at < 0:
            return -1
        if at < pos:
            copies += 1
        pos = at + 1
    return copies


def trace(source, target):
    events = []
    st = {'nxt': None, 'pos': None, 'pieces': [''], 'copies': 1}

    def rec(kind, **kw):
        events.append(dict(kind=kind, nxt=[r[:] for r in st['nxt']], pos=st['pos'], pieces=list(st['pieces']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def shortestWay(self, source, target):
            m = len(source)
            nxt = [[-1] * 26 for _ in range(m + 1)]
            st['nxt'] = nxt
            rec('start', done=m)
            for i in range(m - 1, -1, -1):
                nxt[i] = nxt[i + 1][:]
                nxt[i][ord(source[i]) - ord('a')] = i
                rec('row', i=i, done=i)
            copies, pos = 1, 0
            st['pos'] = pos
            rec('ready', done=0)
            t = -1
            for ch in target:
                t += 1
                c = ord(ch) - ord('a')
                if nxt[0][c] == -1:
                    return -1
                if nxt[pos][c] == -1:
                    rec('late', t=t, done=0)
                    copies += 1
                    pos = 0
                    st['pos'] = pos
                    st['pieces'].append('')
                    rec('copy', t=t, done=0, copies=copies)
                was = pos
                pos = nxt[pos][c] + 1
                st['pos'] = pos
                st['pieces'][-1] += ch
                rec('jump', t=t, done=0, was=was)
            rec('done', done=0, copies=copies)
            return copies

    assert Solution().shortestWay(source, target) == by_pieces(source, target)
    return events


def words(e, source, target, note, seen):
    k, m = e['kind'], len(source)
    if k == 'start':
        return ("First, build a table: from each place in the source, where does each letter come next?",
                note or f"Row {m} is behind the end. No letter comes there.", KEY)
    if k == 'row':
        i, ch = e['i'], source[e['i']]
        return (f"Place {i} has the letter {ch}. Copy the row below, and set {ch} to {i}.",
                'All the other letters come next at the same place as before.' if i == m - 2 else '', KEY if i == m - 2 else 1.5)
    if k == 'ready':
        return "The table is finished. Now go through the target, letter by letter.", 'We start with one copy of the source, at place 0.', STEP
    if k == 'done':
        n = e['copies']
        return f"The target is finished. We needed {n} {'copy' if n == 1 else 'copies'}.", note or 'Each copy was used for as long as possible.', END
    ch = target[e['t']]
    if k == 'late':
        first = k not in seen
        seen.add(k)
        return (f"The next letter is {ch}. In row {e['pos']}, there's no {ch} anymore.",
                note or ('The copy is used up for this letter. We need a new one.' if first else ''), KEY if note or first else STEP)
    if k == 'copy':
        return f"Take copy number {e['copies']}, and go back to place 0.", '', 1.4
    at = e['pos'] - 1
    first = 'jump' not in seen
    seen.add('jump')
    note = '' if e['after'] else note                            # it was shown when the copy was used up
    return (f"{ch} comes next at place {at}. Use it, and set pos to {at + 1}.",
            note or ('pos goes one place behind the letter, so that it isn\'t used twice.' if first else ''), KEY if note or first else STEP)


def build(case, subtitle, notes=None):
    source, target = case
    m = len(source)
    sc = Scene('#1055 Shortest Way to Form String: use each copy for as long as you can', subtitle, side_width=250)
    legend = [(ACTIVE, 'now'), (style('good')[1], 'used'), (style('bad')[1], 'not anymore'), (style('window')[1], 'row of pos')]
    letters = sorted(set(source))
    seen, before = set(), ''
    used = {}
    for e in trace(source, target):
        k, pos = e['kind'], e['pos']
        e['after'] = before
        before = 'late' if k == 'late' or (k == 'copy' and before == 'late') else ''
        note = (notes or {}).get(e.get('t', k), '')
        if k == 'copy':
            used = {}
        if k in ('late', 'done'):
            used = {x: 'good' for x in used}
        if k == 'jump':
            used = {x: 'good' for x in used}
            used[pos - 1] = 'active'
        looks = {**used, m: 'muted'}
        if k == 'row':
            looks[e['i']] = 'active'
        t = e.get('t', len(target) if k == 'done' else -1)
        tl = {x: 'good' for x in range(t)}
        if 0 <= t < len(target):
            tl[t] = 'bad' if k == 'late' else 'active'
        rows, cells = [], {}
        for r in range(m + 1):
            show = r >= e['done']
            rows.append([('-' if e['nxt'][r][ord(ch) - 97] < 0 else str(e['nxt'][r][ord(ch) - 97])) if show else '' for ch in letters])
            for c in range(len(letters)):
                if not show:
                    cells[(r, c)] = 'muted'
        at = letters.index(target[t]) if 0 <= t < len(target) else None
        if k == 'row':
            cells[(e['i'], letters.index(source[e['i']]))] = 'active'
        elif k in ('late', 'copy', 'ready'):
            for c in range(len(letters)):
                cells[(pos, c)] = 'window'
            if k == 'late':
                cells[(pos, at)] = 'bad'
        elif k == 'jump':
            for c in range(len(letters)):
                cells[(e['was'], c)] = 'window'
            cells[(e['was'], at)] = 'active'
        main = [ArrayView(list(target), tl, title='target', cell=42, indices=False),
                ArrayView(list(source) + ['end'], looks, {'pos': pos} if pos is not None else {}, title='source', cell=42),
                DPTableView(rows, row_labels=list(range(m + 1)), col_labels=letters, styles=cells,
                            title='nxt: where does it come next?', max_cell=34, gap=4, font=14)]
        side = MapView([(str(i + 1), p or '...', 'good' if i == len(e['pieces']) - 1 else None) for i, p in enumerate(e['pieces'])]
                       if pos is not None else [], 'Copies', headers=('copy', 'gives'))
        cap, sub, hold = words(e, source, target, note, seen)
        sc.frame(main, cap, sub, hold, side=side, counters={'copies': len(e['pieces'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, t, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_pieces(s, t) == without_plus_one(s, t) == first_place_only(s, t) == want
    assert by_pieces(*HARD_TWICE) == 3 and without_plus_one(*HARD_TWICE) == 1
    assert by_pieces(*HARD_PLACES) == 2 and first_place_only(*HARD_PLACES) == 3
    return [
        (build(HARD_TWICE, 'Hard example: source = "abc", target = "abbcc". The same letter twice in a row. Answer: 3.', NOTES_TWICE),
         "Look for the next letter from the place where the last one was found. That passes all three of LeetCode's examples, because none of them has "
         "the same letter twice in a row. Here you'd use the same b and the same c twice, and answer 1. The right answer is 3: ab, bc, c."),
        (build(HARD_PLACES, 'Hard example: source = "cabac", target = "caccab". Letters that are there twice. Answer: 2.', NOTES_PLACES),
         "Remember one place for each letter, the first one. That passes all three examples too, because no letter is there twice in abc and xyz. "
         "Here you'd miss the second c, and start a new copy too early: 3 instead of 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: source = "xyz", target = "xzyxz"')
    finish(sc, 1055, "Watch the first y: it comes after the z in the target, but before it in the source, so a new copy has to start.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
