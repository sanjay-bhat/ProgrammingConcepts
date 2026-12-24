#!/usr/bin/env python3
"""#1105 Filling Bookcase Shelves: which books stand on the last shelf?

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The bookcase is drawn to scale: one box per unit of width and height.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([[1, 1], [2, 3], [2, 3], [1, 1], [1, 1], [1, 1], [1, 2]], 4)     # LeetCode example 1
SAMPLES = [(*MAIN, 6), ([[1, 3], [2, 4], [3, 2]], 6, 4)]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (i, j) or 'start' / 'done', and hold the frame.
# 1) Filling the shelves from the back, each one as full as possible (from the front fails example 1 already).
HARD_FULL = ([[3, 1], [1, 4], [2, 4], [2, 1]], 4)
NOTES_FULL = {
    'start': "Two tall books in the middle. They should share a shelf, but both of them also fit beside a neighbor.",
    (3, 2): "The two tall books together: the shelf is 4 high only once. Book 1 stays alone above them.",
    (4, 3): "This shelf is as full as it can be, 4 wide. But one tall book is still on the shelf above, so it's 8.",
    'done': "Fill each shelf as far as you can, from the front or from the back, and the tall books get separated. Then it's 8.",
}
# 2) Sorting the books by height first.
HARD_SORT = ([[1, 3], [2, 1], [1, 3], [1, 1], [1, 3]], 3)
NOTES_SORT = {
    'start': "Three tall books, and all three would fit on one shelf. But there are small ones between them.",
    (5, 3): "Two tall books share this shelf. The third one can't join them, because book 2 stands in between and is too wide.",
    'done': "Sort the books by height, and you'd get 4: all tall ones on one shelf. But the order isn't yours to change.",
}


def by_cutting(books, wide):
    """The slow, certain answer: try every way of cutting the row of books into shelves."""
    n, best = len(books), 10 ** 9
    for mask in range(1 << (n - 1)):
        cuts = [0] + [i for i in range(1, n) if mask >> (i - 1) & 1] + [n]
        shelves = [books[a:b] for a, b in zip(cuts, cuts[1:])]
        if all(sum(w for w, _ in s) <= wide for s in shelves):
            best = min(best, sum(max(h for _, h in s) for s in shelves))
    return best


def fill_up(books, wide):
    """Each shelf as full as possible, one book after the other."""
    total = width = height = 0
    for w, h in books:
        if width + w > wide:
            total, width, height = total + height, 0, 0
        width, height = width + w, max(height, h)
    return total + height


def from_the_back(books, wide):
    """First attempt 1."""
    return fill_up(books[::-1], wide)


def sorted_by_height(books, wide):
    """First attempt 2."""
    return fill_up(sorted(books, key=lambda b: (-b[1], -b[0])), wide)


def trace(books, shelfWidth):
    events = []
    ways = {0: []}                                               # recorder only: the shelves behind each dp entry

    def rec(kind, dp, i=0, j=0, width=0, high=0, before=None):
        events.append(dict(kind=kind, dp=list(dp), i=i, j=j, width=width, high=high, before=before, ways=dict(ways)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minHeightShelves(self, books: list[list[int]], shelfWidth: int) -> int:
            n = len(books)
            dp = [float('inf')] * (n + 1)
            dp[0] = 0
            rec('start', dp)

            for i in range(1, n + 1):
                width = 0
                max_height = 0
                for j in range(i, 0, -1):
                    width += books[j - 1][0]
                    if width > shelfWidth:
                        rec('full', dp, i, j, width, max_height)
                        break
                    max_height = max(max_height, books[j - 1][1])
                    before = dp[i]
                    dp[i] = min(dp[i], dp[j - 1] + max_height)
                    if dp[i] < before:
                        ways[i] = ways[j - 1] + [(j - 1, i)]
                    rec('try', dp, i, j, width, max_height, before)

            try:                                                 # so the step is tied to the return line
                return dp[n]
            finally:
                rec('done', dp, n)

    assert Solution().minHeightShelves(books, shelfWidth) == by_cutting(books, shelfWidth)
    return events


def words(e, books, wide, notes, seen):
    k, i, j, dp = e['kind'], e['i'], e['j'], e['dp']
    note = (notes or {}).get((i, j) if k == 'try' else k, '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return (f"The books keep their order, and each shelf is {wide} wide. How low can the bookcase be?",
                note or "Add the books one by one, and always ask: which books stand on the last shelf?", KEY if note else 2.8)
    if k == 'done':
        return (f"All {len(books)} books fit into a height of {dp[-1]}.",
                note or f"That's {len(e['ways'][i])} shelves, with {' plus '.join(str(max(h for _, h in books[a:b])) for a, b in e['ways'][i])}.", END)
    if k == 'full':
        return (f"Book {j} doesn't fit there any more: that would be {e['width']} wide. So for {i} books, the best is {dp[i]}.",
                "Books further to the front can't jump over it, so we can stop here." if first else '', 2.2 if first else 1.4)
    front, h = dp[j - 1], e['high']
    total = front + h
    if j == i:
        head = f"Book {i} alone on the last shelf: {h} high. " + (f"With {front} for the books before, that's {total}." if i > 1 else "Nothing comes before.")
        return head, note, KEY if note else 1.6
    top = f"plus {front} above it, makes {total}" if front else "and there's nothing above it"
    head = f"Take book {j} down to it as well. The shelf is {h} high, {top}."
    if total < e['before']:
        why, big = f"Better than {e['before']}, so {total} is the new best for {i} books.", e['before'] - total > 1 and 'better' not in seen
        seen.add('better') if big else None
        return head, note or why, KEY if note or big else 1.9
    if total == e['before']:
        return head, note or "That's just as good, so nothing changes.", KEY if note else 1.5
    big = 'worse' not in seen
    seen.add('worse')
    return head, note or f"That's worse than {e['before']}. A fuller shelf isn't always better.", KEY if note or big else 1.6


def bookcase(books, shelves, wide, rows):
    """One box per unit. Each book has its own color and stands on the floor of its shelf."""
    cells = [[{'style': 'plain'} for _ in range(wide)] for _ in range(rows)]
    y = 0
    for a, b in shelves:
        high, x = max(h for _, h in books[a:b]), 0
        for r in range(y, y + high):
            for c in range(wide):
                cells[r][c] = {'style': 'muted'}
        for q in range(a, b):
            w, h = books[q]
            for r in range(y + high - h, y + high):
                for c in range(x, x + w):
                    cells[r][c] = {'style': f'region{q}'}
            x += w
        y += high
    return GridView(cells, indices=False, cell=24)


def build(books, wide, subtitle, notes=None):
    sc = Scene('#1105 Filling Bookcase Shelves', subtitle, side_width=260)
    legend = [(style('window')[1], 'the bracket: books on the last shelf'), (ACTIVE, 'being worked out'), (FAINT, 'grey: empty space on a shelf')]
    n, seen, tries = len(books), set(), []
    events = trace(books, wide)
    high = lambda s: sum(max(h for _, h in books[a:b]) for a, b in s)
    drawn = [e['ways'][e['j'] - 1] + [(e['j'] - 1, e['i'])] if e['kind'] == 'try' else e['ways'].get(e['i'], []) for e in events]
    rows = max(high(s) for s in drawn)
    for e, shelves in zip(events, drawn):
        k, i, j, dp = e['kind'], e['i'], e['j'], e['dp']
        if k == 'try':
            if j == i:
                tries = []
            tries.append((f'{j} to {i}' if j < i else f'{i}', f"{e['high']} + {dp[j - 1]} = {dp[j - 1] + e['high']}", dp[j - 1] + e['high']))
        elif k != 'full':
            tries = []
        st = {q: f'region{q}' if q < i or k == 'done' else 'plain' for q in range(n)}
        dst = {i: 'active'} if k != 'done' else {n: 'good'}
        if k == 'try':
            dst[j - 1] = 'window'
        if k == 'full':
            st[j - 1] = 'bad'
        row = ArrayView([f'{w}x{h}' for w, h in books], st, title='books', indices=False, cell=46, window=(j - 1, i - 1) if k == 'try' else (j, i - 1) if k == 'full' else None)
        line = ArrayView([v if v < float('inf') else None for v in dp], dst, title='best ', cell=46)
        best = min(t[2] for t in tries) if tries else None
        cap, sub, hold = words(e, books, wide, notes, seen)
        sc.frame([row, bookcase(books, shelves, wide, rows), line], cap, sub, hold,
                 side=MapView([(a, b, 'good' if t == best else None) for a, b, t in tries], f'First {i} books' if tries else 'Last shelf',
                              headers=('last shelf', 'height + before'), empty='(done)' if k == 'done' else '(none yet)'),
                 counters={'height': high(shelves)}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for books, wide, want in SAMPLES:                           # both first attempts pass LeetCode's examples
        assert by_cutting(books, wide) == from_the_back(books, wide) == sorted_by_height(books, wide) == want
    assert fill_up(*MAIN) == 8                                  # from the front, example 1 already says no
    assert by_cutting(*HARD_FULL) == 6 and from_the_back(*HARD_FULL) == fill_up(*HARD_FULL) == 8
    assert by_cutting(*HARD_SORT) == 6 and sorted_by_height(*HARD_SORT) == 4
    return [
        (build(*HARD_FULL, 'Hard example: books = [[3,1],[1,4],[2,4],[2,1]], shelfWidth = 4. Answer: 6.', NOTES_FULL),
         "Start with the last book, and fill each shelf as far as it goes. That passes both of LeetCode's examples. Here, it separates the two tall books, and "
         "so does filling from the front. Both give 8. If the tall books share the middle shelf, it's 1 + 4 + 1, so 6."),
        (build(*HARD_SORT, 'Hard example: books = [[1,3],[2,1],[1,3],[1,1],[1,3]], shelfWidth = 3. Answer: 6.', NOTES_SORT),
         "Sort the books by height, so that the tall ones stand together. That passes both of LeetCode's examples too. But the books have to stay in their order. "
         "Here, sorting gives 4, and that's a bookcase you're not allowed to build. The answer is 6."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'LeetCode example 1: books = [[1,1],[2,3],[2,3],[1,1],[1,1],[1,1],[1,2]], shelfWidth = 4')
    finish(sc, 1105, "Watch book 3: book 2 leaves the first shelf and joins it, although there was room above. That saves a whole tall shelf.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
