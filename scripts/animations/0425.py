#!/usr/bin/env python3
"""#425 Word Squares: the rows above give the first letters of the next one.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import defaultdict
from itertools import product
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ['area', 'lead', 'wall', 'lady', 'ball']                 # LeetCode example 1
SAMPLES = [MAIN, ['abat', 'baba', 'atan', 'atal']]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (the square so far, step) or 'done', and hold the frame.
# 1) A map that only knows the first two letters.
HARD_LANE = ['ball', 'area', 'lead', 'lady', 'lane']
NOTES_LANE = {
    ('ball area lead', 'look'): "Look up la only, and you'd get lane as well. But the third letter has to be a d.",
    'done': "Check two letters only, and you'd also get ball, area, lead, lane. Its last column is l, a, d, e, and that's no row.",
}
# 2) Treating two squares with the same words as one.
HARD_SAME = ['dad', 'ada', 'add']
NOTES_SAME = {
    ('ada dad ada', 'full'): "The same two words as in the first square, but in other rows. It's a different square.",
    ('ada dad', 'look'): "Two words fit here, so this place gives two squares.",
    'done': "Keep only one square for each set of words, and you'd get 2.",
}


def by_trying(words):
    """The slow, certain answer: any word in any row, checked at the end."""
    n = len(words[0])
    return sorted(s for s in product(words, repeat=n) if all(s[i][j] == s[j][i] for i in range(n) for j in range(n)))


def two_letters(words):
    """First attempt 1: only the first two letters are looked up."""
    n, out = len(words[0]), []

    def go(square):
        if len(square) == n:
            out.append(tuple(square))
            return
        want = ''.join(w[len(square)] for w in square)[:2]
        for w in words:
            if w.startswith(want):
                go(square + [w])
    go([])
    return sorted(out)


def one_per_set(words):
    """First attempt 2: squares with the same words are thrown away as duplicates."""
    return sorted({frozenset(s): s for s in reversed(by_trying(words))}.values())


def trace(words):
    events = []
    levels = []                                                 # (row, beginning, words that fit) for every open row

    def rec(kind, square, found, **kw):
        events.append(dict(kind=kind, square=list(square), found=[list(s) for s in found], levels=list(levels), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def wordSquares(self, words):
            n = len(words[0])
            prefix_map = defaultdict(list)
            for w in words:
                for i in range(n + 1):
                    prefix_map[w[:i]].append(w)

            result = []
            rec('start', [], result)

            def backtrack(square):
                row = len(square)
                if row == n:
                    result.append(list(square))
                    rec('full', square, result)
                    return
                prefix = ''.join(square[i][row] for i in range(row))
                fits = prefix_map[prefix]
                levels.append((row, prefix, list(fits)))
                rec('look', square, result, prefix=prefix, fits=list(fits))
                for w in prefix_map[prefix]:
                    square.append(w)
                    rec('put', square, result, word=w)
                    backtrack(square)
                    square.pop()
                    rec('out', square, result, word=w)
                levels.pop()

            backtrack([])
            rec('done', [], result)
            return result

    assert sorted(map(tuple, Solution().wordSquares(words))) == by_trying(words)
    return events


def spell(text):
    return ', '.join(text)


def build(words, subtitle, notes=None):
    n = len(words[0])
    sc = Scene('#425 Word Squares: the next row has already begun', subtitle, side_width=300)
    legend = [(style('window')[1], 'given by the rows above'), (style('gold')[1], 'word just put in'),
              (style('good')[1], 'square is right'), (style('bad')[1], 'no word begins like this')]
    seen = set()
    events = trace(words)
    for x, e in enumerate(events):
        k, square = e['kind'], e['square']
        if k == 'out' and events[x + 1]['kind'] in ('out', 'done'):     # several rows in a row: show them as one step
            continue
        row = len(square)
        note = (notes or {}).get('done' if k == 'done' else (' '.join(square), k), '')
        first = k not in seen
        seen.add(k)
        cells = [list(w) for w in square] + [[''] * n for _ in range(n - row)]
        cs = {}
        for r in range(row):
            for c in range(n):
                cs[(r, c)] = 'good' if k == 'full' else 'gold' if k == 'put' and r == row - 1 else 'plain'
        for r in range(row, n):
            for c in range(n):
                cs[(r, c)] = 'muted'
        rings = []
        if k == 'look' and row:
            for c, ch in enumerate(e['prefix']):
                cells[row][c] = ch
                cs[(row, c)] = 'window' if e['fits'] else 'bad'
                cs[(c, row)] = 'window' if e['fits'] else 'bad'
        if k == 'done':
            cells = [list(w) for w in e['found'][-1]]           # the last square found stays in view
            cs = {(r, c): 'good' for r in range(n) for c in range(n)}
        side = []
        for r, p, fits in e['levels']:
            text = f'all {len(fits)} words' if r == 0 else ' '.join(fits) or 'none'
            side.append((f'{r}: {p}' if r else '0: any', text, 'bad' if not fits else 'active' if r == e['levels'][-1][0] else 'plain'))
        if k == 'start':
            cap, sub, hold = ("Row 0 must read like column 0, row 1 like column 1, and so on.",
                              "Build it row by row, and prepare a map: which words begin with these letters?", 3.0)
        elif k == 'look' and row == 0:
            cap, sub, hold = "The first row can be any word.", '', 1.4
        elif k == 'look':
            col = f"Column {row} already has {spell(e['prefix'])}."
            if e['fits']:
                cap = f"{col} So row {row} begins like that too: {' or '.join(e['fits'])}."
                two = 'two' not in seen and row > 1
                if two:
                    seen.add('two')
                sub = note or ("One lookup in the map gives the words that fit." if 'one' not in seen else '')
                seen.add('one')
                hold = KEY if note or two else 1.7
            else:
                cap = f"{col} No word begins like that."
                fail = 'fail' not in seen
                seen.add('fail')
                sub = note or ("There's no need to fill in the rest. Go back." if fail else '')
                hold = KEY if note or fail else 1.5
        elif k == 'put':
            cap, sub, hold = f"Put {e['word']} into row {row - 1}.", note, KEY if note else 0.8
        elif k == 'full':
            cap = "All the rows are in, and it's a word square. Save a copy."
            sub, hold = note or ("Nothing has to be checked. Each row was chosen to fit the columns." if first else ''), KEY if note or first else 1.7
        elif k == 'out':
            nxt = events[x + 1]
            cap = (f"Take the words out again, back to row {row}, and try the next one there." if x and events[x - 1]['kind'] == 'out'
                   else f"Take {e['word']} out of row {row} again, and try the next one there.")
            sub, hold = note, KEY if note else 0.8
            assert nxt['kind'] == 'put'
        else:
            m = len(e['found'])
            cap, sub, hold = f"Every start has been tried. There {'is 1 word square' if m == 1 else f'are {m} word squares'}.", note or "Most starts ended after a row or two. That's what makes it fast.", END
        used = set(square) if k != 'done' else set()
        main = [ChipsView([(w, 'gold' if w in used else 'plain') for w in words]),
                DPTableView(cells, styles=cs, rings=rings, max_cell=42, gap=5, col_labels=[str(c) for c in range(n)], row_labels=[str(r) for r in range(n)]),
                TextView([], title='Squares found'), ChipsView([(' '.join(s), 'good') for s in e['found']])]
        sc.frame(main, cap, sub, hold, side=MapView(side, 'Open rows', headers=('row: begins with', 'words that fit'),
                                                    empty='(no open row)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for words in SAMPLES:                                       # both first attempts pass LeetCode's examples
        assert two_letters(words) == one_per_set(words) == by_trying(words) and len(by_trying(words)) == 2
    assert by_trying(HARD_LANE) == [('ball', 'area', 'lead', 'lady')]
    assert two_letters(HARD_LANE) == [('ball', 'area', 'lead', 'lady'), ('ball', 'area', 'lead', 'lane')]
    assert len(by_trying(HARD_SAME)) == 3 and len(one_per_set(HARD_SAME)) == 2
    return [
        (build(HARD_LANE, 'Hard example: ball, area, lead, lady, lane. The last row has to fit three letters. Answer: one square.', NOTES_LANE),
         "In LeetCode's examples, two letters are enough to find the right word. Here lady and lane both begin with la. "
         "A map that only knows two letters lets lane in and returns two squares. The answer is one, because the last row has to begin with lad."),
        (build(HARD_SAME, 'Hard example: dad, ada, add. Two different squares use the same words. Answer: 3 squares.', NOTES_SAME),
         "The squares dad, ada, dad and ada, dad, ada are made of the same two words. A version that treats them as duplicates passes "
         "LeetCode's examples, but returns 2 here. The order of the rows matters, so the answer is 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'words = ' + ', '.join(MAIN))
    finish(sc, 425, "Watch the blue letters: the rows above write the beginning of the next row, and a red one ends the attempt.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
