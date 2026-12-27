#!/usr/bin/env python3
"""#466 Count The Repetitions: walk through one s1 after the other until a position in s2 comes back, then jump.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. LeetCode's examples repeat after a single block, so the
main example is one where a round has two blocks.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = ('acb', 7, 'aab', 2)
SAMPLES = [(('acb', 4, 'ab', 2), 2), (('acb', 1, 'acb', 1), 1)]

# Notes are keyed by (kind, blocks used), or by the kind, and hold the frame.
NOTES_MAIN = {
    ('store', 1): "The rest of the walk depends only on this position. So we store it.",
    ('again', 2): "From here on, the same things happen in the same order. Two blocks always give one copy.",
    ('jump', 6): "We didn't have to look at blocks 3 to 6 at all.",
    'done': "3 divided by 2, rounded down. The third copy has no partner.",
}
# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
HARD_BORDER = ('ba', 5, 'ab', 2)                        # 1) count the copies in one block, and multiply
NOTES_BORDER = {
    ('store', 1): "One block has no complete copy. If you multiply now, you get 5 times 0.",
    ('again', 2): "Here's the copy: its a came from block 1, and its b from block 2.",
    'done': "4 copies are 2 groups of 2. Counting inside a single block gives 0.",
}
HARD_REST = ('aba', 10, 'abb', 1)                       # 2) jump, and forget the blocks that are left
NOTES_REST = {
    ('again', 3): "That was after block 1, and not at the start. So the first block doesn't belong to the round.",
    ('jump', 9): "9 blocks are used, and one is left. If you stop here, you return 4.",
    ('store', 10): "This last block finished one more copy.",
    'done': "The jump alone gives 4. The rest has to be walked through.",
}


def one_block(s1, n1, s2, n2):
    """First attempt: how many copies does one s1 give? Multiply that by n1."""
    return walk(s1, 1, s2) * n1 // n2


def no_rest(s1, n1, s2, n2):
    """First attempt: after the jump, the blocks that are left are forgotten."""
    seen, used, copies, pos = {0: (0, 0)}, 0, 0, 0
    while used < n1:
        for ch in s1:
            if ch == s2[pos]:
                pos = (pos + 1) % len(s2)
                copies += pos == 0
        used += 1
        if pos in seen:
            before, had = seen[pos]
            return (copies + (n1 - used) // (used - before) * (copies - had)) // n2
        seen[pos] = used, copies
    return copies // n2


def walk(s1, n1, s2):
    """The whole long string, letter by letter."""
    pos = copies = 0
    for ch in s1 * n1:
        if ch == s2[pos]:
            pos = (pos + 1) % len(s2)
            copies += pos == 0
    return copies


def trace(args):
    events, st = [], dict(jumped=())

    def rec(kind, **kw):
        events.append(dict(kind=kind, jumped=st['jumped'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def getMaxRepetitions(self, s1: str, n1: int, s2: str, n2: int) -> int:
            seen = {0: (0, 0)}
            rec('start', used=0, copies=0, pos=0, seen=dict(seen))

            used = copies = pos = 0
            while used < n1:
                at = -1                                                         # display only
                for ch in s1:
                    at += 1                                                     # display only
                    was = pos                                                   # display only
                    if ch == s2[pos]:
                        pos += 1
                        if pos == len(s2):
                            pos = 0
                            copies += 1
                            rec('copy', used=used, copies=copies, pos=pos, seen=dict(seen), at=at, was=was)
                    if pos == was + 1:                                          # display only
                        rec('take', used=used, copies=copies, pos=pos, seen=dict(seen), at=at, was=was)
                    elif pos == was and (len(s2) > 1 or ch != s2[0]):
                        rec('skip', used=used, copies=copies, pos=pos, seen=dict(seen), at=at, was=was)
                used += 1

                if pos in seen:
                    rec('again' if (n1 - used) // (used - seen[pos][0]) else 'store', used=used, copies=copies, pos=pos, seen=dict(seen), known=True, first=seen[pos])
                    before, had = seen[pos]
                    rounds = (n1 - used) // (used - before)
                    if rounds:                                                  # display only
                        st['jumped'] = (used + 1, used + rounds * (used - before))
                    used += rounds * (used - before)
                    copies += rounds * (copies - had)
                    if rounds:                                                  # display only
                        rec('jump', used=used, copies=copies, pos=pos, seen=dict(seen), rounds=rounds, period=(used - before) // (rounds + 1), gain=(copies - had) // (rounds + 1))
                else:
                    seen[pos] = (used, copies)
                    rec('store', used=used, copies=copies, pos=pos, seen=dict(seen), known=False)
            rec('done', used=used, copies=copies, pos=pos, seen=dict(seen), answer=copies // n2)
            return copies // n2

    s1, n1, s2, n2 = args
    assert Solution().getMaxRepetitions(*args) == walk(s1, n1, s2) // n2
    return events


def count(n, what):
    return f"{n} {what if n == 1 else what[:-1] + 'ies' if what.endswith('y') else what + 's'}"


def words(e, args, notes, seen_kinds):
    s1, n1, s2, n2 = args
    k = e['kind']
    note = notes.get((k, e['used']), notes.get(k, ''))
    hold = KEY if note else STEP
    wait = f"letter {e['pos'] + 1} of s2, the {s2[e['pos']]}"
    if k == 'start':
        return f"s1 comes {n1} times in a row. We look for the letters of s2, one after the other.", note or f"At the start, we're waiting for {wait}. We count from position 0.", KEY
    if k == 'done':
        return f"{count(e['copies'], 'copy')} of s2, in groups of {n2}. The answer is {e['answer']}." if n2 > 1 else f"The answer is {count(e['copies'], 'copy')}.", note, END
    if k == 'store':
        if e['known']:
            end = f"No full round fits into the {count(n1 - e['used'], 'block')} we have left." if e['used'] < n1 else 'All blocks are used.'
            return f"Block {e['used']} is done, with {count(e['copies'], 'copy')} so far. {end}", note, hold
        return f"Block {e['used']} is done. We're waiting at position {e['pos']}, and that's new. Write it down.", note, hold
    if k == 'again':
        b = e['first'][0]
        return f"Block {e['used']} is done, and we're at position {e['pos']} again, just like {'after block ' + str(b) if b else 'at the start'}.", note, KEY
    if k == 'jump':
        r = e['rounds']
        return f"{'Each round takes ' + count(e['period'], 'block') + ' and' if e['period'] > 1 else 'Each block'} gives {count(e['gain'], 'copy')}. Jump over {count(r, 'round')}: that makes {count(e['copies'], 'copy')}.", note, KEY
    ch = s1[e['at']]
    if k == 'copy':
        return f"This {ch} finishes a copy of s2. That's {count(e['copies'], 'copy')} now, and we begin again with the {s2[0]}.", note, hold
    if k == 'take':
        return f"This {ch} is the letter we're waiting for, so we take it. Next, we need the {s2[e['pos']]}.", note, hold
    return f"This {ch} is no use, because we're waiting for the {s2[e['pos']]}. Cross it out.", note, hold if note else .9


def build(args, subtitle, notes):
    s1, n1, s2, n2 = args
    sc = Scene('#466 Count The Repetitions: find the round, then jump', subtitle, height=570, side_width=250)
    legend = [(ACTIVE, 'this letter, this block'), (style('good')[1], 'taken'), (style('gold')[1], 'jumped over'), (style('window')[1], 'walked through')]
    kinds, got = set(), {}
    for e in trace(args):
        k = e['kind']
        cap, sub, hold = words(e, args, notes, kinds)
        letters = k in ('take', 'skip', 'copy')
        if letters and e['at'] == 0 or k in ('jump', 'done'):
            got = {}
        block = {}
        if letters:
            if k != 'skip':
                got[e['at']] = 'good'
            else:
                got[e['at']] = 'muted'
            block = dict(got)
            block[e['at']] = 'active'
        elif k not in ('start', 'jump', 'done'):
            block = dict(got)
        lo, hi = e['jumped'] or (0, -1)
        row = {b - 1: 'gold' if lo <= b <= hi else 'window' for b in range(1, e['used'] + 1)}
        if letters:
            row[e['used']] = 'active'
        need = {i: 'good' if i < e['pos'] else 'plain' for i in range(len(s2))}
        need[e['pos']] = 'active'
        rows = [(f'position {p}', f'{u} used, {c} done', 'active' if p == e['pos'] and k in ('again', 'store') else None) for p, (u, c) in sorted(e['seen'].items(), key=lambda x: x[1][0])]
        sc.frame([ArrayView(list(range(1, n1 + 1)), styles=row, indices=False, cell=40, title='blocks'),
                  ArrayView(list(s1), styles=block, indices=False, cell=56, title='s1    '),
                  ArrayView(list(s2), styles=need, pointers={'pos': e['pos']}, cell=56, title='s2    ')],
                 cap, sub, hold, side=MapView(rows, 'After a block', ('where we wait', 'blocks and copies')), counters={'copies': e['copies']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert one_block(*a) == no_rest(*a) == want
    assert one_block(*HARD_BORDER) == 0 and walk(*HARD_BORDER[:3]) // 2 == 2
    assert no_rest(*HARD_REST) == 4 and walk(*HARD_REST[:3]) == 5
    return [
        (build(HARD_BORDER, 'Hard example: copies across the border. s1 = "ba", n1 = 5, s2 = "ab", n2 = 2. Answer: 2.', NOTES_BORDER),
         "Count the copies inside one s1 and multiply by n1. That passes both of LeetCode's examples. Here, no single block has a complete copy, so you'd return 0. "
         "But a copy can begin in one block and end in the next."),
        (build(HARD_REST, 'Hard example: a late start and a rest. s1 = "aba", n1 = 10, s2 = "abb", n2 = 1. Answer: 5.', NOTES_REST),
         "The jump over the full rounds is right, but some blocks can be left over. If you forget them, both of LeetCode's examples still pass. Here, the last block finishes one more copy, and you'd return 4 instead of 5."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 's1 = "acb", n1 = 7, s2 = "aab", n2 = 2. One block is one copy of s1.', NOTES_MAIN)
    finish(sc, 466, "Watch the position in s2 at the end of each block. After block 2, it's the same as at the start, so everything repeats, and we can jump.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
