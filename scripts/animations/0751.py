#!/usr/bin/env python3
"""#751 IP to CIDR: from each start, take the largest block that fits.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import ipaddress
import os
import socket
import struct
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('255.0.0.7', 10)                                         # LeetCode example 1
SAMPLES = [(MAIN, ['255.0.0.7/32', '255.0.0.8/29', '255.0.0.16/32']),
           (('117.145.102.62', 8), ['117.145.102.62/31', '117.145.102.64/30', '117.145.102.68/31'])]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (number of the block, kind of step), or by 'start' / 'done', and hold the frame.
# 1) The address 0 has no 1 at all, so "the lowest 1" doesn't exist.
HARD_ZERO = ('0.0.0.0', 10)
NOTES_ZERO = {
    'start': "The very first address there is. All of its bits are 0. How large can a block be that starts here?",
    (0, 'align'): "There's no 1 anywhere. So the start doesn't limit the block at all. The usual bit trick says 0 here, and that's wrong.",
    (0, 'stop'): "Take that 0 literally, and you'd only get a block with a single address.",
    'done': "Without the special case, you'd return five blocks. Two are enough.",
}
# 2) Counting on in the last number of the address only.
HARD_CARRY = ('10.0.0.254', 6)
NOTES_CARRY = {
    'start': "The last number is 254, and it can't go above 255. Where do the six addresses go?",
    (1, 'align'): "After 255 comes 0, and the number to its left goes up by 1. As one large number, that happens by itself.",
    (1, 'add'): "Add only to the last number, and you'd write 10.0.0.256. There's no such address.",
    'done': "Two blocks, and they sit on both sides of the step from 0 to 1.",
}


def text(a):
    return str(ipaddress.ip_address(a))


def by_tables(case):
    """The certain answer: the fewest aligned blocks for the first 1, 2, 3, ... addresses."""
    ip, n = case
    start = int(ipaddress.ip_address(ip))
    best = [[]] + [None] * n
    for i in range(n):
        b = 1
        while i + b <= n and (start + i) % b == 0:
            if best[i + b] is None or len(best[i + b]) > len(best[i]) + 1:
                best[i + b] = best[i] + [f'{text(start + i)}/{33 - b.bit_length()}']
            b *= 2
    return best[n]


def right(case, got):
    """Is `got` as short as possible, and does it cover exactly the right addresses?"""
    start = int(ipaddress.ip_address(case[0]))
    all_ = [int(x) for g in got for x in ipaddress.ip_network(g)]
    return sorted(all_) == list(range(start, start + case[1])) and len(got) == len(by_tables(case))


def no_special_case(case):
    """First attempt 1: addr & -addr, also for the address 0."""
    addr, n, out = int(ipaddress.ip_address(case[0])), case[1], []
    while n > 0:
        low, b = addr & -addr, 1
        while b * 2 <= n and b * 2 <= low:
            b *= 2
        out.append(f'{text(addr)}/{33 - b.bit_length()}')
        addr, n = addr + b, n - b
    return out


def last_number(case):
    """First attempt 2: only the last of the four numbers is counted up."""
    head, last = case[0].rsplit('.', 1)
    a, n, out = int(last), case[1], []
    while n > 0:
        low, b = (a & -a) or 256, 1
        while b * 2 <= n and b * 2 <= low:
            b *= 2
        out.append(f'{head}.{a}/{33 - b.bit_length()}')
        a, n = a + b, n - b
    return out


def trace(case):
    events = []
    st = dict(block=0, result=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, block=st['block'], result=list(st['result']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def ipToCIDR(self, ip: str, n: int) -> list[str]:
            addr = struct.unpack('!I', socket.inet_aton(ip))[0]
            rec('start', addr=addr, n=n)
            result = []
            while n > 0:
                low_bit = addr & (-addr) if addr else (1 << 32)
                rec('align', addr=addr, n=n, low=low_bit, size=1)
                max_block = 1
                while max_block * 2 <= n and max_block * 2 <= low_bit:
                    max_block *= 2
                    rec('double', addr=addr, n=n, low=low_bit, size=max_block)
                rec('stop', addr=addr, n=n, low=low_bit, size=max_block)
                prefix = 32 - int(max_block).bit_length() + 1
                result.append(socket.inet_ntoa(struct.pack('!I', addr)) + f'/{prefix}')
                st['result'].append(result[-1])                 # display only
                rec('add', addr=addr, n=n, low=low_bit, size=max_block, prefix=prefix)
                addr += max_block
                n -= max_block
                st['block'] += 1                                # display only
            try:                                                # so the step is tied to the return line
                return result
            finally:
                rec('done', addr=addr, n=n)

    got = Solution().ipToCIDR(*case)
    assert right(case, got) and got == st['result']
    return events


def many(k):
    return '1 address' if k == 1 else f'{k} addresses'


def words(e, note, seen):
    k = e['kind']
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return (f"Cover {many(e['n'])}, starting at {text(e['addr'])}, with as few blocks as possible.",
                note or 'An address is one large number, only written in four parts. So we can count on from it.', KEY if note else 3.0)
    if k == 'done':
        return f"All the addresses are covered, with {len(e['result'])} blocks.", note or "At every step, we took the largest block that was allowed.", END
    low, n, size, a = e['low'], e['n'], e['size'], e['addr'] % 256
    if k == 'align':
        zeros = low.bit_length() - 1
        if low > 1 << 16:
            cap = "The address is made of zeros only. So a block that starts here can be as large as we like."
        elif zeros == 0:
            cap = f"In bits, {a} ends in a 1. A block that starts here can only have a single address."
        else:
            cap = f"In bits, {a} ends in {'one 0' if zeros == 1 else f'{zeros} zeros' if zeros < 8 else 'at least 8 zeros'}. A block that starts here can have up to {low} addresses."
        return cap, note or ("In a block, the last bits run through all combinations. So the start must have zeros there." if first else ''), KEY if note else 2.6 if first or zeros else 1.6
    if k == 'double':
        return f"Try twice as many: {size} addresses still fit.", note, KEY if note else 0.9
    if k == 'stop':
        nxt = 2 * size
        if nxt > low:
            why = f"{nxt} is too large, because of where the block starts."
        else:
            why = f"{nxt} is too large, because only {n} {'is' if n == 1 else 'are'} left."
        return f"{why} So this block has {many(size)}.", note, KEY if note or size > 2 else 1.8
    bits = size.bit_length() - 1
    return (f"{'All 32 bits are fixed' if not bits else 'The last bit is free, so 31 are fixed' if bits == 1 else f'The last {bits} bits are free, so {32 - bits} are fixed'}. Write down {e['result'][-1]}.",
            note or ("The number after the slash says how many bits at the front stay the same." if first else ''), KEY if note else 2.4 if first else 1.8)


def build(case, subtitle, notes=None):
    ip, n = case
    start = int(ipaddress.ip_address(ip))
    sc = Scene('#751 IP to CIDR: always the largest block that fits', subtitle, side_width=250)
    legend = [(ACTIVE, 'this block'), (style('good')[1], 'last bits that are 0')]
    seen = set()
    for e in trace(case):
        k, b = e['kind'], e['block']
        note = (notes or {}).get(k if k in ('start', 'done') else (b, k), '')
        cells = {}
        pos = 0
        for q, g in enumerate(e['result']):
            size = 2 ** (32 - int(g.split('/')[1]))
            for x in range(pos, pos + size):
                cells[x] = f'region{q}'
            pos += size
        rows, main = [], []
        if k in ('align', 'double', 'stop', 'add'):
            pos = e['addr'] - start
            for x in range(pos, pos + e['size']):
                cells[x] = 'active'
            zeros = min(8, e['low'].bit_length() - 1)
            bits = f"{e['addr'] % 256:08b}"
            main.append(ArrayView(list(bits), {x: 'good' for x in range(8 - zeros, 8)}, title=f"{e['addr'] % 256} in bits", indices=False, cell=34))
            limit = 'no limit' if e['low'] > 1 << 16 else str(e['low'])
            rows = [('start allows', limit), ('still left', str(e['n'])), ('this block', str(e['size']) + (f"  /{e['prefix']}" if k == 'add' else ''), 'active')]
        else:
            rows = [('to cover', str(n))] + ([('blocks', str(len(e['result'])), 'good')] if k == 'done' else [('first', ip)])
        main.append(ArrayView([str((start + x) % 256) for x in range(n)], cells, title='last number', indices=False, cell=40))
        main.append(ChipsView([(g, f'region{q}') for q, g in enumerate(e['result'])], 'Blocks', empty='(none yet)'))
        cap, sub, hold = words(e, note, seen)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'How large?' if len(rows) == 3 else 'Addresses', headers=('', '')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert no_special_case(case) == last_number(case) == want and right(case, want)
    assert by_tables(HARD_ZERO) == ['0.0.0.0/29', '0.0.0.8/31'] and len(no_special_case(HARD_ZERO)) == 5
    assert by_tables(HARD_CARRY) == ['10.0.0.254/31', '10.0.1.0/30'] and last_number(HARD_CARRY) == ['10.0.0.254/31', '10.0.0.256/30']
    return [
        (build(HARD_ZERO, 'Hard example: ip = "0.0.0.0", n = 10. Answer: ["0.0.0.0/29","0.0.0.8/31"].', NOTES_ZERO),
         "The usual trick for the lowest 1 in a number is addr & -addr. For the address 0, it gives 0, and that reads like 'no block fits here'. Both of "
         "LeetCode's examples pass, but here you'd start with single addresses and return five blocks. The answer needs only two."),
        (build(HARD_CARRY, 'Hard example: ip = "10.0.0.254", n = 6. Answer: ["10.0.0.254/31","10.0.1.0/30"].', NOTES_CARRY),
         "In both examples, only the last number of the address changes. So you could leave the first three alone and count on in the last one. "
         "Here you'd return 10.0.0.256/30, and that isn't an address. The right second block is 10.0.1.0/30."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: ip = "255.0.0.7", n = 10')
    finish(sc, 751, "Watch the second block: it starts at 8, which ends in three zeros, so it can grow to 8 addresses.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
