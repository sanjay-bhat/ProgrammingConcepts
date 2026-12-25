#!/usr/bin/env python3
"""#1242 Web Crawler Multithreaded: claim a page the moment you find it, and fetch many pages at once.

The trace comes from running the notebook's Python solution, and its lines are unchanged. Only the thread pool is
replaced: `Pool` has a clock of its own, so every page takes the time that's written down here, and the recording is
the same every time. Nothing goes over the network: the pages and their links are the ones listed below.
"""
import os
import sys
from urllib.parse import urlparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

Y, G, X, E = 'http://news.yahoo.com', 'http://news.google.com', 'http://example.com', 'http://example.com.test'
# links: page -> links on it. ms: how long each page takes. show: name in the circle, and where it is drawn.
MAIN = dict(                                                     # LeetCode example 1
    start=Y + '/news/topics/',
    links={Y: [Y + '/us'], Y + '/news': [], Y + '/news/topics/': [Y, Y + '/news'], G: [Y + '/news/topics/', Y + '/news'], Y + '/us': []},
    ms={Y: 12, Y + '/news': 6, Y + '/news/topics/': 10, Y + '/us': 8},
    show={Y + '/news/topics/': ('topics', (0, .5)), Y: ('yahoo', (.36, .05)), Y + '/news': ('news', (.36, .95)), Y + '/us': ('us', (.72, .05)), G: ('google', (1, .95))})
SAMPLE2 = dict(start=G, links={Y: [Y + '/news/topics/'], Y + '/news': [], Y + '/news/topics/': [Y + '/news'],
                               G: [Y + '/news/topics/', Y + '/news', Y]}, ms={}, show={})

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by the number of the step, or by 'start' / 'done', and hold the frame.
# 1) Marking a page as visited only when it has arrived.
HARD_LATE = dict(
    start=X + '/a',
    links={X + '/a': [X + '/b', X + '/c'], X + '/b': [X + '/d'], X + '/c': [X + '/d'], X + '/d': [X + '/a']},
    ms={X + '/a': 8, X + '/b': 9, X + '/c': 11, X + '/d': 12},
    show={X + '/a': ('a', (0, .5)), X + '/b': ('b', (.4, .05)), X + '/c': ('c', (.4, .95)), X + '/d': ('d', (.8, .5))})
NOTES_LATE = {
    'start': 'Two pages will link to the same third page. So when exactly does a page count as visited?',
    'known': "Page d hasn't arrived yet, it's only on its way. But it's on the list already, so nobody asks for it again.",
    'done': "Put a page on the list only when it has arrived, and you'd fetch d twice, and return it twice.",
}
# 2) Comparing only the beginning of the address.
HARD_PREFIX = dict(
    start=X + '/a',
    links={X + '/a': [X + '/b', E + '/x'], X + '/b': [X + '/a', E + '/y'], E + '/x': [E + '/y'], E + '/y': []},
    ms={X + '/a': 8, X + '/b': 10, E + '/x': 6, E + '/y': 6},
    show={X + '/a': ('a', (0, .5)), X + '/b': ('b', (.42, .05)), E + '/x': ('x', (.55, .95)), E + '/y': ('y', (1, .5))})
NOTES_PREFIX = {
    'start': 'Pages x and y are at example.com.test. Their addresses begin with the same letters as those of a and b.',
    'page': "x is at example.com.test. The hostname only ends at the slash, so this is a different one.",
    'done': "Only check how the address begins, and you'd return x and y as well.",
}


class Page:
    """What pool.submit hands out: one page on its way."""

    def __init__(self, job, url, start, end):
        self.job, self.url, self.start, self.end = job, url, start, end

    def result(self):
        return self.value


class Pool:
    """Stands in for ThreadPoolExecutor and as_completed, with `size` workers and a clock that doesn't depend on the computer."""

    def __init__(self, ms, size=4, tell=lambda kind, **kw: None):
        self.ms, self.free, self.now, self.pages, self.tell = ms, [0] * size, 0, [], tell

    def __call__(self):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def submit(self, job, url):
        k = min(range(len(self.free)), key=lambda i: self.free[i])
        start = max(self.now, self.free[k])
        self.free[k] = start + self.ms.get(url, 10)
        self.pages.append(Page(job, url, start, self.free[k]))
        self.tell('submit', url=url)
        return self.pages[-1]

    def as_completed(self, pages):
        for page in sorted(pages, key=lambda p: (p.end, self.pages.index(p))):     # a copy, like the real one makes
            self.now = max(self.now, page.end)
            page.value = page.job(page.url)
            self.tell('page', url=page.url, kept=page.value)
            yield page


