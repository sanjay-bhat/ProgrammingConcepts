#!/usr/bin/env python3
"""#716 Max Stack: a stack, a heap, and a set with the tickets of what's gone.

The trace comes from running the notebook's Python class with a recorder added; the
algorithm lines are unchanged. The heap on the picture is the real one, drawn as a tree.
"""
import heapq
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403


def calls(text):
    """'push:5 popMax' -> [('push', 5), ('popMax',)]"""
    return [(w[0], *map(int, w[1:])) for w in (c.split(':') for c in text.split())]


MAIN = calls('push:5 push:1 push:5 top popMax top peekMax pop top')          # LeetCode's only example
MAIN_ANSWER = [5, 5, 1, 5, 1, 5]

# Hard examples (interactive page only). All the first attempts pass LeetCode's example.
# Notes are keyed by (number of the call, kind of step), and they hold the frame.
# 1) Noting the number that's gone, instead of a ticket.
HARD_SAME = calls('push:5 push:1 popMax push:5 top popMax top')
NOTES_SAME = {
    (3, 'taken'): "The old 5 is still at the bottom of the stack. Only its ticket, 0, is noted.",
    (4, 'pushed'): "Now there are two 5s in the stack. Number 0 is gone, and number 2 is real.",
    (5, 'top'): "If we had noted that a 5 is gone, we'd throw away this new one, and say 1.",
}
# 2) Cleaning up one entry only, or only in one of the two structures.
HARD_ROW = calls('push:2 push:9 push:8 push:7 popMax popMax pop top peekMax')
NOTES_ROW = {
    (5, 'taken'): "In the stack, the 9 is in the middle. It has to wait there.",
    (6, 'taken'): "Now there are two old entries in a row, under the 7.",
    (7, 'taken'): "This time, it's the heap that still has the entry.",
    (8, 'top'): "If we clean up only one entry, the old 9 would be on top now.",
    (9, 'peekMax'): "And if we forget the heap after a normal pop, we'd say 7 here.",
}


def plain(todo, by_number=False, once=False, heap_too=True):
    """The slow, certain answer: one list, searched for the maximum. The switches turn it into the first attempts."""
    if by_number or once or not heap_too:
        stack, heap, gone, out = [], [], [], []

        def clean():
            for real, key, drop in ((lambda: stack, lambda: stack[-1], stack.pop), (lambda: heap, lambda: heap[0], lambda: heapq.heappop(heap))):
                if real() is heap and not heap_too:
                    continue
                while real():
                    x, t = key() if real() is stack else (-key()[0], -key()[1])
                    mark = x if by_number else t
                    if mark not in gone:
                        break
                    gone.remove(mark)
                    drop()
                    if once:
                        break
        for t, (name, *args) in enumerate(todo):
            if by_number:
                clean()                                             # the slip shows as soon as the new number comes in
            if name == 'push':
                stack.append((args[0], t))
                heapq.heappush(heap, (-args[0], -t))
            elif name in ('pop', 'popMax'):
                x, u = stack.pop() if name == 'pop' else [-v for v in heapq.heappop(heap)]
                gone.append(x if by_number else u)
                clean()
                out.append(x)
            else:
                out.append(stack[-1][0] if name == 'top' else -heap[0][0])
        return out
    a, out = [], []
    for name, *args in todo:
        if name == 'push':
            a += args
            continue
        i = len(a) - 1 if name in ('pop', 'top') else max(range(len(a)), key=lambda j: (a[j], j))
        out.append(a[i])
        if name in ('pop', 'popMax'):
            del a[i]
    return out


def trace(todo):
    events = []
    st = dict(call=0)

    def rec(kind, **kw):
        m = st['m']
        events.append(dict(kind=kind, call=st['call'], stack=list(m.stack), heap=[(-a, -b) for a, b in m.heap], gone=set(m.gone), **kw))

    # ---- the notebook's class, with rec() calls added ----
    class MaxStack:

        def __init__(self):
            st['m'] = self                                          # display only
            self.stack = []
            self.heap = []
            self.gone = set()
            self.next_ticket = 0

        def push(self, x: int) -> None:
            self.stack.append((self.next_ticket, x))
            heapq.heappush(self.heap, (-x, -self.next_ticket))
            rec('pushed', x=x, ticket=self.next_ticket)
            self.next_ticket += 1

        def pop(self) -> int:
            ticket, x = self.stack.pop()
            self.gone.add(ticket)
            rec('taken', x=x, ticket=ticket, frm='stack', other='heap')
            self._clean_up()
            return x

        def top(self) -> int:
            try:                                                    # so the step is tied to the return line
                return self.stack[-1][1]
            finally:
                rec('top', x=self.stack[-1][1], ticket=self.stack[-1][0])

        def peekMax(self) -> int:
            try:                                                    # so the step is tied to the return line
                return -self.heap[0][0]
            finally:
                rec('peekMax', x=-self.heap[0][0], ticket=-self.heap[0][1])

        def popMax(self) -> int:
            minus_x, minus_ticket = heapq.heappop(self.heap)
            self.gone.add(-minus_ticket)
            rec('taken', x=-minus_x, ticket=-minus_ticket, frm='heap', other='stack')
            self._clean_up()
            return -minus_x

        def _clean_up(self):
            while self.stack and self.stack[-1][0] in self.gone:
                x = self.stack[-1][1]                               # display only
                ticket = self.stack[-1][0]                          # display only
                self.gone.remove(self.stack.pop()[0])
                rec('dropped', x=x, ticket=ticket, frm='stack')
            while self.heap and -self.heap[0][1] in self.gone:
                x = -self.heap[0][0]                                # display only
                ticket = -self.heap[0][1]                           # display only
                self.gone.remove(-heapq.heappop(self.heap)[1])
                rec('dropped', x=x, ticket=ticket, frm='heap')

    m, out = MaxStack(), []
    for st['call'], (name, *args) in enumerate(todo, 1):
        out.append(getattr(m, name)(*args))
    assert [v for v in out if v is not None] == plain(todo)
    return events, out


