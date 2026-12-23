#!/usr/bin/env python3
"""#433 Minimum Genetic Mutation: breadth-first search over the genes in the bank, one mutation per round.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# (start, end, bank), and where each gene is drawn: the start first, then the bank in its order
SAMPLE = ('AACCGGTT', 'AAACGGTA', ['AACCGGTA', 'AACCGCTA', 'AAACGGTA'])             # LeetCode example 2
SAMPLE_AT = [(0, .5), (.42, .5), (.9, .05), (.9, .95)]
SAMPLES = [(('AACCGGTT', 'AACCGGTA', ['AACCGGTA']), 1), (SAMPLE, 2)]

# Hard examples (interactive page only), each breaking first attempts that pass both samples.
# Notes are keyed by (kind, gene, other gene), (kind, gene) or kind, replace the second caption line and hold the frame.
# 1) Counting the letters that differ, or only ever moving closer to the end.
DETOUR = ('AACCGGTT', 'AACCGGAA', ['AACCGGTC', 'CACCGGTT', 'AACCGCTC', 'CACCGGAT', 'CACCGGAA', 'AACCGGAA'])
DETOUR_AT = [(0, .5), (.25, .97), (.25, .03), (.52, .97), (.52, .03), (.79, .03), (1, .5)]
NOTES_DETOUR = {
    'start': "The start and the end differ in two letters. But the genes between them aren't in the bank, so it can't be done in two.",
    ('join', 'S', '2'): "This changes the first letter, which was already right. If you only accept steps that get closer, you're stuck here.",
    ('join', '4', '5'): "Now the last two letters are right, but the first one is still wrong.",
    'found': "The last step changes the first letter back. Counting different letters would've said 2.",
}
# 2) Following one path to the end, or counting one mutation for every gene taken out.
SHORTCUT = ('AACCGGTT', 'AACCAGAA', ['AACCGTTT', 'AACCAGAA', 'AACCGGTG', 'AACCCGTT', 'AACCCGTG', 'AACCAGTA', 'AACCAGTT'])
SHORTCUT_AT = [(0, .45), (.2, .02), (1, .45), (.2, .98), (.38, .6), (.6, .98), (.8, .05), (.56, .02)]
NOTES_SHORTCUT = {
    ('join', 'S', '6'): "Four genes are one step away, and all of them wait their turn. Following only the first good one could lead you a long way round.",
    ('pop', '3'): "This is the third gene of round 2. It's still the second mutation, so the count stays at 2.",
    ('used', '4', '3'): "A path that goes 2, 4, 3, 6, 5 gets to the end as well, but with 6 mutations.",
    'found': "Seven genes were taken out, but only three rounds were needed. And the first path you find by going deep has 6 steps.",
}


def differ(a, b):
    return sum(x != y for x, y in zip(a, b))


def shortest(start, end, bank):
    """The answer worked out another way: keep improving every distance until nothing changes."""
    dist = {g: 99 for g in bank}
    dist[start] = 0
    for _ in dist:
        for a in dist:
            for b in dist:
                if differ(a, b) == 1:
                    dist[b] = min(dist[b], dist[a] + 1)
    return dist[end] if dist.get(end, 99) < 99 else -1


def count_letters(start, end, bank):
    """The first attempt that counts the letters that differ."""
    return differ(start, end) if end in bank else -1


def only_closer(start, end, bank):
    """The first attempt that refuses a mutation unless it gets closer to the end."""
    queue, seen = deque([(start, 0)]), {start}
    while queue:
        gene, n = queue.popleft()
        if gene == end:
            return n
        for other in bank:
            if other not in seen and differ(gene, other) == 1 and differ(other, end) < differ(gene, end):
                seen.add(other)
                queue.append((other, n + 1))
    return -1


def deep_first(start, end, bank):
    """The first attempt that follows one path as far as it goes, and returns the first one that gets there."""
    seen = {start}

    def go(gene, n):
        if gene == end:
            return n
        for other in bank:
            if other not in seen and differ(gene, other) == 1:
                seen.add(other)
                found = go(other, n + 1)
                if found != -1:
                    return found
        return -1
    return go(start, 0)


def count_every_gene(start, end, bank):
    """The first attempt that adds a mutation for every gene it takes out, and not for every round."""
    queue, seen, mutations = deque([start]), {start}, 0
    while queue:
        gene = queue.popleft()
        mutations += 1
        for other in bank:
            if other not in seen and differ(gene, other) == 1:
                if other == end:
                    return mutations
                seen.add(other)
                queue.append(other)
    return -1


def trace(startGene, endGene, bank):
    events, out = [], []
    rounds = {startGene: 0}

    def set(genes):                             # the bank in a fixed order, so the pictures are the same in every run
        return dict.fromkeys(genes)

    def rec(kind, queue, mutations, current=None, nxt=None):
        events.append(dict(kind=kind, queue=list(queue), mutations=mutations, current=current, nxt=nxt,
                           rounds=dict(rounds), done=list(out)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minMutation(self, startGene, endGene, bank):
            if startGene == endGene:
                return 0
            bank_set = set(bank)
            if endGene not in bank_set:
                return -1

            queue = deque([startGene])
            visited = {startGene}
            mutations = 0
            rec('start', queue, mutations)

            while queue:
                mutations += 1
                rec('round', queue, mutations)
                for _ in range(len(queue)):
                    current = queue.popleft()
                    rec('pop', queue, mutations, current)
                    for nxt in bank_set:
                        if nxt == current:                      # display only: comparing a gene with itself isn't worth a step
                            continue
                        if nxt not in visited and sum(a != b for a, b in zip(current, nxt)) == 1:
                            if nxt == endGene:
                                rounds[nxt] = mutations         # display only
                                rec('found', queue, mutations, current, nxt)
                                return mutations
                            visited.add(nxt)
                            queue.append(nxt)
                            rounds[nxt] = mutations             # display only
                            rec('join', queue, mutations, current, nxt)
                        else:                                   # display only
                            rec('used' if nxt in visited else 'far', queue, mutations, current, nxt)
                    out.append(current)                         # display only
            return -1

    assert Solution().minMutation(startGene, endGene, bank) == shortest(startGene, endGene, bank)
    return events


def build(problem, places, subtitle, notes=None):
    start, end, bank = problem
    genes = [start] + bank
    between = [g for g in bank if g != end]
    name = {start: 'S', **{g: str(i) for i, g in enumerate(between, 1)}, end: 'E'}
    called = {g: 'the start' if g == start else 'the end' if g == end else f'gene {name[g]}' for g in genes}
    at = {name[g]: xy for g, xy in zip(genes, places)}
    edges = [(name[a], name[b]) for i, a in enumerate(genes) for b in genes[i + 1:] if differ(a, b) == 1]
    notes_of = notes or {}
    sc = Scene('#433 Minimum Genetic Mutation', subtitle, side_width=250)
    legend = [(ACTIVE, 'taken out now'), (CURSOR, 'compared with it'), ('#9aa3b2', 'line: one letter apart')]
    for e in trace(*problem):
        k, cur, nxt, m = e['kind'], e['current'], e['nxt'], e['mutations']
        note = (notes_of.get((k, name.get(cur), name.get(nxt))) or notes_of.get((k, name.get(cur))) or notes_of.get(k))
        hold = KEY if note else STEP
        if k == 'start':
            cap, sub = ("Put the start in the queue. Each line joins two genes that differ in one letter.",
                        note or "We're looking for the fewest lines from S to E.")
        elif k == 'round':
            size = len(e['queue'])
            what = "gene, the start" if m == 1 else "gene" if size == 1 else "genes"
            cap, sub = (f"Round {m}. The queue holds {size} {what}.",
                        f"Everything we reach in this round takes {m} mutation{'s' if m > 1 else ''}.")
        elif k == 'pop':
            cap, sub, hold = f"Take out {called[cur]} and compare it with the genes in the bank.", note or '', KEY if note else 1.0
        elif k == 'far':
            cap, sub, hold = f"{called[nxt].capitalize()} differs in {differ(cur, nxt)} letters. That's more than one mutation, so skip it.", note or '', KEY if note else 0.8
        elif k == 'used':
            cap, sub, hold = f"{called[nxt].capitalize()} was reached before, so skip it.", note or '', KEY if note else 0.8
        elif k == 'join':
            cap, sub = (f"{called[nxt].capitalize()} differs in one letter, and it's new. It joins the queue.",
                        note or f"It takes {m} mutation{'s' if m > 1 else ''} to get here.")
        else:
            cap, sub = (f"The end differs in one letter. We've reached it in round {m}, so the answer is {m}.",
                        note or "Every gene that takes fewer mutations was looked at before. So there can't be a shorter way.")
            hold = END
        if notes is None and k == 'join':
            hold = KEY
            sub = "It takes 1 mutation to get here. It has to wait until round 1 is over." if m == 1 else sub
        styles = {name[g]: f'region{[0, 2, 3, 4, 5][r % 5]}' for g, r in e['rounds'].items()}
        rings, lines = [], {}
        if cur:
            rings.append((name[cur], ACTIVE))
        if nxt:
            rings.append((name[nxt], CURSOR))
            if differ(cur, nxt) == 1:
                lines[(name[cur], name[nxt])] = 'muted' if k == 'used' else 'good'
        if k == 'found':
            styles['E'] = 'good'
        main = [GraphView(at, edges, styles=styles, edge_styles=lines, rings=rings, height=170,
                          labels={name[g]: f'round {r}' for g, r in e['rounds'].items() if r}),
                QueueView([name[g] for g in e['queue']], 'Queue')]
        if nxt:
            diff = [i for i in range(8) if cur[i] != nxt[i]]
            mark = 'good' if len(diff) == 1 else 'bad'
            main += [ArrayView(list(cur), title=f'{name[cur]}:', indices=False, cell=34, styles={i: mark for i in diff}),
                     ArrayView(list(nxt), title=f'{name[nxt]}:', indices=False, cell=34, styles={i: mark for i in diff})]
        rows = [(name[g], g, 'good' if g == end else 'active' if g == cur else 'muted' if g in e['done'] else None) for g in genes]
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'The genes', headers=('name', 'letters')),
                 counters={'answer' if k == 'found' else 'round': m or '-'}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    slips = (count_letters, only_closer, deep_first, count_every_gene)
    for args, want in SAMPLES:                                  # all four pass both samples
        assert shortest(*args) == want and all(slip(*args) == want for slip in slips)
    assert shortest(*DETOUR) == 4 and count_letters(*DETOUR) == 2 and only_closer(*DETOUR) == -1
    assert shortest(*SHORTCUT) == 3 and deep_first(*SHORTCUT) == 6 and count_every_gene(*SHORTCUT) == 7
    return [
        (build(DETOUR, DETOUR_AT, 'Hard example: only two letters differ, but the direct way is closed.', NOTES_DETOUR),
         "The start and the end differ in two letters, but the bank forces a detour through a letter that was already right. Counting "
         "letters gives 2, and only moving closer gives -1. The answer is 4."),
        (build(SHORTCUT, SHORTCUT_AT, 'Hard example: a long way and a short way to the same gene.', NOTES_SHORTCUT),
         "There's a long way round and a short way. Following one path as far as it goes finds 6 mutations, and counting every gene you "
         "take out gives 7. The answer is 3."),
    ]


def main():
    args = cli()
    sc = build(SAMPLE, SAMPLE_AT, 'Change one letter at a time. Every gene on the way has to be in the bank.')
    finish(sc, 433, "Watch gene 1 join the queue: it's the only gene one letter away from the start, so every way to the end goes through it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
