#!/usr/bin/env python3
"""#1226 The Dining Philosophers: everybody takes the lower-numbered fork first.

Real threads run the notebook's Python solution, and its lines are unchanged. Only `threading` is replaced: `Stage`
hands out real locks that report what happens to them, and lets one thread run at a time, switching where the script
says so. A computer may switch threads at any of these points, so each recording is a run that can really happen, and
it's the same every time.
"""
import os
import sys
import threading as real
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# order: who gets to start first. pause: after which steps a philosopher loses the processor.
# behind: how many others go before he gets it back (None: all that are ready).
MAIN = dict(order=(0, 2, 1, 3, 4), pause={(0, 'eat'), (2, 'eat')})            # LeetCode example 1, n = 1
LUCKY = dict(order=(3, 4, 2, 1, 0), pause=set())                              # one after the other, as in LeetCode's output

# Hard examples (interactive page only). Here "hard" means an unlucky moment for switching threads.
# Notes are keyed by (kind of step, philosopher, fork), and hold the frame.
# 1) Everybody takes the left fork first: deadlock. Then the notebook's solution, in the same order.
HARD_CIRCLE = dict(order=(0, 1, 2, 3, 4), pause={(p, 'first') for p in range(5)})
NOTES_CIRCLE = {
    ('wait', 4, 0): 'This is the difference. He waits with empty hands, and fork 4 stays on the table.',
    ('take', 3, 4): "Fork 4 was still free. Now the chain of people who wait ends with somebody who doesn't.",
    ('give', 3, 3): 'Philosopher 2 was waiting for it. From here on, they free each other one by one.',
}
# 2) Looking whether both forks are free, and taking them a moment later.
HARD_LOOK = dict(order=(0, 1, 2, 3, 4), pause={(0, 'first'), (1, 'eat')}, behind=1)
NOTES_LOOK = {
    ('take', 0, 0): "And now the computer switches to philosopher 1, at the same bad moment as before.",
    ('take', 1, 1): "Fork 1 now has a lock with a single owner. Nobody else can take it, whatever they've seen before.",
    ('wait', 0, 1): "He doesn't rely on what he saw. He asks at the moment when he needs it, and the lock says no.",
}


class Stage:
    """Runs real threads, but only one at a time and in a fixed order, so the recording never changes.

    A baton says whose turn it is. A thread keeps it until it has to wait, is done, or reaches a step listed in `pause`.
    Nothing depends on the clock: the time limits are only a safety net. A run in which nobody can go on any more ends
    with `stuck` set, instead of hanging.
    """

    class Stuck(Exception):
        pass

    def __init__(self, pause=(), behind=None):
        self.pause, self.behind = set(pause), behind
        self.baton, self.now, self.over = real.Condition(), None, False
        self.ready, self.waiting, self.locks = [], [], []
        self.state = {p: 'thinks' for p in range(5)}
        self.log, self.stuck = [], False
        self.tell = lambda kind, **kw: None

    @staticmethod
    def me():
        return int(real.current_thread().name)

    def _pass_on(self):
        with self.baton:
            self.now = self.ready.pop(0) if self.ready else None
            self.over = self.now is None
            self.baton.notify_all()

    def _hold(self, me):
        with self.baton:
            assert self.baton.wait_for(lambda: self.over or self.now == me, 20), 'the recording hangs'
            if self.over:
                raise Stage.Stuck

    def wait(self, what):
        me = self.me()
        self.waiting.append((what, me))
        self._pass_on()
        self._hold(me)

    def wake(self, what):
        """The first thread that waits for `what` may go on, once it gets the baton."""
        for pair in self.waiting:
            if pair[0] is what:
                self.waiting.remove(pair)
                self.ready.append(pair[1])
                return pair[1]
        return None

    def reached(self, step):
        """The computer switches to another thread here, if the script says so."""
        me = self.me()
        if (me, step) in self.pause:
            self.ready.insert(len(self.ready) if self.behind is None else self.behind, me)
            self._pass_on()
            self._hold(me)

    def run(self, order, job):
        tracer = sys.gettrace()                                  # lets the page follow the code inside the threads

        def body(p):
            sys.settrace(tracer)
            try:
                self._hold(p)
                job(p)
                self._pass_on()
            except Stage.Stuck:
                pass

        self.ready = list(order)
        crew = [real.Thread(target=body, args=(p,), name=str(p), daemon=True) for p in order]
        for t in crew:
            t.start()
        self._pass_on()
        for t in crew:
            t.join(30)
            assert not t.is_alive(), 'the recording hangs'
        self.stuck = bool(self.waiting)

    def Lock(self):                                              # what the solution sees as threading.Lock
        return Lock(self)


