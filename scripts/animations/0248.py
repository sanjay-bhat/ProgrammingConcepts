#!/usr/bin/env python3
"""#248 Strobogrammatic Number III: build every candidate, one length at a time, and count those in range.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('50', '100')                                  # LeetCode example 1: 3
SAMPLES = [(('50', '100'), 3), (('0', '0'), 1)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, number or length) or 'done', and hold the frame.
# 1) 'num < low' without checking the length first: "101" < "50" as strings.
HARD_LOW = ('50', '200')
NOTES_LOW = {
    ('in', '101'): "101 has more digits than 50, so it can't be too small. As text, though, 101 comes before 50.",
    ('in', '181'): "That's the third one a plain text comparison would throw away. They all start with a 1.",
    'done': "Compare with low without checking the length, and 101, 111 and 181 are lost. You'd answer 3.",
}
# 2) Building only the lengths of low and high, and forgetting the ones between them.
HARD_BETWEEN = ('8', '600')
NOTES_BETWEEN = {
    ('build', 2): "This length belongs to neither end. Everything in it is bigger than 8 and smaller than 600.",
    ('in', '96'): "All four counted, and we never had to compare any of them.",
    ('high', '609'): "So close: 609 is only 9 past the end. It has as many digits as 600, so here text order is right.",
    'done': "Build only 1 digit and 3 digits, the lengths of the two ends, and you'd answer 4.",
}


def candidates(n, target):
    if n == 0:
        return ['']
    if n == 1:
        return ['0', '1', '8']
    pairs = ['11', '69', '88', '96'] if n == target else ['00', '11', '69', '88', '96']
    return [p[0] + s + p[1] for s in candidates(n - 2, target) for p in pairs]


def really_count(low, high):
    """The slow, certain answer: turn every number in the range over."""
    flip = dict(zip('01689', '01986'))
    return sum(set(s) <= set(flip) and ''.join(flip[c] for c in reversed(s)) == s for s in map(str, range(int(low), int(high) + 1)))


def low_without_length(low, high):
    """First attempt 1: the check against low doesn't ask for the same length."""
    return sum(not num < low and not (n == len(high) and num > high)
               for n in range(len(low), len(high) + 1) for num in candidates(n, n))


def only_the_ends(low, high):
    """First attempt 2: builds the length of low and the length of high, and nothing between."""
    return sum(int(low) <= int(num) <= int(high) for n in {len(low), len(high)} for num in candidates(n, n))


def trace(low, high):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, count=count, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    def generate(n, target):
        if n == 0: return ['']
        if n == 1: return ['0', '1', '8']
        inner = generate(n - 2, target)
        result = []
        for s in inner:
            if n != target:
                result.append('0' + s + '0')
            result.append('1' + s + '1')
            result.append('6' + s + '9')
            result.append('8' + s + '8')
            result.append('9' + s + '6')
        return result

    count = 0
    for length in range(len(low), len(high) + 1):
        nums = generate(length, length)
        verdict = {}                                           # display only
        rec('build', length=length, nums=nums, verdict=dict(verdict), num=None)
        for num in nums:
            if len(num) == len(low) and num < low:
                verdict[num] = 'bad'
                rec('low', length=length, nums=nums, verdict=dict(verdict), num=num)
                continue
            if len(num) == len(high) and num > high:
                verdict[num] = 'bad'
                rec('high', length=length, nums=nums, verdict=dict(verdict), num=num)
                continue
            count += 1
            verdict[num] = 'good'
            rec('in', length=length, nums=nums, verdict=dict(verdict), num=num)
    rec('done', length=length, nums=nums, verdict=dict(verdict), num=None)
    assert count == really_count(low, high)
    return events


