#!/usr/bin/env python3
"""#1286 Iterator for Combination: a row of markers on the letters, moved one step per call.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('abc', 2)                                                # LeetCode's example

# Hard examples (interactive page only). The first attempts below all pass LeetCode's example.
# Notes are keyed by (kind, markers) and hold the frame.
# 1) Moving a marker without bringing back the ones to its right. Or counting upward in binary.
HARD_RESET = ('abcd', 2)
NOTES_RESET = {
    ('move', (1, 3)): "Stop here, and the next answer would be bd. Then bc is lost, and nobody ever sees it.",
    ('reset', (1, 2)): "The last marker comes back from d to c. That saves bc.",
}
# 2) Only ever looking at the last marker and the one before it.
HARD_CARRY = ('abcde', 3)
NOTES_CARRY = {
    ('stuck', (0, 3, 4), 1): "Two markers are stuck at once. If you just push the second one anyway, it lands on e, and the third one falls off the end.",
    ('move', (1, 3, 4)): "The first marker is the one that has room. Everything to its right has to come back.",
}


def by_library(characters, k):
    """The certain answer: Python's own combinations of a sorted string are already in order."""
    return [''.join(c) for c in combinations(characters, k)]


def no_reset(characters, k):
    """First attempt 1: move the last marker that has room, and leave the others where they are."""
    n, idx, out = len(characters), list(range(k)), []
    while True:
        out.append(''.join(characters[i] for i in idx))
        pos = k - 1
        while pos >= 0 and idx[pos] == n - k + pos:
            pos -= 1
        if pos < 0:
            return out
        idx[pos] += 1


def count_in_binary(characters, k):
    """First attempt 2: count upward, and keep the numbers with k ones (bit i stands for letter i)."""
    n = len(characters)
    return [''.join(characters[i] for i in range(n) if m >> i & 1) for m in range(1 << n) if bin(m).count('1') == k]


def neighbor_only(characters, k):
    """First attempt 3: if the last marker is stuck, move the one before it, without asking if that one has room."""
    n, idx, out = len(characters), list(range(k)), []
    while True:
        try:
            out.append(''.join(characters[i] for i in idx))
        except IndexError:
            return out + ['crash']
        if idx[0] == n - k:
            return out
        if idx[-1] < n - 1:
            idx[-1] += 1
        else:
            idx[-2] += 1
            idx[-1] = idx[-2] + 1