class Lock:
    """A real threading.Lock that tells the stage what happens to it."""

    def __init__(self, stage):
        self.stage, self.real, self.owner = stage, real.Lock(), None
        self.number = len(stage.locks)
        stage.locks.append(self)

    def __enter__(self):
        stage, me = self.stage, self.stage.me()
        while not self.real.acquire(blocking=False):
            stage.state[me] = f'waits: {self.number}'
            stage.tell('wait', fork=self.number, owner=self.owner)
            stage.wait(self)
        self.owner = me
        mine = [k.number for k in stage.locks if k.owner == me]
        stage.state[me] = 'has ' + ' and '.join(map(str, mine))
        stage.tell('take', fork=self.number)
        stage.reached('first' if len(mine) == 1 else 'second')

    def __exit__(self, *exc):
        if exc[0] is Stage.Stuck:
            return False                                         # the run is over, and nobody's looking any more
        self.owner = None
        self.real.release()
        woken = self.stage.wake(self)
        left = [k.number for k in self.stage.locks if k.owner == self.stage.me()]
        self.stage.state[self.stage.me()] = f'has {left[0]}' if left else 'done'
        self.stage.tell('give', fork=self.number, woken=woken)
        return False


def play(table, stage, order):
    """Everybody eats once. Returns the calls in LeetCode's format, and whether it got stuck."""
    def job(p):
        def says(side, what):
            return lambda: stage.log.append([p, side, what])

        def eat():
            stage.log.append([p, 0, 3])
            stage.state[p] = 'eats'
            stage.tell('eat')
            stage.reached('eat')

        table.wantsToEat(p, says(1, 1), says(2, 1), eat, says(1, 2), says(2, 2))

    stage.run(order, job)
    return stage.log, stage.stuck


def clash(log):
    """The first fork that's in two hands at once, or None."""
    owner = {}
    for p, side, what in log:
        if what != 3:
            fork = p if side == 1 else (p + 1) % 5
            if what == 1 and fork in owner:
                return fork, owner[fork], p
            if what == 1:
                owner[fork] = p
            elif owner.get(fork) == p:
                del owner[fork]
    return None


def left_first(order, pause, behind=None):
    """First attempt: everybody takes the left fork, then the right one. Returns its steps, too."""
    threading = Stage(pause, behind)
    steps = []
    threading.tell = lambda kind, **kw: steps.append(dict(kind=kind, who=threading.me(), state=dict(threading.state),
                                                          owners=[k.owner for k in threading.locks], **kw))

    class DiningPhilosophers:
        def __init__(self):
            self.forks = [threading.Lock() for _ in range(5)]

        def wantsToEat(self, p, pickLeftFork, pickRightFork, eat, putLeftFork, putRightFork):
            with self.forks[p]:
                with self.forks[(p + 1) % 5]:
                    for call in (pickLeftFork, pickRightFork, eat, putLeftFork, putRightFork):
                        call()

    log, stuck = play(DiningPhilosophers(), threading, order)
    return log, stuck, steps


def look_then_take(order, pause, behind=None):
    """First attempt: look whether both forks are free, and take them if so. No locks."""
    stage = Stage(behind=behind)
    steps, taken = [], [None] * 5

    def note(kind, **kw):
        steps.append(dict(kind=kind, who=stage.me(), state=dict(stage.state), owners=list(taken), **kw))

    class DiningPhilosophers:
        def wantsToEat(self, p, pickLeftFork, pickRightFork, eat, putLeftFork, putRightFork):
            left, right = p, (p + 1) % 5
            while taken[left] is not None or taken[right] is not None:
                stage.ready.append(p)                            # look again later
                stage._pass_on()
                stage._hold(p)
            stage.state[p] = 'saw 2 free'
            note('look', forks=(left, right))
            stage.reached('look')
            pickLeftFork()
            pickRightFork()
            double = [f for f in (left, right) if taken[f] is not None]
            taken[left] = taken[right] = p
            stage.state[p] = 'eats'
            note('both', forks=(left, right), double=double)
            eat()
            putLeftFork()
            putRightFork()
            taken[left] = taken[right] = None

    stage.pause = {(p, 'look' if s == 'first' else s) for p, s in pause}
    log, stuck = play(DiningPhilosophers(), stage, order)
    return log, stuck, steps