def words(e, low, high, notes, seen):
    k, num, n = e['kind'], e['num'], e['length']
    note = (notes or {}).get('done' if k == 'done' else (k, n if k == 'build' else num))
    first = k not in seen
    seen.add(k)
    if k == 'build':
        d = f"{n} digit{'' if n == 1 else 's'}"
        why = "Each one is built from the middle outwards, so there's nothing to search for." if first else ''
        return f"Build every number with {d} that reads the same upside down. There are {len(e['nums'])}.", note or why, KEY if note else STEP
    if k == 'low':
        return f"{num} has as many digits as {low}, so compare them. It's too small.", note or '', KEY if note else STEP
    if k == 'high':
        why = f"All {len(e['nums'])} have {n} digits, and {num} is the smallest of them." if first and notes is None else ''
        return (f"{num} has as many digits as {high}, so compare them. It's too big." if first or note else f"{num} is too big as well."), note or why, KEY if note or why else 0.6
    if k == 'in':
        ends = [x for x in (low, high) if len(x) == n]
        if not ends:
            cap = f"{num} is longer than {low} and shorter than {high}. Count it."
        elif len(ends) == 2:
            cap = f"{num} is between {low} and {high}. Count it."
        elif ends[0] == low:
            cap = f"{num} isn't below {low}, and it's shorter than {high}. Count it."
        else:
            cap = f"{num} is longer than {low}, and it isn't above {high}. Count it."
        why = f"No need to compare with {high}: a number with fewer digits is always smaller." if first and notes is None else ''
        return cap, note or why, KEY if note or why else 0.9
    return f"Every length is done. The answer is {e['count']}.", note or "We never walked through the range, only through the numbers that read the same upside down.", END


def build(low, high, subtitle, notes=None):
    sc = Scene('#248 Strobogrammatic Number III: build, then count', subtitle, side_width=270)
    legend = [(ACTIVE, 'checking'), (style('good')[1], 'in range'), (style('bad')[1], 'out of range'), (style('window')[1], 'same number of digits, so compare')]
    seen, found = set(), []
    for e in trace(low, high):
        k, n, num = e['kind'], e['length'], e['num']
        if k == 'in':
            found.append(num)
        chips = [(x, e['verdict'].get(x, 'plain') if x != num or k == 'in' else 'bad') for x in e['nums']]
        views = []
        if k != 'done':
            top = 10 ** max(n, len(high) - (int(high) == 10 ** (len(high) - 1)))
            views.append(IntervalView([(int(low), int(high), '', 'window')], lo=0, hi=top, title=f'The range from {low} to {high}' + (f', and where {num} is' if num else ''),
                                      marker=int(num) if num else None))
            views.append(ChipsView(chips, f"Every one with {n} digit{'' if n == 1 else 's'}"))
        views.append(ChipsView([(x, 'good') for x in found], 'Counted', empty='(none yet)'))
        rows = [('low', f'{low} ({len(low)})', 'window' if n == len(low) and k != 'done' else None),
                ('high', f'{high} ({len(high)})', 'window' if n == len(high) and k != 'done' else None)]
        if num:
            rows.append(('number', f'{num} ({n})', 'active'))
        cap, sub, hold = words(e, low, high, notes, seen)
        sc.frame(views, cap, sub, hold, side=MapView(rows, 'Who is compared?', headers=('', 'value (digits)')),
                 counters={'count': e['count']}, legend=legend if k != 'done' else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:                                    # both shortcuts pass both samples
        assert really_count(*a) == low_without_length(*a) == only_the_ends(*a) == want
    assert really_count(*HARD_LOW) == 6 and low_without_length(*HARD_LOW) == 3
    assert really_count(*HARD_BETWEEN) == 8 and only_the_ends(*HARD_BETWEEN) == 4
    return [
        (build(*HARD_LOW, 'Hard example: 50 to 200. Text order puts 101 before 50. Answer 6.', NOTES_LOW),
         "The numbers are compared as text, and as text 101 comes before 50. Leaving the length out of the check against low passes both "
         "samples. Here it throws away 101, 111 and 181, and answers 3. The right answer is 6."),
        (build(*HARD_BETWEEN, 'Hard example: 8 to 600. The two ends have 1 and 3 digits. Answer 8.', NOTES_BETWEEN),
         "There's a whole length between the two ends. Building only the lengths of low and high passes both samples, where nothing "
         "lies between. Here it misses 11, 69, 88 and 96, and answers 4. The right answer is 8."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'LeetCode example 1: how many numbers from 50 to 100 read the same upside down?')
    finish(sc, 248, "Watch what each number is compared with: only the end that has the same number of digits.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