class HtmlParser:
    """LeetCode's interface. Counts how often each page is asked for."""

    def __init__(self, links):
        self.links, self.asked = links, []

    def getUrls(self, url):
        self.asked.append(url)
        return list(self.links[url])


def reachable(case):
    """The slow, certain answer: one page after the other."""
    host, seen, todo = urlparse(case['start']).netloc, {case['start']}, [case['start']]
    while todo:
        for u in case['links'][todo.pop()]:
            if urlparse(u).netloc == host and u not in seen:
                seen.add(u)
                todo.append(u)
    return sorted(seen)


def first_attempt(case, late=False, prefix=False):
    """late: a page is only marked once it has arrived. prefix: the address only has to begin with the hostname."""
    pool, parser = Pool(case['ms']), HtmlParser(case['links'])
    host = urlparse(case['start']).netloc
    same = (lambda u: u.startswith('http://' + host)) if prefix else (lambda u: urlparse(u).netloc == host)
    visited, result = set() if late else {case['start']}, []
    pages = {pool.submit(parser.getUrls, case['start'])}
    while pages:
        done = set()
        for p in pool.as_completed(pages):
            done.add(p)
            result.append(p.url)
            visited.add(p.url)
            for u in p.result():
                if same(u) and u not in visited:
                    if not late:
                        visited.add(u)
                    pages.add(pool.submit(parser.getUrls, u))
        pages -= done
    return sorted(result)


def trace(case):
    events, st = [], dict(visited=set())

    def rec(kind, **kw):
        events.append(dict(kind=kind, now=pool_.now, pages=[(p.url, p.start, p.end) for p in pool_.pages], visited=set(st['visited']), **kw))

    pool_ = Pool(case['ms'], tell=rec)
    ThreadPoolExecutor, as_completed = pool_, pool_.as_completed

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def crawl(self, startUrl: str, htmlParser: 'HtmlParser') -> list[str]:
            host = urlparse(startUrl).netloc
            visited = {startUrl}
            st['visited'] = visited                              # display only
            rec('start')

            def fetch(url: str) -> list[str]:
                return [
                    u for u in htmlParser.getUrls(url)
                    if urlparse(u).netloc == host
                ]

            with ThreadPoolExecutor() as pool:
                futures = {pool.submit(fetch, startUrl)}
                while futures:
                    done_futures = set()
                    for f in as_completed(futures):
                        done_futures.add(f)
                        for url in f.result():
                            known = url in visited               # display only
                            if url not in visited:
                                visited.add(url)
                                futures.add(pool.submit(fetch, url))
                            if known:                            # display only
                                rec('known', url=url, source=f.url)
                    futures -= done_futures

            try:                                                 # so the step is tied to the return line
                return list(visited)
            finally:
                rec('done')

    parser = HtmlParser(case['links'])
    assert sorted(Solution().crawl(case['start'], parser)) == reachable(case) == sorted(parser.asked)     # each page once
    return events


def listed(xs):
    return ' and '.join([', '.join(xs[:-1]), xs[-1]] if len(xs) > 1 else xs)


def words(e, case, notes, seen):
    k, now, name = e['kind'], e['now'], lambda u: case['show'][u][0]
    first = k not in seen
    seen.add(k)
    note = notes.pop(k, '') if k != 'page' or len(case['links'][e['url']]) > len(e['kept']) else ''
    if k == 'start':
        return (f"Start at the page {name(case['start'])}. Collect all the pages with the same hostname, {urlparse(case['start']).netloc}.",
                note or 'Fetching a page takes several milliseconds, and most of that is waiting. So we want to wait for many pages at once.', KEY)
    if k == 'done':
        one = sum(b - a for _, a, b in e['pages'])
        return (f"No page is on its way any more, so we're done: {len(e['visited'])} pages after {now} milliseconds.",
                note or f'One page after the other, the same pages would have taken {one} milliseconds.', END)
    if k == 'submit':
        u = e['url']
        busy = [name(v) for v, a, b in e['pages'][:-1] if b > now]
        if u == case['start']:
            return f"The page {name(u)} goes onto the list, and a worker starts to fetch it.", '', 1.5
        return (f"The page {name(u)} is new. Put it on the list at once, and send a worker to fetch it.",
                f"The page {listed(busy)} {'is' if len(busy) == 1 else 'are'} still on the way. The two don't have to wait for each other." if len(busy) == 1 else '', KEY if busy else 1.8)
    if k == 'known':
        return f"The page {name(e['source'])} also links to {name(e['url'])}. But that's on the list already, so skip it.", note, KEY
    u, links = e['url'], case['links'][e['url']]
    out = [name(v) for v in links if v not in e['kept']]
    head = f'After {now} milliseconds, the page {name(u)} is here. ' + (f"It links to {listed([name(v) for v in links])}." if links else 'There are no links on it.')
    return head, note or (f"{listed(out)} {'has' if len(out) == 1 else 'have'} a different hostname, so we don't go there." if out else ''), KEY if note else 1.8