def trace(characters, combinationLength):
    events, calls = [], []

    def rec(kind, it, **kw):
        events.append(dict(kind=kind, idx=list(it.idx), calls=list(calls), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class CombinationIterator:
        def __init__(self, characters: str, combinationLength: int):
            self.chars = characters
            self.k = combinationLength
            self.idx = list(range(combinationLength))
            self.has_more = True
            rec('start', self)

        def next(self) -> str:
            result = ''.join(self.chars[i] for i in self.idx)
            calls.append(('next()', result))                     # display only
            rec('read', self, result=result)
            self._advance()
            return result

        def _advance(self):
            n = len(self.chars)
            k = self.k
            pos = k - 1
            while pos >= 0 and self.idx[pos] == n - k + pos:
                rec('stuck', self, pos=pos)
                pos -= 1
            if pos < 0:
                self.has_more = False
                rec('end', self)
                return
            self.idx[pos] += 1
            rec('move', self, pos=pos)
            for i in range(pos + 1, k):
                self.idx[i] = self.idx[i - 1] + 1
                rec('reset', self, pos=i)

        def hasNext(self) -> bool:
            calls.append(('hasNext()', 'true' if self.has_more else 'false'))    # display only
            try:                                                 # so the step is tied to the return line
                return self.has_more
            finally:
                rec('has', self, more=self.has_more)

    it, got = CombinationIterator(characters, combinationLength), []
    while True:
        got.append(it.next())
        if not it.hasNext():
            break
    assert got == by_library(characters, combinationLength)
    return events


ORDER = ('first', 'second', 'third', 'fourth')


def words(e, chars, k, note, seen):
    kd, idx = e['kind'], e['idx']
    first = kd not in seen
    seen.add(kd)
    name = lambda i: 'last' if i == k - 1 else ORDER[i]
    at = lambda i: chars[idx[i]] if idx[i] < len(chars) else 'the end'
    hold = KEY if note else None
    if kd == 'start':
        return (f"Put {k} markers on the first {k} letters. That's all the iterator remembers.",
                "It never builds the list of all combinations.", KEY)
    if kd == 'read':
        return (f"next() reads the letters under the markers: {e['result']}.",
                note or ("Before it returns, it already moves the markers to the next combination." if first else ''), hold or (2.2 if first else 1.2))
    if kd == 'stuck':
        i = e['pos']
        why = (f"It's on {at(i)}, the end of the row." if i == k - 1 else
               f"It's on {at(i)}, and the {k - 1 - i} to its right need the rest.")
        return f"The {name(i)} marker is stuck. {why}", note or ("So look at the marker to its left." if first else ''), hold or (KEY if first else 1.5)
    if kd == 'move':
        i = e['pos']
        last = i == k - 1
        return (f"The {name(i)} marker has room. Move it to {at(i)}.",
                note or ('' if last else "Now the markers to its right have to come back." if idx[i + 1] != idx[i] + 1 else "The marker to its right has to be directly behind it."), hold or (1.3 if last else 2.0))
    if kd == 'reset':
        i = e['pos']
        return (f"Put the {name(i)} marker directly behind the one before it, on {at(i)}.",
                note or ("That's the smallest place that's allowed, so no combination is skipped." if first else ''), hold or (2.2 if first else 1.2))
    if kd == 'end':
        return "No marker has any room left. That was the last combination.", "Note it now, so hasNext() doesn't have to work it out.", KEY
    if e['more']:
        return "hasNext() looks at the note: true, there's more.", '', 0.9
    n = sum(c == 'next()' for c, _ in e['calls'])
    return f"hasNext() says false. All {n} combinations came out, in alphabetical order.", note or f"At any moment, only {k} positions were stored.", END


def build(case, subtitle, notes=None):
    chars, k = case
    sc = Scene('#1286 Iterator for Combination: move the markers', subtitle, side_width=300)
    legend = [(style('good')[1], 'marked letters'), (ACTIVE, 'moving'), (REJECT, 'stuck')]
    seen = set()
    for e in trace(chars, k):
        kd, idx = e['kind'], e['idx']
        styles = {i: 'good' if kd in ('read', 'has') else 'window' for i in idx}
        if kd in ('move', 'reset'):
            styles[idx[e['pos']]] = 'active'
        if kd == 'stuck':
            for q in range(e['pos'], k):
                styles[idx[q]] = 'bad'
        if kd == 'end':
            styles = {i: 'bad' for i in idx}
        note = (notes or {}).get((kd, tuple(idx), e['pos']) if kd == 'stuck' else (kd, tuple(idx)), '')
        ptrs = {}
        for q, i in enumerate(idx):                              # a marker that waits to come back can share a letter
            ptrs[f'idx[{q}]'] = i
        out = [c for f, c in e['calls'] if f == 'next()']
        chips = [(c, 'good' if q == len(out) - 1 and kd == 'read' else None) for q, c in enumerate(out)]
        cap, sub, hold = words(e, chars, k, note, seen)
        sc.frame([ArrayView(list(chars), styles, pointers=ptrs, cell=72),
                  ChipsView(chips, 'Returned so far', empty='(nothing yet)')],
                 cap, sub, hold, side=MapView([(f, r) for f, r in e['calls']][-8:], 'Calls', ('call', 'answer'), empty='(no calls yet)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for f in (no_reset, count_in_binary, neighbor_only):         # all three pass LeetCode's example
        assert f(*MAIN) == by_library(*MAIN) == ['ab', 'ac', 'bc']
    assert by_library(*HARD_RESET) == ['ab', 'ac', 'ad', 'bc', 'bd', 'cd']
    assert no_reset(*HARD_RESET) == ['ab', 'ac', 'ad', 'bd', 'cd']
    assert count_in_binary(*HARD_RESET) == ['ab', 'ac', 'bc', 'ad', 'bd', 'cd']
    assert len(by_library(*HARD_CARRY)) == 10
    assert neighbor_only(*HARD_CARRY) == ['abc', 'abd', 'abe', 'acd', 'ace', 'ade', 'crash']
    return [
        (build(HARD_RESET, 'Hard example: characters = "abcd", combinationLength = 2. There are 6 combinations.', NOTES_RESET),
         "Move the marker that has room, and leave the others alone. That passes LeetCode's example. Here it goes from ad straight to bd, so bc is missing and you get "
         "5 combinations, not 6. Counting upward in binary passes the example as well, but here it returns bc before ad."),
        (build(HARD_CARRY, 'Hard example: characters = "abcde", combinationLength = 3. There are 10 combinations.', NOTES_CARRY),
         "If the last marker is stuck, move the one before it. That passes LeetCode's example, because there are only two markers. Here, both of them are stuck at ade. "
         "Push the second one anyway, and the third one falls off the end: the code crashes after 6 of the 10 combinations."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode\'s example: characters = "abc", combinationLength = 2')
    finish(sc, 1286, "Watch what happens after ac. The last marker is at the end, so the first one has to move.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
