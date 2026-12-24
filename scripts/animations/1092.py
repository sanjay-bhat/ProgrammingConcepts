#!/usr/bin/env python3
"""#1092 Shortest Common Supersequence: count the shared letters, then walk back and write each of them once.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('abac', 'cab')                                           # LeetCode example 1
SAMPLES = [(*MAIN, 5), ('aaaaaaaa', 'aaaaaaaa', 8)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by ('fill' | 'back', r, c) or 'start' / 'filled' / 'done', and hold the frame.
# 1) Gluing the words together where the end of one is the beginning of the other.
HARD_GLUE = ('brace', 'bake')
NOTES_GLUE = {
    'start': "No end of one word is the beginning of the other. If you only look for that, you'd write all 9 letters.",
    'filled': "They share b, a and e, although other letters stand in between. So 6 letters are enough.",
    ('back', 4, 3): "Between the shared a and the shared e, each word has a letter of its own. Both have to be written.",
    'done': "Glue the words end to end, and you'd have 9 letters. The shared letters don't have to be neighbors.",
}
# 2) Taking each letter of str1 and sharing it with the next equal one in str2, at once.
HARD_GREEDY = ('stone', 'tones')
NOTES_GREEDY = {
    'start': "The s is at the very front of one word, and at the very end of the other. Share it, and nothing else fits.",
    ('fill', 1, 5): "Here the s is shared. That's worth 1, and it uses up all of the second word.",
    ('fill', 5, 4): "Without the s, four letters are shared: t, o, n, e. That's what the table was for.",
    'done': "Share the first s right away, and you'd get stone and tones with one shared letter: 9 letters.",
}


class Words(View):
    """Both words, one below the other, in the side panel."""

    def __init__(self, kids):
        self.kids = kids

    def draw(self, p, box):
        y = box[1]
        for v in self.kids:
            v.draw(p, (box[0], y, box[2], box[3]))
            y += v.used + 26
        self.used = y - box[1]


def by_steps(a, b):
    """The slow, certain length: write letters, and count how many it takes until both words are used up."""
    at, n = {(0, 0)}, 0
    while (len(a), len(b)) not in at:
        at = {(i + (a[i:i+1] == ch), j + (b[j:j+1] == ch)) for i, j in at for ch in set(a + b)}
        n += 1
    return n


def fits(word, text):
    it = iter(text)
    return all(ch in it for ch in word)


def glue(a, b):
    """First attempt 1: put one word behind the other, and let the ends overlap."""
    def put(x, y):
        k = next(k for k in range(min(len(x), len(y)), -1, -1) if x.endswith(y[:k]))
        return x + y[k:]
    return min(put(a, b), put(b, a), key=len)


def share_at_once(a, b):
    """First attempt 2: share each letter of a with the next equal one in b, as soon as there is one."""
    out, start = [], 0
    for ch in a:
        if ch in b[start:]:
            k = b.index(ch, start)
            out.append(b[start:k])
            start = k + 1
        out.append(ch)
    return ''.join(out) + b[start:]


def trace(str1, str2):
    events = []

    def rec(kind, dp, r=0, c=0, result=(), **kw):
        events.append(dict(kind=kind, dp=[x[:] for x in dp], r=r, c=c, out=''.join(reversed(result)), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def shortestCommonSupersequence(self, str1: str, str2: str) -> str:
            m, n = len(str1), len(str2)
            dp = [[0] * (n + 1) for _ in range(m + 1)]
            rec('start', dp)
            for i in range(1, m + 1):
                for j in range(1, n + 1):
                    if str1[i - 1] == str2[j - 1]:
                        dp[i][j] = dp[i - 1][j - 1] + 1
                        rec('equal', dp, i, j)
                    else:
                        dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
                        rec('other', dp, i, j)

            result = []
            r, c = m, n
            rec('filled', dp, r, c)
            while r > 0 and c > 0:
                if str1[r - 1] == str2[c - 1]:
                    result.append(str1[r - 1])
                    rec('both', dp, r, c, result)
                    r -= 1; c -= 1
                elif dp[r - 1][c] > dp[r][c - 1]:
                    result.append(str1[r - 1])
                    rec('up', dp, r, c, result)
                    r -= 1
                else:
                    result.append(str2[c - 1])
                    rec('left', dp, r, c, result)
                    c -= 1
            while r > 0:
                result.append(str1[r - 1]); r -= 1
                rec('rest', dp, r + 1, c, result, word='str1')
            while c > 0:
                result.append(str2[c - 1]); c -= 1
                rec('rest', dp, r, c + 1, result, word='str2')
            try:                                                 # so the step is tied to the return line
                return ''.join(reversed(result))
            finally:
                rec('done', dp, 0, 0, result)

    got = Solution().shortestCommonSupersequence(str1, str2)
    assert fits(str1, got) and fits(str2, got) and len(got) == by_steps(str1, str2)
    return events


def words(e, str1, str2, notes, seen):
    k, r, c, dp = e['kind'], e['r'], e['c'], e['dp']
    fill = k in ('equal', 'other')
    note = (notes or {}).get(k) or (notes or {}).get(('fill' if fill else 'back', r, c) if k not in ('start', 'filled', 'done') else None, '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return ("How many letters can the two words share, if you keep their order?",
                note or "Each shared letter has to be written only once. The table answers this for all beginnings of the words.", KEY if note else 2.8)
    if k == 'filled':
        m, n, s = len(str1), len(str2), dp[-1][-1]
        return (f"They share {s}. So {m} plus {n} letters, minus {s}, makes {m + n - s}. That's the length.",
                note or "Now walk back from the last box, and write the word from its end to its beginning.", KEY)
    if k == 'done':
        return (f"Now read it from the front: {e['out']}. That's {len(e['out'])} letters.",
                note or "Leave some letters out and you get the one word, leave others out and you get the other.", END)
    if k == 'rest':
        own = str1[r-1] if e['word'] == 'str1' else str2[c-1]
        return f"The other word is used up. The {own} of {e['word']} is still left, so write it in front.", note, KEY if note else 2.2
    x, y = str1[r-1], str2[c-1]
    if k == 'equal':
        return (f"{x} and {y} are equal, so they can be shared. {dp[r-1][c-1]} before, plus 1, makes {dp[r][c]}.",
                note or ("We count on from the box up and to the left, where neither of the two is used yet." if first else ''), KEY if note else 2.4 if first else 1.6)
    up, left = dp[r-1][c], dp[r][c-1]
    if k == 'other':
        head = f"{x} and {y} are different. " + (f"Both neighbors say {up}, so it stays at {up}." if up == left else f"Keep the larger neighbor, {max(up, left)}.")
        return head, note or ("One of the two letters can't be shared here." if first else ''), KEY if note else 1.6 if first else 0.8
    if k == 'both':
        return (f"Both words end in {x}. Write one {x}, and it counts for both.",
                note or ("Cross it off in both words, and go up and to the left." if first else ''), KEY if note or first else STEP)
    if k == 'up':
        return (f"{x} and {y} are different. Without the {x}, they still share {up}. Without the {y}, only {left}.",
                note or f"So the {x} isn't one of the shared letters. Write it, and cross it off in str1.", KEY)
    head = f"{x} and {y} are different. Without the {x}, they share {up}. Without the {y}, " + (f"it's {left} as well." if up == left else f"it's still {left}.")
    return head, note or (f"It doesn't matter then. This code writes the {y} of str2." if up == left else f"So the {y} isn't one of the shared letters. Write it, and cross it off in str2."), KEY if note or up != left else 2.2


def build(str1, str2, subtitle, notes=None):
    sc = Scene('#1092 Shortest Common Supersequence', subtitle, side_width=300)
    m, n = len(str1), len(str2)
    seen, path = set(), []
    for e in trace(str1, str2):
        k, r, c, dp = e['kind'], e['r'], e['c'], e['dp']
        fill = k in ('equal', 'other')
        full = k not in ('start', 'equal', 'other')
        shown = [[v if full or x == 0 or y == 0 or (x, y) <= (r, c) else None for y, v in enumerate(row)] for x, row in enumerate(dp)]
        styles = {(x, y): 'muted' for x in range(m + 1) for y in range(n + 1) if x == 0 or y == 0}
        a = {i: 'plain' if k == 'start' else 'window' if i < r else 'muted' for i in range(m)}
        b = {j: 'plain' if k == 'start' else 'window' if j < c else 'muted' for j in range(n)}
        rings = []
        if fill:
            a[r-1] = b[c-1] = 'active'
            styles[(r, c)] = 'active'
            styles.update({(r-1, c-1): 'good'} if k == 'equal' else {(r-1, c): 'window', (r, c-1): 'window'})
        elif full:
            styles.update({p: 'gold' for p in path})
            if k in ('both', 'up', 'left', 'rest'):
                path.append((r, c))
                styles[(r, c)] = 'active'
                if k in ('up', 'left'):
                    styles.update({(r-1, c): 'window', (r, c-1): 'window'})
                    rings = [((r-1, c) if k == 'up' else (r, c-1), style('good')[1])]
                if k in ('both', 'up') or e.get('word') == 'str1':
                    a[r-1] = 'good' if k == 'both' else 'active'
                if k in ('both', 'left') or e.get('word') == 'str2':
                    b[c-1] = 'good' if k == 'both' else 'active'
            elif k == 'filled':
                styles[(m, n)] = 'active'
        both = Words([ArrayView(list(str1), a, title='str1', indices=False, cell=44), ArrayView(list(str2), b, title='str2', indices=False, cell=44)])
        row, st = ['?'], {0: 'muted'}
        if full:
            size, out = m + n - dp[-1][-1], e['out']
            row = [None] * (size - len(out)) + list(out)
            st = {i: 'good' if v else 'plain' for i, v in enumerate(row)}
            if k not in ('filled', 'done'):
                st[size - len(out)] = 'active'
        table = DPTableView(shown, row_labels=['-'] + list(str1), col_labels=['-'] + list(str2), styles=styles, rings=rings,
                            title='Shared letters (str1 down, str2 across)', max_cell=54, font=18)
        views = [ArrayView(row, st, title='new word', indices=False, cell=46), table]
        cap, sub, hold = words(e, str1, str2, notes, seen)
        counters = {'length': len(e['out'])} if full else {'shared': dp[r][c]}
        lg = [(ACTIVE, 'looked at now'), (style('window')[1], 'neighbors, still in play'), (style('gold')[1], 'the way back')] if full else [
            (ACTIVE, 'compared now'), (style('window')[1], 'in play'), (style('good')[1], 'counted on from here')]
        sc.frame(views, cap, sub, hold, side=both, counters=counters, legend=lg)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, b, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        for f in (glue, share_at_once):
            got = f(a, b)
            assert fits(a, got) and fits(b, got) and len(got) == want == by_steps(a, b)
    a, b = HARD_GLUE
    assert by_steps(a, b) == 6 and len(glue(a, b)) == 9
    a, b = HARD_GREEDY
    assert by_steps(a, b) == 6 and share_at_once(a, b) == 'tonestone'
    return [
        (build(*HARD_GLUE, 'Hard example: str1 = brace, str2 = bake. The shared letters are spread out. Answer: 6 letters.', NOTES_GLUE),
         "Look for an end of one word that's the beginning of the other, and glue them together there. That passes both of LeetCode's examples. Here, nothing "
         "overlaps, so you'd write all 9 letters. But the words share b, a and e, and 6 letters are enough."),
        (build(*HARD_GREEDY, 'Hard example: str1 = stone, str2 = tones. The s has moved from the front to the back. Answer: 6 letters.', NOTES_GREEDY),
         "Go through the first word, and share each letter with the next equal one in the second word. That passes both examples too. Here, the s takes the last "
         "letter of tones, and nothing else can be shared. You'd get tonestone, with 9 letters. The answer has 6: stones."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'LeetCode example 1: str1 = abac, str2 = cab')
    finish(sc, 1092, "Watch the way back through the table: a letter that both words share is written once, and every other letter is written on its own.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
