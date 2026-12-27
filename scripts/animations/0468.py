#!/usr/bin/env python3
"""#468 Validate IP Address: cut the string into parts, then ask each part one small question after the other.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The main example is chosen so that one string shows the
single 0, both sides of the limit 255, and the second split.
"""
import os
import re
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = '10.0.255.256'
SAMPLES = [('172.16.254.1', 'IPv4'), ('2001:0db8:85a3:0:0:8A2E:0370:7334', 'IPv6'), ('256.256.256.256', 'Neither')]
ASK = {'v4': ['1 to 3 long', 'only digits', 'no leading 0', 'at most 255'], 'v6': ['1 to 4 long', '0-9, a-f, A-F']}

# Notes are keyed by (kind, part) or by (question, part), and hold the frame.
NOTES_MAIN = {
    ('split4', None): "Four parts is the right number for IPv4. Now each part has to pass four questions.",
    (0, 0): "We ask this first. After it, we know the part isn't empty, and its number can't get too big.",
    (2, 1): "This is the one exception. A 0 alone is fine, but 00 or 05 isn't.",
    (3, 2): "255 is the largest number that's allowed.",
    (3, 3): "It's only 1 too much, but that's enough. This can't be IPv4.",
    ('split6', None): "There's no colon in it, so the whole string is one part.",
}
# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
HARD_ZERO = '192.168.01.1'                              # 1) only check that the number is at most 255
NOTES_ZERO = {
    (2, 2): "As a number, 01 is 1, and that's below 255. If you only look at the value, you miss this.",
    'done': "Checking only the value from 0 to 255 would return IPv4.",
}
HARD_EMPTY = 'a1:0b:3:4::5:6:F'                         # 2) no lower limit for the length of a part
NOTES_EMPTY = {
    ('split6', None): "Between the two colons, there's an empty part. It counts, too.",
    (0, 1): "0b begins with a zero. For IPv6, that's allowed, so there's no question about it.",
    (0, 4): "Real IPv6 addresses may use :: as a short form. In this problem, it isn't allowed.",
    'done': "8 parts were there, but one of them is empty. If you only count the parts, you'd return IPv6.",
}


def value_only(s):
    """First attempt: an IPv4 part is fine if it's a number up to 255."""
    parts = s.split('.')
    if len(parts) == 4 and all(p.isdigit() and int(p) <= 255 for p in parts):
        return 'IPv4'
    return pattern(s) if ':' in s else 'Neither'


def no_empty_check(s):
    """First attempt: at most 4 characters, all hexadecimal. An empty part slips through."""
    parts = s.split(':')
    if len(parts) == 8 and all(len(p) <= 4 and all(c in '0123456789abcdefABCDEF' for c in p) for p in parts):
        return 'IPv6'
    return pattern(s) if '.' in s else 'Neither'


def pattern(s):
    """The whole check as two regular expressions, independent of the solution."""
    byte = r'(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]\d|\d)'
    if re.fullmatch(rf'(?:{byte}\.){{3}}{byte}', s):
        return 'IPv4'
    return 'IPv6' if re.fullmatch(r'(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}', s) else 'Neither'


def trace(queryIP):
    events, st = [], dict(at=-1, parts=None, sep='', kind_of='', passed=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, **{**st, **kw}))

    def cut(kind, sep, parts):                                                  # display only
        st.update(at=-1, parts=parts, sep=sep, kind_of=kind, passed=0)
        rec('split4' if kind == 'v4' else 'split6')

    def ask(n, ok, part):                                                       # display only
        if n == 0:
            st['at'] += 1
        rec('ask', q=n, ok=ok, part=part)
        if ok and n == len(ASK[st['kind_of']]) - 1:
            st['passed'] += 1

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def validIPAddress(self, queryIP: str) -> str:
            def is_v4(part: str) -> bool:
                if not 1 <= len(part) <= 3:
                    ask(0, False, part)
                    return False
                ask(0, True, part)
                if not all('0' <= ch <= '9' for ch in part):
                    ask(1, False, part)
                    return False
                ask(1, True, part)
                if part[0] == '0' and len(part) > 1:
                    ask(2, False, part)
                    return False
                ask(2, True, part)
                try:                                                            # display only: record after the return line
                    return int(part) <= 255
                finally:
                    ask(3, int(part) <= 255, part)

            def is_v6(part: str) -> bool:
                if not 1 <= len(part) <= 4:
                    ask(0, False, part)
                    return False
                ask(0, True, part)
                try:                                                            # display only
                    return all(ch in '0123456789abcdefABCDEF' for ch in part)
                finally:
                    ask(1, all(ch in '0123456789abcdefABCDEF' for ch in part), part)

            parts = queryIP.split('.')
            cut('v4', '.', parts)
            if len(parts) == 4 and all(is_v4(part) for part in parts):
                rec('done', answer='IPv4')
                return 'IPv4'

            parts = queryIP.split(':')
            cut('v6', ':', parts)
            if len(parts) == 8 and all(is_v6(part) for part in parts):
                rec('done', answer='IPv6')
                return 'IPv6'

            try:                                                                # display only
                return 'Neither'
            finally:
                rec('done', answer='Neither')

    assert Solution().validIPAddress(queryIP) == pattern(queryIP)
    return events


