#!/usr/bin/env python3
"""#1117 Building H2O: two hydrogen tickets, one oxygen ticket, and a barrier for three.

Real threads run the notebook's Python solution, and its lines are unchanged. Only `threading` is replaced: `Stage`
hands out real semaphores and a real barrier that report what happens to them, and lets one thread run at a time in a
fixed order. So the recording is a real run, and it's the same every time.
"""
import itertools
import os
import sys
import threading as real
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SEMS = ('h_sem', 'o_sem')
MAIN = 'OOHHHH'                                                  # LeetCode example 2; the threads start in this order

# Hard examples (interactive page only). Both first attempts are right for a single molecule, whatever the order.
# Notes are keyed by the number of the step and hold the frame.
# 1) A barrier for three, and no semaphores.
HARD_FLOOD = 'HHHHOO'
NOTES_FLOOD = {
    5: 'This is what the hydrogen tickets are for. With only a barrier, H3 would walk in, and the first three would be HHH.',
    'end': 'With a barrier and no tickets, the same order of the threads gives HHHHOO.',
}
# 2) Print after the barrier, and let the oxygen give back all three tickets.
HARD_REFILL = 'HHOHHO'
NOTES_REFILL = {
    7: 'O1 gives back its own ticket, and only that one. H1 and H2 still have theirs.',
    8: "If O1 had given back all three tickets, H3 could come in now, while H1 and H2 aren't finished yet.",
    'end': 'If the oxygen gives back all the tickets, and everybody prints after the barrier, this order gives OOHHHH.',
}


class Stage:
    """Runs real threads, but only one at a time and always in the same order, so the recording never changes.

    A lock-protected baton says whose turn it is. A thread keeps the baton until it has to wait or is done; then the
    next one that's ready gets it. `swap` holds the numbers of the releases after which a thread loses the baton early,
    the way a real computer may switch threads at any moment. Nothing depends on the clock: the only time limit is a
    safety net. A run in which nobody can go on any more ends with `stuck` set, instead of hanging.

    It stands in for the `threading` module that the solution uses.
    """

    class Stuck(Exception):
        pass

    def __init__(self, names, swap=()):
        self.names, self.swap, self.gives = list(names), set(swap), 0
        self.baton, self.now, self.over = real.Condition(), None, False
        self.ready, self.waiting, self.state = [], [], {}
        self.sems, self.barriers, self.out, self.stuck = [], [], [], False
        self.tell = lambda kind, **kw: None

    # ---- the baton
    def _pass_on(self):
        with self.baton:
            self.now = self.ready.pop(0) if self.ready else None
            self.over = self.now is None
            if self.now:
                self.state[self.now] = 'running'
            self.baton.notify_all()
            if self.over:
                for b in self.barriers:
                    b.real.abort()                               # nobody will come any more

    def _hold(self, me):
        with self.baton:
            assert self.baton.wait_for(lambda: self.over or self.now == me, 20), 'the recording hangs'
            if self.over:
                raise Stage.Stuck

    def wait(self, what):
        me = real.current_thread().name
        self.waiting.append((what, me))
        self._pass_on()
        self._hold(me)

    def wake(self, what):
        """The first thread that waits for `what` may go on, once it gets the baton."""
        for pair in self.waiting:
            if pair[0] is what:
                self.waiting.remove(pair)
                self.ready.append(pair[1])
                self.state[pair[1]] = 'ready'
                return pair[1]
        return None

    def gave(self):
        self.gives += 1
        if self.gives in self.swap:
            me = real.current_thread().name
            self.ready.append(me)
            self.state[me] = 'ready'
            self._pass_on()
            self._hold(me)

    def run(self, jobs):
        """jobs: {thread name: function}, in the order in which the threads get to start."""
        tracer = sys.gettrace()                                  # lets the page follow the code inside the threads

        def body(name, job):
            sys.settrace(tracer)
            try:
                self._hold(name)
                job()
                self.state[name] = 'done'
                self._pass_on()
            except (Stage.Stuck, real.BrokenBarrierError):
                pass

        self.ready, self.state = list(jobs), {name: 'ready' for name in self.names}
        crew = [real.Thread(target=body, args=pair, name=pair[0], daemon=True) for pair in jobs.items()]
        for t in crew:
            t.start()
        self._pass_on()
        for t in crew:
            t.join(30)
            assert not t.is_alive(), 'the recording hangs'
        self.stuck = bool(self.waiting)
        return self

    def printer(self, word):
        def show(x=word):
            self.out.append(str(x))
            self.tell('print', word=str(x))
        return show

    # ---- what the solution sees as `threading`
    def Semaphore(self, value):
        return Semaphore(self, value)

    def Barrier(self, parties):
        return Barrier(self, parties)


