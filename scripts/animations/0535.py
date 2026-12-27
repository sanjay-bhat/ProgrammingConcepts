#!/usr/bin/env python3
"""#535 Encode and Decode TinyURL: number the addresses, and write the number with 62 signs.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
SIGNS = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
BASE = 'http://tinyurl.com/'

# A call is ('encode', address) or ('decode', number of the encode call whose result is used).
LEET = 'https://leetcode.com/problems/design-tinyurl'                # LeetCode's example is this one address, there and back
MAIN = [('encode', LEET), ('encode', 'https://leetcode.com/problemset'), ('encode', LEET), ('decode', 0), ('decode', 1)]
SAMPLES = [[('encode', LEET), ('decode', 0)]]

# Hard examples (interactive page only). Both first attempts pass LeetCode's example.
# Notes are keyed by (number of the call, kind of step), or by the kind alone, and hold the frame.
# 1) Add up the letters, and use the sum as the code.
HARD_SUM = [('encode', 'https://shop.com/?id=12'), ('encode', 'https://shop.com/?id=21'), ('encode', 'https://shop.com/?id=30'),
            ('decode', 0), ('decode', 1), ('decode', 2)]
OLDER = 60                                                          # addresses that were there before
NOTES_SUM = {
    'start': "60 addresses are there already, with the numbers 0 to 59.",
    (1, 'number'): "Its letters add up to the same sum as those of the last one. For a number that counts up, that doesn't matter.",
    (1, 'stored'): "That was the last single sign. What happens with the next address?",
    (2, 'more'): "It's like going from 9 to 10. The next number needs one more place.",
    (3, 'decode'): "With the sum of the letters as the code, all three would share one entry, and we'd get the id 30 here.",
    'done': "Add up the letters, and only the last of the three addresses would come back right.",
}
# 2) Give a repeated address a new code, and take the number of different addresses as the counter.
HARD_AGAIN = [('encode', 'https://a.com/x'), ('encode', 'https://a.com/y'), ('encode', 'https://a.com/x'), ('encode', 'https://a.com/z'),
              ('decode', 2), ('decode', 3), ('decode', 0)]
NOTES_AGAIN = {
    (2, 'known'): "Handing out number 2 here would be allowed too. But then the counter must go up, although no new address has come.",
    (3, 'number'): "Number 2 is still free, because the repeated address didn't take it.",
    (4, 'decode'): "If the x had taken the 2 without being counted, the z would have overwritten it by now.",
    'done': "Count only the different addresses, but give the repeated one a new code, and two links share the 2. The x would come back as the z.",
}


class LetterSum:
    """First attempt 1: the code is the sum of the letters."""

    def __init__(self):
        self.long_of = {}

    def encode(self, url):
        short = BASE + str(sum(map(ord, url)))
        self.long_of[short] = url
        return short

    def decode(self, short):
        return self.long_of[short]


class NewCodeEachTime(LetterSum):
    """First attempt 2: always a new code, but the counter is the number of different addresses."""

    def __init__(self):
        super().__init__()
        self.short_of = {}

    def encode(self, url):
        short = BASE + str(len(self.short_of))
        self.long_of[short], self.short_of[url] = url, short
        return short


def answers(codec, calls, older=0):
    """What the decode calls give back."""
    for i in range(older):
        codec.encode(f'https://example.com/{i}')
    made, out = [], []
    for what, arg in calls:
        if what == 'encode':
            made.append((arg, codec.encode(arg)))
        else:
            out.append((codec.decode(made[arg][1]), made[arg][0]))
    return out


def right(out):
    return sum(got == want for got, want in out)


def trace(calls, older=0):
    events = []
    st = dict(on=False, call=None, answers=[])

    def rec(kind, codec, **kw):
        if st['on']:
            events.append(dict(kind=kind, call=st['call'], answers=list(st['answers']), shelf=list(codec.long_of.items())[-6:], size=len(codec.long_of), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Codec:
        def __init__(self):
            self.long_of = {}
            self.short_of = {}

        def encode(self, longUrl: str) -> str:
            if longUrl in self.short_of:
                rec('known', self, url=longUrl, short=self.short_of[longUrl])
                return self.short_of[longUrl]
            number = len(self.long_of)
            rec('number', self, url=longUrl, number=number, code='')
            full = number                                            # display only
            code = SIGNS[number % 62]
            rec('sign', self, url=longUrl, number=number, code=code, full=full)
            while number >= 62:
                number //= 62
                code = SIGNS[number % 62] + code
                rec('more', self, url=longUrl, number=number, code=code, full=full)
            shortUrl = 'http://tinyurl.com/' + code
            self.long_of[shortUrl] = longUrl
            self.short_of[longUrl] = shortUrl
            rec('stored', self, url=longUrl, number=full, code=code, short=shortUrl)
            return shortUrl

        def decode(self, shortUrl: str) -> str:
            try:                                                     # so the step is tied to the return line
                return self.long_of[shortUrl]
            finally:
                rec('decode', self, short=shortUrl, url=self.long_of[shortUrl])

    codec = Codec()
    for i in range(older):
        codec.encode(f'https://example.com/{i}')
    st['on'] = True
    rec('start', codec)
    made = []
    for i, (what, arg) in enumerate(calls):
        st['call'] = i
        if what == 'encode':
            made.append((arg, codec.encode(arg)))
            st['answers'].append(made[-1][1][len(BASE):])
        else:
            assert codec.decode(made[arg][1]) == made[arg][0]
            st['answers'].append('ok')
    st['call'] = None
    rec('done', codec)
    return events


def tail(url):
    return url.rstrip('/').split('/')[-1]


def words(e, calls, notes, seen):
    k, call = e['kind'], e['call']
    first = k not in seen
    seen.add(k)
    note = notes.get((call, k)) or notes.get(k)
    hold = KEY if note else STEP
    if k == 'start':
        return "Each new address gets the next number, like a coat in a cloakroom.", note or "The object has to remember which number belongs to which address.", hold
    if k == 'done':
        n = sum(w == 'decode' for w, _ in calls)
        return f"{'Both' if n == 2 else f'All {n}'} short addresses led back to exactly the address that went in.", note or "Every new address took a number that nobody had before.", END
    if k == 'known':
        return (f"The address ending in {tail(e['url'])} is known already. It gets its old short address with the code {e['short'][len(BASE):]} again.", note or
                "Nothing new is stored, so no number is used up.", KEY)
    if k == 'number':
        return (f"The address ending in {tail(e['url'])} is new. {'Nothing is' if not e['size'] else '1 address is' if e['size'] == 1 else str(e['size']) + ' addresses are'} stored so far, "
                f"so it gets the number {e['number']}.", note or ("Counting starts at 0, so the number of entries is the next free number." if first else ''), hold)
    if k == 'sign':
        n = e['full']
        if n < 62:
            return f"Write {n} as a sign. That's {e['code']}.", note or ("There are 62 signs: the digits, the small letters and the capital letters." if first else ''), hold
        return f"{n} is too large for one sign. Divide by 62: the rest is {n % 62}, so the last sign is {e['code'][-1]}.", note or '', hold
    if k == 'more':
        return f"{e['number']} is left over. Its sign goes in front, so the code is {e['code']}.", note or '', KEY
    if k == 'stored':
        return f"Store it, and return the short address {e['short']}.", note or '', hold
    return f"Look up the code {e['short'][len(BASE):]}. It leads back to the address ending in {tail(e['url'])}.", note or ("A single lookup, and nothing has to be computed." if first else ''), hold


def build(calls, subtitle, notes, older=0):
    sc = Scene('#535 TinyURL: hand out numbers', subtitle, width=900, height=620, side_width=350)
    legend = [(ACTIVE, 'this call'), (style('good')[1], 'its result')]
    seen, codes = set(), []
    for what, arg in calls:
        codes.append(tail(arg) if what == 'encode' else arg)
    for e in trace(calls, older):
        k, call = e['kind'], e['call']
        chips = []
        for i, (what, arg) in enumerate(calls):
            text = f'encode {codes[i]}' if what == 'encode' else f"decode {e['answers'][arg]}" if arg < len(e['answers']) else f'decode call {arg + 1}'
            chips.append((text, 'active' if i == call else 'muted' if k == 'done' or (call is not None and i < call) else 'plain'))
        lines = []
        if k in ('number', 'sign', 'more', 'stored', 'known'):
            lines = [('long:  ' + e['url'], None), ('short: ' + (BASE + (e.get('code') or '?') if k != 'known' else e['short']), 'good' if k in ('stored', 'known') else None)]
        elif k == 'decode':
            lines = [('short: ' + e['short'], None), ('long:  ' + e['url'], 'good')]
        else:
            lines = ['encode: long address -> short address', 'decode: short address -> long address']
        views = [ChipsView(chips, title='The calls', size=14), TextView([ln if isinstance(ln, str) or ln[1] else ln[0] for ln in lines], title='This call' if call is not None else 'What the class does', size=15)]
        if k in ('sign', 'more', 'stored'):
            views.append(ArrayView(list(e['code']), styles={0: 'good' if k == 'stored' else 'active'} | ({i: 'good' for i in range(len(e['code']))} if k == 'stored' else {}),
                                   title='code', indices=False))
        hit = e.get('short') if k in ('known', 'stored', 'decode') else None
        rows = [(s[len(BASE):], tail(u) if len(u) > 26 else u.replace('https://', ''), 'good' if s == hit else None) for s, u in e['shelf']]
        cap, sub, hold = words(e, calls, notes, seen)
        title = 'Remembered' + (f" (the last 6 of {e['size']})" if e['size'] > 6 else '')
        sc.frame(views, cap, sub, hold, legend=legend, counters={'stored': e['size']}, side=MapView(rows, title, headers=('code', 'long address'), empty='(nothing yet)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for calls in SAMPLES:
        assert right(answers(LetterSum(), calls)) == right(answers(NewCodeEachTime(), calls)) == 1
    assert right(answers(LetterSum(), HARD_SUM)) == 1 and answers(LetterSum(), HARD_SUM)[0][0] == HARD_SUM[2][1]
    assert right(answers(NewCodeEachTime(), HARD_AGAIN)) == 2 and answers(NewCodeEachTime(), HARD_AGAIN)[0] == ('https://a.com/z', 'https://a.com/x')
    return [
        (build(HARD_SUM, 'Hard example: three addresses with the same letter sum, and the single signs run out.', NOTES_SUM, OLDER),
         "Add up the letters of the address, and use the sum as the code. That passes LeetCode's example, because it has only one address. Here, the ids 12, 21 and 30 "
         "give the same sum, so the third address overwrites the other two. Numbers that count up can't collide."),
        (build(HARD_AGAIN, 'Hard example: the same address comes twice.', NOTES_AGAIN),
         "Give every call a new code, and use the number of different addresses as the counter. That passes LeetCode's example too. Here, the x comes twice, and the "
         "counter doesn't go up for it. So the z gets the same code as the second x, and the x comes back as the z."),
    ]


def main():
    args = cli()
    sc = build(MAIN, "LeetCode's address first, then a second one, and then the first one again.", {})
    finish(sc, 535, "Watch the third call. The address is known already, so it gets its old code back, and nothing new is stored.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
