#!/usr/bin/env python3
"""#1195 Fizz Buzz Multithreaded: four gates, one ticket, and whoever prints decides who's next.

Real threads run the notebook's Python solution, and its lines are unchanged. Only `threading` is replaced: `Stage`
hands out real semaphores that report what happens to them, and lets one thread run at a time in a fixed order. So
the recording is a real run, and it's the same every time.
"""
import itertools
import os
import sys
import threading as real
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

THREADS = ('number', 'fizz', 'buzz', 'fizzbuzz')
SEMS = ('num_sem', 'fizz_sem', 'buzz_sem', 'fb_sem')             # in the order in which __init__ creates them
MAIN = dict(n=5, order=('fizz', 'number', 'buzz', 'fizzbuzz'))   # LeetCode example 2; fizz gets there too early

# Hard examples (interactive page only).
# Notes are keyed by the thread and the word it prints, or by the kind of step, and hold the frame.
# 1) A loop of its own for each thread, and the one for fizz stops too early.
HARD_LOOPS = dict(n=6, order=('fizz', 'number', 'buzz', 'fizzbuzz'))
NOTES_LOOPS = {
    'start': "The last number is a fizz here. In LeetCode's two examples, it's a buzz and a fizzbuzz.",
    ('give', 6): "6 is the last number, and only fizz may print it. A loop over range(3, 6, 3) would've ended after 3.",
    'end': "If fizz had left early, its ticket would just lie there, and the output would end with buzz.",
}
# 2) Asking "is it my turn?" without a lock, with two looks at the counter.
HARD_LOOK = dict(n=7, order=('number', 'fizz', 'buzz', 'fizzbuzz'), at=5)
NOTES_LOOK = {
    'start': "There's only one counter for all four. Is it enough if everybody just looks at it?",
    ('give', 5): "The number thread will go to sleep now. It can't look at the counter while buzz is changing it.",
    ('buzz', 'buzz'): "If number were asking all the time, it could look at 5 now, and once more when it's 6.",
    ('fizz', 'fizz', 6): "6 divides by 3, but not by 5. With one look at 5 and one at 6, number would've thought that it's its turn.",
    'end': "With the two looks, you could get 1, 2, fizz, 4, buzz, 6, 7. It works most of the time, and that's what makes it so nasty.",
}


class Stage:
    """Runs real threads, but only one at a time and always in the same order, so the recording never changes.

    A lock-protected baton says whose turn it is. A thread keeps the baton until it has to wait or is done; then the
    next one that's ready gets it. Nothing depends on the clock: the only time limit is a safety net. A run in which
    nobody can go on any more ends with `stuck` set, instead of hanging.

    It stands in for the `threading` module that the solution uses.
    """

    class Stuck(Exception):
        pass

    def __init__(self, names):
        self.names = list(names)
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

    def switch(self, to=None):
        """The computer takes the thread off, and lets the others go first, or only the thread `to`."""
        me = real.current_thread().name
        self.ready.append(me)
        if to:
            rest = [x for x in self.ready if x not in (to, me)]
            self.ready = [to, me] + rest
        self.state[me] = 'ready'
        self._pass_on()
        self._hold(me)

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


def play(cls, stage, n, order):
    f = cls(n)
    show = stage.printer
    jobs = {'number': lambda: f.number(show('')), 'fizz': lambda: f.fizz(show('fizz')),
            'buzz': lambda: f.buzz(show('buzz')), 'fizzbuzz': lambda: f.fizzbuzz(show('fizzbuzz'))}
    stage.run({name: jobs[name] for name in order})
    return stage.out, stage.stuck


def answer(n):
    return ['fizzbuzz' if i % 15 == 0 else 'fizz' if i % 3 == 0 else 'buzz' if i % 5 == 0 else str(i) for i in range(1, n + 1)]


