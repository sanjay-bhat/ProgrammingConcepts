#!/usr/bin/env python3
"""#97 Interleaving String: box (i, j) = can the first i letters of s1 and the
first j letters of s2 be shuffled together into the first i+j letters of s3?

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The code keeps only one row; the
earlier rows stay on screen so you can see where each value came from.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

EXAMPLE = ("aabcc", "dbbca", "aadbbcbcac")          # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, i, j) and
# replace that frame's second caption line (held as a KEY moment).
# 1) Both strings can supply the next letter, and always preferring the same
#    one gets stuck. Taking s2's letter first passes all three samples; it
#    answers false here, and so does taking s1's first. The answer is true.
HARD1 = ("aba", "abb", "ababab")
HARD1_NOTES = {
    ('seed', 0, 2): "A walk that always prefers s2 goes this way: 'a', then 'b', both from s2.",
    ('cell', 1, 3): "The s2-first walk takes s2's last 'b' and lands here. Now only 'ba' of s1 is left, and s3 wants an 'a'.",
    ('cell', 2, 2): "Same four letters of s3, but this route took that 'b' from s1 and kept s2's for later.",
    ('cell', 2, 3): "This is where the s2-first walk gets stuck. It has no way to go back and choose differently.",
    ('done', 3, 3): "Always taking s2's letter first answers false, and so does always taking s1's. Neither one can go back.",
}
# 2) The right letters, and each string appears in order inside s3, but the two
#    can't both be served at once. "Same letters + s1 and s2 are both
#    subsequences of s3" passes all three samples and answers true here.
HARD2 = ("abc", "abc", "abccba")
HARD2_NOTES = {
    ('base', 0, 0): "s3 has the right letters, and you can find a, b, c in order inside it. That isn't enough.",
    ('cell', 3, 1): "All of s1 is used up, so the rest must come from s2. It starts with 'a', and s3 wants a 'c'.",
    ('done', 3, 3): "Finding each string inside s3 separately uses the same 'a' and 'b' twice. Each letter of s3 can be used once.",
}


def prefers(s1, s2, s3):
    """First attempt 1: walk s3 once, taking the letter from s2 whenever s2 has it."""
    if len(s1) + len(s2) != len(s3):
        return False
    i = j = 0
    for ch in s3:
        if j < len(s2) and s2[j] == ch:
            j += 1
        elif i < len(s1) and s1[i] == ch:
            i += 1
        else:
            return False
    return True


def both_in_order(s1, s2, s3):
    """First attempt 2: same letters overall, and each string is a subsequence of s3."""
    def inside(s):
        letters = iter(s3)
        return all(ch in letters for ch in s)
    return sorted(s1 + s2) == sorted(s3) and inside(s1) and inside(s2)


def trace(s1, s2, s3):
    events, rows = [], {}

    def rec(kind, dp, i=0, j=0, **kw):
        rows[i] = [v if c <= j or kind in ('rows', 'done') else None for c, v in enumerate(dp)]
        events.append(dict(kind=kind, i=i, j=j, table={r: list(v) for r, v in rows.items()}, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def isInterleave(self, s1: str, s2: str, s3: str) -> bool:
            m, n = len(s1), len(s2)
            if m + n != len(s3):
                return False

            dp = [False] * (n + 1)
            dp[0] = True
            rec('base', dp)

            for j in range(1, n + 1):
                dp[j] = dp[j - 1] and s2[j - 1] == s3[j - 1]
                rec('seed', dp, 0, j)

            for i in range(1, m + 1):
                dp[0] = dp[0] and s1[i - 1] == s3[i - 1]
                rec('left', dp, i, 0)

                for j in range(1, n + 1):
                    up = dp[j]
                    dp[j] = (dp[j] and s1[i - 1] == s3[i + j - 1]) \
                        or (dp[j - 1] and s2[j - 1] == s3[i + j - 1])
                    rec('cell', dp, i, j, up=up)

            rec('done', dp, m, n)
            return dp[n]

    Solution().isInterleave(s1, s2, s3)
    return events


def sources(e, s1, s2, s3):
    """What the two neighbours offer this box: (name, letter, letter matches, neighbour true)."""
    i, j, t = e['i'], e['j'], e['table']
    out = {}
    if i:
        out['above'] = (s1[i - 1], s1[i - 1] == s3[i + j - 1], bool(t[i - 1][j]))
    if j:
        out['left'] = (s2[j - 1], s2[j - 1] == s3[i + j - 1], bool(t[i][j - 1]))
    return out


def words(e, s, seen, notes=None):
    cap, sub, hold = _words(e, s, seen)
    if notes is not None:
        key = (e['kind'], e['i'], e['j'])
        if key in notes:
            return cap, notes[key], (END if e['kind'] == 'done' else KEY)
        if hold == KEY:
            hold = STEP
    return cap, sub, hold


def _words(e, s, seen):
    s1, s2, s3 = s
    k, i, j = e['kind'], e['i'], e['j']
    if k == 'base':
        return ("Box (i, j): can i letters of s1 and j of s2, each kept in order, make the start of s3?",
                "Moving down uses one more letter of s1. Moving right uses one more of s2. Nothing used yet: true.", KEY)
    if k == 'done':
        if e['table'][i][j]:
            return ("The last box is true, so s3 is an interleaving of s1 and s2.",
                    "The ringed boxes are one way through. Each box was filled once: O(m × n) time.", END)
        return ("The last box is false: no route gets there, so the answer is false.",
                "Every route was covered, because every box looked at both of its neighbours.", END)
    ch, src = s3[i + j - 1], sources(e, s1, s2, s3)
    good = [n for n, (_, hit, ok) in src.items() if hit and ok]
    name = {'above': 's1', 'left': 's2'}
    head = f"({i}, {j}): s3's next letter is '{ch}'. "
    if len(good) == 2:
        first = 'both' not in seen
        seen.add('both')
        return (head + "Both strings can supply it. True.",
                "Two routes meet here, and we don't have to pick one. That's what a one-way walk can't do." if first else "",
                KEY if first else STEP)
    if good:
        n = good[0]
        first = ('one', n) not in seen
        seen.add(('one', n))
        return (head + f"{name[n]} has '{ch}' next, and the box {'above' if n == 'above' else 'to the left'} is true. True.",
                {'above': "Coming from above means the last letter came from s1.",
                 'left': "Coming from the left means the last letter came from s2."}[n] if first else "", STEP)
    near = [n for n, (_, hit, ok) in src.items() if hit]
    if near:
        first = 'near' not in seen
        seen.add('near')
        n = near[0]
        return (head + f"{name[n]} has it, but the box {'above' if n == 'above' else 'to the left'} is false. False.",
                "The letter matches, but there was no way to get to the spot before it." if first else "",
                KEY if first else QUICK * 1.6)
    who = "Neither string has it next" if len(src) == 2 else f"{name[next(iter(src))]} doesn't have it next"
    return (head + who + ". False.", "", QUICK * 1.4)


def route(table, s1, s2, s3):
    """One way back from the last box to the first, through true boxes."""
    i, j, out = len(s1), len(s2), []
    if not table[i][j]:
        return out
    while i or j:
        out.append((i, j))
        if i and table[i - 1][j] and s1[i - 1] == s3[i + j - 1]:
            i -= 1
        else:
            j -= 1
    return out + [(0, 0)]


def build(s, notes=None):
    s1, s2, s3 = s
    m, n = len(s1), len(s2)
    sc = Scene('#97 Interleaving String: two ways into every box',
               f's1 = "{s1}", s2 = "{s2}", s3 = "{s3}". Down = use a letter of s1. Right = use a letter of s2.', height=740)
    legend = [(ACTIVE, 'box being filled'), (style('good')[1], 'true: reachable'), (REJECT, "can't come from there")]
    seen = set()
    for e in trace(*s):
        k, i, j, t = e['kind'], e['i'], e['j'], e['table']
        vals = [[None if r not in t or t[r][c] is None else ('T' if t[r][c] else 'F') for c in range(n + 1)] for r in range(m + 1)]
        styles = {(r, c): ('good' if v == 'T' else 'muted') for r, row in enumerate(vals) for c, v in enumerate(row) if v}
        rings, links, rows = [((i, j), ACTIVE)], [], []
        if k in ('seed', 'left', 'cell'):
            for name, (letter, hit, ok) in sources(e, s1, s2, s3).items():
                frm = (i - 1, j) if name == 'above' else (i, j - 1)
                works = hit and ok
                links.append(dict(src=frm, dst=(i, j), color=style('good')[1], cross=not works))
                who = 's1' if name == 'above' else 's2'
                rows += [(f'{name} box', 'true' if ok else 'false', 'good' if ok else 'muted'),
                         (f"{who} next: '{letter}'", 'matches' if hit else 'no match', 'good' if hit else 'muted')]
            rows.append(('this box', 'true' if t[i][j] else 'false', 'active'))
        if k == 'done':
            path = route(t, *s)
            rings = [(c, style('good')[1]) for c in path] or [((m, n), REJECT)]
            styles.update({c: 'window' for c in path})
            rows = [('answer', 'true' if t[m][n] else 'false', 'good' if t[m][n] else 'bad')]
        used = i + j
        look = {c: 'muted' for c in range(used)}
        if k in ('seed', 'left', 'cell'):
            look[used - 1] = 'active'
        if k == 'done':
            look = {c: ('good' if t[m][n] else 'bad') for c in range(len(s3))}
        strip = ArrayView(list(s3), look, title='s3', cell=42)
        table = DPTableView(vals, row_labels=['""'] + list(s1), col_labels=['""'] + list(s2), styles=styles,
                            rings=rings, links=links, max_cell=48, gap=12)
        cap, sub, hold = words(e, s, seen, notes)
        side = MapView(rows, f'Box ({i}, {j})', headers=('check', ''), empty='(nothing used yet: true)')
        sc.frame([strip, table], cap, sub, hold, side=side, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    samples = [(EXAMPLE, True), (("aabcc", "dbbca", "aadbbbaccc"), False), (("", "", ""), True)]
    for s, wrong, right in ((HARD1, prefers, True), (HARD2, both_in_order, False)):
        last = trace(*s)[-1]
        assert last['table'][len(s[0])][len(s[1])] is right and wrong(*s) is (not right)
        assert all(wrong(*x) is want for x, want in samples)          # LeetCode's samples all pass
    assert prefers(HARD1[1], HARD1[0], HARD1[2]) is False             # preferring s1 fails here too
    return [(build(HARD1, HARD1_NOTES),
             "\"ababab\" from \"aba\" and \"abb\". Walk s3 once, always taking s2's letter when it fits, and all three "
             "samples pass; here it gets stuck and says false. The table keeps every route open and finds one."),
            (build(HARD2, HARD2_NOTES),
             "\"abccba\" from \"abc\" and \"abc\". The letters add up and each string can be found in order inside s3, "
             "but not both at once. Checking those two things passes every sample and wrongly says true here.")]


def main():
    args = cli()
    sc = build(EXAMPLE)
    finish(sc, 97, "Watch the first box where both strings can supply the next letter: the table doesn't choose "
                   "between them, it just remembers that the spot can be reached.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
