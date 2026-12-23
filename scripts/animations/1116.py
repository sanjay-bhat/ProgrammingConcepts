#!/usr/bin/env python3
"""#1116 Print Zero Even Odd: three semaphores, and the zero thread decides who's next.

Real threads run the notebook's Python solution, and its lines are unchanged. Only `threading` is replaced: `Stage`
hands out real semaphores that report what happens to them, and lets one thread run at a time in a fixed order. So
the recording is a real run, and it's the same every time.
"""
import os
import sys
import threading as real
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

THREADS = ('zero', 'even', 'odd')
SEMS = ('zero_sem', 'even_sem', 'odd_sem')
MAIN = dict(n=2, order=('even', 'zero', 'odd'))                  # LeetCode example 1; even gets there far too early

# Hard examples (interactive page only). Here "hard" means an unlucky order of the threads.
# Notes are keyed by the number of the step and hold the frame.
# 1) One semaphore for both number threads.
HARD_SHARED = dict(n=3, order=('even', 'odd', 'zero'))
NOTES_SHARED = {
    1: 'Even is the first one in the queue. If both number threads waited at the same semaphore, that would matter.',
    5: "The ticket is in odd's own semaphore. With a shared one, even would get it, and print 2 before 1.",
    'end': 'With one semaphore for both, the same order of the threads prints 020103.',
}
# 2) One condition variable for all three, and notify() instead of notify_all().
HARD_NOTIFY = dict(n=3, order=('odd', 'even', 'zero'))
NOTES_NOTIFY = {
    2: 'Now two threads are asleep. Remember who was first: odd, and then even.',
    9: "odd wakes the zero thread, and nobody else. With one condition variable for all, even would be next in line and hear the call.",
    'end': 'With a shared condition variable and notify, all of them would be asleep after 01.',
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
    z = cls(n)
    show = stage.printer('')
    jobs = {'zero': lambda: z.zero(show), 'even': lambda: z.even(show), 'odd': lambda: z.odd(show)}
    stage.run({name: jobs[name] for name in order})
    return ''.join(stage.out), stage.stuck


def answer(n):
    return ''.join(f'0{i}' for i in range(1, n + 1))


def shared_semaphore(n, order):
    """First attempt: after each zero, let 'a number thread' go, whichever it is."""
    threading = Stage(THREADS)

    class ZeroEvenOdd:
        def __init__(self, n):
            self.n = n
            self.zero_sem, self.number_sem = threading.Semaphore(1), threading.Semaphore(0)

        def zero(self, printNumber):
            for _ in range(self.n):
                self.zero_sem.acquire()
                printNumber(0)
                self.number_sem.release()

        def numbers(self, start, printNumber):
            for i in range(start, self.n + 1, 2):
                self.number_sem.acquire()
                printNumber(i)
                self.zero_sem.release()

        def even(self, printNumber):
            self.numbers(2, printNumber)

        def odd(self, printNumber):
            self.numbers(1, printNumber)

    return play(ZeroEvenOdd, threading, n, order)


def notify_one(n, order, swap=()):
    """First attempt: a flag and one condition variable for all three, but only one thread is woken."""
    stage = Stage(THREADS, swap)

    class ZeroEvenOdd:
        def __init__(self, n):
            self.n, self.turn, self.cv = n, 'zero', Signal(stage)

        def step(self, me, x, after, printNumber):
            with self.cv:
                while self.turn != me:
                    self.cv.wait()
                printNumber(x)
                self.turn = after
                self.cv.notify()
            stage.gave()                                         # the computer may switch threads here

        def zero(self, printNumber):
            for i in range(1, self.n + 1):
                self.step('zero', 0, 'odd' if i % 2 else 'even', printNumber)

        def even(self, printNumber):
            for i in range(2, self.n + 1, 2):
                self.step('even', i, 'zero', printNumber)

        def odd(self, printNumber):
            for i in range(1, self.n + 1, 2):
                self.step('odd', i, 'zero', printNumber)

    return play(ZeroEvenOdd, stage, n, order)


def trace(n, order, swap=()):
    events = []
    threading = Stage(THREADS, swap)

    def rec(kind, **kw):
        events.append(dict(kind=kind, who=real.current_thread().name, out=list(threading.out), state=dict(threading.state),
                           tickets=[s.real._value for s in threading.sems], **kw))

    threading.tell = rec

    # ---- the notebook's solution, line for line ----
    class ZeroEvenOdd:
        def __init__(self, n: int):
            self.n = n
            self.zero_sem = threading.Semaphore(1)
            self.even_sem = threading.Semaphore(0)
            self.odd_sem  = threading.Semaphore(0)
            rec('start')

        def zero(self, printNumber) -> None:
            for i in range(1, self.n + 1):
                self.zero_sem.acquire()
                printNumber(0)
                if i % 2 == 1:
                    self.odd_sem.release()
                else:
                    self.even_sem.release()

        def even(self, printNumber) -> None:
            for i in range(2, self.n + 1, 2):
                self.even_sem.acquire()
                printNumber(i)
                self.zero_sem.release()

        def odd(self, printNumber) -> None:
            for i in range(1, self.n + 1, 2):
                self.odd_sem.acquire()
                printNumber(i)
                self.zero_sem.release()

    assert play(ZeroEvenOdd, threading, n, order) == (answer(n), False)
    rec('end')
    return events


def words(e, n):
    k, me = e['kind'], e['who']
    if k == 'start':
        return ('zero_sem starts with one ticket, and the other two with none.',
                "A thread needs a ticket before it may print. So the first thing in the output has to be a 0.", KEY)
    if k == 'end':
        return (f"The output is {''.join(e['out'])}. All three threads are done.",
                'One ticket is left in zero_sem. Nobody needs it any more, and it does no harm.', END)
    sem = SEMS[e['sem']] if 'sem' in e else ''
    if k == 'wait':
        why = ("It only gets a new one when a number has been printed." if me == 'zero' else
               f"Only the zero thread puts tickets in there, when an {me} number is next.")
        return f'{me} asks for a ticket from {sem}, but there is none. So it has to wait.', why, KEY
    if k == 'take':
        return f'{me} takes the ticket from {sem}.', '', 1.1
    if k == 'print':
        return f"{me} prints {e['word']}.", f"The output so far: {''.join(e['out'])}", 1.0
    woken = f" {e['woken']} was waiting for that, so it can go on." if e['woken'] else ''
    if me == 'zero':
        i = e['out'].count('0')
        kind = 'odd' if i % 2 else 'even'
        return (f'The next number is {i}. That is {kind}, so the ticket goes into {sem}.',
                woken.strip() or f"{kind} isn't waiting for it yet. The ticket stays there until it comes.", KEY)
    return f'{me} puts a ticket into zero_sem.{woken}', '', 1.4


def build(run, subtitle, notes=None):
    n = run['n']
    due = {'zero': n, 'even': n // 2, 'odd': (n + 1) // 2}
    sc = Scene('#1116 Print Zero Even Odd', subtitle, side_width=270)
    legend = [(ACTIVE, 'running'), (style('window')[1], 'could run'), (style('bad')[1], 'waiting for a ticket'), (style('good')[1], 'done')]
    look = {'running': 'active', 'ready': 'window', 'waits': 'bad', 'done': 'good'}
    printed = dict.fromkeys(THREADS, 0)
    for i, e in enumerate(trace(**run)):
        if e['kind'] == 'print':
            printed[e['who']] += 1
        cap, sub, hold = words(e, n)
        note = (notes or {}).get('end' if e['kind'] == 'end' else i)
        if note:
            sub, hold = note, max(hold, KEY)
        views = []
        for name, sem in zip(THREADS, SEMS):
            state = e['state'].get(name, 'ready')
            text = {'running': 'running', 'ready': 'could run', 'waits': f'waits for {sem}', 'done': 'done'}[state]
            views.append(ChipsView([(text, look[state]), f'printed {printed[name]} of {due[name]}'], f'Thread {name}', size=17))
        last = len(e['out']) - 1 if e['kind'] == 'print' else None
        views.append(ChipsView([(w, 'active' if j == last else 'good' if e['kind'] == 'end' else 'plain') for j, w in enumerate(e['out'])],
                               'Output', empty='(nothing yet)', size=18))
        rows = [(s, str(v), *(['gold'] if v else [])) for s, v in zip(SEMS, e['tickets'])]
        sc.frame(views, cap, sub, hold, side=MapView(rows, 'Semaphores', headers=('name', 'tickets')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n in (2, 5):                                            # LeetCode's examples, in an order that happens to suit
        assert shared_semaphore(n, ('odd', 'even', 'zero')) == (answer(n), False)
        assert notify_one(n, ('zero', 'even', 'odd'), swap={2, 5}) == (answer(n), False)
    assert shared_semaphore(**HARD_SHARED) == ('020103', False)
    assert notify_one(**HARD_NOTIFY) == ('01', True)
    return [
        (build(HARD_SHARED, 'Hard example: n = 3, and even gets there first. Answer: 010203.', NOTES_SHARED),
         "Use one semaphore for both number threads, because one of them has to go after each zero anyway. If odd gets there first, both of LeetCode's "
         "examples come out right. Here even gets there first and takes the first ticket, and you'd print 020103."),
        (build(HARD_NOTIFY, 'Hard example: n = 3, and two threads are asleep before the first 0. Answer: 010203.', NOTES_NOTIFY),
         "Note whose turn it is, use one condition variable for all three threads, and wake one of them with notify. If you're lucky, it's always the right one, and both of LeetCode's examples come out right. "
         "Here it's the wrong one: it looks at the turn and goes back to sleep. Nobody else was woken, so it stops after 01."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: n = 2. The even thread gets there first, long before its turn.')
    finish(sc, 1116, "Watch where the zero thread puts its ticket: that's how it decides who prints next.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