class Semaphore:
    """A real threading.Semaphore that tells the stage what happens to it."""

    def __init__(self, stage, value):
        self.stage, self.real = stage, real.Semaphore(value)
        stage.sems.append(self)

    def acquire(self):
        while not self.real.acquire(blocking=False):
            me = real.current_thread().name
            self.stage.state[me] = 'ticket'
            self.stage.tell('wait', sem=self.stage.sems.index(self))
            self.stage.wait(self)
        self.stage.tell('take', sem=self.stage.sems.index(self))

    def release(self, count=1):
        for _ in range(count):
            self.real.release()
            woken = self.stage.wake(self)
            self.stage.tell('give', sem=self.stage.sems.index(self), woken=woken)
            self.stage.gave()


class Barrier:
    """A real threading.Barrier. A thread hands on the baton before it goes to sleep in there."""

    def __init__(self, stage, parties):
        self.stage, self.real, self.inside = stage, real.Barrier(parties), []
        stage.barriers.append(self)

    def wait(self):
        me = real.current_thread().name
        self.inside.append(me)
        if len(self.inside) < self.real.parties:
            self.stage.state[me] = 'barrier'
            self.stage.tell('arrive', there=len(self.inside))
            self.stage.waiting.append((self, me))
            self.stage._pass_on()
            self.real.wait(20)
            self.stage._hold(me)
        else:
            group, self.inside = self.inside, []
            for _ in group[1:]:
                self.stage.wake(self)
            self.stage.tell('open', group=group)
            self.real.wait(20)


def name_threads(water):
    """'HOH' -> ['H1', 'O1', 'H2']"""
    return [f'{a}{water[:i + 1].count(a)}' for i, a in enumerate(water)]


def play(cls, stage, water):
    h2o = cls()
    calls = {'H': lambda: h2o.hydrogen(stage.printer('H')), 'O': lambda: h2o.oxygen(stage.printer('O'))}
    stage.run({name: calls[name[0]] for name in name_threads(water)})
    return ''.join(stage.out), stage.stuck


def is_water(out):
    """Every three letters in a row are two H and one O."""
    return len(out) % 3 == 0 and all(sorted(out[i:i + 3]) == ['H', 'H', 'O'] for i in range(0, len(out), 3))


def barrier_only(water):
    """First attempt: always three together, but it doesn't matter which three."""
    threading = Stage(name_threads(water))

    class H2O:
        def __init__(self):
            self.barrier = threading.Barrier(3)

        def hydrogen(self, release):
            release()
            self.barrier.wait()

        oxygen = hydrogen

    return play(H2O, threading, water)


def oxygen_refills(water):
    """First attempt: print after the barrier, and let the oxygen give back all three tickets."""
    threading = Stage(name_threads(water))

    class H2O:
        def __init__(self):
            self.h_sem, self.o_sem, self.barrier = threading.Semaphore(2), threading.Semaphore(1), threading.Barrier(3)

        def hydrogen(self, releaseHydrogen):
            self.h_sem.acquire()
            self.barrier.wait()
            releaseHydrogen()

        def oxygen(self, releaseOxygen):
            self.o_sem.acquire()
            self.barrier.wait()
            releaseOxygen()
            self.h_sem.release(2)
            self.o_sem.release()

    return play(H2O, threading, water)


def trace(water):
    events = []
    threading = Stage(name_threads(water))

    def rec(kind, **kw):
        events.append(dict(kind=kind, who=real.current_thread().name, out=list(threading.out), state=dict(threading.state),
                           tickets=[s.real._value for s in threading.sems], inside=[n for b in threading.barriers for n in b.inside], **kw))

    threading.tell = rec

    # ---- the notebook's solution, line for line ----
    class H2O:
        def __init__(self):
            self.h_sem   = threading.Semaphore(2)
            self.o_sem   = threading.Semaphore(1)
            self.barrier = threading.Barrier(3)
            rec('start')

        def hydrogen(self, releaseHydrogen: 'Callable[[], None]') -> None:
            self.h_sem.acquire()
            releaseHydrogen()
            self.barrier.wait()
            self.h_sem.release()

        def oxygen(self, releaseOxygen: 'Callable[[], None]') -> None:
            self.o_sem.acquire()
            releaseOxygen()
            self.barrier.wait()
            self.o_sem.release()

    out, stuck = play(H2O, threading, water)
    assert is_water(out) and len(out) == len(water) and not stuck
    rec('end')
    return events


