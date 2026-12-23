#!/usr/bin/env python3
"""#1062 Longest Repeating Substring: guess a length, then slide a window of that length.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 'aabcaabdaab'                                            # LeetCode example 3
SAMPLES = [('abcd', 0), ('abbaba', 2), (MAIN, 3)]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (kind, length) or by kind alone, and hold the frame.
# 1) The same hash means the same piece. These two English words have the same one.
HARD_CLASH = 'handstrokeunimplicit'
NOTES_CLASH = {
    'start': "Two English words, written one after the other. They have more in common than you'd think.",
    ('clash', 10): "The number is the same, but the letters aren't. Trust the number, and you'd say that length 10 works.",
    ('none', 10): "11 different pieces, but only 10 different numbers. Comparing the letters saved us.",
    'done': "Trust the number alone, and you'd return 10. Really, no two letters in a row come up twice.",
}
# 2) The two copies can't overlap, so the answer is at most half of the length.
HARD_OVERLAP = 'abababa'
NOTES_OVERLAP = {
    'start': "Seven letters. If the copies had to lie side by side, 3 would be the longest possible.",
    ('hit', 5): "The two copies share three letters. They start at different places, and that's all that counts.",
    'done': "Search only up to half of the length, and you'd return 3.",
}


def by_pairs(s):
    """The slow, certain answer: compare all pairs of starts."""
    best = 0
    for i in range(len(s)):
        for j in range(i + 1, len(s)):
            k = 0
            while j + k < len(s) and s[i + k] == s[j + k]:
                k += 1
            best = max(best, k)
    return best


def trust_the_hash(s):
    """First attempt 1: the hash was there before, so the piece was, too. The binary search is the notebook's."""
    lo, hi = 1, len(s) - 1
    while lo < hi:
        mid = lo + (hi - lo + 1) // 2
        lo, hi = (mid, hi) if same_hash(s, mid) else (lo, mid - 1)
    return lo if same_hash(s, lo) else 0


def same_hash(s, length):
    """has_duplicate without the comparison of the letters."""
    seen = set()
    for i in range(len(s) - length + 1):
        h = 0
        for ch in s[i:i + length]:
            h = (h * 31 + ord(ch)) % (10**9 + 7)
        if h in seen:
            return True
        seen.add(h)
    return False