def trace(order, pause, behind=None):
    events = []
    threading = Stage(pause, behind)

    def rec(kind, **kw):
        who = None if kind in ('start', 'end') else threading.me()
        events.append(dict(kind=kind, who=who, state=dict(threading.state), owners=[k.owner for k in threading.locks],
                           log=list(threading.log), **kw))

    threading.tell = rec

    # ---- the notebook's solution, line for line ----
    class DiningPhilosophers:
        def __init__(self):
            self.chopsticks = [threading.Lock() for _ in range(5)]
            rec('start')

        def wantsToEat(self, philosopher: int,
                       pickLeftFork, pickRightFork,
                       eat,
                       putLeftFork, putRightFork) -> None:
            left  = philosopher
            right = (philosopher + 1) % 5
            first, second = (left, right) if left < right else (right, left)

            with self.chopsticks[first]:
                with self.chopsticks[second]:
                    pickLeftFork()
                    pickRightFork()
                    eat()
                    putLeftFork()
                    putRightFork()

    log, stuck = play(DiningPhilosophers(), threading, order)
    assert not stuck and clash(log) is None and len(log) == 25
    rec('end')
    return events


def words(e, note):
    k, p = e['kind'], e['who']
    if k == 'start':
        return ('Five philosophers, five forks. To eat, you need both forks next to you.',
                note or 'The rule: always take the fork with the lower number first.', KEY)
    if k == 'end':
        ate = [x[0] for x in e['log'] if x[2] == 3]
        return f"Everybody has eaten, in the order {', '.join(map(str, ate[:-1]))} and {ate[-1]}.", note or 'No fork was ever in two hands, and nobody got stuck.', END
    if k == 'eat':
        n = sum(s == 'eats' for s in e['state'].values())
        others = [q for q, s in e['state'].items() if s == 'eats' and q != p]
        return (f'Philosopher {p} has both forks, and eats.',
                note or (f'Philosopher {others[0]} is eating at the same time. They have no fork in common.' if n == 2 else ''), KEY if n == 2 else 1.2)
    f = e['fork']
    if k == 'take':
        return f'Philosopher {p} takes fork {f}.', note, KEY if note else 0.9
    if k == 'wait':
        sub = ''
        held = [i for i, o in enumerate(e['owners']) if o == p]
        if p == 4 and f == 0:
            sub = 'He sits between forks 4 and 0, so he has to begin with 0. Fork 4 stays on the table.'
        elif held:
            sub = f'He keeps fork {held[0]} in his hand while he waits.'
        return f"Philosopher {p} asks for fork {f}, but philosopher {e['owner']} has it. He waits.", note or sub, KEY if note or p == 4 else STEP
    sub = f"Philosopher {e['woken']} was waiting for it, and wakes up." if e['woken'] is not None else ''
    return f'Philosopher {p} puts fork {f} back.', note or sub, KEY if note else 1.2 if sub else 0.7


PLACES = {}
for _i in range(5):                                              # clockwise: P0, fork 1, P1, fork 2, ...
    for _k, _at in ((('p', _i), 2 * _i), (('f', (_i + 1) % 5), 2 * _i + 1)):
        _a = 2 * math.pi * _at / 10 - math.pi / 2
        PLACES[_k] = (0.5 + 0.44 * math.cos(_a), 0.5 + 0.5 * math.sin(_a))
EDGES = [(('p', p), ('f', f)) for p in range(5) for f in (p, (p + 1) % 5)]
TEXT = {('p', p): f'P{p}' for p in range(5)} | {('f', f): str(f) for f in range(5)}
LEGEND = [(style('gold')[1], 'fork, and who has it'), (style('bad')[1], 'waits for this fork'), (style('good')[1], 'eats')]
LOOKS = {'eats': 'good', 'waits': 'bad', 'done': 'muted', 'has': 'active', 'saw': 'window'}


def draw(sc, e, caption, sub, hold, extra=None):
    """One frame: the table with its forks, and what everybody is doing."""
    nodes = {('f', f): 'gold' for f in range(5)}
    edges, rows = {}, []
    for p in range(5):
        s = e['state'][p]
        look = LOOKS.get(s.split()[0].rstrip(':'), None)
        nodes['p', p] = look or 'plain'
        if s.startswith('waits'):
            edges[('p', p), ('f', int(s.split()[-1]))] = 'bad'
        text = s.replace('waits:', 'waits: fork').replace('has ', 'has fork ') if ' and ' not in s else s.replace('has', 'has forks')
        rows.append((f'P{p}', text, *([look] if look else [])))
    for f, o in enumerate(e['owners']):
        if o is not None:
            edges[('p', o), ('f', f)] = 'gold'
    for p, f in extra or []:                                     # a fork in two hands
        edges[('p', p), ('f', f)] = nodes['f', f] = 'bad'
    sc.frame([GraphView(PLACES, EDGES, styles=nodes, edge_styles=edges, text=TEXT, height=372)], caption, sub, hold,
             side=MapView(rows, 'Philosophers', headers=('who', 'does what')), legend=LEGEND)


