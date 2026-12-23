#!/usr/bin/env python3
"""#158 Read N Characters II: whatever one call doesn't use waits in buf4 for the next one.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

FILE, CALLS = 'abc', [1, 2, 1]                        # LeetCode example 1: 1, 2, 0
SAMPLES = [((FILE, CALLS), [1, 2, 0]), (('abc', [4, 1]), [3, 0])]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, call number, character or None), replace the second caption line
# and hold the frame.
# 1) Emptying the leftovers after every use loses c and d: the third call returns "efg".
HARD_CLEAR = ('abcdefg', [1, 1, 3, 4])
NOTES_CLEAR = {
    ('ret', 2, None): "This call only used one of the leftovers. Clear buf4 now, and c and d are gone for good.",
    ('start', 3, None): "The next character has to be c. Code that cleared buf4 would ask for new ones here, and hand out e, f and g.",
    'done': "Every letter came out once, in order. Clearing buf4 after each use would have skipped c and d.",
}
# 2) One refill per call: the second call would stop at 6 characters.
HARD_ONCE = ('abcdefghijk', [2, 9])
NOTES_ONCE = {
    ('copy', 2, 'h'): "Leftovers and one refill gave 6 characters, and the caller wants 9. So the loop has to go round again.",
    ('refill', 2, 3): "This time only 3 are real. The h in the last slot is old, and buf4_count is what stops us copying it.",
    'done': "One call used two leftovers and two refills. Refill once per call, and it would have returned 6.",
}


def clear_after_use(file, calls):
    """First attempt 1: use the leftovers, then throw the whole list away."""
    pos, left, out = 0, '', []
    for n in calls:
        got, left = left[:n], ''
        while len(got) < n:
            chunk = file[pos:pos + 4]
            pos += 4
            if not chunk:
                break
            take = n - len(got)
            got, left = got + chunk[:take], chunk[take:]
        out.append(got)
    return out


def refill_once(file, calls):
    """First attempt 2: leftovers first, then a single read4."""
    pos, left, out = 0, '', []
    for n in calls:
        got, left = left[:n], left[n:]
        if len(got) < n:
            chunk = file[pos:pos + 4]
            pos += 4
            take = n - len(got)
            got, left = got + chunk[:take], chunk[take:]
        out.append(got)
    return out


def trace(file, calls):
    events, log = [], []
    st = {'pos': 0, 'call': 0, 'n': 0, 'buf': [], 'total': 0}

    def rec(kind, **kw):
        events.append(dict(kind=kind, pos=st['pos'], call=st['call'], n=st['n'], buf=list(st['buf']), total=st['total'],
                           buf4=list(sol.buf4), count=sol.buf4_count, index=sol.buf4_index, log=list(log), **kw))

    def read4(buf4):                                           # LeetCode's helper
        chunk = file[st['pos']:st['pos'] + 4]
        buf4[:len(chunk)] = chunk
        st['pos'] += len(chunk)
        return len(chunk)

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def __init__(self):
            self.buf4 = [''] * 4
            self.buf4_count = 0
            self.buf4_index = 0

        def read(self, buf, n):
            total = 0
            rec('start')
            while total < n:
                if self.buf4_index == self.buf4_count:
                    self.buf4_count = read4(self.buf4)
                    self.buf4_index = 0
                    rec('refill')
                    if self.buf4_count == 0:
                        break
                while total < n and self.buf4_index < self.buf4_count:
                    buf[total] = self.buf4[self.buf4_index]
                    total += 1
                    self.buf4_index += 1
                    st['total'] = total
                    rec('copy', ch=buf[total - 1])
            log.append((n, ''.join(buf[:total])))
            try:                                               # so the step is tied to the return line
                return total
            finally:
                rec('ret')

    sol = Solution()
    out = []
    for k, n in enumerate(calls, 1):
        st.update(call=k, n=n, buf=[''] * n, total=0)
        got = sol.read(st['buf'], n)
        out.append(''.join(st['buf'][:got]))
    rec('done')
    events[-1]['out'] = out
    return events


def words(e, notes, single):
    k, n, call = e['kind'], e['n'], e['call']
    waiting = ''.join(e['buf4'][e['index']:e['count']])
    key = (k, call, e.get('ch') if k == 'copy' else e['count'] if k == 'refill' else None)
    note = notes.get('done' if k == 'done' else key)
    many = lambda c: f"{c} character" + ('' if c == 1 else 's')
    if k == 'start':
        cap = f"Call {call}: read {many(n)}. " + (f"{' and '.join(waiting) if len(waiting) < 3 else ', '.join(waiting)} "
                                                  f"{'is' if len(waiting) == 1 else 'are'} still waiting in buf4." if waiting else
                                                  "Nothing is waiting in buf4." if call > 1 else "buf4 starts out empty.")
        plain = "Give those out first. The file won't hand them over a second time." if waiting and single else ''
        return cap, note or plain, KEY if note or plain else STEP
    if k == 'refill':
        if e['count'] == 0:
            return ("buf4 is used up, so call read4 again. It returns 0: the file is finished.",
                    note or "Stop here, whatever the caller asked for.", KEY if note else STEP)
        return (f"buf4 is {'empty' if e['pos'] <= 4 else 'used up'}, so call read4. It takes the next {many(e['count'])} out of the file.",
                note or ("The caller only wants 1, but read4 always takes as many as it can, up to 4." if single and call == 1 else ''),
                KEY if note else STEP)
    if k == 'copy':
        return (f"Copy {e['ch']} to the caller. That's {e['total']} of {n}.", note or '', KEY if note else QUICK * 2)
    if k == 'ret':
        got = e['total']
        cap = f"Call {call} returns {got}" + (f", which is all it wanted." if got == n else ", because there's nothing more to give." if got == 0 else f", fewer than the {n} it asked for.")
        plain = ''
        if waiting and single:
            plain = f"{' and '.join(waiting)} stay in buf4, and buf4_index remembers where to carry on. Nothing is cleared."
        return cap, note or plain, KEY if note or plain else STEP
    return (f"The calls returned {', '.join(str(len(t)) for t in e['out'])}. Every character was handed out once, in order.",
            note or "Four characters and two numbers are all that's ever kept: O(1) extra space.", END)


def build(case, subtitle, notes=None):
    file, calls = case
    sc = Scene('#158 Read N Characters: keep what you did not hand out', subtitle, side_width=280)
    legend = [(style('gold')[1], 'waiting in buf4'), (ACTIVE, 'just moved'), (style('good')[1], 'handed out')]
    cell = 44
    for e in trace(file, calls):
        k, idx, cnt, pos = e['kind'], e['index'], e['count'], e['pos']
        given = pos - (cnt - idx)                               # characters handed out so far
        fst = {i: 'good' if i < given else 'gold' if i < pos else 'plain' for i in range(len(file))}
        bst = {i: 'gold' if idx <= i < cnt else 'muted' for i in range(4)}
        ust = {i: 'good' for i in range(e['total'])}
        if k == 'refill':
            fst.update({i: 'active' for i in range(pos - cnt, pos)})
            bst.update({i: 'active' for i in range(cnt)})
        if k == 'copy':
            fst[given - 1] = bst[idx - 1] = ust[e['total'] - 1] = 'active'
        view = [ArrayView(list(file), fst, title='file', cell=cell if len(file) < 10 else 38),
                ArrayView([c or None for c in e['buf4']], bst, pointers={'index': idx} if idx < 4 else {}, title='buf4', cell=cell),
                ArrayView([c or None for c in e['buf']], ust, title='buf', cell=cell)]
        rows = [(f'read({n})', f'"{t}" = {len(t)}', 'good') for n, t in e['log']]
        if len(e['log']) < e['call'] and k != 'done':
            rows.append((f'read({e["n"]})', f'{e["total"]} so far', 'active'))
        rows += [('buf4_index', idx, None), ('buf4_count', cnt, None)]
        cap, sub, hold = words(e, notes or {}, notes is None)
        sc.frame(view, cap, sub, hold, side=MapView(rows, 'Calls and saved numbers', headers=('name', 'value')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    counts = lambda out: [len(t) for t in out]
    for case, want in SAMPLES:                                  # both shortcuts pass both samples
        assert counts(trace(*case)[-1]['out']) == counts(clear_after_use(*case)) == counts(refill_once(*case)) == want
    assert trace(*HARD_CLEAR)[-1]['out'] == ['a', 'b', 'cde', 'fg'] and clear_after_use(*HARD_CLEAR) == ['a', 'b', 'efg', '']
    assert trace(*HARD_ONCE)[-1]['out'] == ['ab', 'cdefghijk'] and refill_once(*HARD_ONCE) == ['ab', 'cdefgh']
    return [
        (build(HARD_CLEAR, 'Hard example: file = "abcdefg", calls for 1, 1, 3 and 4.', NOTES_CLEAR),
         "The second call uses only one of three leftovers. Empty buf4 after every use and both samples pass, but here c and d "
         "are lost, and the third call returns efg when it should be cde."),
        (build(HARD_ONCE, 'Hard example: file = "abcdefghijk", calls for 2 and 9.', NOTES_ONCE),
         "The second call needs two leftovers and two refills. Call read4 only once per read and both samples pass, but here "
         "it returns 6 characters when it should be 9."),
    ]


def main():
    args = cli()
    assert [len(t) for t in trace(FILE, CALLS)[-1]['out']] == [1, 2, 0]
    sc = build((FILE, CALLS), 'file = "abc", calls for 1, 2 and 1 characters')
    finish(sc, 158, "Watch the end of the first call: b and c have already left the file, so they stay in buf4 and the second call "
                    "starts with them.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