def words(e, name, note, seen):
    k, x, t = e['kind'], e.get('x'), e.get('ticket')
    new = k not in seen
    if k == 'pushed':
        return f"push({x}): it gets ticket {t}, and goes into the stack and into the heap.", note or ("The stack knows what came last, and the heap knows what's biggest." if new else ""), KEY if note or new else STEP
    if k == 'top':
        return f"top(): the {x} is on top of the stack. That's the answer.", note, KEY
    if k == 'peekMax':
        return f"peekMax(): the {x} is on top of the heap. That's the answer.", note, KEY
    if k == 'taken':
        sub = note or (f"If there's a tie, the higher ticket is on top. We don't search the {e['other']} for it." if new else f"We don't search for it. It's thrown away when it gets to the top of the {e['other']}.")
        return f"{name}(): the {e['frm']} hands out {x}. The {e['other']} still has it, so we note ticket {t}.", sub, KEY
    return f"Ticket {t} is on top of the {e['frm']}, and it's gone. We throw the {x} away.", note or "Now it's in neither of the two, so we can forget the note as well.", KEY


def build(todo, subtitle, notes=None):
    events, out = trace(todo)
    notes, seen = notes or {}, set()
    levels = max(len(e['heap']) for e in events).bit_length()
    sc = Scene('#716 Max Stack: a stack and a heap', subtitle, height=470 + 82 * levels)
    legend = [(ACTIVE, 'now'), (style('good')[1], 'biggest'), (style('muted')[1], 'gone, thrown away later')]
    for i, e in enumerate(events):
        k = e['kind']
        name = todo[e['call'] - 1][0]
        cap, sub, hold = words(e, name, notes.get((e['call'], k), ''), seen)
        seen.add(k)
        looks = {j: 'muted' if t in e['gone'] else 'active' if k in ('pushed', 'peekMax') and t == e['ticket'] else 'good' if j == 0 else 'plain'
                 for j, (x, t) in enumerate(e['heap'])}
        pile = [(f'{x}   ticket {t}', 'muted' if t in e['gone'] else 'active' if k in ('pushed', 'top') and t == e['ticket'] else 'plain') for t, x in e['stack']]
        done = i + 1 == len(events) or events[i + 1]['call'] != e['call']
        log = []
        for j in range(e['call']):
            n, *args = todo[j]
            now = j == e['call'] - 1
            got = '' if out[j] is None or (now and not done) else f' → {out[j]}'
            log.append((f"{n}({', '.join(map(str, args))}){got}", 'active' if now else 'plain'))
        sc.frame([TreeView([x for x, _ in e['heap']], looks, {j: f'ticket {t}' for j, (_, t) in enumerate(e['heap'])}),
                  ChipsView([(f'ticket {t}', 'muted') for t in sorted(e['gone'])], 'Noted as gone', empty='(nothing)', size=14),
                  ChipsView(log, 'Calls', size=14)],
                 cap, sub, END if i == len(events) - 1 else hold, side=StackView(pile), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    slips = (dict(by_number=True), dict(once=True), dict(heap_too=False))
    say = lambda todo: [v for v in trace(todo)[1] if v is not None]
    assert say(MAIN) == MAIN_ANSWER and all(plain(MAIN, **s) == MAIN_ANSWER for s in slips)       # they all pass LeetCode's example
    assert say(HARD_SAME) == [5, 5, 5, 1] and plain(HARD_SAME, by_number=True)[1] == 1
    assert say(HARD_ROW) == [9, 8, 7, 2, 2] and plain(HARD_ROW, once=True)[3] == 9 and plain(HARD_ROW, heap_too=False)[4] == 7
    return [
        (build(HARD_SAME, 'Hard example: a new 5 comes in after the old one is gone', NOTES_SAME),
         "Do you need the tickets? LeetCode's example works without them, if you just note that a 5 is gone. Here, a new 5 comes in while the old one "
         "is still lying in the stack, and top has to return 5."),
        (build(HARD_ROW, 'Hard example: two old entries in a row', NOTES_ROW),
         "Both biggest numbers are taken from the middle of the stack, right next to each other. If you clean up with an if instead of a loop, "
         "top returns the old 9. And if you never clean up the heap after a pop, peekMax returns the old 7."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'push 5, 1 and 5, and then take the biggest one')
    finish(sc, 716, "Every number is in the stack on the right and in the heap on the left. When one of them hands it out, the other one keeps an old entry, in grey, until it gets to the top.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
