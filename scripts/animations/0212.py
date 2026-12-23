#!/usr/bin/env python3
"""#212 Word Search II: one trie for all the words, and a backtracking walk from
every square that steps down the trie as it steps across the board.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The input is LeetCode's example 1.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

BOARD = [["o", "a", "a", "n"], ["e", "t", "a", "e"], ["i", "h", "k", "r"], ["i", "f", "l", "v"]]
WORDS = ["oath", "pea", "eat", "rain"]   # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, starting square, letters
# walked) or 'begin' / 'done' and replace that frame's second caption line, or both lines
# if it's a pair (held as a KEY moment).
# 1) oat is the start of both oath and oats. Returning as soon as a word is found passes
#    both LeetCode samples and answers ["oat"] here. Answer: all three words.
HARD1 = ([["o", "a", "n"], ["e", "t", "s"], ["i", "h", "k"]], ["oat", "oath", "oats"])
HARD1_NOTES = {
    'begin': ("All three words share one path in the trie, and oat ends in the middle of it.",
              "A word can end at a node that still has children."),
    ('found', (0, 0), 'oat'): "oat is finished, but the trie goes on below it. Returning now would lose oath and oats.",
    ('found', (0, 0), 'oath'): "This word was only reachable because the walk carried on after finding oat.",
    ('restore', (0, 0), 'oath'): "Back on the t, which still has a neighbour to try. The other word goes through there.",
    ('found', (0, 0), 'oats'): "One walk, three words. The three share everything up to the t.",
    'done': "Returning as soon as a word was found would have given only oat.",
}
# 2) Two letters on four squares. ababa needs five squares, so it can't be traced, but a
#    walk that doesn't mark its squares steps back onto the first a and finds it. aba can be
#    traced many ways, so reading the word without removing it lists it 4 times. Both slips
#    pass LeetCode's samples. Answer: ["aba"].
HARD2 = ([["a", "b"], ["b", "a"]], ["aba", "ababa"])
HARD2_NOTES = {
    'begin': ("ababa has five letters and the board has four squares.",
              "It can't be traced without using a square twice, so the marks have to stop it."),
    ('found', (0, 0), 'aba'): "Three more walks on this board spell aba. The word is popped now, so none of them can add it again.",
    ('reject', (0, 0), 'abab'): "The next letter needed is an a, and there's one right here. It's the square this path started on, so it shows #.",
    ('enter', (1, 1), 'aba'): "This spells aba again. The trie node no longer holds the word, so nothing is recorded.",
    'done': "Without the marks, ababa would be here too. Without the pop, aba would be listed 4 times.",
}


class Row(View):
    """Two views side by side (board on the left, trie on the right)."""

    def __init__(self, left, right, split=0.52):
        self.left, self.right, self.split = left, right, split

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        mid = x0 + (x1 - x0) * self.split
        self.left.draw(p, (x0, y0, mid - 12, y1))
        self.right.draw(p, (mid + 12, y0, x1, y1))
        self.used = max(self.left.used, self.right.used)


def trace(board_in, words):
    board = [r[:] for r in board_in]
    events, calls, path, result = [], [], [], []
    st = {'start': None}

    def rec(kind, **kw):
        events.append(dict(kind=kind, board=[r[:] for r in board], calls=list(calls), path=list(path),
                           result=list(result), start=st['start'], **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def findWords(self, board: list[list[str]], words: list[str]) -> list[str]:
            root = {}
            for word in words:
                node = root
                for c in word:
                    node = node.setdefault(c, {})
                node['$'] = word

            m, n = len(board), len(board[0])
            result_ = result

            def dfs(i: int, j: int, node: dict) -> None:
                if i < 0 or i >= m or j < 0 or j >= n:
                    return
                c = board[i][j]
                if c not in node:
                    rec('reject', cell=(i, j), c=c, depth=len(path))
                    return
                node = node[c]
                path.append((i, j)); calls.append(''.join(board_in[a][b] for a, b in path))
                rec('enter', cell=(i, j), c=c)
                if '$' in node:
                    result_.append(node.pop('$'))
                    rec('found', cell=(i, j), word=result_[-1])
                board[i][j] = '#'
                for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    dfs(i + di, j + dj, node)
                board[i][j] = c
                path.pop(); calls.pop()
                rec('restore', cell=(i, j), c=c)

            for i in range(m):
                for j in range(n):
                    st['start'] = (i, j)
                    dfs(i, j, root)
            st['start'] = None
            return result_

    rec('begin')
    ans = Solution().findWords(board, words)
    rec('done', ans=ans)
    return events


def words(e, seen, notes=None):
    k = e['kind']
    if notes is None:
        return _words(e)
    pre = e['calls'][-1] if e['calls'] else ''
    if k == 'restore':
        c = e['cell']
        pre += e['c']
        cap, sub, hold = f"Back out of ({c[0]},{c[1]}): restore '{e['c']}' for other paths.", "", QUICK * 1.6
    elif k == 'enter' and len(pre) > 1:
        c = e['cell']
        cap, sub, hold = f"Step to ({c[0]},{c[1]}): \"{pre}\" is on a path in the trie. Mark the square and keep going.", "", STEP
    else:
        cap, sub, hold = _words(e)
    key = k if e['start'] is None else (k, e['start'], pre)
    if key in notes and key not in seen:                   # each note shows once
        if k == 'reject' and e['c'] != '#':
            return cap, sub, hold
        seen.add(key)
        note = notes[key]
        cap, sub = note if isinstance(note, tuple) else (cap, note)
        hold = END if k == 'done' else KEY
    return cap, sub, hold


def _words(e):
    k = e['kind']
    c = e.get('cell')
    if k == 'begin':
        return ("All four words go into one trie. Then start a walk from every square.",
                "Each step on the board is a step down the trie; no child means no word goes this way.", STEP)
    if k == 'reject':
        if e['depth'] == 0:
            return (f"Start at ({c[0]},{c[1]}): no word begins with '{e['c']}'. Skip it.", "", QUICK * 0.8)
        if e['c'] == '#':
            return (f"({c[0]},{c[1]}) is already on this path: not allowed twice.", "", QUICK)
        return (f"Neighbour ({c[0]},{c[1]}) is '{e['c']}': no word continues \"{e['calls'][-1]}{e['c']}\".",
                "", QUICK)
    if k == 'enter':
        pre = e['calls'][-1]
        if pre == 'eat' or (pre == 'ea' and e['start'] == (1, 3)):
            if pre == 'eat':
                return (f"({c[0]},{c[1]}) is 't' again, free now: \"eat\".",
                        "The oath walk restored this square when it backed out, so eat can use it.", KEY)
        if len(pre) == 1:
            return (f"Start at ({c[0]},{c[1]}): '{pre}' begins a word, so walk from here.", "", STEP)
        return (f"Step to ({c[0]},{c[1]}): \"{pre}\" is still the start of a word. Mark it and keep going.", "", STEP)
    if k == 'found':
        return (f"The trie node for \"{e['word']}\" holds a word: record it and pop it.",
                "Popping means a second path to the same word would find nothing to add.", KEY)
    if k == 'restore':
        if e['c'] == 't' and len(e['path']) == 2 and e['start'] == (0, 0):
            return (f"Back out of ({c[0]},{c[1]}): restore its 't'.",
                    "Without this undo, the square stays blocked and eat is never found.", KEY)
        return (f"Back out of ({c[0]},{c[1]}): restore '{e['c']}' for other paths.", "", QUICK)
    return (f"findWords returns {e['ans']}.",
            "pea never starts (no p), and rain dies after r: no a beside it.", END)


def trie_nodes(words):
    kids = {'': []}
    for w in words:
        for i in range(len(w)):
            if w[:i + 1] not in kids:
                kids[w[:i + 1]] = []
                kids[w[:i]].append(w[:i + 1])
    leaves, xs = [], {}

    def walk(p):
        if not kids[p]:
            xs[p] = len(leaves); leaves.append(p)
        else:
            for c in kids[p]:
                walk(c)
            xs[p] = (xs[kids[p][0]] + xs[kids[p][-1]]) / 2
    walk('')
    deepest = max(map(len, kids))
    pos = {p: (xs[p] / (len(leaves) - 1) if len(leaves) > 1 else len(p) / deepest, len(p) / deepest) for p in kids}
    return kids, pos


def build(BOARD, WORDS, subtitle, notes=None):
    seen = set()
    sc = Scene('#212 Word Search II: walk the board and the trie together',
               subtitle,
               side_width=270)
    legend = [(ACTIVE, 'current square'), (style('window')[1], 'on the path'), (style('good')[1], 'word found'),
              (REJECT, 'rejected')]
    kids, pos = trie_nodes(WORDS)
    edges = [(p, c) for p, cs in kids.items() for c in cs]
    for e in trace(BOARD, WORDS):
        found_cells = set()
        cells = []
        on_path = set(e['path'])
        for i, row in enumerate(e['board']):
            cells.append([])
            for j, v in enumerate(row):
                st = 'window' if (i, j) in on_path else 'plain'
                cells[-1].append({'style': st, 'label': v})
        outlines, marks = [], {}
        if e['kind'] in ('enter', 'found', 'restore'):
            outlines.append((e['cell'], ACTIVE, 5))
        if e['kind'] == 'reject':
            outlines.append((e['cell'], REJECT, 3)); marks[e['cell']] = '×'
        if e['start'] and e['kind'] != 'reject':
            pass
        grid = GridView(cells, outlines=outlines, marks=marks)
        pre = e['calls'][-1] if e['calls'] else ''
        tstyles = {w: 'good' for w in e['result']}
        for i in range(len(pre) + 1):
            if pre[:i] in kids:
                tstyles[pre[:i]] = 'window' if pre[:i] not in e['result'] else 'good'
        estyles = {(pre[:i], pre[:i + 1]): 'active' for i in range(len(pre)) if pre[:i + 1] in kids}
        rings = [(pre, ACTIVE)] if pre in kids and pre else []
        text = {p: (p[-1] if p else 'root') for p in kids}
        trie = GraphView(pos, edges, styles=tstyles, edge_styles=estyles, rings=rings, text=text, height=300)
        stack = [f'dfs{a} "{w}"' for a, w in zip(e['path'], e['calls'])]
        cap, sub, hold = words(e, seen, notes)
        sc.frame(Row(grid, trie), cap, sub, hold,
                 side=StackView(stack, 'Call stack', base='findWords', empty='(between starts)'),
                 counters={'found': ', '.join(e['result']) or 'none'}, legend=legend)
    return sc


def attempt(board, word_list, stop_at_word=False, mark=True, pop=True):
    """The notebook's search with one common slip switched on."""
    board, root, out = [r[:] for r in board], {}, []
    for w in word_list:
        node = root
        for c in w:
            node = node.setdefault(c, {})
        node['$'] = w

    def dfs(i, j, node):
        if not (0 <= i < len(board) and 0 <= j < len(board[0])) or board[i][j] not in node:
            return
        c = board[i][j]
        node = node[c]
        if '$' in node:
            out.append(node.pop('$') if pop else node['$'])
            if stop_at_word:
                return
        if mark:
            board[i][j] = '#'
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            dfs(i + di, j + dj, node)
        board[i][j] = c
    for i in range(len(board)):
        for j in range(len(board[0])):
            dfs(i, j, root)
    return out


