#!/usr/bin/env python3
"""#1333 Filter Restaurants by Vegan-Friendly, Price and Distance: throw out first, then sort by two keys.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The list of restaurants reports each one that is looked at.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

FIVE = [[1, 4, 1, 40, 10], [2, 8, 0, 50, 5], [3, 8, 1, 30, 4], [4, 10, 0, 10, 3], [5, 1, 1, 15, 1]]
MAIN = (FIVE, 1, 50, 10)                                         # LeetCode example 1
SAMPLES = [(MAIN, [3, 1, 5]), ((FIVE, 0, 50, 10), [4, 3, 2, 1, 5]), ((FIVE, 0, 30, 3), [4, 5])]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind, id) or by the kind of step, and hold the frame.
# 1) Sorting by rating only, and then turning the list around.
HARD_ORDER = ([[4, 7, 1, 20, 3], [9, 7, 0, 15, 6], [2, 9, 1, 30, 8], [6, 7, 1, 25, 5]], 0, 40, 10)
NOTES_ORDER = {
    'start': "Look at the ids: 4, 9, 2, 6. They aren't sorted. In LeetCode's examples, they always are.",
    ('place', 9): "Ratings are equal, so the ids decide: 9, then 6, then 4.",
    'done': "Sort by rating only and turn the list around, and you'd return 2, 6, 9, 4. The three with rating 7 are just the input backward.",
}
# 2) Gluing rating and id together: rating * 10000 + id.
HARD_GLUE = ([[90000, 1, 1, 10, 5], [5, 8, 1, 10, 5], [70000, 5, 1, 10, 5], [12, 6, 1, 10, 5]], 1, 20, 10)
NOTES_GLUE = {
    'start': "Only four restaurants, but two of them have huge ids. Ids can go up to 100,000.",
    ('place', 5): "Rating 8 is the best. The id only counts if two ratings are the same.",
    ('place', 90000): "Rating 1 is the worst one. The huge id doesn't help.",
    'done': "Sort by rating times 10000 plus id, and 90000 with rating 1 would beat 5 with rating 8.",
}


def by_picking(restaurants, vegan, price, distance):
    """The slow, certain answer: pick the best one again and again."""
    left = [r for r in restaurants if not (vegan and not r[2]) and r[3] <= price and r[4] <= distance]
    out = []
    while left:
        best = left[0]
        for r in left:
            if r[1] > best[1] or (r[1] == best[1] and r[0] > best[0]):
                best = r
        out.append(best[0])
        left.remove(best)
    return out


def first_attempt(restaurants, vegan, price, distance, key):
    """The right filter, but sorted by a single number and then turned around."""
    left = [r for r in restaurants if not (vegan and not r[2]) and r[3] <= price and r[4] <= distance]
    return [r[0] for r in sorted(left, key=key)][::-1]


def rating_only(r):
    return r[1]


def glued(r):
    return r[1] * 10000 + r[0]


def trace(restaurants, veganFriendly, maxPrice, maxDistance):
    events = []
    want = by_picking(restaurants, veganFriendly, maxPrice, maxDistance)

    def rec(kind, r=None, **kw):
        events.append(dict(kind=kind, r=r, **kw))

    class Watched(list):                                        # reports each restaurant as the loop reaches it
        def __iter__(self):
            for r in list.__iter__(self):
                rec('look', r)
                yield r

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def filterRestaurants(
            self,
            restaurants: list[list[int]],
            veganFriendly: int,
            maxPrice: int,
            maxDistance: int
        ) -> list[int]:
            rec('start')
            kept = [
                r for r in restaurants
                if (veganFriendly == 0 or r[2] == 1)
                and r[3] <= maxPrice
                and r[4] <= maxDistance
            ]
            rec('filtered', kept=list(kept))
            kept.sort(key=lambda r: (r[1], r[0]), reverse=True)
            for p in range(len(kept)):                          # display only: read the sorted list
                rec('place', kept[p], kept=list(kept), p=p)
            try:                                                # so the step is tied to the return line
                return [r[0] for r in kept]
            finally:
                rec('done', kept=list(kept))

    assert Solution().filterRestaurants(Watched(restaurants), veganFriendly, maxPrice, maxDistance) == want
    return events


def reason(r, vegan, price, distance):
    """The column that throws r out, or None. Checked in the order of the code."""
    return 2 if vegan and not r[2] else 3 if r[3] > price else 4 if r[4] > distance else None


def words(e, case, note):
    restaurants, vegan, price, distance = case
    k, r = e['kind'], e['r']
    if k == 'start':
        want = f"Price up to {price}, distance up to {distance}" + (', and vegan-friendly only.' if vegan else ". Vegan-friendly or not, we don't care.")
        return want, note or 'First throw out what breaks a limit. Then sort the rest.', KEY if note else 2.4
    if k == 'filtered':
        n = len(e['kept'])
        return (f"{n} of {len(restaurants)} are left. Now sort them.",
                note or "The key is a pair: the rating first, then the id. The id only counts if two ratings are the same.", 2.4)
    if k == 'done':
        return f"The answer is {', '.join(str(x[0]) for x in e['kept'])}.", note or 'Only the ids are returned, best rating first.', END
    if k == 'place':
        p, same = e['p'], [x for x in e['kept'] if x[1] == r[1]]
        cap = f"Restaurant {r[0]} comes {'first' if p == 0 else 'last' if p == len(e['kept']) - 1 else 'next'}, with rating {r[1]}."
        if len(same) > 1:
            cap = f"Restaurant {r[0]} comes {'first' if p == 0 else 'last' if p == len(e['kept']) - 1 else 'next'}. Its rating, {r[1]}, occurs {len(same)} times."
        return cap, note, KEY if note else STEP
    why = reason(r, vegan, price, distance)
    if why is None:
        edge = [t for t, on in (('price', r[3] == price), ('distance', r[4] == distance)) if on]
        cap = f"Restaurant {r[0]} costs {r[3]} and is {r[4]} away. It stays."
        return cap, note or (f"Its {edge[0]} is exactly the limit, and that's still allowed." if edge else ''), KEY if note or edge else STEP
    top = r[1] == max(x[1] for x in restaurants)
    cap = f"Restaurant {r[0]} " + {2: "isn't vegan-friendly", 3: f'costs {r[3]}', 4: f'is {r[4]} away'}[why] + ", so it's out."
    return cap, note or ('It has the best rating of all, but a filter is a filter.' if top else ''), KEY if note or top else STEP


def build(case, subtitle, notes=None):
    restaurants, vegan, price, distance = case
    sc = Scene('#1333 Filter Restaurants', subtitle, side_width=230)
    legend = [(ACTIVE, 'looking at'), (style('good')[1], 'stays'), (REJECT, 'breaks a limit')]
    done = []
    for e in trace(*case):
        k, r = e['kind'], e['r']
        note = (notes or {}).get((k, r[0]) if r else k, '')
        if k == 'look':
            done.append(r)
        looks = {}
        for y, x in enumerate(restaurants):
            if x not in done:
                continue
            why = reason(x, vegan, price, distance)
            for c in range(5):
                looks[y, c] = 'good' if why is None else 'muted'
            if x is r and k == 'look':
                looks.update({(y, c): 'active' for c in range(5)})
            if why is not None:
                looks[y, why] = 'bad'
            elif x is r and k == 'look':
                looks.update({(y, c): 'good' for c in (2, 3, 4)})
        shown = [[x[0], x[1], 'yes' if x[2] else 'no', x[3], x[4]] for x in restaurants]
        kept = e.get('kept', [x for x in done if reason(x, vegan, price, distance) is None])
        rows = [(str(x[0]), str(x[1]), *(['active'] if k == 'place' and x is r else ['good'] if k == 'done' or k == 'place' and t < e['p'] else [])) for t, x in enumerate(kept)]
        cap, sub, hold = words(e, case, note)
        table = TableView(shown, col_labels=['id', 'rating', 'vegan', 'price', 'away'], styles=looks)
        sc.frame(table, cap, sub, hold, side=MapView(rows, 'Sorted' if k in ('place', 'done') else 'Kept', headers=('id', 'rating'), empty='(nobody yet)'),
                 legend=legend, counters={'price': f'≤ {price}', 'away': f'≤ {distance}'})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_picking(*case) == first_attempt(*case, rating_only) == first_attempt(*case, glued) == want
    assert by_picking(*HARD_ORDER) == [2, 9, 6, 4] and first_attempt(*HARD_ORDER, rating_only) == [2, 6, 9, 4]
    assert by_picking(*HARD_GLUE) == [5, 12, 70000, 90000] and first_attempt(*HARD_GLUE, glued) == [70000, 90000, 5, 12]
    return [
        (build(HARD_ORDER, 'Hard example: the ids of the input are not sorted. Answer: [2,9,6,4].', NOTES_ORDER),
         "Sort by rating only and turn the list around. Equal ratings then come out in the reverse order of the input. In LeetCode's examples, the input is "
         "sorted by id, so that's right by accident. Here it isn't, and you'd return [2,6,9,4]. The answer is [2,9,6,4]."),
        (build(HARD_GLUE, 'Hard example: ids with five digits. Answer: [5,12,70000,90000].', NOTES_GLUE),
         "Make one number out of the two: rating times 10000, plus id. There are at most 10,000 restaurants, so that looks safe, and it passes all three "
         "examples. But ids go up to 100,000. Here you'd return [70000,90000,5,12], and the answer is [5,12,70000,90000]."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: veganFriendly = 1, maxPrice = 50, maxDistance = 10')
    finish(sc, 1333, "Watch restaurant 4: it has the best rating, but it's thrown out before anybody sorts anything.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
