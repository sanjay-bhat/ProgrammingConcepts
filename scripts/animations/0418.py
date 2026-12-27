#!/usr/bin/env python3
"""#418 Sentence Screen Fitting: jump ahead by one line, then go back to a space.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (['a', 'bcd', 'e'], 3, 6)                                 # LeetCode example 2
SAMPLES = [((['hello', 'world'], 2, 8), 1), (MAIN, 2), ((['i', 'had', 'apple', 'pie'], 4, 5), 1)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind of step, line), or by the kind alone, and hold the frame.
# 1) The area of the screen divided by the length of the sentence.
HARD_AREA = (['we', 'will', 'rock', 'you'], 5, 7)
NOTES_AREA = {
    'start': "The screen has 35 places, and the sentence takes 17. So you might expect that it fits twice.",
    ('fits', 1): "The word ends exactly at the edge. It needs no space behind it.",
    ('back', 2): "Three places stay empty on this line. That's what the area doesn't tell you.",
    ('back', 5): "The words that would have completed the second sentence have no line any more.",
    'done': "Divide the area, 35 by 17, and you'd get 2. The empty places at the ends of the lines make the difference.",
}
# 2) Start a new line if a word doesn't fit, and put it there without another look.
HARD_WIDE = (['a', 'elephant'], 4, 5)
NOTES_WIDE = {
    'start': "Elephant has 8 letters, and a line has only 5 places.",
    ('back', 2): "The elephant doesn't fit, even with the whole line for itself. We're back where we started, and the line stays empty.",
    ('back', 3): "The same again. Nothing ever changes from here, but the loop still ends after the last line.",
    'done': "Put the elephant on a line of its own without checking its width, and you'd get 2.",
}


def by_placing(case):
    """The slow, certain answer: write word after word, line by line. Also returns the lines."""
    sentence, rows, cols = case
    k, lines = 0, []
    for _ in range(rows):
        line = ''
        while True:
            w = sentence[k % len(sentence)]
            longer = f'{line} {w}' if line else w
            if len(longer) > cols:
                break
            line, k = longer, k + 1
        lines.append(line)
    return k // len(sentence), lines


def by_area(case):
    """First attempt 1: how often does the sentence fit into rows times cols places?"""
    sentence, rows, cols = case
    return rows * cols // (len(' '.join(sentence)) + 1)


def without_width_check(case):
    """First attempt 2: a word that doesn't fit goes on a new line, whether that's wide enough or not."""
    sentence, rows, cols = case
    k, line, left = 0, 1, cols
    while True:
        w = sentence[k % len(sentence)]
        if len(w) > left:
            line, left = line + 1, cols
            if line > rows:
                return k // len(sentence)
        left -= len(w) + 1
        k += 1


def trace(case):
    sentence, rows, cols = case
    events, marks = [], [0]                                      # marks: where each line starts in the endless text
    st = dict(used=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, marks=list(marks), used=st['used'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def wordsTyping(self, sentence: list[str], rows: int, cols: int) -> int:
            text = " " + " ".join(sentence)
            used = 0
            rec('start')

            for _ in range(rows):
                used += cols + 1
                st['used'] = jump = used                         # display only
                if text[used % len(text)] != " ":                # display only
                    rec('jump', line=len(marks))
                while text[used % len(text)] != " ":
                    used -= 1
                st['used'] = used                                # display only
                marks.append(used)                               # display only
                rec('back' if jump > used else 'fits', line=len(marks) - 1, jump=jump)
            try:                                                 # so the last step is tied to the return line
                return used // len(text)
            finally:
                rec('done')

    right, lines = by_placing(case)
    assert Solution().wordsTyping(sentence, rows, cols) == right
    text = ' ' + ' '.join(sentence)                              # and every line is what we'd get by placing the words
    assert [''.join(text[i % len(text)] for i in range(a + 1, b)) for a, b in zip(marks, marks[1:])] == lines
    return events, text


def word_at(text, i):
    """The word that covers place i of the endless text."""
    n, a, b = len(text), i, i
    while text[(a - 1) % n] != ' ':
        a -= 1
    while text[(b + 1) % n] != ' ':
        b += 1
    return '"' + ''.join(text[j % n] for j in range(a, b + 1)) + '"'


def words(e, case, text, notes, seen):
    sentence, rows, cols = case
    k, n = e['kind'], len(text)
    note = notes.get((k, e.get('line')), notes.get(k, '') if k in ('start', 'done') else '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return (f"The endless text is the sentence again and again, with a space in front of every word.", note or
                f"With those spaces, one sentence takes {n} places.", KEY)
    if k == 'done':
        return (f"We're at {e['used']}, and one sentence takes {n} places. So it's complete {['0 times', 'once', 'twice'][e['used'] // n]}.",
                note or "We looked only at the edges of the lines, and never at the words in between.", END)
    r = e['line']
    if k == 'jump':
        start, u = e['marks'][-1], e['used']
        return (f"Line {r}: jump {cols + 1} places ahead, from {start} to {u}. That's a letter of {word_at(text, u)}.",
                f"{cols} places for the screen, and one for the space at the start, which isn't shown." if first else '', KEY if first else STEP)
    if k == 'back':
        w, back = word_at(text, e['jump']), e['jump'] - e['used']
        if e['marks'][-1] == e['marks'][-2]:
            return f"Line {r}: go back {back} places, to {e['used']}. No word is on this line.", note, KEY
        nxt = f"{w} will start line {r + 1}" if r < rows else f"there's no line left for {w}"
        return (f"Line {r}: go back {'by 1' if back == 1 else f'{back} places'}, to the space at {e['used']}. The line is done, and {nxt}.",
                note or ("Everything before that space fits, so we don't have to check those words." if first else ''), KEY if first or note else STEP)
    if k == 'fits':
        return (f"Line {r}: jump {cols + 1} places ahead, to {e['used']}. That's a space, so the line is done.", note or
                ("The last word ends at the edge or before it." if first else ''), KEY)
    raise ValueError(k)


def build(case, subtitle, notes=None):
    sentence, rows, cols = case
    events, text = trace(case)
    n = len(text)
    at = lambda i: text[i % n]
    space = '_'
    sc = Scene('#418 Sentence Screen Fitting: jump one line, go back to a space', subtitle, width=900, height=410 + 46 * rows, side_width=230)
    legend = [(style('region0')[1], '1st sentence'), (style('region1')[1], '2nd sentence'), (ACTIVE, 'where the jump ended')]
    seen = set()
    for e in events:
        k, marks = e['kind'], e['marks']
        cells = []
        for r in range(rows):
            row = []
            for c in range(cols):
                if r + 1 < len(marks):
                    i = marks[r] + 1 + c
                    if i < marks[r + 1]:
                        row.append({'style': f'region{i // n}' if at(i) != ' ' else 'plain', 'label': at(i).strip()})
                    else:
                        row.append({'style': 'muted', 'label': '-'})
                else:
                    row.append({'style': 'plain'})
            cells.append(row)
        main = [GridView(cells, bridges=False, indices=False, cell=38)]
        if k in ('start', 'done'):
            strip = list(range(n + 1))
            looks = {i: 'window' if at(i) != ' ' else 'gold' for i in strip[:-1]} | {n: 'gold'}
            title, ptr = 'text', {}
        else:
            start = marks[-1] if k == 'jump' else marks[-2]
            end = start + cols + 1
            strip = list(range(start, end + 1))
            stop = end if k == 'jump' else e['used']
            looks = {j: 'gold' if at(i) == ' ' else 'window' if i < stop else 'muted' for j, i in enumerate(strip)}
            looks[stop - start] = 'active' if k == 'jump' else 'good'
            title, ptr = 'text', {'here': stop - start}
        main.append(ArrayView([space if at(i) == ' ' else at(i) for i in strip], looks, ptr, title=title, indices=False,
                              subs={j: str(i) for j, i in enumerate(strip)}, cell=min(46, 500 // len(strip) - 6)))
        cap, sub, hold = words(e, case, text, notes or {}, seen)
        rowsv = [('position', str(e['used']), 'active' if k == 'jump' else 'good'), ('one sentence', str(n)), ('lines done', f'{len(marks) - 1} of {rows}')]
        sc.frame(main, cap, sub, hold, side=MapView(rowsv, 'What we store', headers=('name', 'value')), legend=legend,
                 counters={'complete': e['used'] // n} if k == 'done' else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:
        assert by_placing(case)[0] == by_area(case) == without_width_check(case) == want
    assert by_placing(HARD_AREA)[0] == 1 and by_area(HARD_AREA) == 2
    assert by_placing(HARD_WIDE)[0] == 0 and without_width_check(HARD_WIDE) == 2
    return [
        (build(HARD_AREA, 'Hard example: "we will rock you" on 5 lines with 7 places each. Answer: 1.', NOTES_AREA),
         "Divide the number of places on the screen by the length of the sentence. That passes all three of LeetCode's examples. "
         "Here, it gives 2. But many places at the ends of the lines stay empty, and the right answer is 1."),
        (build(HARD_WIDE, 'Hard example: "a elephant" on 4 lines with 5 places each. Answer: 0.', NOTES_WIDE),
         "Place word after word, and start a new line if one doesn't fit. If you don't ask whether the new line is wide enough, you still pass all of "
         "LeetCode's examples. Here, you'd write 8 letters on a line with 5 places, and return 2. The right answer is 0."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: sentence = ["a","bcd","e"], rows = 3, cols = 6. A space is drawn as _ in the text.')
    finish(sc, 418, "Watch the position in the text. It jumps ahead by a whole line, and only goes back if it has cut into a word.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