def words(e, notes):
    k = e['kind']
    if k == 'done':
        text = {'IPv4': "All 4 parts passed. The answer is IPv4.", 'IPv6': "All 8 parts passed. The answer is IPv6.",
                'Neither': "It's not IPv4, and it's not IPv6. The answer is Neither."}[e['answer']]
        return text, notes.get('done', ''), END
    if k in ('split4', 'split6'):
        n, need = len(e['parts']), 4 if k == 'split4' else 8
        name = 'dots' if k == 'split4' else 'colons'
        many = f"{n} part{'s' if n > 1 else ''}"
        tail = "." if n == need else f", but IPv{'4' if k == 'split4' else '6'} needs {need}."
        return f"Cut the string at the {name}. That gives {many}{tail}", notes.get((k, None), ''), KEY
    q, part, v4 = e['q'], e['part'], e['kind_of'] == 'v4'
    note = notes.get((q, e['at']), '')
    hold = KEY if note or not e['ok'] else 1.1
    top = 3 if v4 else 4
    n = f"{len(part)} character{'s' if len(part) != 1 else ''}"
    if q == 0:
        if not part:
            return f"Part {e['at'] + 1} is empty. It needs at least 1 character, so the answer is no.", note, hold
        return f"Part {e['at'] + 1} is {part}. It has {n}, and 1 to {top} are allowed.", note, hold
    if q == 1:
        what = 'digits' if v4 else 'digits and letters from a to f'
        return (f"Are there only {what} in {part}? Yes." if e['ok'] else f"{part} has a character that isn't allowed."), note, hold
    if q == 2:
        if not e['ok']:
            return f"{part} has a zero in front. That's not allowed in IPv4.", note, hold
        return (f"{part} is a single zero, and that's fine." if part == '0' else f"{part} has no zero in front."), note, hold
    return (f"{part} isn't larger than 255. This part passes." if e['ok'] else f"{part} is larger than 255, so the answer is no."), note, hold


def build(s, subtitle, notes):
    sc = Scene('#468 Validate IP Address: cut, then ask', subtitle, height=560, side_width=230)
    legend = [(ACTIVE, 'this part'), (style('good')[1], 'passed'), (style('bad')[1], 'failed')]
    failed = None
    for e in trace(s):
        k = e['kind']
        cap, sub, hold = words(e, notes)
        if k in ('split4', 'split6'):
            failed = None
        parts, at = e['parts'], e['at']
        rules = ASK[e['kind_of']]
        if k == 'ask' and not e['ok']:
            failed = at
        looks = {i: 'good' for i in range(e['passed'])}
        if k == 'ask':
            looks[at] = 'active'
            if e['ok'] and e['q'] == len(rules) - 1:
                looks[at] = 'good'
        if failed is not None:
            looks[failed] = 'bad'
        # where the part is in the string
        chars = {i: 'muted' for i, c in enumerate(s) if c == e['sep']}
        window = (0, -1)
        if k == 'ask' and e['part']:
            lo = sum(len(p) + 1 for p in parts[:at])
            window = (lo, lo + len(e['part']) - 1)
            chars.update({i: 'active' for i in range(lo, lo + len(e['part']))})
        rows = []
        for n, r in enumerate(rules):
            if k != 'ask' or n > e['q']:
                rows.append((r, '-', None))
            else:
                ok = n < e['q'] or e['ok']
                rows.append((r, 'yes' if ok else 'no', ('active' if n == e['q'] else None) if ok else 'bad'))
        sc.frame([ArrayView(list(s), styles=chars, window=window, indices=False, title='string', cell=34 if len(s) < 14 else 29),
                  ArrayView([p or ' ' for p in parts] if len(parts) > 1 else ['1 part'], styles=looks, indices=False, title='parts ', cell=54 if len(parts) > 1 else 92)],
                 cap, sub, hold, side=MapView(rows, 'IPv4 questions' if e['kind_of'] == 'v4' else 'IPv6 questions', ('', '')), legend=legend,
                 counters={'parts': len(parts)})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert value_only(s) == no_empty_check(s) == want == pattern(s)
    assert value_only(HARD_ZERO) == 'IPv4' and pattern(HARD_ZERO) == 'Neither'
    assert no_empty_check(HARD_EMPTY) == 'IPv6' and pattern(HARD_EMPTY) == 'Neither'
    return [
        (build(HARD_ZERO, 'Hard example: a zero in front. queryIP = "192.168.01.1". Answer: Neither.', NOTES_ZERO),
         "Turn each part into a number, and check that it's at most 255. That passes all three of LeetCode's examples. "
         "But 01 becomes 1, and the zero in front is gone before anyone has seen it. You'd return IPv4."),
        (build(HARD_EMPTY, f'Hard example: two colons in a row. queryIP = "{HARD_EMPTY}". Answer: Neither.', NOTES_EMPTY),
         "Check that a part has at most 4 characters, and that all of them are hexadecimal. That passes all three of LeetCode's examples. "
         "But an empty part has no wrong character, and it isn't too long either. You'd return IPv6."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'queryIP = "10.0.255.256". Is it IPv4, IPv6 or neither?', NOTES_MAIN)
    finish(sc, 468, "Watch the questions on the right. Each part gets them in the same order, and the first no ends the check.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
