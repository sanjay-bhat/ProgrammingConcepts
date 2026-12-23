#!/usr/bin/env python3
"""#519 Random Flip Matrix: a list of free cells that's never built, only its exceptions are written down.

The trace comes from running the notebook's Python class with a recorder added; the algorithm
lines are unchanged. The random rolls are seeded, so every run gives the same animation.
"""
import os
import random
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# LeetCode's example. With this seed the rolls give the cells in the statement.
MAIN = (3, 1, ['flip', 'flip', 'flip', 'reset', 'flip'], 11)
ANSWERS = [[1, 0], [2, 0], [0, 0], None, [2, 0]]
# Notes are keyed by (call number, step) and hold the frame.
NOTES_MAIN = {
    (0, 'fill'): "The free cells are 0 and 2 now, and they're in slots 0 and 1. There's no gap, so the next roll hits again.",
    (1, 'take'): "The same roll as before, but a different cell. The map says that slot 1 holds cell 2 now.",
}

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's example with these rolls.
# 1) The number of the last slot is written down, not the cell that's in it.
HARD_LOOK = (2, 3, ['flip'] * 5, 35)
NOTES_LOOK = {
    (1, 'fill'): "Slot 4 was changed by the first flip. If you wrote its number, 4, then cell 4 would be free again, although it's flipped.",
    (3, 'take'): "This is where it would show: slot 2 would hold cell 4, and you'd return [1, 1] a second time.",
}
# 2) reset() puts the total back, but doesn't clear the map.
HARD_RESET = (2, 3, ['flip', 'flip', 'flip', 'reset', 'flip', 'flip', 'flip'], 15)
NOTES_RESET = {
    (3, 'reset'): "The map has to be empty again. The old entries say that slot 1 holds cell 5 and slot 0 holds cell 3.",
    (4, 'take'): "With the old entry for slot 1, you'd get cell 5 here.",
    (5, 'take'): "This time, slot 1 really holds cell 5. With the old map, that would be cell 5 for the second time in a row.",
}


class MapAndCalls(View):
    """Side panel: the map on top, the latest calls below it."""
    def __init__(self, rows, log):
        self.map, self.log = MapView(rows, 'map', ('slot', 'holds'), empty='(nothing changed)'), log[-5:]

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        split = y1 - 36 - 22 * 5
        self.map.draw(p, (x0, y0, x1, split))
        p.text((x0 + 4, split + 14), 'Latest calls', 'bold', 15)
        for i, (line, now) in enumerate(self.log):
            p.text((x0 + 4, split + 40 + 22 * i), line, 'monob' if now else 'mono', 15, INK if now else MUTED, 'lm')
        self.used = y1 - y0