def own_loops(n, order):
    """First attempt: each thread counts for itself, and the loop for fizz leaves out the last number."""
    threading = Stage(THREADS)

    class FizzBuzz:
        def __init__(self, n):
            self.n, self.i = n, 1
            self.gate = {name: threading.Semaphore(int(name == 'number')) for name in THREADS}

        def step(self, me, show):
            self.gate[me].acquire()
            show()
            self.i += 1
            i = self.i
            if i <= self.n:
                self.gate['fizzbuzz' if i % 15 == 0 else 'fizz' if i % 3 == 0 else 'buzz' if i % 5 == 0 else 'number'].release()

        def number(self, show):
            for i in range(1, self.n + 1):
                if i % 3 and i % 5:
                    self.step('number', lambda: show(i))

        def fizz(self, show):
            for i in range(3, self.n, 3):                        # it should be n + 1
                if i % 5:
                    self.step('fizz', show)

        def buzz(self, show):
            for i in range(5, self.n + 1, 5):
                if i % 3:
                    self.step('buzz', show)

        def fizzbuzz(self, show):
            for i in range(15, self.n + 1, 15):
                self.step('fizzbuzz', show)

    return play(FizzBuzz, threading, n, order)


def two_looks(n, order, at=None):
    """First attempt: ask all the time, without a lock. `at` is the number at which the computer lets buzz go
    between the two looks of the number thread."""
    stage = Stage(THREADS)

    class FizzBuzz:
        def __init__(self, n):
            self.n, self.i = n, 1

        def number(self, show):
            while self.i <= self.n:
                if self.i % 3 != 0:
                    if self.i == at:
                        stage.switch(to='buzz')
                    if self.i % 5 != 0:
                        show(self.i)
                        self.i += 1
                        continue                         # still its turn on the processor, so it looks again
                stage.switch()

        def turn(self, mine, show):
            while self.i <= self.n:
                if mine(self.i):
                    show()
                    self.i += 1
                stage.switch()

        def fizz(self, show):
            self.turn(lambda i: i % 3 == 0 and i % 5 != 0, show)

        def buzz(self, show):
            self.turn(lambda i: i % 5 == 0 and i % 3 != 0, show)

        def fizzbuzz(self, show):
            self.turn(lambda i: i % 15 == 0, show)

    return play(FizzBuzz, stage, n, order)


def trace(n, order):
    events, box, wave = [], [], []
    threading = Stage(THREADS)

    def rec(kind, **kw):
        i = box[0].i if box else 1
        if kind == 'take' and i <= n:
            return                                               # the print comes right after it
        if kind == 'give' and i > n:                             # the four releases at the end are one step
            wave.append(kw['woken'])
            if len(wave) < 4:
                return
            kind, kw = 'all', {}
        events.append(dict(kind=kind, i=i, who=real.current_thread().name, out=list(threading.out), state=dict(threading.state),
                           tickets=[s.real._value for s in threading.sems], **kw))

    threading.tell = rec

    # ---- the notebook's solution, line for line ----
    class FizzBuzz:
        def __init__(self, n: int):
            box.append(self)                                     # display only
            self.n = n
            self.i = 1
            self.num_sem  = threading.Semaphore(1)
            self.fizz_sem = threading.Semaphore(0)
            self.buzz_sem = threading.Semaphore(0)
            self.fb_sem   = threading.Semaphore(0)
            rec('start')

        def _advance(self):
            self.i += 1
            if self.i > self.n:
                self.fizz_sem.release(); self.buzz_sem.release()
                self.fb_sem.release();   self.num_sem.release()
                return
            if   self.i % 15 == 0: self.fb_sem.release()
            elif self.i % 3  == 0: self.fizz_sem.release()
            elif self.i % 5  == 0: self.buzz_sem.release()
            else:                  self.num_sem.release()

        def number(self, printNumber) -> None:
            while True:
                self.num_sem.acquire()
                if self.i > self.n: return
                printNumber(self.i)
                self._advance()

        def fizz(self, printFizz) -> None:
            while True:
                self.fizz_sem.acquire()
                if self.i > self.n: return
                printFizz()
                self._advance()

        def buzz(self, printBuzz) -> None:
            while True:
                self.buzz_sem.acquire()
                if self.i > self.n: return
                printBuzz()
                self._advance()

        def fizzbuzz(self, printFizzBuzz) -> None:
            while True:
                self.fb_sem.acquire()
                if self.i > self.n: return
                printFizzBuzz()
                self._advance()

    assert play(FizzBuzz, threading, n, order) == (answer(n), False)
    rec('end')
    return events


