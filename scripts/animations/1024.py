#!/usr/bin/env python3
"""#1024 Video Stitching: from the end of the film, take the clip that gets it furthest.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([[0, 2], [4, 6], [8, 10], [1, 9], [1, 5], [5, 9]], 10)     # LeetCode example 1
SAMPLES = [(*MAIN, 3), ([[0, 1], [1, 2]], 5, -1),
           ([[0, 1], [6, 8], [0, 2], [5, 6], [0, 4], [0, 3], [6, 7], [1, 3], [4, 7], [1, 4], [2, 5], [2, 6], [3, 4],
             [4, 5], [5, 7], [6, 9]], 9, 3)]

# Hard examples (interactive page only), each breaking a first attempt.
# Notes are keyed by (round, step) or 'start' / 'done' / 'stuck', and hold the frame.
# 1) Taking the clip that shows the most new material. It passes all three of LeetCode's examples.
HARD_LONGEST = ([[1, 9], [0, 5], [4, 10], [3, 6]], 10)
NOTES_LONGEST = {
    'start': "The clip from 1 to 9 is the longest by far. It's tempting to start with it, but it doesn't start at 0.",
    (1, 'take'): "This has to come first, because nothing else shows the beginning.",
    (2, 'take'): "The long clip was one of the three. It's no use any more, because 10 is further than 9.",
    'done': "Take the clip that shows the most, and you'd get 3: the long one, and then one more on each side.",
}
# 2) Thinking in whole seconds, so that a clip may start one second after the last one ended.
HARD_GAP = ([[2, 5], [7, 10], [0, 3], [6, 9], [4, 5]], 10)
NOTES_GAP = {
    'start': "Look at the space between 5 and 6. The clips come very close there.",
    (2, 'late'): "All that's left starts at 6 or later. Watch what that means for the next round.",
    'stuck': "One clip ends at 5 and the next one starts at 6. Count in whole seconds, and that looks fine: you'd answer 4.",
}


def by_table(clips, time):
    """The slow, certain answer: the fewest clips that cover 0 to i, for every i."""
    best = [0] + [None] * time
    for i in range(1, time + 1):
        found = [best[s] + 1 for s, e in clips if s < i <= e and best[s] is not None]
        best[i] = min(found) if found else None
    return -1 if best[time] is None else best[time]


def most_new(clips, time):
    """First attempt 1: always take the clip that shows the most of what's still missing."""
    shown, used = set(), 0
    while len(shown) < time:
        new = max((set(range(s, min(e, time))) - shown for s, e in clips), key=len)
        if not new:
            return -1
        shown |= new
        used += 1
    return used


def whole_seconds(clips, time):
    """First attempt 2: the right rule, but a clip may start one second after the film ends."""
    used, end = 0, 0
    while end < time:
        far = max((e for s, e in clips if s <= end + 1), default=0)
        if far <= end:
            return -1
        end = far
        used += 1
    return used


