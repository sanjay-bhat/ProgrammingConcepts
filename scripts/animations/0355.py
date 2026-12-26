#!/usr/bin/env python3
"""#355 Design Twitter: only the last tweet of each person can be the next one in the feed.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import heapq
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

POST, FEED, FOLLOW, UNFOLLOW = 'postTweet', 'getNewsFeed', 'follow', 'unfollow'
MAIN = [(POST, 1, 5), (FEED, 1), (FOLLOW, 1, 2), (POST, 2, 6), (FEED, 1), (UNFOLLOW, 1, 2), (FEED, 1)]      # LeetCode example 1
MAIN_ANSWER = [[5], [6, 5], [5]]

# Hard examples (interactive page only). Both first attempts pass LeetCode's example.
# Notes are keyed by (number of the call, kind of step), or by the kind alone, and hold the frame.
# 1) Delivering each tweet to the followers at the moment when it's posted.
HARD_LATE = [(POST, 2, 11), (POST, 2, 12), (FOLLOW, 1, 2), (POST, 2, 13), (POST, 1, 14), (FEED, 1), (UNFOLLOW, 1, 1), (UNFOLLOW, 1, 3), (FEED, 1)]
NOTES_LATE = {
    'start': "User 2 posts two tweets before anybody follows them. Do these belong in the feed of user 1 later?",
    (2, 'follow'): "User 2 has written 11 and 12 already. If a tweet only goes to those who follow at that moment, user 1 never gets them.",
    (5, 'answer'): "11 and 12 are here, although user 1 started to follow later. The feed is built when somebody asks for it.",
    (6, 'unfollow'): "It's a strange call, but it mustn't hide your own tweets.",
    (8, 'answer'): "Tweet 14 is still there. We add you to the authors in every feed, so nothing can take you out.",
    'done': "Deliver each tweet only once, when it's posted, and both feeds would be 14 and 13.",
}
# 2) Sorting by the number of the tweet. Here there are also more than ten.
HARD_ORDER = [(POST, 1, 90), (POST, 2, 80), (POST, 3, 10), (POST, 2, 70), (POST, 1, 20), (POST, 2, 60), (POST, 3, 40),
              (POST, 2, 30), (POST, 1, 50), (POST, 3, 15), (POST, 2, 5), (POST, 1, 25), (FOLLOW, 1, 2), (FOLLOW, 1, 3), (FEED, 1)]
NOTES_ORDER = {
    'start': "There will be twelve tweets, and their numbers are all mixed up. Only ten fit into a feed.",
    (14, 'answer'): "That's ten, so we stop. The two oldest are left out, 90 and 80, although they have the largest numbers.",
    'done': "Sort by the numbers, and the feed would start with 90 and 80, the two that don't belong there at all.",
}


def by_scanning(calls):
    """The slow, certain answer: walk back through all the tweets of everybody."""
    posts, pairs, out = [], set(), []
    for op, a, *b in calls:
        if op == POST:
            posts.append((a, b[0]))
        elif op == FOLLOW:
            pairs.add((a, b[0]))
        elif op == UNFOLLOW:
            pairs.discard((a, b[0]))
        else:
            out.append([t for u, t in reversed(posts) if u == a or (a, u) in pairs][:10])
    return out


def deliver(calls):
    """First attempt 1: a tweet goes to the author and the followers of that moment, once."""
    boxes, pairs, out = {}, set(), []
    for op, a, *b in calls:
        if op == POST:
            for u in {a} | {f for f, who in pairs if who == a}:
                boxes.setdefault(u, []).append((a, b[0]))
        elif op == FOLLOW:
            pairs.add((a, b[0]))
        elif op == UNFOLLOW:
            pairs.discard((a, b[0]))
        else:
            out.append([t for u, t in reversed(boxes.get(a, [])) if u == a or (a, u) in pairs][:10])
    return out


def by_number(calls):
    """First attempt 2: the tweet with the largest number counts as the newest."""
    posts, pairs, out = [], set(), []
    for op, a, *b in calls:
        if op == POST:
            posts.append((a, b[0]))
        elif op == FOLLOW:
            pairs.add((a, b[0]))
        elif op == UNFOLLOW:
            pairs.discard((a, b[0]))
        else:
            out.append(sorted((t for u, t in posts if u == a or (a, u) in pairs), reverse=True)[:10])
    return out


def trace(calls):
    events = []
    st = dict(call=-1, out=[], tweets={}, following={}, heap=[], feed=[], asking=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, call=st['call'], out=list(st['out']), heap=sorted(st['heap']), feed=list(st['feed']), asking=st['asking'],
                           tweets={u: list(v) for u, v in st['tweets'].items()}, following={u: set(v) for u, v in st['following'].items()}, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Twitter:

        def __init__(self):
            self.now = 0
            self.tweets = {}
            self.following = {}
            st.update(tweets=self.tweets, following=self.following)          # display only
            rec('start')

        def postTweet(self, userId: int, tweetId: int) -> None:
            self.now += 1
            self.tweets.setdefault(userId, []).append((self.now, tweetId))
            rec('post', user=userId, tweet=tweetId, time=self.now)

        def getNewsFeed(self, userId: int) -> list[int]:
            heap = []
            st.update(heap=heap, feed=[], asking=userId)                     # display only
            for author in self.following.get(userId, set()) | {userId}:
                posts = self.tweets.get(author, [])
                if posts:
                    time, tweet = posts[-1]
                    heapq.heappush(heap, (-time, tweet, author, len(posts) - 1))
                    rec('offer', user=author, tweet=tweet, time=time)

            feed = []
            st['feed'] = feed                                                # display only
            while heap and len(feed) < 10:
                _, tweet, author, i = heapq.heappop(heap)
                feed.append(tweet)
                rec('take', user=author, tweet=tweet, time=-_, i=i)
                if i > 0:
                    time, older = self.tweets[author][i - 1]
                    heapq.heappush(heap, (-time, older, author, i - 1))
                    rec('refill', user=author, tweet=older, time=time, i=i - 1)
            try:                                                             # so the step is tied to the return line
                return feed
            finally:
                rec('answer', user=userId)
                st.update(heap=[], feed=[], asking=None)

        def follow(self, followerId: int, followeeId: int) -> None:
            self.following.setdefault(followerId, set()).add(followeeId)
            rec('follow', user=followerId, other=followeeId)

        def unfollow(self, followerId: int, followeeId: int) -> None:
            known = followeeId in self.following.get(followerId, set())      # display only
            self.following.get(followerId, set()).discard(followeeId)
            rec('unfollow', user=followerId, other=followeeId, known=known)

    twitter = Twitter()
    for n, (op, *args) in enumerate(calls):
        st['call'] = n
        got = getattr(twitter, op)(*args)
        if op == FEED:
            st['out'].append(got)
    st['call'] = len(calls)
    rec('done')
    assert st['out'] == by_scanning(calls)
    return events


def listed(items):
    items = [str(x) for x in items]
    return items[0] if len(items) == 1 else ', '.join(items[:-1]) + ' and ' + items[-1] if items else 'empty'


def words(e, note, first):
    k, u, t = e['kind'], e.get('user'), e.get('tweet')
    hold = KEY if note else STEP
    if k == 'start':
        return "Every user gets their own list of tweets, and a set of people they follow.", note or "The interesting part is the news feed. Watch where the next tweet can come from.", KEY
    if k == 'done':
        return f"That's all. The last feed was {listed(e['out'][-1])}.", note or "The feed is put together each time somebody asks. So it always fits who they're following right now.", END
    if k == 'post':
        return f"User {u} posts tweet {t}. It goes to the end of their list, with time {e['time']}.", note, KEY if note else (STEP if len(e['tweets'][u]) < 2 else QUICK)
    if k == 'follow':
        return f"User {u} follows user {e['other']} now.", note, hold
    if k == 'unfollow':
        return (f"User {u} doesn't follow user {e['other']} any more." if e['known'] else
                f"User {u} unfollows {'themselves' if u == e['other'] else 'user ' + str(e['other'])}. They weren't in the set, so nothing happens."), note, hold
    if k == 'offer':
        own = u == e['asking']
        return (f"The feed for user {e['asking']}. The last tweet of user {u} is {t}. Put it into the heap.",
                note or ("Your own tweets always belong to the feed." if own else f"All the other tweets of user {u} are older. So they can't be the newest one."), hold)
    if k == 'take':
        rest = len(e['heap'])
        return (f"Tweet {t} is the newest one in the heap, so it comes out. It's number {len(e['feed'])} in the feed.",
                note or (f"Time {e['time']} is later than all the others in the heap. And every tweet that isn't in there is older still." if first and rest else ''),
                KEY if note or (first and rest) else STEP)
    if k == 'refill':
        return (f"User {u} has an older tweet, {t}. It takes the free place in the heap.",
                note or ("Without this step, everybody would get only one tweet into the feed." if first else ''), KEY if first or note else STEP)
    return f"The feed of user {u} is {listed(e['feed'])}.", note or ("The heap is empty, so there's nothing more to add." if not e['heap'] else ''), hold


def build(calls, subtitle, notes=None):
    sc = Scene("#355 Design Twitter: who has the newest tweet?", subtitle, side_width=230)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this step'), (style('window')[1], 'in the heap'), (style('good')[1], 'in the feed')]
    users = sorted({c[1] for c in calls if c[0] == POST})
    for e in trace(calls):
        k = e['kind']
        note = notes.get((e['call'], k), notes.get(k, ''))
        waiting = {t for _, t, _, _ in e['heap']}
        rows = []
        for u in users:
            posts = e['tweets'].get(u, [])
            part = e['asking'] is None or u == e['asking'] or u in e['following'].get(e['asking'], ())
            looks = {}
            for i, (_, t) in enumerate(posts):
                looks[i] = 'good' if t in e['feed'] else 'window' if t in waiting else 'plain' if part else 'muted'
                if t == e.get('tweet'):
                    looks[i] = 'active'
            rows.append(ArrayView([t for _, t in posts] or [None], styles=looks if posts else {0: 'muted'},
                                  subs={i: f'time {when}' for i, (when, _) in enumerate(posts)}, title=f'user {u}', indices=False, cell=56))
        pairs = [f"{a} follows {listed(sorted(b))}" for a, b in sorted(e['following'].items()) if b]
        rows.append(ChipsView(pairs, title='Who follows whom', empty='(nobody follows anybody)'))
        if k == 'done':
            rows.append(ChipsView([(listed(f), 'good') for f in e['out']], title='All the feeds, the newest tweet first'))
        else:
            rows.append(ChipsView([(str(t), 'good') for t in e['feed']], title=f"Feed of user {e['asking']}" if e['asking'] else 'Feed', empty='(empty)'))
        heap = [(f'{t} by {a}', f'time {-w}', 'active' if t == e.get('tweet') else 'window') for w, t, a, _ in e['heap']]
        cap, sub, hold = words(e, note, k not in seen)
        if k != 'take' or e['heap']:
            seen.add(k)
        sc.frame(rows, cap, sub, hold, legend=legend, side=MapView(heap, 'Heap: newest on top', headers=('tweet', 'posted at'), empty='(empty)'),
                 counters={'tweets': sum(len(v) for v in e['tweets'].values())})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert by_scanning(MAIN) == deliver(MAIN) == by_number(MAIN) == MAIN_ANSWER           # both pass LeetCode's example
    assert by_scanning(HARD_LATE) == [[14, 13, 12, 11]] * 2 and deliver(HARD_LATE) == [[14, 13]] * 2
    assert by_scanning(HARD_ORDER) == [[25, 5, 15, 50, 30, 40, 60, 20, 70, 10]] and by_number(HARD_ORDER) == [[90, 80, 70, 60, 50, 40, 30, 25, 20, 15]]
    return [
        (build(HARD_LATE, 'Hard example: user 2 has posted already when user 1 starts to follow.', NOTES_LATE),
         "Give each tweet to the followers at the moment when it's posted. That passes LeetCode's example, because the follow comes before the tweet there. "
         "Here, two tweets are older than the follow, and they'd be missing. You'd return 14 and 13. The right feed is 14, 13, 12 and 11."),
        (build(HARD_ORDER, 'Hard example: twelve tweets by three users, and the numbers are mixed up.', NOTES_ORDER),
         "Use the number of a tweet as its time. That passes LeetCode's example, because 6 is posted after 5. Here, the numbers say nothing about the "
         "order, and your feed would start with the two oldest tweets, 90 and 80. The right one starts with 25 and 5, and leaves these two out."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: two users, two tweets, and three feeds')
    finish(sc, 355, "Watch the second feed: only the last tweet of each person is in the heap, and the newest of them comes next.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
