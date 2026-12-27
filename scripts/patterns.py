"""The pattern guides, written by hand. scripts/build_patterns.py makes patterns/*.html from them.

Each guide:
  id        the page's address, patterns/<id>.html
  category  the category in tracker.html whose other problems should point to this guide (not every guide has one)
  title     the name people search for
  lead      one sentence: what the pattern does for you
  spot      how to recognise it in a question
  idea      why it works, in plain language
  code      a skeleton in Python that runs
  check     expressions that must be true after running the code; the build runs them
  cost      time and memory
  mistakes  (what goes wrong, what to do)
  problems  (number, what this one adds), in the order to solve them. "What next" links follow this order

Text may use `code` and *stress*. Nothing else is formatted.
"""

GUIDES = [
    dict(
        id='two-pointers', category='Two Pointers', title='Two pointers',
        lead='Walk two markers through a list, so each step rules out many pairs at once.',
        spot=['The list is sorted, or you may sort it.',
              'You look for a pair or a triple: a sum, a widest container, a match from both ends.',
              'You have to change a list in place, without a second list.'],
        idea=['Trying every pair of 10,000 numbers means about 50 million pairs. In a sorted list you can do better. Put one marker on the smallest number and one on the largest. If their sum is too small, the smallest number is finished: even with the largest partner it wasn\'t enough. So move the left marker. If the sum is too big, the largest number is finished, so move the right one.',
              'Every step throws away one number together with all its pairs. After at most one step per number you are done.',
              'The second form has both markers start on the left. One reads every item, the other marks where the next kept item goes. That is how you remove things from a list in place.'],
        code='''def pair_with_sum(nums, target):      # nums is sorted
    left, right = 0, len(nums) - 1
    while left < right:
        total = nums[left] + nums[right]
        if total == target:
            return [left, right]
        if total < target:
            left += 1                 # nums[left] is too small for every partner
        else:
            right -= 1                # nums[right] is too big for every partner
    return []


def keep(nums, wanted):               # in place; returns how many were kept
    write = 0
    for x in nums:
        if wanted(x):
            nums[write] = x
            write += 1
    return write''',
        check=['pair_with_sum([1, 3, 4, 6, 9], 10) == [0, 4]', 'pair_with_sum([1, 3, 4], 100) == []',
               '(lambda a: (keep(a, lambda x: x), a[:2]))([0, 5, 0, 7]) == (2, [5, 7])'],
        cost='O(n) steps and O(1) extra memory, plus O(n log n) if you have to sort first.',
        mistakes=[('Forgetting to sort', 'Moving a marker is only safe because everything on one side is smaller. In an unsorted list you would skip right answers.'),
                  ('Giving the same triple twice', 'In 3Sum, equal neighbours lead to equal answers. After using a number, skip its copies.'),
                  ('Using `left <= right` for pairs', 'Then an item can be paired with itself. Use `<` when you need two different items.')],
        problems=[(125, 'Compare from both ends and skip what doesn\'t count.'),
                  (167, 'The pattern in its purest form.'),
                  (283, 'The read-and-write form: one marker reads, one writes.'),
                  (11, 'There is no sum here. Work out for yourself why the shorter line is the one to move.'),
                  (15, 'Fix one number, then find the pair. Skipping copies is the hard part.'),
                  (75, 'Three groups in one walk, with three markers.'),
                  (18, 'One more loop around 3Sum, and numbers that can overflow.'),
                  (42, 'The marker on the lower side always knows its water level.')]),

    dict(
        id='sliding-window', category='Sliding Window', title='Sliding window',
        lead='Keep one stretch of the list in view, and grow or shrink it instead of starting again.',
        spot=['The question asks for the longest, shortest or best *run*: a substring or a part of a list without gaps.',
              'You can say when a run is allowed: no repeats, at most k changes, a sum of at least s.',
              'Making an allowed run shorter keeps it allowed (or making it longer does).'],
        idea=['There are about n² runs in a list of n items, and neighbouring runs are almost the same. So don\'t count each one again. Keep a window and note what is inside it.',
              'Move the right edge one step and add the new item. If the window breaks the rule, move the left edge until it is fine again. Each item enters once and leaves at most once, so the two edges make at most 2n steps together.'],
        code='''from collections import Counter

def longest_with_k_kinds(items, k):
    inside = Counter()
    left = best = 0
    for right, x in enumerate(items):
        inside[x] += 1                    # 1. let the new item in
        while len(inside) > k:            # 2. shrink until the rule holds
            gone = items[left]
            inside[gone] -= 1
            if inside[gone] == 0:
                del inside[gone]
            left += 1
        best = max(best, right - left + 1)    # 3. the window is allowed here
    return best''',
        check=['longest_with_k_kinds("eceba", 2) == 3', 'longest_with_k_kinds("aa", 1) == 2', 'longest_with_k_kinds("", 2) == 0'],
        cost='O(n) steps. Memory for what is inside the window, usually a small map.',
        mistakes=[('Using it when numbers can be negative', 'For sums, the window relies on "longer means more". With negative numbers that is false. Use prefix sums instead.'),
                  ('Taking the answer at the wrong moment', 'For the longest run, measure after shrinking. For the shortest run, measure while shrinking, because the window is still allowed then.'),
                  ('Leaving zeros in the map', 'If you count kinds by the size of the map, a kind with count 0 must be removed.')],
        problems=[(643, 'A window of fixed size: one in, one out.'),
                  (3, 'The window may not hold a letter twice.'),
                  (209, 'The shortest run, so measure while you shrink.'),
                  (567, 'A fixed window, comparing letter counts.'),
                  (424, 'The rule needs a small insight: length minus the most common letter.'),
                  (340, 'The skeleton above, for any k.'),
                  (76, 'Shrink while everything needed is inside. The classic hard one.'),
                  (2444, 'Count the runs instead of finding the best one.')]),

    dict(
        id='prefix-sum', category='Prefix Sum & Range Query', title='Prefix sums',
        lead='Add everything up once, and get the sum of any stretch with a single subtraction.',
        spot=['You need the sum (or count) of many different stretches.',
              'You count stretches with a certain sum, and numbers may be negative.',
              'Many ranges each get something added, and you only need the result at the end.'],
        idea=['Write down the running total before each position. The sum from i up to j is then the total at the end minus the total at the start.',
              'Now turn it around. A stretch that ends here has sum k if the total at its start was `total - k`. So remember in a map how often each total has come up, and one lookup counts all fitting starts at once.',
              'The reverse trick handles many range updates: add at the start of the range, take away after its end, and make the running total once.'],
        code='''from collections import Counter

def count_with_sum(nums, k):
    seen = Counter({0: 1})        # the empty start has total 0
    total = answer = 0
    for x in nums:
        total += x
        answer += seen[total - k]     # every start that leaves exactly k
        seen[total] += 1
    return answer


def add_to_ranges(n, updates):        # updates: (first, last, amount)
    change = [0] * (n + 1)
    for first, last, amount in updates:
        change[first] += amount
        change[last + 1] -= amount
    total, out = 0, []
    for c in change[:n]:
        total += c
        out.append(total)
    return out''',
        check=['count_with_sum([1, 1, 1], 2) == 2', 'count_with_sum([1, -1, 0], 0) == 3',
               'add_to_ranges(5, [(1, 3, 2), (2, 4, 3)]) == [0, 2, 5, 5, 3]'],
        cost='O(n) to build, O(1) per question afterwards. The map needs O(n) memory.',
        mistakes=[('Forgetting the empty start', 'Without `{0: 1}` you miss every stretch that begins at the first number.'),
                  ('Saving the total before looking it up', 'With k = 0 you would count the empty stretch.'),
                  ('Being off by one', 'Decide once whether a total includes its own position, and write it down. "Total before position i" makes the formulas shortest.')],
        problems=[(1480, 'Only the running total.'),
                  (724, 'Left sum and right sum from one total.'),
                  (238, 'The same idea with products, from both sides.'),
                  (560, 'Totals plus a map. The most important one here.'),
                  (974, 'Remember remainders instead of totals.'),
                  (1109, 'The reverse trick: many range updates.'),
                  (304, 'Two directions: add two boxes, take two away.'),
                  (1074, 'Fix two rows, and it becomes the map trick again.')]),

    dict(
        id='binary-search', category='Binary Search', title='Binary search',
        lead='Ask one question in the middle and throw away half of what is left.',
        spot=['The data is sorted, or it is sorted in two pieces.',
              'You can ask a yes-or-no question whose answers go "no, no, no, yes, yes, yes".',
              'The question demands O(log n).'],
        idea=['Think of it as finding the first "yes". Everything before it is "no", everything from there on is "yes". Look at the middle. If it says yes, the first yes is there or to the left. If it says no, it is to the right.',
              'Use one version for everything: the space from `lo` up to but not including `hi`, and stop when they meet. A million items take 20 steps.'],
        code='''def first_true(lo, hi, yes):          # answers in [lo, hi); returns hi if there is none
    while lo < hi:
        mid = (lo + hi) // 2
        if yes(mid):
            hi = mid                  # mid could be the answer, so keep it
        else:
            lo = mid + 1              # mid is not the answer, so drop it
    return lo


def find(nums, target):
    i = first_true(0, len(nums), lambda m: nums[m] >= target)
    return i if i < len(nums) and nums[i] == target else -1''',
        check=['find([1, 3, 5, 7], 5) == 2', 'find([1, 3, 5, 7], 4) == -1', 'find([], 1) == -1', 'find([5], 5) == 0',
               'first_true(0, 10, lambda m: False) == 10'],
        cost='O(log n) questions and O(1) memory.',
        mistakes=[('Mixing two versions', '`while lo < hi` goes with `hi = mid`, and `while lo <= hi` goes with `hi = mid - 1`. Mixed, they run forever or miss the last item.'),
                  ('Stopping at the first match', 'If numbers repeat, any match is not the first match. Keep going left.'),
                  ('Overflow in the middle', 'In C#, Go on 32 bits and Rust, `lo + (hi - lo) / 2` is safe where `(lo + hi) / 2` can overflow.')],
        problems=[(704, 'Get your own version right, and keep it.'),
                  (35, 'Where would it go? That is the first yes.'),
                  (34, 'The first and the last of many copies.'),
                  (74, 'A grid that is really one long sorted list.'),
                  (162, 'Nothing is sorted, and it still works. Follow the way up.'),
                  (153, 'Sorted in two pieces: which piece are you in?'),
                  (33, 'The same, now looking for a value.'),
                  (4, 'Search for a cut through two lists at once.')]),

    dict(
        id='binary-search-on-the-answer', title='Binary search on the answer',
        lead='When checking an answer is easy and finding it is hard, guess it and halve the range.',
        spot=['The question asks for the smallest speed, size or number of days that is enough, or for the largest minimum.',
              'If some value is enough, every larger one is enough too.',
              'You can check a single value with one simple pass.'],
        idea=['There may be no sorted list anywhere in the question. But the possible answers are sorted: 1, 2, 3 and so on. And for each one you can ask "is this enough?". The answers go no, no, yes, yes. So you are looking for the first yes, exactly as in normal binary search.',
              'All the thinking goes into the check. It is nearly always a greedy pass: fill the ship until the next box doesn\'t fit, then start a new day.'],
        code='''def smallest_capacity(weights, days):
    def enough(capacity):
        used, load = 1, 0
        for w in weights:
            if load + w > capacity:       # doesn't fit any more: next day
                used, load = used + 1, 0
            load += w
        return used <= days

    lo, hi = max(weights), sum(weights)   # hi is surely enough
    while lo < hi:
        mid = (lo + hi) // 2
        if enough(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo''',
        check=['smallest_capacity([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5) == 15', 'smallest_capacity([3, 2, 2, 4, 1, 4], 3) == 6',
               'smallest_capacity([5], 1) == 5'],
        cost='O(n log R), where R is the range of possible answers. Even a range of a billion takes only 30 checks.',
        mistakes=[('Starting too low', 'A ship must hold the heaviest box, so `lo` is `max(weights)`, not 0 or 1.'),
                  ('Going the wrong way for "largest"', 'For the largest value that still works, the answers go yes, yes, no. Look for the first no and step back one.'),
                  ('Not checking that it only flips once', 'If a larger value can be worse again, halving throws away the answer.')],
        problems=[(875, 'The easiest check: add up the hours.'),
                  (1283, 'The same check in other clothes.'),
                  (1011, 'The skeleton above.'),
                  (1482, 'The check has to find neighbours.'),
                  (410, 'The ship again, disguised as splitting a list.'),
                  (378, 'Guess a value and count what is below it.'),
                  (1231, 'The largest minimum, so everything turns around.'),
                  (719, 'The check itself needs two pointers.')]),

    dict(
        id='monotonic-stack', category='Stack & Queue', title='Stacks and monotonic stacks',
        lead='Keep what is still waiting for its answer, newest on top.',
        spot=['Things open and close, or are nested in each other.',
              'You need the *next* larger or smaller item for each position.',
              'You ask how far something can stretch to the left and right.'],
        idea=['Imagine people in a line, each waiting for someone taller to arrive. When a tall person comes, everybody shorter at the end of the line gets an answer and leaves. Those who stay are ordered from tall to short, so you only ever look at the end of the line.',
              'That is a monotonic stack: items on it only go down (or only up). It looks like a loop in a loop, but each item is put on once and taken off once.'],
        code='''def days_until_warmer(temps):
    answer = [0] * len(temps)
    waiting = []                          # positions; their temperatures only go down
    for today, t in enumerate(temps):
        while waiting and temps[waiting[-1]] < t:
            day = waiting.pop()           # today is the answer for that day
            answer[day] = today - day
        waiting.append(today)
    return answer''',
        check=['days_until_warmer([73, 74, 75, 71, 69, 72, 76, 73]) == [1, 1, 4, 2, 1, 1, 0, 0]', 'days_until_warmer([3, 3]) == [0, 0]'],
        cost='O(n) time and O(n) memory.',
        mistakes=[('Storing values instead of positions', 'You nearly always need the distance or the width. A position gives you both.'),
                  ('Choosing `<` or `<=` by feel', 'Decide what equal items do to each other. Does an equal temperature count as warmer?'),
                  ('Forgetting who is still waiting', 'At the end, the stack isn\'t empty. In the histogram problem, those bars reach to the right edge.')],
        problems=[(20, 'A plain stack: the last one opened must close first.'),
                  (155, 'Remember the smallest at every height.'),
                  (150, 'Take two, put one back.'),
                  (394, 'Put away the outer work while you do the inner.'),
                  (739, 'The skeleton above.'),
                  (84, 'Each bar learns how far it stretches when it leaves.'),
                  (85, 'One histogram per row.'),
                  (239, 'The same order, with items also leaving at the front.')]),

    dict(
        id='linked-list', category='Linked List', title='Linked lists',
        lead='Change the arrows between the boxes, and never lose the rest of the chain.',
        spot=['The input is a linked list, and you may not copy it to an array.',
              'You need the middle, the end, or a loop, without knowing the length.'],
        idea=['Three tools cover almost everything. First, before you change an arrow, save where it pointed. Second, put a dummy box in front, so the first box is no special case. Third, let two walkers go at different speeds: when the fast one reaches the end, the slow one is in the middle. If there is a loop, the fast one catches up with the slow one.',
              'Harder problems just put these together. To reorder a list, find the middle, turn the second half around, and zip the halves.'],
        code='''class Node:
    def __init__(self, val, next=None):
        self.val, self.next = val, next


def reverse(head):
    before = None
    while head:
        after = head.next             # save the rest first
        head.next = before            # turn the arrow around
        before, head = head, after
    return before


def middle(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    return slow


def remove_all(head, val):
    dummy = Node(0, head)             # so the first box is no special case
    at = dummy
    while at.next:
        if at.next.val == val:
            at.next = at.next.next    # stay: the new neighbour may match too
        else:
            at = at.next
    return dummy.next''',
        check=['values(reverse(chain(1, 2, 3))) == [3, 2, 1]', 'reverse(None) is None', 'middle(chain(1, 2, 3, 4, 5)).val == 3',
               'values(remove_all(chain(6, 6, 1, 6), 6)) == [1]'],
        setup='''def chain(*vals):
    head = None
    for v in reversed(vals):
        head = Node(v, head)
    return head
def values(head):
    out = []
    while head:
        out.append(head.val); head = head.next
    return out''',
        cost='O(n) time and O(1) extra memory.',
        mistakes=[('Losing the rest of the list', 'After `head.next = before` the old arrow is gone. Save it one line earlier.'),
                  ('Asking an empty box for its next', 'Before `fast.next.next`, check both `fast` and `fast.next`.'),
                  ('Leaving a loop behind', 'After cutting a list in two, set the end of the first half to `None`.')],
        problems=[(206, 'Turn the arrows around. You will need it again and again.'),
                  (21, 'A dummy box, and always take the smaller one.'),
                  (141, 'Two walkers: does the fast one catch up?'),
                  (142, 'Where does the loop begin? A little arithmetic explains it.'),
                  (19, 'Two walkers with a fixed distance.'),
                  (143, 'Middle, reverse and merge, all in one.'),
                  (148, 'Merge sort, which suits linked lists best.'),
                  (25, 'Reverse in groups, and connect the pieces.')]),

    dict(
        id='tree-recursion', category='Tree', title='Trees and recursion',
        lead='Let each branch solve its own part, and only decide what to do with the two results.',
        spot=['The input is a tree and the question is about depth, paths, balance or comparing.',
              'The answer for a node depends on the answers of its two children.'],
        idea=['Trust the function. Suppose it already works for the left and the right branch. What do you still have to do? For the depth it is one line: the deeper branch, plus one.',
              'Decide two things. What does a node *pass up* to its parent? And what does it get *handed down*, such as the allowed range in a search tree? Often what you pass up is not the final answer. The longest path may turn around at a node, but the parent can only use one of its sides. So keep the best answer next to it.'],
        code='''class Node:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right


def longest_path(root):               # number of edges between the two furthest nodes
    best = 0

    def depth(node):
        nonlocal best
        if not node:
            return 0
        left, right = depth(node.left), depth(node.right)
        best = max(best, left + right)    # the path that turns around here
        return 1 + max(left, right)       # what the parent can use: one side

    depth(root)
    return best


def is_search_tree(node, low=float('-inf'), high=float('inf')):
    if not node:
        return True
    return (low < node.val < high
            and is_search_tree(node.left, low, node.val)      # handed down: the allowed range
            and is_search_tree(node.right, node.val, high))''',
        check=['longest_path(Node(1, Node(2, Node(4), Node(5)), Node(3))) == 3', 'longest_path(None) == 0',
               'is_search_tree(Node(2, Node(1), Node(3)))', 'not is_search_tree(Node(5, Node(4), Node(6, Node(3), Node(7))))'],
        cost='O(n) time. Memory for the height of the tree: log n if it is balanced, n if it is one long chain.',
        mistakes=[('Comparing only with the children', 'In a search tree, *every* node on the left must be smaller, not just the child. That\'s why the range is handed down.'),
                  ('Passing up the wrong thing', 'Passing up the best path, instead of one side, builds paths that split in two.'),
                  ('Measuring depth again at every node', 'Calling `depth` inside another recursion makes it O(n²). Return both facts from one walk.')],
        problems=[(104, 'One line of thinking.'),
                  (226, 'Swap, then trust the function for the rest.'),
                  (100, 'Walk two trees at once.'),
                  (543, 'The skeleton: pass up one side, remember the best.'),
                  (110, 'Pass up a signal that something is wrong.'),
                  (98, 'Hand down the allowed range.'),
                  (236, 'Let the search report what it found.'),
                  (105, 'Build a tree from two lists.'),
                  (124, 'Number 543 with values that can be negative.'),
                  (297, 'Write a tree down and read it back.')]),

    dict(
        id='breadth-first-search', category='BFS', title='Breadth-first search',
        lead='Go outwards in rounds, and the first time you reach a place is the shortest way there.',
        spot=['You need the fewest steps, moves or changes, and every step costs the same.',
              'Something spreads: rot, water, fire, a rumour.',
              'You need the rows of a tree.'],
        idea=['Drop a stone in water. The ring reaches all places one step away, then all places two steps away. A queue does exactly that: whatever was found first is handled first.',
              'The places don\'t have to be squares. A word, the state of a lock, or a position plus the keys you hold are places too. If you can list the neighbours, you can search.'],
        code='''from collections import deque

def fewest_steps(start, goal, neighbours):
    queue = deque([(start, 0)])
    seen = {start}
    while queue:
        place, steps = queue.popleft()
        if place == goal:
            return steps
        for near in neighbours(place):
            if near not in seen:
                seen.add(near)            # mark it now, not when it comes out
                queue.append((near, steps + 1))
    return -1''',
        check=['fewest_steps(2, 9, lambda x: [x + 1, x * 2] if x < 20 else []) == 3', 'fewest_steps(1, 1, lambda x: []) == 0',
               'fewest_steps(1, 5, lambda x: []) == -1'],
        cost='O(places + connections), for time and memory.',
        mistakes=[('Marking too late', 'If you mark a place when it leaves the queue, it can be put in many times before that. On a big grid this is fatal.'),
                  ('Using it when steps cost different amounts', 'Then the first way isn\'t the cheapest. Use Dijkstra, which always takes the cheapest place next.'),
                  ('Starting several searches', 'With many starting points, put them all in the queue at the beginning. One search is enough.')],
        problems=[(102, 'The rows of a tree, one round each.'),
                  (994, 'Many starting points at once.'),
                  (286, 'Search from the gates, not from the rooms.'),
                  (1091, 'The shortest way through a grid.'),
                  (752, 'The places are states of a lock.'),
                  (127, 'The places are words.'),
                  (1129, 'The same place can count twice, once per colour.'),
                  (1197, 'An endless board: search only where it makes sense.'),
                  (1345, 'Use each group of equal numbers once, or it gets too slow.')]),

    dict(
        id='flood-fill', category='DFS', title='Flood fill and graph search',
        lead='Start somewhere, visit everything connected to it, and never go anywhere twice.',
        spot=['You count or measure groups: islands, regions, friend circles.',
              'You ask whether one place can be reached from another.',
              'The order doesn\'t matter, only what is connected.'],
        idea=['Sweep over all places. When you find one you haven\'t visited, it must belong to a new group. Walk through the whole group and mark it. Then go on with the sweep.',
              'Sometimes it is easier to start from the goal. "Which squares can\'t escape?" is hard. "Which squares can the edge reach?" is a normal flood fill from the edge, and the rest are the answer.'],
        code='''def count_groups(grid):               # grid of 0 and 1
    rows, cols = len(grid), len(grid[0])
    seen = set()

    def visit(r, c):
        stack = [(r, c)]
        seen.add((r, c))
        while stack:
            r, c = stack.pop()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] and (nr, nc) not in seen:
                    seen.add((nr, nc))
                    stack.append((nr, nc))

    groups = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] and (r, c) not in seen:
                groups += 1               # nobody reached it before: a new group
                visit(r, c)
    return groups''',
        check=['count_groups([[1, 1, 0], [0, 0, 0], [1, 0, 1]]) == 3', 'count_groups([[0]]) == 0'],
        cost='O(places + connections). Every square is entered once.',
        mistakes=[('Marking after the visit', 'Then two neighbours send each other back and forth forever. Mark first.'),
                  ('Recursion that is too deep', 'A 300 × 300 snake of land is up to 45,000 calls deep. Python stops at 1,000. Use a stack, or say so in the interview.'),
                  ('Checking the value before the border', 'Test `0 <= nr < rows` first. In Python, `grid[-1]` doesn\'t even fail; it silently reads the last row.')],
        problems=[(200, 'The skeleton above.'),
                  (695, 'Measure each group instead of counting them.'),
                  (133, 'Copy while you walk: the map is also the mark.'),
                  (130, 'Start from the edge, and turn the question around.'),
                  (417, 'Two floods, uphill. What did both reach?'),
                  (1254, 'Sink the groups that touch the edge first.'),
                  (399, 'The connections carry numbers.'),
                  (329, 'Remember each answer, and it becomes dynamic programming.')]),

    dict(
        id='topological-sort', title='Topological sort',
        lead='Put things in an order where everything comes after what it needs.',
        spot=['Some tasks must happen before others: courses, builds, dependencies.',
              'You need a valid order, or only want to know whether one exists.'],
        idea=['Count for each task how many others it is still waiting for. Tasks that wait for nothing can start now. When you finish one, everybody who waited for it waits for one less. Whoever reaches zero can start.',
              'If you run out of free tasks before all are done, the rest wait for each other in a circle, and no order exists.'],
        code='''from collections import deque

def order(n, needs):                  # needs: (task, what it needs first)
    unlocks = [[] for _ in range(n)]
    waiting = [0] * n
    for task, first in needs:
        unlocks[first].append(task)
        waiting[task] += 1
    free = deque(t for t in range(n) if waiting[t] == 0)
    done = []
    while free:
        t = free.popleft()
        done.append(t)
        for other in unlocks[t]:
            waiting[other] -= 1
            if waiting[other] == 0:
                free.append(other)
    return done if len(done) == n else []     # shorter: there is a circle''',
        check=['order(4, [(1, 0), (2, 0), (3, 1), (3, 2)]) == [0, 1, 2, 3]', 'order(2, [(0, 1), (1, 0)]) == []', 'order(1, []) == [0]'],
        cost='O(tasks + requirements), for time and memory.',
        mistakes=[('Drawing the arrows backwards', '"To take a you need b" means the arrow goes from b to a. Say it aloud before you type it.'),
                  ('Forgetting the circle', 'Compare the length of the result with the number of tasks.'),
                  ('Counting the same requirement twice', 'In the alien dictionary, one pair of letters can appear many times. Count it once, or the letter never becomes free.')],
        problems=[(207, 'Is there an order at all?'),
                  (210, 'Give the order.'),
                  (1136, 'Work in rounds, and count them.'),
                  (310, 'Peel a tree from the outside in.'),
                  (269, 'First find the requirements, hidden in a list of words.'),
                  (1203, 'Two orders at once: the groups, and the items in them.')]),

    dict(
        id='union-find', category='Union Find', title='Union-find',
        lead='Merge groups quickly, and ask at any time whether two things are in the same one.',
        spot=['Connections arrive one by one, and you want to know the groups in between.',
              'You look for the connection that closes a circle.',
              'You need the cheapest set of connections that joins everything.'],
        idea=['Every group has a leader. Each member points to someone, and following the pointers leads you to the leader. Two things are in the same group if they have the same leader. To merge two groups, let one leader point to the other.',
              'Two small habits make it fast. While looking for the leader, let members point further up. And let the smaller group join the larger one.'],
        code='''class Groups:
    def __init__(self, n):
        self.boss = list(range(n))
        self.size = [1] * n
        self.count = n

    def leader(self, x):
        while self.boss[x] != x:
            self.boss[x] = self.boss[self.boss[x]]    # skip a step for next time
            x = self.boss[x]
        return x

    def join(self, a, b):             # False if they were together already
        a, b = self.leader(a), self.leader(b)
        if a == b:
            return False
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.boss[b] = a
        self.size[a] += self.size[b]
        self.count -= 1
        return True''',
        check=['(lambda g: (g.join(0, 1), g.join(1, 2), g.join(0, 2), g.count))(Groups(4)) == (True, True, False, 2)'],
        cost='Practically O(1) per question, after O(n) to set up.',
        mistakes=[('Joining the members, not the leaders', '`boss[a] = b` tears a out of its group. Find both leaders first.'),
                  ('Comparing `boss[a]` with `boss[b]`', 'Those may be halfway up. Compare the leaders.'),
                  ('Using it to split groups', 'It can only merge. If connections disappear, try to go through time backwards.')],
        problems=[(323, 'Start with n groups and count down.'),
                  (261, 'A tree: everything joined, and no circle.'),
                  (684, 'The first connection that joins nothing new.'),
                  (1584, 'Cheapest connections first. Compare it with the other way, Prim\'s.'),
                  (1135, 'The same, with the connections given.'),
                  (685, 'With directions, two things can go wrong at once.')]),

    dict(
        id='heap', category='Heap', title='Heaps',
        lead='Always have the smallest (or largest) item at hand, without keeping everything sorted.',
        spot=['You need the k largest, closest or most frequent.',
              'You merge several sorted lists.',
              'Items keep arriving, and you need the best one again and again.'],
        idea=['A heap gives you the smallest item at once, and adding or removing one takes about log n steps. That is all it can do, and it is often all you need.',
              'For the k largest, use a heap of the *smallest* kind, and keep only k items in it. The weakest of your best k is on top. A new item only has to beat that one.',
              'For the middle value, use two heaps: the lower half with its largest on top, the upper half with its smallest on top.'],
        code='''import heapq

def k_largest(nums, k):
    best = []
    for x in nums:
        heapq.heappush(best, x)
        if len(best) > k:
            heapq.heappop(best)       # the weakest one leaves
    return sorted(best, reverse=True)


def merge(lists):
    heap = [(row[0], i, 0) for i, row in enumerate(lists) if row]
    heapq.heapify(heap)
    out = []
    while heap:
        value, i, at = heapq.heappop(heap)
        out.append(value)
        if at + 1 < len(lists[i]):
            heapq.heappush(heap, (lists[i][at + 1], i, at + 1))
    return out''',
        check=['k_largest([3, 2, 1, 5, 6, 4], 2) == [6, 5]', 'merge([[1, 4, 5], [1, 3, 4], [], [2, 6]]) == [1, 1, 2, 3, 4, 4, 5, 6]'],
        cost='O(n log k) for the k best, with O(k) memory.',
        mistakes=[('Taking the wrong kind', 'For the k *largest* you need the *smallest* on top, because that is the one to throw out.'),
                  ('Ties that can\'t be compared', 'Python compares the next field when the first is equal. Put a number in between, such as the list\'s index.'),
                  ('Looking for an item inside', 'A heap can\'t find or remove any other item quickly. Leave outdated ones in and skip them when they come to the top.')],
        problems=[(215, 'The k largest, with a heap of size k.'),
                  (973, 'The same with distances.'),
                  (347, 'Count first. Then compare a heap with buckets.'),
                  (23, 'One item per list is enough.'),
                  (253, 'The meeting that ends first is on top.'),
                  (743, 'Dijkstra: always the cheapest place next.'),
                  (295, 'Two heaps around the middle.'),
                  (480, 'Two heaps, with items that also have to leave.')]),

    dict(
        id='intervals', category='Sorting & Intervals', title='Intervals',
        lead='Sort by time first, and each interval only has to be compared with the one before it.',
        spot=['The input is a list of pairs with a start and an end.',
              'You merge, insert, count overlaps, or pick as many as possible.'],
        idea=['Unsorted, any interval can touch any other. Sorted by start, an interval that doesn\'t touch the last merged one can\'t touch the earlier ones either. One pass is enough.',
              'If you want to keep as many as possible, sort by *end*. The interval that ends first leaves the most room for the others.',
              'If you want to know how many overlap at once, forget the pairs. Note +1 at each start and -1 at each end, sort all the moments, and count along.'],
        code='''def merge(intervals):
    out = []
    for start, end in sorted(intervals):
        if out and start <= out[-1][1]:
            out[-1][1] = max(out[-1][1], end)     # max: it may lie fully inside
        else:
            out.append([start, end])
    return out


def most_at_once(intervals):
    moments = sorted([(s, 1) for s, e in intervals] + [(e, -1) for s, e in intervals])
    now = best = 0
    for _, change in moments:         # at the same moment, -1 sorts before +1
        now += change
        best = max(best, now)
    return best''',
        check=['merge([[1, 3], [8, 10], [2, 6]]) == [[1, 6], [8, 10]]', 'merge([[1, 9], [2, 3]]) == [[1, 9]]',
               'most_at_once([[0, 30], [5, 10], [10, 20]]) == 2'],
        cost='O(n log n) for sorting; the pass itself is O(n).',
        mistakes=[('Taking the new end without `max`', '[2, 3] lies inside [1, 9]. Without `max`, the merged interval shrinks.'),
                  ('Not asking about touching ends', 'Do [1, 2] and [2, 3] overlap? For meetings usually not, for merging usually yes. Ask.'),
                  ('Sorting by start when choosing', 'A long interval that starts first blocks many short ones. To keep the most, sort by end.')],
        problems=[(252, 'Is there any overlap?'),
                  (56, 'The skeleton above.'),
                  (57, 'Already sorted: before, touching, after.'),
                  (435, 'Keep the one that ends first.'),
                  (253, 'How many at once?'),
                  (729, 'Bookings arrive one by one.'),
                  (1851, 'Sort the questions too, and use a heap.')]),

    dict(
        id='backtracking', category='Backtracking & Recursion', title='Backtracking',
        lead='Take a choice, go on, take it back, and try the next one.',
        spot=['You have to list *all* combinations, orders or ways.',
              'The limits are small, about 20 items or fewer.',
              'A choice made now limits the choices later, as in a Sudoku.'],
        idea=['Picture a tree of decisions. At each level you make one choice, and every path to the bottom is one result. The code walks this tree with a single list that grows and shrinks. That is why each choice has to be taken back.',
              'What makes it fast is stopping early. If the sum is already too large, nothing below this point can work, so turn around at once.'],
        code='''def combinations_with_sum(nums, target):      # each number may be used again
    nums = sorted(nums)
    out, chosen = [], []

    def go(start, left):
        if left == 0:
            out.append(chosen[:])         # a copy: chosen keeps changing
            return
        for i in range(start, len(nums)):
            if nums[i] > left:
                break                     # all later ones are larger still
            chosen.append(nums[i])        # take it
            go(i, left - nums[i])         # i + 1 if each may be used once
            chosen.pop()                  # take it back

    go(0, target)
    return out''',
        check=['combinations_with_sum([2, 3, 6, 7], 7) == [[2, 2, 3], [7]]', 'combinations_with_sum([2], 1) == []'],
        cost='As many steps as there are results, or more: 2ⁿ for subsets, n! for orders. Memory for one path.',
        mistakes=[('Saving the list itself', '`out.append(chosen)` saves the same list many times, and at the end all of them are empty. Save a copy.'),
                  ('The same result twice', 'If numbers repeat, sort them and skip a number that equals the one before it *on the same level*.'),
                  ('Not taking something back', 'Everything you changed must be undone: the list, the marked square, the used column.')],
        problems=[(78, 'Every item: in or out.'),
                  (77, 'Only results of one length, so stop early.'),
                  (39, 'The skeleton above.'),
                  (46, 'The order counts, so remember what is used.'),
                  (90, 'Items repeat: skip copies on the same level.'),
                  (22, 'The rules decide which choices are open.'),
                  (79, 'Choices on a grid, with squares to unmark.'),
                  (131, 'Choose where to cut.'),
                  (51, 'Columns and diagonals block each other.'),
                  (37, 'The same idea, at full size.')]),

    dict(
        id='dynamic-programming-1d', category='Dynamic Programming', title='Dynamic programming on a line',
        lead='Solve each small question once, write the answer down, and build the next one from it.',
        spot=['You count the ways, or want the least or the most.',
              'You could try everything, but the same small question keeps coming back.',
              'One number describes where you are: a position, an amount, a length.'],
        idea=['First say in words what one box of your table means. "`best[a]` is the fewest coins that make amount a." If you can\'t say that sentence, no code will help.',
              'Then ask what the *last* step was. The last coin was 1, 2 or 5, so the answer is one more than the best for a - 1, a - 2 or a - 5. Fill in the smallest cases and go up.',
              'If a box only needs the last two, keep only those two.'],
        code='''def fewest_coins(coins, amount):
    # best[a] = fewest coins that make a
    never = amount + 1
    best = [0] + [never] * amount
    for a in range(1, amount + 1):
        for coin in coins:                # what was the last coin?
            if coin <= a:
                best[a] = min(best[a], best[a - coin] + 1)
    return best[amount] if best[amount] < never else -1


def most_without_neighbours(nums):
    before, now = 0, 0                    # best without and with the last item in view
    for x in nums:
        before, now = now, max(now, before + x)
    return now''',
        check=['fewest_coins([1, 2, 5], 11) == 3', 'fewest_coins([2], 3) == -1', 'fewest_coins([1], 0) == 0',
               'most_without_neighbours([2, 7, 9, 3, 1]) == 12'],
        cost='Number of boxes times the choices per box. For coins: O(amount × coins).',
        mistakes=[('Being greedy instead', 'With coins 1, 3 and 4, the largest coin first makes 6 as 4 + 1 + 1. Two threes are better.'),
                  ('Starting with a 0 that means "impossible"', 'Use a number that can\'t happen, such as amount + 1, or everything looks free.'),
                  ('Turning the two loops around by accident', 'Coins outside counts combinations. Amounts outside counts orders. For the fewest coins both work; for counting they don\'t.')],
        problems=[(70, 'The last step was one stair or two.'),
                  (198, 'Take it or leave it.'),
                  (213, 'The same street as a circle: solve it twice.'),
                  (322, 'The skeleton above.'),
                  (518, 'Count the ways. Now the order of the loops matters.'),
                  (139, 'Which places can be reached by whole words?'),
                  (300, 'Look back at everything smaller, then speed it up.'),
                  (152, 'Carry the smallest too, because a minus can turn it around.'),
                  (416, 'Which sums can be reached? Go downwards, so no number is used twice.'),
                  (1235, 'Take a job, and jump back with binary search.')]),

    dict(
        id='dynamic-programming-2d', title='Dynamic programming on a table',
        lead='When two numbers describe where you are, fill a table instead of a line.',
        spot=['You compare two strings, or walk through a grid.',
              'You choose a range from i to j.',
              'One number isn\'t enough: a position *and* how much is left.'],
        idea=['The recipe is the same: say what a box means, look at the last step, fill in the edges, then the rest. For two strings, `t[i][j]` is the answer for the first i letters of one and the first j letters of the other.',
              'Then look at the last two letters. If they are equal, use both and go diagonally. If not, one of them is useless, so take the better of leaving out either.',
              'For ranges, fill in the short ranges first, because long ones are built from them.'],
        code='''def longest_common(a, b):
    # t[i][j] = longest common subsequence of a[:i] and b[:j]
    t = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                t[i][j] = t[i - 1][j - 1] + 1
            else:
                t[i][j] = max(t[i - 1][j], t[i][j - 1])
    return t[len(a)][len(b)]''',
        check=['longest_common("abcde", "ace") == 3', 'longest_common("abc", "") == 0'],
        cost='O(rows × columns). A box usually needs only the row above, so one row of memory is often enough.',
        mistakes=[('Mixing up box and letter', 'Row i stands for the first i letters, so its last letter is `a[i - 1]`.'),
                  ('Making the rows with `[[0] * n] * m`', 'In Python that is the same row m times. Change one, and all change.'),
                  ('Filling in the wrong order', 'Every box you read must be finished. For ranges that means going by length, not row by row.')],
        problems=[(62, 'From above, or from the left.'),
                  (64, 'The same, with prices.'),
                  (1143, 'The skeleton above.'),
                  (72, 'Three things you can do with the last letter.'),
                  (5, 'Ranges: the inside must be a palindrome too.'),
                  (221, 'A square is as big as its three neighbours allow.'),
                  (97, 'Two strings feed a third.'),
                  (115, 'Count the ways instead of measuring.'),
                  (10, 'A pattern with a star: use it once more, or drop it.'),
                  (312, 'Choose the *last* balloon in each range.')]),
]