def trace(clips, time):
    clips = [c[:] for c in clips]
    want = by_table(clips, time)
    events, chosen = [], []
    st = {'round': 0, 'best': None}

    def rec(kind, end=0, far=0, i=0, used=0, **kw):
        events.append(dict(kind=kind, end=end, far=far, i=i, used=used, clips=clips, chosen=list(chosen), **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def videoStitching(self, clips, time):
            clips.sort()
            rec('start')
            clips_used = 0
            current_end = 0
            farthest_reach = 0
            i = 0

            while current_end < time:
                st['round'] += 1
                while i < len(clips) and clips[i][0] <= current_end:
                    better = clips[i][1] > farthest_reach
                    old = st['best']
                    if better:
                        st['best'] = i
                    farthest_reach = max(farthest_reach, clips[i][1])
                    rec('look', current_end, farthest_reach, i, clips_used, better=better, old=old)
                    i += 1
                if i < len(clips):
                    rec('late', current_end, farthest_reach, i, clips_used)
                if farthest_reach <= current_end:
                    rec('stuck', current_end, farthest_reach, i, clips_used)
                    return -1
                current_end = farthest_reach
                clips_used += 1
                chosen.append(st['best'])
                rec('take', current_end, farthest_reach, i, clips_used)

            rec('done', current_end, farthest_reach, i, clips_used)
            return clips_used

    assert Solution().videoStitching(clips, time) == want
    return events


def words(e, time, note, seen):
    k = e['kind']
    first = k not in seen
    seen.add(k)
    clip = e['clips'][min(e['i'], len(e['clips']) - 1)]
    if k == 'start':
        return ("The clips, sorted by where they start. The film has to run from 0 to " + f"{time}.",
                note or "Nothing is covered yet, so the first clip has to start at 0.", KEY)
    if k == 'look':
        s, t = clip
        if e['better']:
            return (f"The clip from {s} to {t} may come next. With it, the film reaches {t}.",
                    "That's further than the others so far, so forget them." if e['old'] is not None and e['old'] not in e['chosen'] else '', STEP)
        return f"The clip from {s} to {t} may come next too, but it doesn't get further than {e['far']}.", '', 1.0
    if k == 'late':
        return (f"The next clip starts at {clip[0]}, and the film ends at {e['end']}. That's too late, so stop looking.",
                note or ("Because the clips are sorted, all the others start even later, or at the same point." if first else ''), KEY if note else 1.8 if first else 1.1)
    if k == 'take':
        s, t = e['clips'][e['chosen'][-1]]
        return (f"Take the clip that gets furthest: {s} to {t}. The film runs to {t} now, with {e['used']} clip{'s' if e['used'] > 1 else ''}.",
                note or ("Any other choice would leave us further back, with the same number of clips." if e['round'] == 2 else ''), KEY)
    if k == 'stuck':
        return f"The film ends at {e['end']}, and no clip gets it any further. The answer is -1.", note or "There's a hole that nothing fills.", END
    return f"The film is complete. The answer is {e['used']}.", note or "Each clip was looked at once, and only the best one of each round was used.", END


def build(data, subtitle, notes=None):
    clips, time = data
    sc = Scene('#1024 Video Stitching: get as far as you can', subtitle, side_width=270)
    legend = [(style('good')[1], 'used'), (ACTIVE, 'being looked at'), (style('gold')[1], 'furthest so far'), (style('muted')[1], 'not needed'), (style('bad')[1], 'starts too late')]
    seen = set()
    hi = max(time, max(c[1] for c in clips))
    for e in trace(clips, time):
        k = e['kind']
        note = next(((notes or {})[x] for x in (k, (e['round'], k)) if x in (notes or {})), '')
        bars = []
        for j, (s, t) in enumerate(e['clips']):
            looked = j < e['i'] or (j == e['i'] and k == 'look')
            st = 'plain'
            if j in e['chosen']:
                st = 'good'
            elif k == 'look' and j == e['i']:
                st = 'active'
            elif k in ('look', 'late') and j == e['best']:
                st = 'gold'
            elif looked:
                st = 'muted'
            elif k == 'late' and j == e['i']:
                st = 'bad'
            bars.append((s, t, f'[{s},{t}]', st))
        cap, sub, hold = words(e, time, note, seen)
        rows = [(f'{a + 1}', f'{e["clips"][j][0]} to {e["clips"][j][1]}', 'good') for a, j in enumerate(e['chosen'])]
        sc.frame(IntervalView(bars, lo=0, hi=hi, title='Clips (line: end of the film so far)', marker=e['end']), cap, sub, hold,
                 side=MapView(rows, 'Clips used', headers=('number', 'from and to'), empty='(none yet)'),
                 counters={'film ends at': e['end'], 'could reach': e['far']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for clips, time, want in SAMPLES:
        assert most_new(clips, time) == by_table(clips, time) == want
    assert [whole_seconds(c, t) for c, t, _ in SAMPLES] == [2, -1, 3]           # the first example catches this one
    assert by_table(*HARD_LONGEST) == 2 and most_new(*HARD_LONGEST) == 3
    assert by_table(*HARD_GAP) == -1 and whole_seconds(*HARD_GAP) == 4
    return [
        (build(HARD_LONGEST, 'Hard example: one long clip in the middle, and time = 10. Answer: 2.', NOTES_LONGEST),
         "Always take the clip that shows the most new material, and all three of LeetCode's examples come out right. Here, that takes the long clip "
         "first, and a piece is missing on both sides of it, so you'd need 3. From left to right, 2 clips are enough."),
        (build(HARD_GAP, 'Hard example: a small hole between 5 and 6, and time = 10. Answer: -1.', NOTES_GAP),
         "The numbers are points on a line, not whole seconds in a list. If you let a clip start one second after the last one ended, you'd answer 4 "
         "here. But nothing shows the time between 5 and 6, so the answer is -1."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'clips = {str(MAIN[0]).replace(" ", "")}, time = {MAIN[1]}')
    finish(sc, 1024, "Watch the second round: the clip from 1 to 5 would do, but the one from 1 to 9 gets further for the same price.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