def first_steps(sc, name, run):
    """What a first attempt does with the same order of the threads, up to the moment when it has failed."""
    blank = dict(state={p: 'thinks' for p in range(5)}, owners=[None] * 5)
    if name == 'left':
        steps = left_first(**run)[2]
        draw(sc, blank, 'First, the plan that seems obvious: everybody takes the left fork, then the right one.',
             'All five are hungry at the same moment. Can you see what will happen?', KEY)
        for s in steps:
            p, f = s['who'], s['fork']
            if s['kind'] == 'take':
                draw(sc, s, f'Philosopher {p} takes fork {f}. Then the computer switches to the next one.' if p < 4 else
                     'Philosopher 4 takes fork 4. Now everybody has one fork, and none is left.', '', 1.0 if p < 4 else KEY)
            else:
                draw(sc, s, f"Philosopher {p} asks for fork {f}, but philosopher {s['owner']} has it. He waits.", '', 1.0)
        draw(sc, steps[-1], 'Deadlock! Everybody holds one fork, and waits for the next person.',
             "The red and yellow lines close the circle. Nobody can eat, so nobody will ever put a fork down.", KEY)
        return
    draw(sc, blank, 'First, a plan without locks: look whether both forks are free, and if so, take them.',
         'Looking and taking are two steps. What if the computer switches threads in between?', KEY)
    for s in look_then_take(**run)[2]:
        p, (a, b) = s['who'], s['forks']
        if s['kind'] == 'look':
            draw(sc, s, f'Philosopher {p} looks at forks {a} and {b}. Both are free.',
                 'But before he can take them, the computer switches to philosopher 1.' if p == 0 else 'Nobody has taken anything yet, so for him, it looks fine as well.', STEP)
            continue
        draw(sc, s, f'Philosopher {p} takes both forks, and eats.' if not s['double'] else
             f"Philosopher {p} goes on where he stopped, takes forks {a} and {b}, and eats.",
             '' if not s['double'] else f"What he saw is out of date. Now fork {s['double'][0]} is in two hands at once.", KEY if s['double'] else STEP,
             [(q, f) for f in s['double'] for q in (p, 1)])
        if s['double']:
            return


def build(run, subtitle, notes=None, first=None):
    sc = Scene('#1226 The Dining Philosophers', subtitle, side_width=280)
    if first:
        first_steps(sc, first, run)
    for e in trace(**run):
        k = e['kind']
        note = (notes or {}).get((k, e['who'], e.get('fork')), '')
        cap, sub, hold = words(e, note)
        if first and k == 'start':
            cap = 'Now the same moment again, but everybody takes the fork with the lower number first.' if first == 'left' else \
                  'Now the same moment again, with a lock for each fork, and the lower number first.'
            sub = 'Only philosopher 4 has to change anything: he begins with fork 0.' if first == 'left' else 'With a lock, looking and taking are a single step.'
        draw(sc, e, cap, sub, hold)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for attempt in (left_first, look_then_take):                 # one after the other, both first attempts are fine
        log, stuck, _ = attempt(**LUCKY)
        assert not stuck and clash(log) is None and len(log) == 25
    log, stuck, _ = left_first(**HARD_CIRCLE)
    assert stuck and log == []
    log, stuck, _ = look_then_take(**HARD_LOOK)
    assert clash(log) == (1, 1, 0)
    order = [x[0] for x in trace(**HARD_CIRCLE)[-1]['log'] if x[2] == 3]
    assert order == [3, 2, 1, 0, 4]
    return [
        (build(HARD_CIRCLE, 'Hard example: all five reach for a fork at the same moment.', NOTES_CIRCLE, 'left'),
         "Everybody takes the left fork, then the right one. If they come one after the other, as in LeetCode's sample output, that works. But here, each of them gets one fork before "
         "anybody gets a second one. You'll see the deadlock first, and then the notebook's solution with the same order of the threads."),
        (build(HARD_LOOK, 'Hard example: the computer switches threads between looking and taking.', NOTES_LOOK, 'look'),
         "No locks: look whether both forks are free, and take them if they are. One after the other, that works as well. But the computer can switch threads after the look. "
         "Then two neighbors have both seen a free fork, and both eat with it."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: n = 1, so everybody eats once. P0 and P2 get there first.')
    finish(sc, 1226, "Watch philosopher 4: fork 4 lies free beside him, and he leaves it there, because he has to begin with fork 0.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
