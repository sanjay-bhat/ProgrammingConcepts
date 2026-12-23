#!/usr/bin/env python3
"""#875 Koko Eating Bananas: binary search over the SPEED, not the piles.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The per-pile hour breakdown shown
under the piles is checked against the solution's own `hours` total.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

PILES, H = [3, 6, 7, 11], 8          # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, speed) or 'start' /
# 'done' and replace that frame's second caption line (held as a KEY moment).
# 1) There are exactly as many hours as bananas, so the answer is 1, the slowest speed.
#    Starting at lo = 0 passes all three LeetCode samples, but here it goes on to try
#    speed 0 and divides by zero.
HARD1 = ([8, 3, 1], 12)
HARD1_NOTES = {
    'start': "Start lo at 1, not 0. With h = 12, there's an hour for every banana, so this search goes all the way down.",
    ('fits', 2): "Only speeds 1 and 2 are left. If lo had started at 0, speed 0 would still be in the range too.",
    ('fits', 1): "lo and hi are both 1, so the search stops. If lo were 0, the next guess would be speed 0, and p / 0 crashes.",
    'done': "Exactly one hour per banana. Starting at lo = 0 passes every LeetCode sample and crashes on this input.",
}
# 2) The first speed tried is the answer, and every later guess is too slow. hi = mid - 1
#    returns 5 (6 hours, too slow). Rounding the hours down returns 4. Answer: 6.
HARD2 = ([12, 6, 5], 5)
HARD2_NOTES = {
    'start': "Here the very first guess turns out to be the answer. The search has to hold on to it until the end.",
    ('fits', 6): "Setting hi = 5 would throw 6 away for good, and 6 is the answer. Nothing below it will fit.",
    ('slow', 5): "Rounding down would count 2 + 1 + 1 = 4 hours here, and speed 5 would wrongly look fast enough.",
    'done': "hi = mid - 1 would have returned 5, a speed that takes 6 hours. Rounding down would have returned 4.",
}


def trace(piles, h):
    events, tried = [], []
    st = {'lo': None, 'hi': None, 'mid': None, 'fits_from': max(piles), 'slow_upto': 0}

    def rec(kind, **kw):
        events.append(dict(kind=kind, tried=list(tried), **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    lo, hi = 1, max(piles)
    st.update(lo=lo, hi=hi)
    rec('start')
    while lo < hi:
        mid = lo + (hi - lo) // 2
        st['mid'] = mid
        rec('mid')
        hours = sum(math.ceil(p / mid) for p in piles)
        each = [math.ceil(p / mid) for p in piles]          # display only
        assert sum(each) == hours
        for i in range(len(piles)):
            rec('pile', i=i, each=each[:i + 1])
        if hours <= h:
            hi = mid
            st['fits_from'] = mid
            tried.append((mid, hours, True))
            st.update(lo=lo, hi=hi)
            rec('fits', hours=hours, each=each)
        else:
            lo = mid + 1
            st['slow_upto'] = mid
            tried.append((mid, hours, False))
            st.update(lo=lo, hi=hi)
            rec('slow', hours=hours, each=each)
    st['mid'] = None
    rec('done', answer=lo, each=[math.ceil(p / lo) for p in piles])   # display only
    return events


def words(e, first, PILES, H, notes=None):
    cap, sub, hold = _words(e, first, PILES, H)
    note = (notes or {}).get(e['kind'] if e['kind'] in ('start', 'done') else (e['kind'], e['mid']))
    if note:
        sub, hold = note, (END if e['kind'] == 'done' else KEY)
    return cap, sub, hold


def _words(e, first, PILES, H):
    k = e['kind']
    if k == 'start':
        return (f"Search the speeds 1 to {max(PILES)}, not the piles.",
                f"At speed {max(PILES)} every pile takes one hour, and h ≥ {len(PILES)} piles, so {max(PILES)} always fits.", KEY)
    if k == 'mid':
        return (f"Range is {e['lo']}..{e['hi']}. Try the middle speed: {e['mid']} banana{'s' if e['mid'] > 1 else ''} an hour.",
                "Add up how many hours every pile would take at this speed.", STEP)
    if k == 'pile':
        i, m = e['i'], e['mid']
        p, hrs = PILES[i], e['each'][-1]
        if first.get('roundup') == id(e):
            what = (f"{p} bananas take less than an hour at speed {m}, but cost a whole hour."
                    if p < m else f"{p}/{m} isn't a whole number, so it rounds up to {hrs} hours.")
            return (f"Pile {p}: {what}",
                    "She waits out the rest of the hour instead of starting the next pile, so round UP.", KEY)
        return (f"Pile {p} at speed {m}: {hrs} hour{'s' if hrs > 1 else ''}.", "", QUICK)
    if k == 'fits':
        m = e['mid']
        if first.get('fits') == id(e):
            return (f"{e['hours']} hours ≤ {H}: speed {m} fits. Set hi = {m}, not {m - 1}.",
                    f"{m} might be the answer itself, and every faster speed fits too.", KEY)
        return (f"{e['hours']} hours ≤ {H}: speed {m} fits, so hi = {m}.",
                "Keep it in range: it might be the smallest one that works.", STEP * 1.4)
    if k == 'slow':
        m = e['mid']
        return (f"{e['hours']} hours > {H}: speed {m} is too slow, so lo = {m + 1}.",
                f"Every speed up to {m} is too slow as well, so they're all ruled out.", KEY)
    return (f"lo and hi meet at {e['answer']}. Answer: speed {e['answer']}.",
            f"{sum(e['each'])} hours, within the {H} allowed. Each guess halved the range: a billion speeds need only about 30.", END)


def speed_styles(e, PILES):
    out = {}
    for s in range(1, max(PILES) + 1):
        if s <= e['slow_upto']:
            out[s - 1] = 'bad'
        elif s >= e['fits_from']:
            out[s - 1] = 'good'
        else:
            out[s - 1] = 'window'
    if e['mid'] is not None and e['kind'] in ('mid', 'pile'):
        out[e['mid'] - 1] = 'active'
    return out


def build(PILES, H, notes=None):
    events = trace(PILES, H)
    first = {}
    for e in events:
        if e['kind'] == 'pile' and 'roundup' not in first and PILES[e['i']] % e['mid']:
            first['roundup'] = id(e)
        if e['kind'] == 'fits' and 'fits' not in first:
            first['fits'] = id(e)
    sc = Scene('#875 Koko Eating Bananas: binary search on speed',
               f'piles = {PILES}, h = {H}. Find the smallest speed that finishes in time.')
    legend = [(style('good')[1], 'fits'), (style('bad')[1], 'too slow'),
              (style('window')[1], 'not known yet'), (ACTIVE, 'speed being tried')]
    for e in events:
        speeds = ArrayView(list(range(1, max(PILES) + 1)), speed_styles(e, PILES),
                           pointers={'lo': e['lo'] - 1, 'hi': e['hi'] - 1}
                           if e['kind'] != 'done' else {'answer': e['answer'] - 1},
                           window=(e['lo'] - 1, e['hi'] - 1), title='speed', indices=False)
        each = e.get('each', [])
        pstyles = {}
        if e['kind'] == 'pile':
            pstyles = {j: 'gold' for j in range(e['i'])}
            pstyles[e['i']] = 'active'
        elif e['kind'] == 'done':
            pstyles = {j: 'good' for j in range(len(PILES))}
        elif e['kind'] in ('fits', 'slow'):
            pstyles = {j: 'good' if e['kind'] == 'fits' else 'bad' for j in range(len(PILES))}
        subs = {j: f'{v}h' for j, v in enumerate(each)}
        piles = ArrayView(PILES, pstyles, title='piles', subs=subs, indices=False, cell=62)
        rows = [(f'k = {m}', f'{hrs}h  {"fits" if ok else "too slow"}', 'good' if ok else 'bad')
                for m, hrs, ok in e['tried']]
        hours = sum(each) if each else '-'
        cap, sub, hold = words(e, first, PILES, H, notes)
        sc.frame([speeds, piles], cap, sub, hold,
                 side=MapView(rows, 'Speeds tried', headers=('speed', 'hours, verdict'),
                              empty='(none yet)'),
                 counters={'hours': hours, 'h': H}, legend=legend)
    return sc


def search(piles, h, lo=1, drop=0, hours_for=lambda p, k: math.ceil(p / k)):
    """The notebook's search, with switches for the first attempts it warns about."""
    hi = max(piles)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if sum(hours_for(p, mid) for p in piles) <= h:
            hi = mid - drop
        else:
            lo = mid + 1
    return lo