def only_to_half(s):
    """First attempt 2: the copies can't overlap, so try nothing longer than half."""
    fits = [x for x in range(1, len(s) // 2 + 1) if len({s[i:i + x] for i in range(len(s) - x + 1)}) < len(s) - x + 1]
    return max(fits, default=0)


def trace(s, detail=None):
    """detail: lengths whose windows are recorded one by one (None = all)."""
    events = []
    st = {'lo': 1, 'hi': len(s) - 1, 'length': None, 'log': []}

    def rec(kind, start=None, other=None, **kw):
        if kind == 'slide' and detail is not None and st['length'] not in detail:
            return
        events.append(dict(kind=kind, start=start, other=other, lo=st['lo'], hi=st['hi'],
                           length=st['length'], log=list(st['log']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def longestRepeatingSubstring(self, s: str) -> int:
            n = len(s)

            def has_duplicate(length: int) -> bool:
                st.update(length=length, log=[])
                mod, base = 10**9 + 7, 31
                h, pow_ = 0, 1
                seen: dict[int, list[int]] = {}
                for i in range(length):
                    h = (h * base + ord(s[i])) % mod
                    if i > 0:
                        pow_ = pow_ * base % mod
                seen[h] = [0]
                st['log'].append((h, 0))
                rec('first', 0, h=h)
                for i in range(1, n - length + 1):
                    h = (h - ord(s[i - 1]) * pow_ % mod + mod) % mod
                    h = (h * base + ord(s[i + length - 1])) % mod
                    st['log'].append((h, i))
                    if h not in seen:
                        rec('slide', i, h=h)
                    for j in seen.get(h, []):
                        if s[j:j + length] == s[i:i + length]:
                            rec('hit', i, j, h=h)
                            return True
                        rec('clash', i, j, h=h)
                    seen.setdefault(h, []).append(i)
                rec('none')
                return False

            lo, hi = 1, n - 1
            rec('start')
            while lo < hi:
                mid = lo + (hi - lo + 1) // 2
                st['length'] = mid
                rec('try')
                if has_duplicate(mid):
                    lo = mid
                    st['lo'] = lo
                    rec('longer')
                else:
                    hi = mid - 1
                    st['hi'] = hi
                    rec('shorter')
            st['length'] = lo
            rec('last')
            ans = lo if has_duplicate(lo) else 0
            rec('done', ans=ans)
            return ans

    assert Solution().longestRepeatingSubstring(s) == by_pairs(s)
    return events


def words(e, s, notes, seen):
    kind, L, i, j = e['kind'], e['length'], e['start'], e['other']
    note = (notes or {}).get(kind) or (notes or {}).get((kind, L), '')
    if note and (kind, L) in seen:
        note = ''                                               # the last check repeats a length: say it only once
    first = kind not in seen
    seen.update({kind, (kind, L)})
    piece = s[i:i + L] if i is not None else ''
    if kind == 'start':
        return ("How long is the longest piece that comes up twice?",
                note or f"We don't look for the piece. We look for its length, between 1 and {len(s) - 1}.", KEY if note else 2.8)
    if kind == 'try':
        why = "If a length works, every shorter one does, too. So the middle tells us which half to keep." if first else ''
        return f"Between {e['lo']} and {e['hi']}, try length {L}.", why, KEY if first else STEP
    if kind == 'first':
        why = "It becomes a number, its hash. The panel remembers it." if first else ''
        return f"The first window of length {L} is {piece}.", why, 2.4 if first else 1.0
    if kind == 'slide':
        why = f"Take off the {s[i - 1]} on the left, add the {s[i + L - 1]} on the right. That's one short calculation." if first else ''
        return f"Move on by one: {piece}. This number is new.", why, KEY if first else 0.8
    if kind == 'hit':
        return (f"The number of {piece} is there already, from the window at {j}.",
                note or "The letters are the same as well. So this length works.", KEY if note or first else 1.8)
    if kind == 'clash':
        return f"{piece} has the same number as {s[j:j + L]}!", note or "But the letters are different, so it isn't a repeat.", KEY
    if kind == 'none':
        return f"The string is through, and no piece of length {L} comes up twice.", note, KEY if note else STEP
    if kind == 'longer':
        return f"Length {L} works, so 1 to {L} are fine. lo moves up to {L}.", '', STEP
    if kind == 'shorter':
        return f"Length {L} doesn't work, so nothing longer does. hi goes down to {e['hi']}.", "A longer repeat would contain one of this length." if first else '', 2.2 if first else STEP
    if kind == 'last':
        return f"Only length {L} is left. Check it once more.", "If the search ends at 1, that length may not have been tried yet.", 2.2
    return (f"The answer is {e['ans']}.",
            note or "Binary search found the length. The piece itself was never needed.", END)


def build(s, subtitle, notes=None, detail=None):
    n = len(s)
    sc = Scene('#1062 Longest Repeating Substring: guess the length', subtitle, side_width=300)
    legend = [(ACTIVE, 'the window'), (style('good')[1], 'the same piece, earlier'), (style('bad')[1], 'same number, other letters')]
    seen, ok, no = set(), set(), set()
    per = n if n <= 12 else (n + 1) // 2                        # long strings go on two rows
    for e in trace(s, detail):
        kind, L, i, j = e['kind'], e['length'], e['start'], e['other']
        if kind == 'longer':
            ok.add(L)
        if kind == 'shorter':
            no.add(L)
        st = {}
        if i is not None:
            st = {x: 'active' for x in range(i, i + L)}
            if j is not None:
                st.update({x: 'bad' if kind == 'clash' else 'good' for x in range(j, j + L)})
                st.update({x: 'active' for x in range(i, i + L) if x not in range(j, j + L)})
        if kind == 'done' and e['ans']:
            hit = by_place(s, e['ans'])
            st = {x: 'good' for at in hit for x in range(at, at + e['ans'])}
        rows = []
        for a in range(0, n, per):
            part = s[a:a + per]
            win = (i, i + L - 1) if i is not None and per == n else None
            rows.append(ArrayView(list(part), {x - a: c for x, c in st.items() if a <= x < a + per}, window=win,
                                  indices=per == n, cell=min(46, (530 - 6 * per) // per)))
        lo, hi = e['lo'], e['hi']
        if n <= 12:
            lens = list(range(1, n))
            lst = {x - 1: 'good' if x <= max(ok, default=0) else 'bad' if x >= min(no, default=99) else 'plain' for x in lens}
            if kind in ('try', 'first', 'slide', 'hit', 'none', 'last') and L:
                lst[L - 1] = 'active'
            scale = [TextView([], title='Lengths: green works, red does not'),
                     ArrayView(lens, lst, pointers={'lo': lo - 1, 'hi': hi - 1}, indices=False, cell=min(42, (530 - 6 * n) // n))]
        else:
            scale = [TextView([f'{lo} to {hi}' if lo < hi else f'only {lo}'], title='Lengths that are still possible', size=20)]
        log = [(f'{h}', s[at:at + L], 'plain') for h, at in e['log']] if L else []
        if kind in ('hit', 'clash'):
            c = 'good' if kind == 'hit' else 'bad'
            k = [at for _, at in e['log']].index(j)
            log = log[:k] + log[k + 1:-1] + [(*log[k][:2], c), (*log[-1][:2], c)]
        if kind in ('try', 'last', 'done'):
            log = []
        cap, sub, hold = words(e, s, notes, seen)
        sc.frame(rows + scale, cap, sub, hold, side=MapView(log, f'Windows of length {L}' if L else 'Windows', headers=('number', 'piece'), empty='(none yet)'),
                 counters={'length': L} if L and kind != 'done' else {'answer': e['ans']} if kind == 'done' else None, legend=legend)
    return sc


def by_place(s, length):
    """Starts of the first piece of this length that comes up again."""
    for i in range(len(s)):
        at = [j for j in range(len(s) - length + 1) if s[j:j + length] == s[i:i + length]]
        if len(at) > 1:
            return at
    return []


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert by_pairs(s) == trust_the_hash(s) == only_to_half(s) == want
    assert by_pairs(HARD_CLASH) == 1 and trust_the_hash(HARD_CLASH) == 10
    assert by_pairs(HARD_OVERLAP) == 5 and only_to_half(HARD_OVERLAP) == 3
    return [
        (build(HARD_CLASH, f'Hard example: s = "{HARD_CLASH}". Two different words with the same hash. Answer: 1.', NOTES_CLASH, detail={10, 1}),
         "Most first attempts say \"this hash was there before, so it's a repeat\". That passes all of LeetCode's examples. But the words handstroke and unimplicit "
         "have exactly the same hash, with the usual base 31 and the usual modulus. That version returns 10. The longest repeat is a single letter, so the answer is 1."),
        (build(HARD_OVERLAP, f'Hard example: s = "{HARD_OVERLAP}". The two copies overlap. Answer: 5.', NOTES_OVERLAP),
         "If you think that the two copies have to lie side by side, you'd only search up to half of the length. LeetCode's examples don't show the "
         "difference. Here that version returns 3, but ababa comes up twice, at 0 and at 2. The answer is 5."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f's = "{MAIN}"')
    assert trace(MAIN)[-1]['ans'] == 3
    finish(sc, 1062, "Watch the row of lengths: length 6 fails and 3 works, so each check rules out several lengths at once.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