def prove():
    """The slips pass LeetCode's samples and get the hard examples wrong."""
    answer = lambda board, word_list: trace(board, word_list)[-1]['ans']
    for board, word_list in ((BOARD, WORDS), ([["a", "b"], ["c", "d"]], ["abcb"])):
        for slip in (dict(stop_at_word=True), dict(mark=False), dict(pop=False)):
            assert attempt(board, word_list, **slip) == answer(board, word_list)
    assert sorted(answer(*HARD1)) == ["oat", "oath", "oats"] and attempt(*HARD1, stop_at_word=True) == ["oat"]
    assert answer(*HARD2) == ["aba"] and sorted(attempt(*HARD2, mark=False)) == ["aba", "ababa"]
    assert attempt(*HARD2, pop=False) == ["aba"] * 4


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    side = 'Board left, trie of all the words right. Orange: the current path. # = square in use.'
    return [(build(*HARD1, side, HARD1_NOTES),
             "oat is also the start of oath and oats. Return as soon as a word is found and both LeetCode samples "
             "pass, but here you get only oat. The answer has all three words."),
            (build(*HARD2, side, HARD2_NOTES),
             "ababa needs five squares and the board has four. Forget to mark squares and it's found anyway, by "
             "stepping back onto the first a. Forget to pop found words and aba is listed 4 times. The answer is just aba.")]


def main():
    args = cli()
    sc = build(BOARD, WORDS, 'Board left, trie of all four words right. Orange: the current path. # = square in use.')
    finish(sc, 212, "Watch the oath walk back out of (1,1) and restore its 't': a moment later the eat walk "
                    "comes through the same square and needs it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