def answers(m, n, calls, seed, look=True, clear=True):
    """The notebook's method in short. look=False and clear=False are the two first attempts."""
    random.seed(seed)
    slots, total, out = {}, m * n, []
    for call in calls:
        if call == 'reset':
            if clear:
                slots = {}
            total = m * n
            out.append(None)
            continue
        r = random.randint(0, total - 1)
        total -= 1
        x = slots.get(r, r)
        slots[r] = slots.get(total, total) if look else total
        out.append([x // n, x % n])
    return out


def real_list(m, n, calls, seed):
    """An independent check: the same rolls on a real list of the free cells."""
    random.seed(seed)
    free, out = list(range(m * n)), []
    for call in calls:
        if call == 'reset':
            free = list(range(m * n))
            out.append(None)
        else:
            r = random.randint(0, len(free) - 1)
            out.append([free[r] // n, free[r] % n])
            free[r] = free[-1]
            free.pop()
    return out


def trace(m, n, calls, seed):
    events = []
    st = {'call': 0}
    flipped = []

    def rec(kind, obj, **kw):
        events.append(dict(kind=kind, total=obj.total, map=dict(obj.map), flipped=flipped[:], **st, **kw))

    # ---- the notebook's class, with rec() calls added ----
    class Solution:
        def __init__(self, m: int, n: int):
            self.m, self.n = m, n
            self.total = m * n
            self.map: dict[int, int] = {}
            rec('start', self)

        def flip(self) -> list[int]:
            r = random.randint(0, self.total - 1)
            rec('roll', self, r=r)
            self.total -= 1
            x = self.map.get(r, r)
            known = r in self.map
            flipped.append(x)
            rec('take', self, r=r, x=x, known=known)
            changed = self.total in self.map
            self.map[r] = self.map.get(self.total, self.total)
            rec('fill', self, r=r, x=x, moved=self.map[r], changed=changed)
            try:                                        # so the step can be tied to the return line
                return [x // self.n, x % self.n]
            finally:
                rec('return', self, r=r, x=x)

        def reset(self) -> None:
            self.map.clear()
            self.total = self.m * self.n
            flipped.clear()
            rec('reset', self)

    random.seed(seed)
    obj, out = Solution(m, n), []
    for st['call'], name in enumerate(calls):
        out.append(getattr(obj, name)())
    assert out == answers(m, n, calls, seed) == real_list(m, n, calls, seed)
    return events, out


def words(e, n, out, notes, seen):
    k, t = e['kind'], e['total']
    first = k not in seen
    seen.add(k)
    note = notes.get((e['call'], k), '') if k != 'start' else ''
    if k == 'start':
        return (f"Number the {t} cells row by row. In the beginning, every slot holds its own number.",
                "So there's nothing to write down, and the map is empty. Only changes will go into it.", 2.8)
    if k == 'roll':
        cap = f"flip(): roll a slot from 0 to {t - 1}. It's {e['r']}." if t > 1 else "flip(): there's only one slot left, slot 0."
        sub, hold = "Every slot has the same chance, and each one holds a free cell." if first else '', 2.2 if first else 1.2
    elif k == 'take':
        cap = f"Slot {e['r']} holds cell {e['x']}. That's what the map says." if e['known'] else f"Slot {e['r']} isn't in the map, so it holds its own number: cell {e['x']}."
        sub, hold = f"There's one slot less from now on. The last one was slot {t}." if first else '', 2.2 if first else 1.4
    elif k == 'fill':
        if e['r'] == t:
            cap, sub, hold = f"Slot {t} was the last slot itself, so its cell is written onto itself.", "This entry is never read again, so it does no harm.", 1.6
        elif e['changed']:
            cap, sub, hold = f"The last slot, {t}, holds cell {e['moved']}. Write that into slot {e['r']}.", "Look it up in the map, because the last slot isn't always unchanged.", 1.8
        else:
            cap, sub, hold = f"The last slot, {t}, holds its own number. Write cell {e['moved']} into slot {e['r']}.", '', 1.5
    elif k == 'return':
        a = out[e['call']]
        cap = f"Cell {e['x']} is row {a[0]}, column {a[1]}. Return {a}."
        sub, hold = f"Divide by the {n} column{'s' if n > 1 else ''}: the result is the row, and the remainder is the column." if first else '', 2.0 if first else 1.1
    else:
        cap, sub, hold = f"reset(): clear the map, and there are {t} slots again.", "All cells are free. It doesn't matter how large the board is.", 1.8
    return cap, note or sub, KEY if note else hold


def build(m, n, calls, seed, subtitle, notes=None):
    sc = Scene('#519 Random Flip Matrix: write down only what changed', subtitle)
    legend = [(ACTIVE, 'this flip'), (style('window')[1], 'slot that changed'), (style('good')[1], 'flipped cell'), (style('muted')[1], 'slot that\'s gone')]
    events, out = trace(m, n, calls, seed)
    seen, size = set(), m * n
    for i, e in enumerate(events):
        k, t, slots = e['kind'], e['total'], e['map']
        board = {(c // n, c % n): 'good' for c in e['flipped']}
        st = {s: 'window' for s in slots if s < t}
        st.update({s: 'muted' for s in range(t, size)})
        ptr, rings = {}, []
        if k in ('roll', 'take', 'fill'):
            ptr['r'] = e['r']
            st[e['r']] = 'active'
        if k == 'fill' and e['r'] != t:
            ptr['last'] = t
        if k in ('take', 'return', 'fill'):
            rings = [((e['x'] // n, e['x'] % n), ACTIVE)]
        done = i + 1 == len(events) or events[i + 1]['call'] != e['call']
        log = [(f"{calls[j]}()" + (f" = {out[j]}" if out[j] else ''), j == e['call']) for j in range(e['call'] + (1 if done and k != 'start' else 0))]
        cap, sub, hold = words(e, n, out, notes or {}, seen)
        last = i + 1 == len(events)
        if last:
            sub, hold = f"{sum(c == 'flip' for c in calls)} flips, {sum(c == 'flip' for c in calls)} rolls, and no cell twice between two resets." if 'reset' in calls else f"{len(calls)} flips, {len(calls)} rolls, and no cell twice.", END
        rows = [(f'slot {s}', f'cell {c}', 'muted' if s >= t else 'active' if k == 'fill' and s == e['r'] else None) for s, c in slots.items()]
        main = [TableView([[r * n + c for c in range(n)] for r in range(m)], row_labels=[f'row {r}' for r in range(m)], col_labels=[f'col {c}' for c in range(n)], styles=board, rings=rings,
                          title='Board: the number of each cell'),
                ArrayView([slots.get(s, s) if s < t or s in slots else s for s in range(size)], styles=st, pointers=ptr, title='slots')]
        sc.frame(main, cap, sub, hold, side=MapAndCalls(rows, log),
                 counters={'free cells': t}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert answers(*MAIN, look=False) == answers(*MAIN, clear=False) == answers(*MAIN) == ANSWERS   # both first attempts pass here
    good, bad = answers(*HARD_LOOK), answers(*HARD_LOOK, look=False)
    assert bad[0] == bad[3] == [1, 1] and good[3] == [1, 2] and len({tuple(x) for x in good}) == 5
    good, bad = answers(*HARD_RESET)[4:], answers(*HARD_RESET, clear=False)[4:]
    assert good == [[0, 1], [1, 2], [0, 0]] and bad == [[1, 2], [1, 2], [1, 0]]
    return [
        (build(*HARD_LOOK, 'Hard example: the last slot was changed by an earlier flip.', NOTES_LOOK),
         "If you write the last slot's number into the gap, and don't look up what's in it, LeetCode's example still works with these rolls. "
         "Here, the fourth flip would return [1, 1], which the first flip already returned. The right cell is [1, 2]."),
        (build(*HARD_RESET, 'Hard example: three flips after a reset.', NOTES_RESET),
         "If reset() only puts the total back and leaves the map as it is, LeetCode's example still works with these rolls. Here, the three "
         "flips after the reset would return [1, 2], [1, 2] and [1, 0], so one cell comes up twice. The right ones are [0, 1], [1, 2] and [0, 0]."),
    ]


def main():
    args = cli()
    assert trace(*MAIN)[1] == ANSWERS
    sc = build(*MAIN, 'Solution(3, 1): flip, flip, flip, reset, flip. The rolls are fixed, so it always looks the same.', NOTES_MAIN)
    finish(sc, 519, "Watch slot 1: it's rolled twice in a row, and gives a different cell the second time, because the last one has moved in.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