def words(e):
    k, me = e['kind'], e['who']
    out = ''.join(e['out'])
    if k == 'start':
        return ('There are two hydrogen tickets and one oxygen ticket. One molecule needs exactly that.',
                'Nobody may print without a ticket, and tickets only come back when a molecule is complete.', KEY)
    if k == 'end':
        return (f"The output is {' and '.join(out[i:i + 3] for i in range(0, len(out), 3))}. Each group is one molecule.",
                "The order inside a group doesn't matter.", END)
    sem, atom = SEMS['HO'.index(me[0])], {'H': 'hydrogen', 'O': 'oxygen'}[me[0]]
    if k == 'wait':
        part = out[len(out) // 3 * 3:]                           # what the current molecule has so far
        why = ('This molecule already has its oxygen.' if 'O' in part and me[0] == 'O' else
               'This molecule already has both of its hydrogens.' if part.count('H') == 2 and me[0] == 'H' else
               "The last molecule is complete, but its tickets aren't all back yet.")
        return f'{me} wants {"a hydrogen" if me[0] == "H" else "an oxygen"} ticket, but there is none left. So it has to wait.', why, KEY
    if k == 'print':
        return f"{me} has {'a hydrogen' if me[0] == 'H' else 'the oxygen'} ticket, so it prints {me[0]}.", '', STEP
    if k == 'arrive':
        n = e['there']
        return (f"{me} waits at the barrier. {'It is the first one there.' if n == 1 else 'Now there are two.'}",
                "It keeps its ticket for now." if n == 1 else 'One is still missing.', 1.5)
    if k == 'open':
        return (f'{me} is the third one at the barrier, so it opens. {out[-3:]} is complete.',
                'All three letters are printed. Only now do the tickets go back.', KEY)
    woken = f" {e['woken']} was waiting for one, so it can go on." if e['woken'] else ''
    return f'{me} gives its {atom} ticket back.{woken}', '', 1.5


def build(water, subtitle, notes=None):
    names = name_threads(water)
    sc = Scene('#1117 Building H2O', subtitle, side_width=250)
    look = {'running': 'active', 'ready': 'window', 'ticket': 'bad', 'barrier': 'gold', 'done': 'good'}
    legend = [(ACTIVE, 'running'), (style('window')[1], 'could run'), (style('bad')[1], 'waits for a ticket'),
              (style('gold')[1], 'waits at the barrier'), (style('good')[1], 'done')]
    steps = [e for e in trace(water) if e['kind'] != 'take'                     # taking the ticket is told together with the print
             and not (e['kind'] == 'give' and len(e['out']) == len(water))]     # the last tickets don't matter any more
    for i, e in enumerate(steps):
        cap, sub, hold = words(e)
        note = (notes or {}).get('end' if e['kind'] == 'end' else i)
        if note:
            sub, hold = note, max(hold, KEY)
        end = e['kind'] == 'end'
        state = {n: 'done' if end else e['state'].get(n, 'ready') for n in names}
        out = ''.join(e['out'])
        groups = [out[j:j + 3] for j in range(0, len(out), 3)]
        views = [
            ChipsView([(n, look[state[n]]) for n in names], 'Threads', size=18),
            ChipsView([(n, 'bad') for n in names if state[n] == 'ticket'], 'Waiting for a ticket', empty='(nobody)', size=18),
            ChipsView([(n, 'good') for n in e['group']] if e['kind'] == 'open' else [(n, 'gold') for n in e['inside']],
                      'At the barrier, which opens for three', empty='(nobody)', size=18),
            ChipsView([(g, 'good' if len(g) == 3 else 'active') for g in groups], 'Output, three at a time', empty='(nothing yet)', size=18),
        ]
        rows = [(s, str(v), *(['gold'] if v else [])) for s, v in zip(SEMS, e['tickets'])]
        sc.frame(views, cap, sub, hold, side=MapView(rows, 'Semaphores', headers=('name', 'tickets')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for order in set(itertools.permutations('HOH')):            # LeetCode's first example, in every order
        assert is_water(barrier_only(''.join(order))[0]) and is_water(oxygen_refills(''.join(order))[0])
    assert barrier_only(HARD_FLOOD) == ('HHHHOO', False)
    assert oxygen_refills(HARD_REFILL) == ('OOHHHH', False)
    return [
        (build(HARD_FLOOD, 'Hard example: water = HHHHOO. All the hydrogens come first. Answer: two molecules.', NOTES_FLOOD),
         "Use a barrier that opens for three threads, and nothing else. With one molecule, that's always right, because there are only three threads. Here the "
         "first three are all hydrogens. The barrier opens for them just the same, and you'd get HHHHOO."),
        (build(HARD_REFILL, 'Hard example: water = HHOHHO. The oxygen is quicker than its hydrogens. Answer: two molecules.', NOTES_REFILL),
         "Print after the barrier, and let the oxygen give back all three tickets, because there's only one of it. One molecule always comes out right. Here the "
         "oxygen gives the tickets back before its hydrogens have printed. The next molecule starts too early, and you'd get OOHHHH."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: water = OOHHHH. The threads start in this order.')
    finish(sc, 1117, "Watch the tickets on the right: a new molecule can only start with the tickets that the last one gave back.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