def build(case, subtitle, notes=None):
    sc = Scene('#1242 Web Crawler Multithreaded', subtitle, side_width=230)
    legend = [(style('window')[1], 'on its way'), (style('good')[1], 'here'), (REJECT, 'different hostname')]
    events, notes, seen = trace(case), dict(notes or {}), set()
    name = lambda u: case['show'][u][0]
    host = urlparse(case['start']).netloc
    edges = [(u, v) for u, links in case['links'].items() for v in links]
    n, end = len(events[-1]['pages']), events[-1]['now']
    for e in events:
        k, now, u = e['kind'], e['now'], e.get('url')
        here = {v for v, a, b in e['pages'] if b < now or b == now and k == 'done'} | ({u} if k == 'page' else set())
        here |= {x['url'] for x in events[:events.index(e)] if x['kind'] == 'page'}
        looks = {v: 'good' if v in here else 'window' if v in e['visited'] else 'plain' for v in case['links']}
        lines, bars = {}, []
        if k == 'page':
            for v in case['links'][u]:
                lines[(u, v)] = 'active' if v in e['kept'] else 'bad'
                if v not in e['kept']:
                    looks[v] = 'bad'
        if k == 'known':
            lines[(e['source'], u)] = 'bad'
        if k == 'submit' and u != case['start']:
            src = next(x['url'] for x in reversed(events[:events.index(e)]) if x['kind'] == 'page')
            lines[(src, u)] = 'good'
        for v, a, b in e['pages']:
            bars.append((a, b, name(v), 'good' if v in here else 'window'))
        for _ in range(n - len(bars)):
            bars.append((0, 0, '', 'plain'))
        rows = [(name(v), 'here' if v in here else 'on its way', *(['good'] if v in here else ['window'])) for v in [p[0] for p in e['pages']] if v in e['visited']]
        if k == 'start':
            rows = [(name(case['start']), 'next')]
        cap, sub, hold = words(e, case, notes, seen)
        graph = GraphView({v: case['show'][v][1] for v in case['links']}, edges, directed=True, styles=looks, edge_styles=lines,
                          text={v: name(v) for v in case['links']}, height=165, split=True)
        time = IntervalView([b for b in bars if b[2]] or [(0, 0, '', 'plain')], lo=0, hi=end, title='Time in milliseconds', marker=now)
        sc.frame([graph, time], cap, sub, hold, side=MapView(rows, 'The list', headers=('page', 'state')), counters={'time': f'{now} ms'}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case in (MAIN, SAMPLE2):                                # both first attempts pass LeetCode's examples
        assert first_attempt(case, late=True) == first_attempt(case, prefix=True) == reachable(case)
    d = HARD_LATE['start'][:-1] + 'd'
    assert first_attempt(HARD_LATE, late=True).count(d) == 2 and reachable(HARD_LATE).count(d) == 1
    assert len(first_attempt(HARD_PREFIX, prefix=True)) == 4 and len(reachable(HARD_PREFIX)) == 2
    return [
        (build(HARD_LATE, 'Hard example: a links to b and c, both of them link to d, and d links back to a. Answer: a, b, c, d.', NOTES_LATE),
         "Put a page on the list when it has arrived. It sounds natural, and it passes both of LeetCode's examples. Here, b and c both link to d. When c arrives, d is still on its way, "
         "so it isn't on the list, and you'd fetch it a second time. The answer would contain d twice."),
        (build(HARD_PREFIX, 'Hard example: a and b are at example.com, x and y are at example.com.test. Answer: a, b.', NOTES_PREFIX),
         "Take http:// and the hostname, and check if a link begins with that. It passes both of LeetCode's examples. But http://example.com.test/x begins with http://example.com as well, "
         "so you'd crawl a strange website. Cut out the whole hostname, up to the next slash, and compare that."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1, starting at http://news.yahoo.com/news/topics/. The times are made up.')
    finish(sc, 1242, "Watch the time line: two pages are on their way at the same moment. That's all the speed there is to win.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
