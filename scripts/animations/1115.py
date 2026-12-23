#!/usr/bin/env python3
"""#1115 Print FooBar Alternately: two semaphores, and each thread fills the other one.

Real threads run the notebook's Python solution, and its lines are unchanged. Only `threading` is replaced: `Stage`
hands out real semaphores that report what happens to them, and lets one thread run at a time in a fixed order. So
the recording is a real run, and it's the same every time.
"""
import os
import sys
import threading as real
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SEMS = ('foo_sem', 'bar_sem')
MAIN = dict(n=2, order=('bar', 'foo'))                           # LeetCode example 2; bar gets there first

# Hard examples (interactive page only). Here "hard" means an unlucky order of the threads.
# Notes are keyed by the number of the step and hold the frame.
# 1) Only bar waits. Nothing holds foo back.
HARD_FAST = dict(n=3, order=('bar', 'foo'), swap={1})            # after foo's first release, bar gets to go at once
NOTES_FAST = {
    8: "Round 1 went well. If only bar had to wait, it would've gone just as well.",
    11: "This time, foo keeps the processor. It goes straight into its next round.",
    12: "That's what foo_sem is for. Without it, foo would print again right here, before bar.",
    'end': 'If only bar waits, the same order of the threads prints foobarfoofoobarbar.',
}
# 2) A signal that nobody remembers: Condition.notify() without a flag.
HARD_LATE = dict(n=2, order=('foo', 'bar'))
NOTES_LATE = {
    3: "bar hasn't even started. A plain signal would be lost now. A ticket isn't.",
    5: 'Here bar arrives, and finds the ticket that foo left for it earlier.',
    'end': 'With a plain signal, both threads would still be waiting, and the output would be just foo.',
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
        self.sems, self.out, self.stuck = [], [], False
        self.tell = lambda kind, **kw: None

    # ---- the baton
    def _pass_on(self):
        with self.baton:
            self.now = self.ready.pop(0) if self.ready else None
            self.over = self.now is None
            if self.now:
                self.state[self.now] = 'running'
            self.baton.notify_all()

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
            except Stage.Stuck:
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


class Semaphore:
    """A real threading.Semaphore that tells the stage what happens to it."""

    def __init__(self, stage, value):
        self.stage, self.real = stage, real.Semaphore(value)
        stage.sems.append(self)

    def acquire(self):
        while not self.real.acquire(blocking=False):
            me = real.current_thread().name
            self.stage.state[me] = 'waits'
            self.stage.tell('wait', sem=self.stage.sems.index(self))
            self.stage.wait(self)
        self.stage.tell('take', sem=self.stage.sems.index(self))

    def release(self):
        self.real.release()
        woken = self.stage.wake(self)
        self.stage.tell('give', sem=self.stage.sems.index(self), woken=woken)
        self.stage.gave()


class Signal:
    """threading.Condition on the stage. A notify() that finds nobody waiting is gone, as with the real one."""

    def __init__(self, stage):
        self.stage = stage

    def __enter__(self):
        return self                                              # only one thread runs at a time, so there's no lock

    def __exit__(self, *exc):
        return False

    def wait(self):
        self.stage.wait(self)

    def notify(self):
        self.stage.wake(self)


def play(cls, stage, n, order):
    fb = cls(n)
    jobs = {'foo': lambda: fb.foo(stage.printer('foo')), 'bar': lambda: fb.bar(stage.printer('bar'))}
    stage.run({name: jobs[name] for name in order})
    return ''.join(stage.out), stage.stuck


def only_bar_waits(n, order, swap=()):
    """First attempt: foo prints when it likes, and bar waits for foo."""
    threading = Stage(('foo', 'bar'), swap)

    class FooBar:
        def __init__(self, n):
            self.n, self.bar_sem = n, threading.Semaphore(0)

        def foo(self, printFoo):
            for _ in range(self.n):
                printFoo()
                self.bar_sem.release()

        def bar(self, printBar):
            for _ in range(self.n):
                self.bar_sem.acquire()
                printBar()

    return play(FooBar, threading, n, order)


def plain_signal(n, order, swap=()):
    """First attempt: tell the other thread with notify(), and don't note anywhere whose turn it is."""
    stage = Stage(('foo', 'bar'), swap)

    class FooBar:
        def __init__(self, n):
            self.n, self.cv = n, Signal(stage)

        def foo(self, printFoo):
            for _ in range(self.n):
                with self.cv:
                    printFoo()
                    self.cv.notify()
                    self.cv.wait()

        def bar(self, printBar):
            for _ in range(self.n):
                with self.cv:
                    self.cv.wait()
                    printBar()
                    self.cv.notify()

    return play(FooBar, stage, n, order)


def trace(n, order, swap=()):
    events = []
    threading = Stage(('foo', 'bar'), swap)

    def rec(kind, **kw):
        events.append(dict(kind=kind, who=real.current_thread().name, out=list(threading.out), state=dict(threading.state),
                           tickets=[s.real._value for s in threading.sems], **kw))

    threading.tell = rec

    # ---- the notebook's solution, line for line ----
    class FooBar:
        def __init__(self, n: int):
            self.n = n
            self.foo_sem = threading.Semaphore(1)
            self.bar_sem = threading.Semaphore(0)
            rec('start')

        def foo(self, printFoo: 'Callable[[], None]') -> None:
            for _ in range(self.n):
                self.foo_sem.acquire()
                printFoo()
                self.bar_sem.release()

        def bar(self, printBar: 'Callable[[], None]') -> None:
            for _ in range(self.n):
                self.bar_sem.acquire()
                printBar()
                self.foo_sem.release()

    assert play(FooBar, threading, n, order) == ('foobar' * n, False)
    rec('end')
    return events


def words(e, n):
    k, me = e['kind'], e['who']
    if k == 'start':
        return ('foo_sem starts with one ticket, and bar_sem with none.',
                'A thread needs a ticket before it may print. So foo has to go first, even if bar gets there earlier.', KEY)
    if k == 'end':
        return (f"The output is {''.join(e['out'])}. Both threads are done.",
                'One ticket is left in foo_sem. Nobody needs it any more, and it does no harm.', END)
    sem = SEMS[e['sem']] if 'sem' in e else ''
    other = 'bar' if me == 'foo' else 'foo'
    if k == 'wait':
        return (f'{me} asks for a ticket from {sem}, but there is none. So it has to wait.',
                f"Only {other} puts tickets in there, and only after it has printed.", KEY)
    if k == 'take':
        return f'{me} takes the ticket from {sem}. Now there are none left in it.', '', STEP
    if k == 'print':
        return f'{me} prints its word.', f"The output so far: {''.join(e['out'])}", 1.0
    if e['woken']:
        return f"{me} puts a ticket into {sem}. {e['woken']} was waiting for that, so it can go on.", '', 1.6
    return f"{me} puts a ticket into {sem}. {other} isn't waiting for it right now, so it stays there.", '', 1.6


def build(run, subtitle, notes=None):
    n = run['n']
    sc = Scene('#1115 Print FooBar Alternately', subtitle, side_width=270)
    legend = [(ACTIVE, 'running'), (style('window')[1], 'could run'), (style('bad')[1], 'waiting for a ticket'), (style('good')[1], 'done')]
    look = {'running': 'active', 'ready': 'window', 'waits': 'bad', 'done': 'good'}
    for i, e in enumerate(trace(**run)):
        cap, sub, hold = words(e, n)
        note = (notes or {}).get('end' if e['kind'] == 'end' else i)
        if note:
            sub, hold = note, max(hold, KEY)
        views = []
        for name, sem in zip(('foo', 'bar'), SEMS):
            state = e['state'].get(name, 'ready')
            text = {'running': 'running', 'ready': 'could run', 'waits': f'waits for {sem}', 'done': 'done'}[state]
            views.append(ChipsView([(text, look[state]), f"printed {e['out'].count(name)} of {n}"], f'Thread {name}', size=18))
        last = len(e['out']) - 1 if e['kind'] == 'print' else None
        views.append(ChipsView([(w, 'active' if j == last else 'good' if e['kind'] == 'end' else 'plain') for j, w in enumerate(e['out'])],
                               'Output', empty='(nothing yet)', size=18))
        rows = [(s, str(v), *(['gold'] if v else [])) for s, v in zip(SEMS, e['tickets'])]
        sc.frame(views, cap, sub, hold, side=MapView(rows, 'Semaphores', headers=('name', 'tickets')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for order in (('foo', 'bar'), ('bar', 'foo')):              # n = 1 is LeetCode's first example
        assert only_bar_waits(1, order) == ('foobar', False)
    for n in (1, 2):                                            # both of LeetCode's examples, if bar gets there first
        assert plain_signal(n, ('bar', 'foo')) == ('foobar' * n, False)
    assert only_bar_waits(**HARD_FAST) == ('foobarfoofoobarbar', False)
    assert plain_signal(**HARD_LATE) == ('foo', True)
    return [
        (build(HARD_FAST, 'Hard example: n = 3, and foo is quick in round 2. Answer: foobarfoobarfoobar.', NOTES_FAST),
         "Let only bar wait, because foo goes first anyway. With n = 1, that's right in any order, and with more rounds it's right as long as the threads "
         "take turns by luck. Here foo gets to go on after its second word, and you'd print foobarfoofoobarbar."),
        (build(HARD_LATE, 'Hard example: n = 2, and bar starts late. Answer: foobarfoobar.', NOTES_LATE),
         "Use a condition variable, and just call notify to wake the other thread. That works as long as bar is already waiting. Here bar starts late. The "
         "signal finds nobody and is lost, so both threads wait for ever, and you'd print only foo."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: n = 2. The thread that prints bar gets there first.')
    finish(sc, 1115, "Watch the tickets on the right: there's never more than one, and it moves back and forth between the two semaphores.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