def words(e, n):
    k, me, i = e['kind'], e['who'], e['i']
    if k == 'start':
        return ("Four threads, and each has its own gate. A gate only opens for a ticket.",
                "There's a single ticket, and it lies in num_sem, because 1 is a plain number. The counter i starts at 1.", KEY)
    if k == 'end':
        return f"The output is {', '.join(e['out'])}.", 'All four threads are done.', END
    if k == 'wait':
        return f"{me} asks for a ticket from {SEMS[e['sem']]}, but there is none. So it goes to sleep.", '', 1.5
    if k == 'take':
        return f"{me} takes its ticket, and sees that i is {i}. That's larger than {n}, so it stops.", '', 1.4
    if k == 'print':
        return f"{me} takes its ticket, and prints {e['word']}.", '', 1.3
    if k == 'all':
        return (f"Now i is {i}, and that's larger than {n}. So {me} puts a ticket into all four gates.",
                "Nobody will print any more. But the threads that are asleep have to wake up once, or they'd wait for ever.", KEY)
    why = ('divides by 3 and by 5' if i % 15 == 0 else 'divides by 3' if i % 3 == 0 else 'divides by 5' if i % 5 == 0 else "divides by neither 3 nor 5")
    sub = f"{e['woken']} was waiting for that, so it can go on." if e['woken'] else 'It can take that one itself.' if SEMS[THREADS.index(me)] == SEMS[e['sem']] else "It isn't waiting for it yet. The ticket stays there until it comes."
    return f"The next number is {i}. It {why}, so the ticket goes into {SEMS[e['sem']]}.", sub, KEY if i in (2, 3) else 1.8


def build(run, subtitle, notes=None):
    n = run['n']
    sc = Scene('#1195 Fizz Buzz Multithreaded', subtitle, side_width=230)
    legend = [(ACTIVE, 'running'), (style('window')[1], 'could run'), (style('bad')[1], 'asleep'), (style('good')[1], 'done')]
    look = {'running': 'active', 'ready': 'window', 'waits': 'bad', 'done': 'good'}
    for e in trace(n, run['order']):
        kind = e['kind']
        cap, sub, hold = words(e, n)
        keys = [kind, (kind, e['i']), (e['who'], e.get('word')), (e['who'], e.get('word'), e['i'])]
        note = next((notes[k] for k in reversed(keys) if k in notes), None) if notes else None
        if note:
            sub, hold = note, max(hold, KEY)
        chips = []
        for name in THREADS:
            state = e['state'].get(name, 'ready')
            chips.append((f"{name}: " + {'running': 'running', 'ready': 'could run', 'waits': 'asleep', 'done': 'done'}[state], look[state]))
        last = len(e['out']) - 1 if kind == 'print' else None
        out = [(w, 'active' if j == last else 'good' if kind == 'end' else 'plain') for j, w in enumerate(e['out'])]
        rows = [('i', str(e['i']))] + [(s, str(v), *(['gold'] if v else [])) for s, v in zip(SEMS, e['tickets'])]
        sc.frame([ChipsView(chips, 'The four threads', size=19), ChipsView(out, 'Output', empty='(nothing yet)', size=19)],
                 cap, sub, hold, side=MapView(rows, 'Counter and tickets', headers=('name', 'value')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for order in itertools.permutations(THREADS):
        for n in (5, 15):                                       # the first attempts pass LeetCode's examples
            assert own_loops(n, order) == two_looks(n, order) == (answer(n), False)
        assert own_loops(6, order) == (answer(5), False)
    assert two_looks(**HARD_LOOK) == (['1', '2', 'fizz', '4', 'buzz', '6', '7'], False)
    return [
        (build(HARD_LOOPS, 'Hard example: n = 6. The last number belongs to fizz. Answer: 1, 2, fizz, 4, buzz, fizz.', NOTES_LOOPS),
         "Give each thread a loop of its own, and let fizz run through range(3, n, 3). That passes both of LeetCode's examples, whatever the threads do: 5 isn't a fizz, and neither is 15. "
         "With n = 6, fizz is already gone when the 6 comes. Nobody else may print it, so the output ends with buzz, and the last fizz is missing."),
        (build(HARD_LOOK, "Hard example: n = 7, if you don't use gates and the threads switch at a bad moment. Answer: 1, 2, fizz, 4, buzz, fizz, 7.", NOTES_LOOK),
         "No gates: every thread keeps asking whether i is its number, and the number thread checks i % 3 != 0 and i % 5 != 0. Usually, both examples come out right. "
         "But it looks at i twice. If it sees 5 in the first check, and buzz moves on to 6 before the second one, both checks are true. Then it prints 6, where fizz should be."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: n = 5. The fizz thread gets there first, long before its turn.')
    finish(sc, 1195, "Watch where the ticket goes after each print, and what happens when there's nothing left to print.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