def prove():
    """The first attempts get the hard examples wrong; lo = 0 passes every LeetCode sample."""
    answer = lambda piles, h: trace(piles, h)[-1]['answer']
    for piles, h, ans in ((PILES, H, 4), ([30, 11, 23, 4, 20], 5, 30), ([30, 11, 23, 4, 20], 6, 23)):
        assert answer(piles, h) == search(piles, h) == search(piles, h, lo=0) == ans
    assert answer(*HARD1) == 1
    try:
        search(*HARD1, lo=0)
        raise AssertionError('lo = 0 should have divided by zero')
    except ZeroDivisionError:
        pass
    assert answer(*HARD2) == 6 and search(*HARD2, drop=1) == 5
    assert search(*HARD2, hours_for=lambda p, k: p // k) == 4


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(*HARD1, HARD1_NOTES),
             "The answer is the slowest speed of all, 1. Starting the search at lo = 0 passes all three LeetCode "
             "samples, but here it goes on to try speed 0 and divides by zero."),
            (build(*HARD2, HARD2_NOTES),
             "The first speed tried is the answer. Setting hi = mid - 1 throws it away and returns 5, which is too "
             "slow. Rounding the hours down returns 4, which is slower still. The answer is 6.")]


def main():
    args = cli()
    sc = build(PILES, H)
    finish(sc, 875, "Watch speed 6 fit and hi drop to 6, not 5: the guess that works stays in range, "
                    "because it might be the answer.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
