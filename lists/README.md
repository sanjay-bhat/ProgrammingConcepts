# Problems by category

## Array & Matrix

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 31 | [📓 Next Permutation](../leetcode/0031.ipynb) | <span title="Find the rightmost descent, swap with the smallest successor to the right, then reverse the suffix.">Three-Step Reverse</span> | Time: O(n), Space: O(1) | Medium |
| 41 | [📓 First Missing Positive](../leetcode/0041.ipynb) | <span title="Negate nums[val-1] to stamp which values are present, then scan for the first positive slot.">In-place Index Negation</span> | Time: O(n), Space: O(1) | Hard |
| 48 | [📓 Rotate Image](../leetcode/0048.ipynb) | <span title="Transpose the matrix across the main diagonal, then reverse each row to achieve a 90 degree clockwise rotation.">Transpose + Row Reverse</span> | Time: O(n²), Space: O(1) | Medium |
| 54 | [📓 Spiral Matrix](../leetcode/0054.ipynb) | <span title="Shrink four boundary pointers inward after each directional pass to peel the matrix layer by layer.">Boundary Shrinking</span> | Time: O(m·n), Space: O(1) | Medium |
| 59 | [📓 Spiral Matrix II](../leetcode/0059.ipynb) | <span title="Fill numbers 1 to n-squared in spiral order using four boundary pointers that shrink inward after each directional pass.">Boundary Simulation</span> | Time: O(n²), Space: O(n²) | Medium |
| 66 | [📓 Plus One](../leetcode/0066.ipynb) | <span title="Simulate digit-by-digit carry propagation (like hand addition) through linked list nodes.">Carry Simulation</span> | Time: O(n), Space: O(1) | Easy |
| 73 | [📓 Set Matrix Zeroes](../leetcode/0073.ipynb) | <span title="Use the first row and column as markers for which rows and cols to zero, saving their original state in two booleans.">First Row/Col as Flags</span> | Time: O(m·n), Space: O(1) | Medium |
| 118 | [📓 Pascal's Triangle](../leetcode/0118.ipynb) | <span title="Process the matrix one row at a time, applying local rules to update state.">Row-by-Row Simulation</span> | Time: O(n²), Space: O(n²) | Easy |
| 119 | [📓 Pascal's Triangle II](../leetcode/0119.ipynb) | <span title="Reuse a fixed-size DP array row by row, reducing space from O(m·n) to O(n).">Rolling Array</span> | Time: O(k²), Space: O(k) | Easy |
| 121 | [📓 Best Time to Buy and Sell Stock](../leetcode/0121.ipynb) | <span title="Make the locally optimal choice at each step; one left-to-right pass suffices.">Greedy (One Pass)</span> | Time: O(n), Space: O(1) | Easy |
| 163 | [📓 Missing Ranges](../leetcode/0163.ipynb) | Array | Time: O(n), Space: O(1) | Easy |
| 169 | [📓 Majority Element](../leetcode/0169.ipynb) | <span title="Keep one candidate and a counter: the same number adds one, a different one takes one away. The majority always survives.">Boyer-Moore Voting</span> | Time: O(n), Space: O(1) | Easy |
| 189 | [📓 Rotate Array](../leetcode/0189.ipynb) | <span title="Rotate an array by reversing the whole array, then each part separately.">Three Reversals</span> | Time: O(n), Space: O(1) | Medium |
| 228 | [📓 Summary Ranges](../leetcode/0228.ipynb) | <span title="Single left-to-right pass; update a running answer (min, max, count, etc.) at each step.">Linear Scan</span> | Time: O(n), Space: O(1) | Easy |
| 229 | [📓 Majority Element II](../leetcode/0229.ipynb) | Boyer-Moore Voting Algorithm | Time: O(n), Space: O(1) | Medium |
| 243 | [📓 Shortest Word Distance](../leetcode/0243.ipynb) | <span title="One traversal, accumulating the answer without backtracking.">One-Pass Linear Scan</span> | Time: O(n), Space: O(1) | Easy |
| 245 | [📓 Shortest Word Distance III](../leetcode/0245.ipynb) | Array, Hash Map | Time: O(n), Space: O(1) | Medium |
| 251 | [📓 Flatten 2D Vector](../leetcode/0251.ipynb) | Array, Iterator | Time: O(1), Space: O(1) | Medium |
| 289 | [📓 Game of Life](../leetcode/0289.ipynb) | <span title="Add 2 to every square that will be alive, so odd still means alive now, and halve all the numbers at the end.">Old and New in One Number</span> | Time: O(m·n), Space: O(1) | Medium |
| 311 | [📓 Sparse Matrix Multiplication](../leetcode/0311.ipynb) | <span title="An entry in column j only ever meets row j of the other matrix, so short lists without the zeros are enough.">Only Pairs Without a Zero</span> | Time: O(m·k·n), Space: O(k·n) | Medium |
| 348 | [📓 Design Tic-Tac-Toe](../leetcode/0348.ipynb) | <span title="Use per-row, per-column, and diagonal integer counters to detect wins in O(1) per move.">Array, Simulation</span> | Time: O(1), Space: O(n) | Medium |
| 361 | [📓 Bomb Enemy](../leetcode/0361.ipynb) | <span title="All squares between two walls see the same enemies in that direction, so one count is enough for all of them.">Count Each Stretch Once</span> | Time: O(m·n), Space: O(n) | Medium |
| 419 | [📓 Battleships in a Board](../leetcode/0419.ipynb) | <span title="Each ship has exactly one square with no X above it and none to its left, so counting those squares counts the ships.">Count Only the First Squares</span> | Time: O(m·n), Space: O(1) | Medium |
| 422 | [Valid Word Square](https://leetcode.com/problems/valid-word-square/) | Matrix | Time: O(n²), Space: O(1) | Easy |
| 442 | [📓 Find All Duplicates in an Array](../leetcode/0442.ipynb) | <span title="Each number has a place of its own in the list, so a minus sign there records that the number was seen.">Minus Sign as a Tick</span> | Time: O(n), Space: O(1) | Medium |
| 448 | [📓 Find All Numbers Disappeared in an Array](../leetcode/0448.ipynb) | <span title="Negate arr[\|val\|-1] to mark \|val\| as seen; positive indices signal missing values.">In-place Negation</span> | Time: O(n), Space: O(1) | Easy |
| 463 | [📓 Island Perimeter](../leetcode/0463.ipynb) | <span title="Count each edge once (shared between adjacent cells) in a single grid scan.">Single Pass (Count + Shared Edges)</span> | Time: O(m·n), Space: O(1) | Easy |
| 485 | [📓 Max Consecutive Ones](../leetcode/0485.ipynb) | <span title="Process each element exactly once; maintain running state to build the result.">Single Pass</span> | Time: O(n), Space: O(1) | Easy |
| 495 | [Teemo Attacking](https://leetcode.com/problems/teemo-attacking/) | Sliding Window | Time: O(n), Space: O(1) | Easy |
| 498 | [Diagonal Traverse](https://leetcode.com/problems/diagonal-traverse/) | Array | Time: O(n), Space: O(1) | Medium |
| 531 | [📓 Lonely Pixel I](../leetcode/0531.ipynb) | <span title="A black pixel is lonely when its row and its column both hold exactly one, so two short lists of counts answer it for every pixel.">Count Rows and Columns First</span> | Time: O(m·n), Space: O(m + n) | Medium |
| 539 | [📓 Minimum Time Difference](../leetcode/0539.ipynb) | <span title="A day has only 1,440 minutes, so ticking them off puts the times in order without sorting, and only neighbours on the circle can be closest.">Tick Off the Minutes</span> | Time: O(n), Space: O(1) | Medium |
| 556 | [Next Greater Element III](https://leetcode.com/problems/next-greater-element-iii/) | Array | Time: O(n), Space: O(n) | Medium |
| 562 | [Longest Line of Consecutive One in Matrix](https://leetcode.com/problems/longest-line-of-consecutive-one-in-matrix/) | Matrix | Time: O(n), Space: O(1) | Medium |
| 565 | [Array Nesting](https://leetcode.com/problems/array-nesting/) | Array | Time: O(n), Space: O(n) | Medium |
| 566 | [Reshape the Matrix](https://leetcode.com/problems/reshape-the-matrix/) | Matrix | Time: O(n), Space: O(n) | Easy |
| 573 | [Squirrel Simulation](https://leetcode.com/problems/squirrel-simulation/) | Array, Dynamic Programming | Time: O(n), Space: O(n) | Medium |
| 581 | [Shortest Unsorted Continuous Subarray](https://leetcode.com/problems/shortest-unsorted-continuous-subarray/) | Array | Time: O(n), Space: O(1) | Medium |
| 598 | [Range Addition II](https://leetcode.com/problems/range-addition-ii/) | Array | Time: O(1), Space: O(1) | Easy |
| 624 | [Maximum Distance in Arrays](https://leetcode.com/problems/maximum-distance-in-arrays/) | Array | Time: O(n), Space: O(1) | Medium |
| 628 | [Maximum Product of Three Numbers](https://leetcode.com/problems/maximum-product-of-three-numbers/) | Array | Time: O(n log n), Space: O(1) | Easy |
| 645 | [Set Mismatch](https://leetcode.com/problems/set-mismatch/) | Array, Hash Set | Time: O(n), Space: O(n) | Easy |
| 661 | [Image Smoother](https://leetcode.com/problems/image-smoother/) | Array | Time: O(n), Space: O(1) | Easy |
| 665 | [Non-decreasing Array](https://leetcode.com/problems/non-decreasing-array/) | Array | Time: O(n), Space: O(1) | Medium |
| 670 | [Maximum Swap](https://leetcode.com/problems/maximum-swap/) | Array, Greedy | Time: O(n), Space: O(n) | Medium |
| 674 | [Longest Continuous Increasing Subsequence](https://leetcode.com/problems/longest-continuous-increasing-subsequence/) | Array | Time: O(n), Space: O(1) | Easy |
| 710 | [Random Pick with Blacklist](https://leetcode.com/problems/random-pick-with-blacklist/) | Array, Hash Map | Time: O(1), Space: O(n) | Hard |
| 717 | [1-bit and 2-bit Characters](https://leetcode.com/problems/1-bit-and-2-bit-characters/) | Array | Time: O(n), Space: O(1) | Easy |
| 723 | [📓 Candy Crush](../leetcode/0723.ipynb) | <span title="Mark visited elements by negating or cycling their values; no extra space needed.">In-place Marking</span> | Time: O((r·c)²), Space: O(1) | Medium |
| 747 | [Largest Number At Least Twice of Others](https://leetcode.com/problems/largest-number-at-least-twice-of-others/) | Array | Time: O(n), Space: O(1) | Easy |
| 755 | [Pour Water](https://leetcode.com/problems/pour-water/) | Simulation | Time: O(n²), Space: O(1) | Medium |
| 766 | [Toeplitz Matrix](https://leetcode.com/problems/toeplitz-matrix/) | Array | Time: O(n), Space: O(1) | Easy |
| 775 | [Global and Local Inversions](https://leetcode.com/problems/global-and-local-inversions/) | Array, Sorting | Time: O(n log n), Space: O(n) | Medium |
| 782 | [Transform to Chessboard](https://leetcode.com/problems/transform-to-chessboard/) | Array | Time: O(n²), Space: O(1) | Hard |
| 794 | [Valid Tic-Tac-Toe State](https://leetcode.com/problems/valid-tic-tac-toe-state/) | Simulation | Time: O(1), Space: O(1) | Medium |
| 799 | [Champagne Tower](https://leetcode.com/problems/champagne-tower/) | Simulation, DP | Time: O(n²), Space: O(n²) | Medium |
| 807 | [Max Increase to Keep City Skyline](https://leetcode.com/problems/max-increase-to-keep-city-skyline/) | Array, Simulation | Time: O(n²), Space: O(n) | Medium |
| 821 | [Shortest Distance to a Character](https://leetcode.com/problems/shortest-distance-to-a-character/) | Array, Two Pointers | Time: O(n), Space: O(1) | Easy |
| 825 | [Friends Of Appropriate Ages](https://leetcode.com/problems/friends-of-appropriate-ages/) | Array, Sorting | Time: O(n log n), Space: O(1) | Medium |
| 832 | [Flipping an Image](https://leetcode.com/problems/flipping-an-image/) | Array | Time: O(n), Space: O(1) | Easy |
| 835 | [Image Overlap](https://leetcode.com/problems/image-overlap/) | Array | Time: O(n²), Space: O(1) | Medium |
| 838 | [Push Dominoes](https://leetcode.com/problems/push-dominoes/) | Array, Simulation | Time: O(n), Space: O(n) | Medium |
| 840 | [Magic Squares In Grid](https://leetcode.com/problems/magic-squares-in-grid/) | Array | Time: O(n), Space: O(1) | Medium |
| 845 | [Longest Mountain in Array](https://leetcode.com/problems/longest-mountain-in-array/) | Array, Two Pointers | Time: O(n), Space: O(1) | Medium |
| 848 | [Shifting Letters](https://leetcode.com/problems/shifting-letters/) | Array | Time: O(n), Space: O(1) | Medium |
| 849 | [Maximize Distance to Closest Person](https://leetcode.com/problems/maximize-distance-to-closest-person/) | Array, Simulation | Time: O(n), Space: O(1) | Medium |
| 861 | [Score After Flipping Matrix](https://leetcode.com/problems/score-after-flipping-matrix/) | Array | Time: O(n), Space: O(1) | Medium |
| 867 | [Transpose Matrix](https://leetcode.com/problems/transpose-matrix/) | Array | Time: O(n), Space: O(1) | Easy |
| 874 | [Walking Robot Simulation](https://leetcode.com/problems/walking-robot-simulation/) | Simulation, Set | Time: O(n), Space: O(n) | Medium |
| 885 | [Spiral Matrix III](https://leetcode.com/problems/spiral-matrix-iii/) | Simulation | Time: O(n), Space: O(1) | Medium |
| 896 | [📓 Monotonic Array](../leetcode/0896.ipynb) | Array | Time: O(n), Space: O(1) | Easy |
| 900 | [RLE Iterator](https://leetcode.com/problems/rle-iterator/) | Array, Iterator | Time: O(1), Space: O(n) | Medium |
| 915 | [Partition Array into Disjoint Intervals](https://leetcode.com/problems/partition-array-into-disjoint-intervals/) | Array, Dynamic Programming | Time: O(n), Space: O(n) | Medium |
| 927 | [Three Equal Parts](https://leetcode.com/problems/three-equal-parts/) | Array, Simulation | Time: O(n), Space: O(1) | Hard |
| 941 | [Valid Mountain Array](https://leetcode.com/problems/valid-mountain-array/) | Array | Time: O(n), Space: O(1) | Easy |
| 942 | [DI String Match](https://leetcode.com/problems/di-string-match/) | Array | Time: O(n), Space: O(1) | Easy |
| 944 | [Delete Columns to Make Sorted](https://leetcode.com/problems/delete-columns-to-make-sorted/) | Array | Time: O(n), Space: O(1) | Easy |
| 945 | [Minimum Increment to Make Array Unique](https://leetcode.com/problems/minimum-increment-to-make-array-unique/) | Array, Hash Set | Time: O(n log n), Space: O(n) | Medium |
| 955 | [Delete Columns to Make Sorted II](https://leetcode.com/problems/delete-columns-to-make-sorted-ii/) | Array, Sorting | Time: O(n log n), Space: O(1) | Medium |
| 957 | [Prison Cells After N Days](https://leetcode.com/problems/prison-cells-after-n-days/) | Array, Simulation | Time: O(n), Space: O(1) | Medium |
| 960 | [Delete Columns to Make Sorted III](https://leetcode.com/problems/delete-columns-to-make-sorted-iii/) | Array, Sorting | Time: O(n log n), Space: O(1) | Hard |
| 961 | [N-Repeated Element in Size 2N Array](https://leetcode.com/problems/n-repeated-element-in-size-2n-array/) | Array, Hash Set | Time: O(n), Space: O(n) | Easy |
| 976 | [Largest Perimeter Triangle](https://leetcode.com/problems/largest-perimeter-triangle/) | Array, Sorting | Time: O(n log n), Space: O(1) | Easy |
| 985 | [Sum of Even Numbers After Queries](https://leetcode.com/problems/sum-of-even-numbers-after-queries/) | Array | Time: O(n), Space: O(1) | Medium |
| 989 | [Add to Array-Form of Integer](https://leetcode.com/problems/add-to-array-form-of-integer/) | Array | Time: O(n), Space: O(1) | Easy |
| 1041 | [Robot Bounded In Circle](https://leetcode.com/problems/robot-bounded-in-circle/) | Simulation | Time: O(1), Space: O(1) | Medium |
| 1053 | [📓 Previous Permutation With One Swap](../leetcode/1053.ipynb) | <span title="Scan from the right for the first descent, then swap with the leftmost occurrence of the largest valid smaller element.">Array, Sorting</span> | Time: O(n), Space: O(1) | Medium |
| 1089 | [📓 Duplicate Zeros](../leetcode/1089.ipynb) | <span title="Count zeros first, then fill backwards from right using a virtual extended index to duplicate each zero in-place.">Two-Pass In-Place</span> | Time: O(n), Space: O(1) | Easy |
| 1121 | [Divide Array Into Increasing Sequences](https://leetcode.com/problems/divide-array-into-increasing-sequences/) | Array, Counting | – | Hard |
| 1138 | [Alphabet Board Path](https://leetcode.com/problems/alphabet-board-path/) | Simulation, String | Time: O(n), Space: O(1) | Medium |
| 1182 | [📓 Shortest Distance to Target Color](../leetcode/1182.ipynb) | <span title="Left-to-right and right-to-left sweeps per color precompute distances so each query answers in O(1).">Two-Pass Precomputation</span> | Time: O(n + q), Space: O(n) | Medium |
| 1183 | [📓 Maximum Number of Ones](../leetcode/1183.ipynb) | <span title="Count positions by tile-type (row mod sideLength, col mod sideLength), then greedily fill the most-common types first.">Array, HashMap</span> | Time: O(s² log s), Space: O(s²) | Hard |
| 1184 | [📓 Distance Between Bus Stops](../leetcode/1184.ipynb) | <span title="Sum the clockwise arc from source to destination and return the minimum of that and the total-minus-clockwise distance.">Array, Math</span> | Time: O(n), Space: O(1) | Easy |
| 1222 | [📓 Queens That Can Attack the King](../leetcode/1222.ipynb) | <span title="Store queens in a HashSet, then walk outward in all 8 directions from the king, stopping at the first queen found.">Array, Matrix</span> | Time: O(q), Space: O(q) | Medium |
| 1243 | [📓 Array Transformation](../leetcode/1243.ipynb) | <span title="Apply local-min-up/local-max-down each round, stopping as soon as a full pass produces no changes.">Simulation</span> | Time: O(n²), Space: O(n) | Easy |
| 1252 | [Cells with Odd Values in a Matrix](https://leetcode.com/problems/cells-with-odd-values-in-a-matrix/) | Matrix, Array | Time: O(n), Space: O(n) | Easy |
| 1253 | [Reconstruct a 2-Row Binary Matrix](https://leetcode.com/problems/reconstruct-a-2-row-binary-matrix/) | Matrix | Time: O(n), Space: O(n) | Medium |
| 1260 | [Shift 2D Grid](https://leetcode.com/problems/shift-2d-grid/) | Matrix, Array | Time: O(n), Space: O(n) | Easy |
| 1267 | [Count Servers that Communicate](https://leetcode.com/problems/count-servers-that-communicate/) | Matrix, HashMap | Time: O(n), Space: O(n) | Medium |
| 1275 | [Find Winner on a Tic Tac Toe Game](https://leetcode.com/problems/find-winner-on-a-tic-tac-toe-game/) | Matrix, Array | Time: O(n), Space: O(n) | Easy |
| 1287 | [📓 Element Appearing More Than 25% In Sorted Array](../leetcode/1287.ipynb) | <span title="Check arr[i] == arr[i + n/4] for each i; the dominant element must bridge any quarter-length gap.">Quarter-Jump Check</span> | Time: O(n), Space: O(1) | Easy |
| 1299 | [📓 Replace Elements with Greatest Element on Right Side](../leetcode/1299.ipynb) | <span title="Scan right-to-left maintaining a running maximum; write it into each position before extending it with the original value.">Array, Iteration</span> | Time: O(n), Space: O(1) | Easy |
| 1304 | [📓 Find N Unique Integers Sum up to Zero](../leetcode/1304.ipynb) | <span title="Fill slots with 1 through n-1, then set the last element to their negated sum to guarantee a total of zero.">Direct Construction</span> | Time: O(n), Space: O(n) | Easy |
| 1313 | [📓 Decompress Run-Length Encoded List](../leetcode/1313.ipynb) | <span title="Iterate through [freq, val] pairs and append val exactly freq times to reconstruct each run.">Single Pass Expansion</span> | Time: O(k), Space: O(k) | Easy |
| 1329 | [📓 Sort the Matrix Diagonally](../leetcode/1329.ipynb) | <span title="Group cells by diagonal key (row minus col), sort each group, then scatter values back in traversal order.">Diagonal Grouping</span> | Time: O(m·n·log min(m, n)), Space: O(m·n) | Medium |
| 1330 | [📓 Reverse Subarray To Maximize Array Value](../leetcode/1330.ipynb) | Running Extremes | Time: O(n), Space: O(1) | Hard |
| 1333 | [📓 Filter Restaurants by Vegan-Friendly, Price and Distance](../leetcode/1333.ipynb) | <span title="Filter by constraints first, then sort survivors by rating descending and id descending.">Array, Sorting</span> | Time: O(n log n), Space: O(n) | Medium |
| 1375 | [📓 Number of Times Binary String Is Prefix-Aligned](../leetcode/1375.ipynb) | Running Maximum | Time: O(n), Space: O(1) | Medium |
| 1380 | [Lucky Numbers in a Matrix](https://leetcode.com/problems/lucky-numbers-in-a-matrix/) | Matrix, HashSet | Time: O(n), Space: O(n) | Easy |
| 1389 | [📓 Create Target Array in the Given Order](../leetcode/1389.ipynb) | <span title="Use a resizable list&#x27;s built-in insert to place each element at its specified index, shifting the tail right.">Array, Insertion</span> | Time: O(n²), Space: O(n) | Easy |
| 1395 | [📓 Count Number of Teams](../leetcode/1395.ipynb) | <span title="Fix each element as the middle soldier and count smaller/larger elements on each side to multiply valid triplet counts.">Array, Sorting</span> | Time: O(n²), Space: O(1) | Medium |
| 1409 | [📓 Queries on a Permutation With Key](../leetcode/1409.ipynb) | <span title="Maintain the permutation in a list; for each query, find the element&#x27;s position, record it, and move it to the front.">Array, Map</span> | Time: O(q·m), Space: O(m + q) | Medium |
| 1424 | [📓 Diagonal Traverse II](../leetcode/1424.ipynb) | <span title="Squares with the same row + column share a diagonal: collect them per sum, then read the diagonals in order.">One List per Diagonal</span> | Time: O(n), Space: O(n) | Medium |
| 1431 | [📓 Kids With the Greatest Number of Candies](../leetcode/1431.ipynb) | <span title="Find the global maximum first, then check if each kid&#x27;s total with extra candies meets or exceeds it.">Single Pass</span> | Time: O(n), Space: O(1) | Easy |
| 1437 | [📓 Check If All 1's Are at Least Length K Places Away](../leetcode/1437.ipynb) | <span title="Track the index of the last seen 1 and reject any pair whose gap falls below k.">Array, Sliding Window</span> | Time: O(n), Space: O(1) | Easy |
| 1450 | [📓 Number of Students Doing Homework at a Given Time](../leetcode/1450.ipynb) | <span title="Count students whose [startTime, endTime] interval contains queryTime using one linear pass.">Single Pass</span> | Time: O(n), Space: O(1) | Easy |
| 1470 | [📓 Shuffle the Array](../leetcode/1470.ipynb) | <span title="Write first-half elements at even positions and second-half elements at odd positions in a single output pass.">Index Interleaving</span> | Time: O(n), Space: O(n) | Easy |
| 1476 | [Subrectangle Queries](https://leetcode.com/problems/subrectangle-queries/) | Matrix, Array | Time: O(n), Space: O(n) | Medium |
| 1491 | [📓 Average Salary Excluding the Minimum and Maximum Salary](../leetcode/1491.ipynb) | <span title="Find min and max in one pass, subtract both from the total sum, then divide by count minus two.">Array, Sorting</span> | Time: O(n), Space: O(1) | Easy |
| 2515 | [📓 Shortest Distance to Target String in a Circular Array](../leetcode/2515.ipynb) | Circular Array | Time: O(n), Space: O(1) | Easy |

## BFS

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 126 | [📓 Word Ladder II](../leetcode/0126.ipynb) | BFS, Graph | Time: O(n·26·L²), Space: O(n·26·L) | Hard |
| 127 | [📓 Word Ladder](../leetcode/0127.ipynb) | BFS, Graph | Time: O(n·26·L²), Space: O(n·L) | Hard |
| 286 | [📓 Walls and Gates](../leetcode/0286.ipynb) | <span title="Breadth-first search with a queue; visit all neighbors level by level.">BFS (Queue)</span> | Time: O(m·n), Space: O(m·n) | Medium |
| 314 | [📓 Binary Tree Vertical Order Traversal](../leetcode/0314.ipynb) | <span title="Read line by line, the values reach each column from top to bottom, so nothing has to be sorted.">Level by Level With Column Numbers</span> | Time: O(n), Space: O(n) | Medium |
| 317 | [📓 Shortest Distance from All Buildings](../leetcode/0317.ipynb) | <span title="A path is as long as the path back, so the buildings do the walking. Each one lowers the land it reaches, and the next one only walks there.">One Search per Building</span> | Time: O(b·m·n), Space: O(m·n) | Hard |
| 364 | [📓 Nested List Weight Sum II](../leetcode/0364.ipynb) | <span title="Adding the running sum after every level counts each integer once per level, which is exactly its weight.">Level by Level, Running Sum</span> | Time: O(n), Space: O(n) | Medium |
| 429 | [📓 N-ary Tree Level Order Traversal](../leetcode/0429.ipynb) | <span title="Breadth-first search with a queue; visit all neighbors level by level.">BFS (Queue)</span> | Time: O(n), Space: O(n) | Medium |
| 433 | [📓 Minimum Genetic Mutation](../leetcode/0433.ipynb) | <span title="Breadth-first search with a queue; visit all neighbors level by level.">BFS (Queue)</span> | Time: O(N²·L), Space: O(N) | Medium |
| 490 | [📓 The Maze](../leetcode/0490.ipynb) | BFS, DFS | Time: O(m·n·max(m, n)), Space: O(m·n) | Medium |
| 499 | [The Maze III](https://leetcode.com/problems/the-maze-iii/) | BFS | Time: O(n), Space: O(n) | Hard |
| 505 | [The Maze II](https://leetcode.com/problems/the-maze-ii/) | Breadth-First Search | Time: O(n), Space: O(n) | Medium |
| 529 | [📓 Minesweeper](../leetcode/0529.ipynb) | <span title="Each blank square puts its hidden neighbors into a queue once, so one pass opens the whole area without deep recursion.">Spread Out With a Queue</span> | Time: O(m·n), Space: O(m·n) | Medium |
| 662 | [📓 Maximum Width of Binary Tree](../leetcode/0662.ipynb) | <span title="Each node knows its place in a tree without gaps, so a level&#x27;s width is the last place minus the first, plus 1.">Number the Places on Each Level</span> | Time: O(n), Space: O(w) | Medium |
| 675 | [Cut Off Trees for Golf Event](https://leetcode.com/problems/cut-off-trees-for-golf-event/) | BFS, Graph, Priority Queue | Time: O(n log n), Space: O(n) | Hard |
| 752 | [📓 Open the Lock](../leetcode/0752.ipynb) | <span title="Breadth-first search with a queue; visit all neighbors level by level.">BFS (Queue)</span> | Time: O(N + D), Space: O(N + D) | Medium |
| 773 | [Sliding Puzzle](https://leetcode.com/problems/sliding-puzzle/) | BFS | Time: O(n²), Space: O(n²) | Hard |
| 815 | [📓 Bus Routes](../leetcode/0815.ipynb) | <span title="One ride reaches every stop of a line at once, so the first round in which the target shows up is the smallest number of buses.">Search in Rounds of Rides</span> | Time: O(n), Space: O(n) | Hard |
| 854 | [K-Similar Strings](https://leetcode.com/problems/k-similar-strings/) | BFS | Time: O(2^n), Space: O(2^n) | Hard |
| 863 | [📓 All Nodes Distance K in Binary Tree](../leetcode/0863.ipynb) | <span title="Once each node knows its parent as a neighbour, spreading out k steps from the target finds every node at distance k.">Neighbour Map, Then Rings</span> | Time: O(n), Space: O(n) | Medium |
| 864 | [Shortest Path to Get All Keys](https://leetcode.com/problems/shortest-path-to-get-all-keys/) | BFS, Bitmask | Time: O(n), Space: O(n) | Hard |
| 909 | [📓 Snakes and Ladders](../leetcode/0909.ipynb) | <span title="All rolls cost the same, so if you first list what 1 roll reaches, then 2, the last square turns up with the fewest rolls.">Squares Listed Roll by Roll</span> | Time: O(n²), Space: O(n²) | Medium |
| 934 | [📓 Shortest Bridge](../leetcode/0934.ipynb) | <span title="If all squares of one island grow into the water together, the closest one arrives first, and the number of full rings is the length of the bridge.">Let One Island Grow</span> | Time: O(n²), Space: O(n²) | Medium |
| 958 | [📓 Check Completeness of a Binary Tree](../leetcode/0958.ipynb) | <span title="Read line by line with the empty places included, a complete tree has all its nodes before the first gap.">No Node After the First Gap</span> | Time: O(n), Space: O(n) | Medium |
| 994 | [📓 Rotting Oranges](../leetcode/0994.ipynb) | <span title="Put every rotten orange into one queue, spread one round per minute, and return -1 if a fresh orange is left.">BFS from All Rotten Oranges</span> | Time: O(m·n), Space: O(m·n) | Medium |
| 1030 | [📓 Matrix Cells in Distance Order](../leetcode/1030.ipynb) | <span title="BFS from the center cell naturally yields cells in non-decreasing Manhattan-distance order with no sorting needed.">BFS</span> | Time: O(R·C), Space: O(R·C) | Easy |
| 1034 | [📓 Coloring A Border](../leetcode/1034.ipynb) | <span title="BFS the connected component from the source cell; mark cells whose neighbour is out-of-bounds or a different colour.">BFS Connected-Component</span> | Time: O(mn), Space: O(mn) | Medium |
| 1036 | [📓 Escape a Large Maze](../leetcode/1036.ipynb) | <span title="BFS from source and target each capped at b^2 visits; exceeding the cap proves the start cannot be enclosed by b blocked cells.">Bounded BFS</span> | Time: O(b²), Space: O(b²) | Hard |
| 1091 | [📓 Shortest Path in Binary Matrix](../leetcode/1091.ipynb) | <span title="Breadth-first search with a queue; visit all neighbors level by level.">BFS (Queue)</span> | Time: O(n²), Space: O(n²) | Medium |
| 1129 | [📓 Shortest Path with Alternating Colors](../leetcode/1129.ipynb) | <span title="BFS over (node, last-color) states to find the shortest alternating-color path from node 0.">BFS (Color State)</span> | Time: O(n + e), Space: O(n + e) | Medium |
| 1162 | [📓 As Far from Land as Possible](../leetcode/1162.ipynb) | <span title="If all the land spreads at the same time, every water square is first reached from its nearest land, and the last square reached is the farthest.">One Wave from All Land</span> | Time: O(n²), Space: O(n²) | Medium |
| 1197 | [📓 Minimum Knight Moves](../leetcode/1197.ipynb) | <span title="BFS from origin in the symmetry-reduced first quadrant; shortest path = minimum knight moves.">BFS, Queue</span> | Time: O(d²), Space: O(d²) | Medium |
| 1210 | [📓 Minimum Moves to Reach Target with Rotations](../leetcode/1210.ipynb) | <span title="BFS on (tail_row, tail_col, orientation) state space; first hit guarantees minimum moves.">BFS, Queue</span> | Time: O(n²), Space: O(n²) | Hard |
| 1215 | [📓 Stepping Numbers](../leetcode/1215.ipynb) | <span title="Seed BFS with digits 1-9 and expand each number by appending last_digit ± 1; collect those within [low, high].">BFS Digit Expansion</span> | Time: O(k), Space: O(k) | Medium |
| 1236 | [Web Crawler](https://leetcode.com/problems/web-crawler/) | Depth-First Search, Breadth-First Search, String | – | Medium |
| 1263 | [📓 Minimum Moves to Move a Box to Their Target Location](../leetcode/1263.ipynb) | <span title="BFS on (box_pos, player_pos) state; inner BFS checks player reachability for each potential push direction.">BFS, Deque</span> | Time: O(m² n²), Space: O(m² n²) | Hard |
| 1284 | [📓 Minimum Number of Flips to Convert Binary Matrix to Zero Matrix](../leetcode/1284.ipynb) | <span title="Encode the matrix as a bitmask and BFS; the first time zero state is reached is the minimum flips.">BFS (Bitmask State)</span> | Time: O(2^mn·mn), Space: O(2^mn) | Hard |
| 1293 | [📓 Shortest Path in a Grid with Obstacles Elimination](../leetcode/1293.ipynb) | <span title="A square is worth visiting again only with more removals left than anybody had there before, so one number per square replaces a mark for every combination.">BFS that keeps the best rest</span> | Time: O(m·n·k), Space: O(m·n·k) | Hard |
| 1298 | [📓 Maximum Candies You Can Get from Boxes](../leetcode/1298.ipynb) | <span title="BFS with key and box sets; opening a box may unlock others already in hand, each processed at most once.">BFS with Keys</span> | Time: O(n + k), Space: O(n + k) | Hard |
| 1306 | [📓 Jump Game III](../leetcode/1306.ipynb) | <span title="BFS from start index trying both jump directions; first reach of a zero-valued index is the answer.">BFS (Visited Set)</span> | Time: O(n), Space: O(n) | Medium |
| 1311 | [📓 Get Watched Videos by Your Friends](../leetcode/1311.ipynb) | <span title="BFS from person 0 stops at level k; tally video frequencies among level-k friends and sort by frequency then title.">BFS Level-by-Level</span> | Time: O(n + F + W + V log V), Space: O(n + V) | Medium |
| 1345 | [📓 Jump Game IV](../leetcode/1345.ipynb) | <span title="BFS with same-value group pruning; clear each group after visiting to guarantee O(n) total work.">BFS, Queue</span> | Time: O(n), Space: O(n) | Hard |
| 1391 | [📓 Check if There is a Valid Path in a Grid](../leetcode/1391.ipynb) | <span title="BFS from (0,0) using a per-street-type direction table; a move is valid only when both cells agree on the shared edge.">BFS with Street Connectivity</span> | Time: O(mn), Space: O(mn) | Medium |

## Backtracking & Recursion

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 17 | [📓 Letter Combinations of a Phone Number](../leetcode/0017.ipynb) | <span title="Explore all candidates recursively; undo (backtrack) a choice when it leads to a dead end.">Backtracking</span> | Time: O(4^n·n), Space: O(n) | Medium |
| 22 | [📓 Generate Parentheses](../leetcode/0022.ipynb) | <span title="Use open/close counters as constraints; only add ( when opens &lt; n and ) when closes &lt; opens.">Backtracking (DFS)</span> | Time: O(n), Space: O(n) | Medium |
| 37 | [📓 Sudoku Solver](../leetcode/0037.ipynb) | <span title="Try digits 1-9 in each empty cell; validate row, column, and 3×3 box; backtrack on failure.">Backtracking</span> | Time: O(9^m), Space: O(m) | Hard |
| 39 | [📓 Combination Sum](../leetcode/0039.ipynb) | <span title="DFS with explicit undo steps; prune branches early when constraints are already violated.">Backtracking (DFS)</span> | Time: O(N^T/M), Space: O(T/M) | Medium |
| 40 | [📓 Combination Sum II](../leetcode/0040.ipynb) | <span title="DFS with explicit undo steps; prune branches early when constraints are already violated.">Backtracking (DFS)</span> | Time: O(2^n), Space: O(n) | Medium |
| 46 | [📓 Permutations](../leetcode/0046.ipynb) | <span title="Swap each element to the current position, recurse on the suffix, then swap back to restore order.">Backtracking (Swap)</span> | Time: O(n·n!), Space: O(n) | Medium |
| 47 | [📓 Permutations II](../leetcode/0047.ipynb) | <span title="Sort first, then skip duplicate elements at the same recursion depth to avoid repeated permutations.">Backtracking + Dedup</span> | Time: O(n·n!), Space: O(n) | Medium |
| 51 | [📓 N-Queens](../leetcode/0051.ipynb) | <span title="Recurse row by row with three bitmasks tracking attacked columns and diagonals; prune invalid states in O(1).">Backtracking (Bitmask)</span> | Time: O(n!), Space: O(n) | Hard |
| 52 | [📓 N-Queens II](../leetcode/0052.ipynb) | <span title="Count valid N-Queens placements using bitmask backtracking without reconstructing boards.">Backtracking (Bitmask)</span> | Time: O(n!), Space: O(n) | Hard |
| 77 | [📓 Combinations](../leetcode/0077.ipynb) | <span title="Fix a start index and recurse forward; prune branches where remaining elements cannot fill the combination.">Backtracking</span> | Time: O(n), Space: O(k) | Medium |
| 78 | [📓 Subsets](../leetcode/0078.ipynb) | <span title="Record the running path at every step, then recurse from index+1 to generate all 2^n subsets.">Backtracking</span> | Time: O(n·2^n), Space: O(n) | Medium |
| 79 | [📓 Word Search](../leetcode/0079.ipynb) | <span title="Mark each visited cell with a sentinel character in-place; restore it after the recursive call returns.">DFS + Backtracking</span> | Time: O(m·n·3^L), Space: O(L) | Medium |
| 90 | [📓 Subsets II](../leetcode/0090.ipynb) | <span title="Sort first, then skip duplicate elements at the same recursion depth to avoid repeated subsets.">Backtracking + Dedup</span> | Time: O(2^n·n), Space: O(n) | Medium |
| 93 | [📓 Restore IP Addresses](../leetcode/0093.ipynb) | <span title="Try 1-3 digit segments at each of 4 boundaries; prune segments outside 0-255 or with leading zeros.">Backtracking</span> | Time: O(1), Space: O(1) | Medium |
| 131 | [📓 Palindrome Partitioning](../leetcode/0131.ipynb) | Backtracking | Time: O(n·2^n), Space: O(n) | Medium |
| 216 | [📓 Combination Sum III](../leetcode/0216.ipynb) | Backtracking | Time: O(2^9·k), Space: O(k) | Medium |
| 241 | [📓 Different Ways to Add Parentheses](../leetcode/0241.ipynb) | Recursion | Time: O(2^n), Space: O(n) | Medium |
| 254 | [📓 Factor Combinations](../leetcode/0254.ipynb) | Backtracking | Time: O(√n·C), Space: O(log n) | Medium |
| 267 | [📓 Palindrome Permutation II](../leetcode/0267.ipynb) | Backtracking | Time: O((n/2)!·n), Space: O(n) | Medium |
| 282 | [📓 Expression Add Operators](../leetcode/0282.ipynb) | Backtracking | Time: O(n·4^n), Space: O(n) | Hard |
| 291 | [📓 Word Pattern II](../leetcode/0291.ipynb) | <span title="A new letter tries every word that starts here, a repeated letter has to match its word, and a wrong guess is taken back from the map and the set.">Try, Check, Take Back</span> | Time: O(n·2^n), Space: O(n) | Medium |
| 301 | [📓 Remove Invalid Parentheses](../leetcode/0301.ipynb) | <span title="Where the count of open brackets falls below 0, one of the closing brackets so far has to go, so no removal is wasted.">Repair From the Left, Then the Right</span> | Time: O(n·2^n), Space: O(n²) | Hard |
| 320 | [📓 Generalized Abbreviation](../leetcode/0320.ipynb) | <span title="If every letter goes or stays, neighbours that go are always one piece, so two numbers can never touch.">Keep or Swallow Each Letter</span> | Time: O(n·2^n), Space: O(n²) | Medium |
| 351 | [📓 Android Unlock Patterns](../leetcode/0351.ipynb) | <span title="A jump is allowed or not depending on which dots are used already, so patterns have to be drawn dot by dot.">Draw, Count, Take Back</span> | Time: O(9!), Space: O(9) | Medium |
| 395 | [📓 Longest Substring with At Least K Repeating Characters](../leetcode/0395.ipynb) | <span title="A letter that comes fewer than k times can&#x27;t be in any good piece, so the string is cut there, and each part is counted and solved again.">Cut at Rare Letters</span> | Time: O(n), Space: O(1) | Medium |
| 411 | [📓 Minimum Unique Word Abbreviation](../leetcode/0411.ipynb) | <span title="As long as a word still fits the short form, one of the letters where that word differs has to stay, so only those are worth trying.">Let the Words Choose the Letters</span> | Time: O(2^m·(m + n)), Space: O(2^m) | Hard |
| 425 | [📓 Word Squares](../leetcode/0425.ipynb) | Backtracking | Time: O(P·L), Space: O(n·L) | Hard |
| 473 | [📓 Matchsticks to Square](../leetcode/0473.ipynb) | <span title="The used sticks decide what&#x27;s left and how long the open side is, so a set that failed once will fail in any order.">Never Fail Twice at the Same Sticks</span> | Time: O(n·2^n), Space: O(2^n) | Medium |
| 488 | [Zuma Game](https://leetcode.com/problems/zuma-game/) | Backtracking | Time: O(2^n), Space: O(n) | Hard |
| 489 | [Robot Room Cleaner](https://leetcode.com/problems/robot-room-cleaner/) | Backtracking | Time: O(2^n), Space: O(n) | Hard |
| 491 | [Non-decreasing Subsequences](https://leetcode.com/problems/non-decreasing-subsequences/) | Backtracking | Time: O(2^n), Space: O(n) | Medium |
| 679 | [📓 24 Game](../leetcode/0679.ipynb) | <span title="Brackets only decide which two numbers get merged first, so trying every pair in every step covers all of them.">Merge Two Numbers Into One</span> | Time: O(1), Space: O(1) | Hard |
| 779 | [K-th Symbol in Grammar](https://leetcode.com/problems/k-th-symbol-in-grammar/) | Recursion | Time: O(log n), Space: O(1) | Medium |
| 784 | [📓 Letter Case Permutation](../leetcode/0784.ipynb) | <span title="DFS with explicit undo steps; prune branches early when constraints are already violated.">Backtracking (DFS)</span> | Time: O(n·2^n), Space: O(n) | Medium |
| 842 | [Split Array into Fibonacci Sequence](https://leetcode.com/problems/split-array-into-fibonacci-sequence/) | Backtracking, Recursion | Time: O(n), Space: O(n) | Medium |
| 902 | [Numbers At Most N Given Digit Set](https://leetcode.com/problems/numbers-at-most-n-given-digit-set/) | Backtracking, DFS | Time: O(n), Space: O(1) | Hard |
| 932 | [Beautiful Array](https://leetcode.com/problems/beautiful-array/) | Divide and Conquer | Time: O(n log n), Space: O(n) | Medium |
| 980 | [Unique Paths III](https://leetcode.com/problems/unique-paths-iii/) | Backtracking, DFS | Time: O(n²), Space: O(n²) | Hard |
| 996 | [Number of Squareful Arrays](https://leetcode.com/problems/number-of-squareful-arrays/) | Backtracking | Time: O(2^n), Space: O(n) | Hard |
| 1079 | [📓 Letter Tile Possibilities](../leetcode/1079.ipynb) | <span title="Recurse over the 26-letter frequency array; each non-zero letter placed is a valid new sequence, pruning duplicates automatically.">Frequency Backtracking</span> | Time: O(n!), Space: O(n) | Medium |
| 1087 | [Brace Expansion](https://leetcode.com/problems/brace-expansion/) | Stack, Breadth-First Search, String | – | Medium |
| 1088 | [Confusing Number II](https://leetcode.com/problems/confusing-number-ii/) | Math, Backtracking | – | Hard |
| 1096 | [Brace Expansion II](https://leetcode.com/problems/brace-expansion-ii/) | String | Time: O(2^n), Space: O(n) | Hard |
| 1219 | [📓 Path with Maximum Gold](../leetcode/1219.ipynb) | <span title="Mark visited cells as 0 during DFS and restore them after backtracking, trying every non-zero starting cell to find the maximum gold path.">DFS Backtracking</span> | Time: O(m·n + k·3^k), Space: O(k) | Medium |
| 1239 | [Maximum Length of a Concatenated String with Unique Characters](https://leetcode.com/problems/maximum-length-of-a-concatenated-string-with-unique-characters/) | Bit Manipulation, Array, String | – | Medium |
| 1240 | [📓 Tiling a Rectangle with the Fewest Squares](../leetcode/1240.ipynb) | <span title="Fill the lowest skyline column first with the largest valid square; prune branches exceeding the current best.">Backtracking + Skyline Pruning</span> | Time: O(n), Space: O(n + m) | Hard |
| 1274 | [Number of Ships in a Rectangle](https://leetcode.com/problems/number-of-ships-in-a-rectangle/) | Array, Divide and Conquer, Interactive | – | Hard |
| 1286 | [📓 Iterator for Combination](../leetcode/1286.ipynb) | <span title="Advance a k-size index array like a mixed-radix counter to yield combinations on demand in O(k) per call.">Index Array (On-Demand)</span> | Time: O(k), Space: O(k) | Medium |
| 1307 | [📓 Verbal Arithmetic Puzzle](../leetcode/1307.ipynb) | <span title="Assign digits to letters with backtracking using net coefficient sums to prune invalid partial assignments.">Backtracking</span> | Time: O(10!), Space: O(1) | Hard |
| 1415 | [📓 The k-th Lexicographical String of All Happy Strings of Length n](../leetcode/1415.ipynb) | <span title="Skip subtrees of size 2^(n-1-pos) to locate the k-th happy string character by character in O(n).">DFS (Mathematical Skip)</span> | Time: O(n), Space: O(n) | Medium |

## Binary Search

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 4 | [📓 Median of Two Sorted Arrays](../leetcode/0004.ipynb) | <span title="Binary search the partition point in two sorted arrays so left halves together equal right halves.">Binary Search on Partitions</span> | Time: O(log(min(m, n))), Space: O(1) | Hard |
| 33 | [📓 Search in Rotated Sorted Array](../leetcode/0033.ipynb) | <span title="One half is always sorted; check if target falls in the sorted half and narrow accordingly.">Binary Search with Pivot Detection</span> | Time: O(log n), Space: O(1) | Medium |
| 34 | [📓 Find First and Last Position of Element in Sorted Array](../leetcode/0034.ipynb) | <span title="Two separate binary searches: one for the leftmost index, one for the rightmost index.">Two Binary Searches</span> | Time: O(log n), Space: O(1) | Medium |
| 35 | [📓 Search Insert Position](../leetcode/0035.ipynb) | <span title="Halve the search space each step by comparing the midpoint to a monotone predicate.">Binary Search</span> | Time: O(log n), Space: O(1) | Easy |
| 74 | [📓 Search a 2D Matrix](../leetcode/0074.ipynb) | <span title="Treat the 2D matrix as a 1D array; map flat index → (row, col) with mid/cols and mid%cols.">Binary Search on Flattened Index</span> | Time: O(log(m·n)), Space: O(1) | Medium |
| 81 | [📓 Search in Rotated Sorted Array II](../leetcode/0081.ipynb) | <span title="When arr[lo] == arr[mid], can&#x27;t determine sorted half — increment lo to skip the duplicate.">Binary Search with Duplicate Handling</span> | Time: O(log n), Space: O(1) | Medium |
| 153 | [📓 Find Minimum in Rotated Sorted Array](../leetcode/0153.ipynb) | <span title="Compare arr[mid] to arr[hi] to determine which half contains the minimum.">Binary Search on Rotation Pivot</span> | Time: O(log n), Space: O(1) | Medium |
| 154 | [📓 Find Minimum in Rotated Sorted Array II](../leetcode/0154.ipynb) | <span title="When arr[mid] == arr[hi], can&#x27;t determine which half has the min — decrement hi safely.">Binary Search with Duplicate Shrinking</span> | Time: O(log n), Space: O(1) | Hard |
| 162 | [📓 Find Peak Element](../leetcode/0162.ipynb) | <span title="Move toward the rising slope: if arr[mid] &lt; arr[mid+1] the peak is to the right.">Binary Search on Gradient</span> | Time: O(log n), Space: O(1) | Medium |
| 240 | [📓 Search a 2D Matrix II](../leetcode/0240.ipynb) | <span title="Start at top-right corner of a sorted 2D matrix; eliminate a row or column each step.">Staircase Search</span> | Time: O(m + n), Space: O(1) | Medium |
| 275 | [📓 H-Index II](../leetcode/0275.ipynb) | <span title="Binary search directly on the answer value; use a feasibility check to halve the range.">Binary Search on Answer</span> | Time: O(log n), Space: O(1) | Medium |
| 278 | [📓 First Bad Version](../leetcode/0278.ipynb) | <span title="Halve the search space each step by comparing the midpoint to a monotone predicate.">Binary Search</span> | Time: O(log n), Space: O(1) | Easy |
| 302 | [📓 Smallest Rectangle Enclosing Black Pixels](../leetcode/0302.ipynb) | <span title="The shape is connected, so rows and columns with black in them have no gaps, and from the given pixel outward they change only once on each side.">Binary Search for Four Edges</span> | Time: O(m·log n + n·log m), Space: O(1) | Hard |
| 367 | [📓 Valid Perfect Square](../leetcode/0367.ipynb) | <span title="Halve the search space each step by comparing the midpoint to a monotone predicate.">Binary Search</span> | Time: O(log n), Space: O(1) | Easy |
| 374 | [📓 Guess Number Higher or Lower](../leetcode/0374.ipynb) | <span title="Halve the search space each step by comparing the midpoint to a monotone predicate.">Binary Search</span> | Time: O(log n), Space: O(1) | Easy |
| 378 | [📓 Kth Smallest Element in a Sorted Matrix](../leetcode/0378.ipynb) | <span title="Guess a value and count how many numbers are not above it, walking the matrix like a staircase. Halve the range of values.">Binary Search on the Value</span> | Time: O(n log(max - min)), Space: O(1) | Medium |
| 410 | [📓 Split Array Largest Sum](../leetcode/0410.ipynb) | <span title="Binary search for the insert position within a DP transition (e.g., patience sorting for LIS).">Binary Search, Dynamic Programming</span> | Time: O(n·log S), Space: O(1) | Hard |
| 436 | [📓 Find Right Interval](../leetcode/0436.ipynb) | <span title="Sort interval start points; for each query end, binary search for the smallest start ≥ end.">Binary Search on Sorted Starts</span> | Time: O(n log n), Space: O(n) | Medium |
| 441 | [📓 Arranging Coins](../leetcode/0441.ipynb) | <span title="Halve the search space each step by comparing the midpoint to a monotone predicate.">Binary Search</span> | Time: O(log n), Space: O(1) | Easy |
| 475 | [📓 Heaters](../leetcode/0475.ipynb) | <span title="Halve the search space each step by comparing the midpoint to a monotone predicate.">Binary Search</span> | Time: O((m + n) log n), Space: O(1) | Medium |
| 483 | [📓 Smallest Good Base](../leetcode/0483.ipynb) | <span title="There are at most 60 possible numbers of ones, and for each one the value grows with the base, so halving the range finds the base quickly.">Binary Search per Number of Ones</span> | Time: O(log³ n), Space: O(1) | Hard |
| 528 | [📓 Random Pick with Weight](../leetcode/0528.ipynb) | <span title="Add the weights up as you go, pick a random point in the total, and binary search for the weight it falls in.">Running Totals + Binary Search</span> | Time: O(n), Space: O(log n) | Medium |
| 540 | [📓 Single Element in a Sorted Array](../leetcode/0540.ipynb) | <span title="Before the lone element, each pair starts at an even index; use that parity invariant to binary search.">Binary Search on Parity</span> | Time: O(log n), Space: O(1) | Medium |
| 644 | [Maximum Average Subarray II](https://leetcode.com/problems/maximum-average-subarray-ii/) | Dynamic Programming | Time: O(n log n), Space: O(1) | Hard |
| 658 | [📓 Find K Closest Elements](../leetcode/0658.ipynb) | <span title="The answer is k neighbours, and comparing the first of them with the number right behind them shows which way to go.">Search for the Window's Start</span> | Time: O(logn + k), Space: O(1) | Medium |
| 668 | [📓 Kth Smallest Number in Multiplication Table](../leetcode/0668.ipynb) | <span title="Halve the search space each step by comparing the midpoint to a monotone predicate.">Binary Search</span> | Time: O(m log(mn)), Space: O(1) | Hard |
| 702 | [📓 Search in a Sorted Array of Unknown Size](../leetcode/0702.ipynb) | <span title="Double the window (1,2,4,8…) until the target is within range, then binary search inside.">Exponential Search + Binary Search</span> | Time: O(log p), Space: O(1) | Medium |
| 704 | [📓 Binary Search](../leetcode/0704.ipynb) | <span title="Halve the search space each step by comparing the midpoint to a monotone predicate.">Binary Search</span> | Time: O(log n), Space: O(1) | Easy |
| 719 | [📓 Find K-th Smallest Pair Distance](../leetcode/0719.ipynb) | <span title="Sort first; binary search for the right boundary; sliding window counts pairs in O(n).">Binary Search, Two Pointer</span> | Time: O(n log n + n log W), Space: O(1) | Hard |
| 744 | [📓 Find Smallest Letter Greater Than Target](../leetcode/0744.ipynb) | <span title="Halve the search space each step by comparing the midpoint to a monotone predicate.">Binary Search</span> | Time: O(log n), Space: O(1) | Easy |
| 774 | [📓 Minimize Max Distance to Gas Station](../leetcode/0774.ipynb) | <span title="Halve the search space each step by comparing the midpoint to a monotone predicate.">Binary Search</span> | Time: O(100·n), Space: O(1) | Hard |
| 786 | [📓 K-th Smallest Prime Fraction](../leetcode/0786.ipynb) | <span title="Counting the fractions up to a guess takes one walk, and exactly k of them means the largest one is the answer.">Guess a Value and Count</span> | Time: O(n log m), Space: O(1) | Medium |
| 793 | [📓 Preimage Size of Factorial Zeroes Function](../leetcode/0793.ipynb) | <span title="Halve the search space each step by comparing the midpoint to a monotone predicate.">Binary Search</span> | Time: O(log² k), Space: O(1) | Hard |
| 852 | [📓 Peak Index in a Mountain Array](../leetcode/0852.ipynb) | <span title="Halve the search space each step by comparing the midpoint to a monotone predicate.">Binary Search</span> | Time: O(log n), Space: O(1) | Medium |
| 875 | [📓 Koko Eating Bananas](../leetcode/0875.ipynb) | <span title="Binary search on Koko&#x27;s eating rate; count hours needed at each rate to find the minimum.">Binary Search on Eating Speed</span> | Time: O(n log m), Space: O(1) | Medium |
| 878 | [Nth Magical Number](https://leetcode.com/problems/nth-magical-number/) | Math, Binary Search | Time: O(log n), Space: O(1) | Hard |
| 911 | [Online Election](https://leetcode.com/problems/online-election/) | Array, Hash Map | Time: O(1), Space: O(n) | Medium |
| 981 | [📓 Time Based Key-Value Store](../leetcode/0981.ipynb) | <span title="New entries go at the end, so each key&#x27;s list is sorted by time, and binary search finds the last one that isn&#x27;t too late.">One Sorted List per Key</span> | Time: O(log n), Space: O(n) | Medium |
| 1011 | [📓 Capacity To Ship Packages Within D Days](../leetcode/1011.ipynb) | <span title="Greedily simulate a feasibility check (e.g., days or capacity) inside a binary-search loop.">Binary Search, Greedy</span> | Time: O(n·log S), Space: O(1) | Medium |
| 1044 | [Longest Duplicate Substring](https://leetcode.com/problems/longest-duplicate-substring/) | String, Binary Search, Hashing | Time: O(n log n), Space: O(n) | Hard |
| 1060 | [📓 Missing Element in Sorted Array](../leetcode/1060.ipynb) | <span title="Count how many numbers are missing up to index i; binary search for the boundary.">Binary Search on Missing Count</span> | Time: O(log n), Space: O(1) | Medium |
| 1062 | [📓 Longest Repeating Substring](../leetcode/1062.ipynb) | <span title="Binary search on length; use rolling hash or suffix array to detect duplicate substrings.">Binary Search, String</span> | Time: O(n log n), Space: O(n) | Medium |
| 1064 | [📓 Fixed Point](../leetcode/1064.ipynb) | <span title="arr[i]-i is strictly increasing; binary search on this monotone function to find the smallest fixed-point index">Binary Search</span> | Time: O(log n), Space: O(1) | Easy |
| 1095 | [📓 Find in Mountain Array](../leetcode/1095.ipynb) | <span title="Find mountain peak, then binary search the ascending half, then the descending half.">Three Binary Searches</span> | Time: O(log n), Space: O(1) | Hard |
| 1146 | [📓 Snapshot Array](../leetcode/1146.ipynb) | <span title="Store (snap_id, value) pairs per index; binary-search for the floor entry to answer get() in O(log s).">Binary Search on Snapshots</span> | Time: O(log s), Space: O(n + w) | Medium |
| 1150 | [Check If a Number Is Majority Element in a Sorted Array](https://leetcode.com/problems/check-if-a-number-is-majority-element-in-a-sorted-array/) | Array, Binary Search | – | Easy |
| 1201 | [Ugly Number III](https://leetcode.com/problems/ugly-number-iii/) | Math, Priority Queue | Time: O(n), Space: O(n) | Medium |
| 1231 | [📓 Divide Chocolate](../leetcode/1231.ipynb) | <span title="Binary search for the insert position within a DP transition (e.g., patience sorting for LIS).">Binary Search, Dynamic Programming</span> | Time: O(n log s), Space: O(1) | Hard |
| 1283 | [📓 Find the Smallest Divisor Given a Threshold](../leetcode/1283.ipynb) | <span title="Combine binary search with a mathematical formula to evaluate the feasibility predicate.">Binary Search, Math</span> | Time: O(n·log m), Space: O(1) | Medium |
| 1300 | [📓 Sum of Mutated Array Closest to Target](../leetcode/1300.ipynb) | <span title="Sort the array then binary search; or sort + two-pointer sweep after the search.">Binary Search, Array</span> | Time: O(n log m), Space: O(1) | Medium |
| 1351 | [Count Negative Numbers in a Sorted Matrix](https://leetcode.com/problems/count-negative-numbers-in-a-sorted-matrix/) | Matrix, Binary Search | Time: O(n), Space: O(n) | Easy |
| 1428 | [Leftmost Column with at Least a One](https://leetcode.com/problems/leftmost-column-with-at-least-a-one/) | Matrix, Binary Search | Time: O(n), Space: O(n) | Medium |
| 1482 | [📓 Minimum Number of Days to Make m Bouquets](../leetcode/1482.ipynb) | <span title="Halve the search space each step by comparing the midpoint to a monotone predicate.">Binary Search</span> | Time: O(n log D), Space: O(1) | Medium |
| 1498 | [📓 Number of Subsequences That Satisfy the Given Sum Condition](../leetcode/1498.ipynb) | <span title="Sort first, then binary search for target positions or boundaries.">Binary Search, Sorting</span> | Time: O(n log n), Space: O(n) | Medium |

## Bit Manipulation

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 89 | [📓 Gray Code](../leetcode/0089.ipynb) | <span title="Generate each Gray code as i XOR (i &gt;&gt; 1) for all i in [0, 2^n) — O(1) per element.">Binary-Reflected XOR Formula</span> | Time: O(2^n), Space: O(2^n) | Medium |
| 136 | [📓 Single Number](../leetcode/0136.ipynb) | <span title="XOR all elements; duplicate values cancel out (a ^ a = 0), leaving the unique value.">XOR</span> | Time: O(n), Space: O(1) | Easy |
| 137 | [📓 Single Number II](../leetcode/0137.ipynb) | <span title="For each bit position, sum counts across all numbers; mod 3 isolates the unique number&#x27;s bits.">Bit-Count Mod 3</span> | Time: O(n), Space: O(1) | Medium |
| 190 | [📓 Reverse Bits](../leetcode/0190.ipynb) | <span title="Shift source bits one at a time into a result register, reversing their order.">Bit-by-bit Reversal</span> | Time: O(1), Space: O(1) | Easy |
| 191 | [📓 Number of 1 Bits](../leetcode/0191.ipynb) | <span title="Clear the lowest set bit with n &amp;= (n-1) and count iterations to find the bit count in O(k).">Brian Kernighan's Algorithm</span> | Time: O(k), Space: O(1) | Easy |
| 201 | [📓 Bitwise AND of Numbers Range](../leetcode/0201.ipynb) | <span title="Right-shift both endpoints until equal; the common prefix, shifted back, is the answer.">Common Prefix (Right Shift)</span> | Time: O(log n), Space: O(1) | Medium |
| 260 | [📓 Single Number III](../leetcode/0260.ipynb) | <span title="XOR all values to get x^y; split by the lowest differing bit into two groups; XOR each group.">XOR Partition by Lowest Differing Bit</span> | Time: O(n), Space: O(1) | Medium |
| 268 | [📓 Missing Number](../leetcode/0268.ipynb) | <span title="XOR all indices with all values; identical pairs cancel, leaving only the missing number.">XOR with Indices</span> | Time: O(n), Space: O(1) | Easy |
| 318 | [📓 Maximum Product of Word Lengths](../leetcode/0318.ipynb) | <span title="Encode each word&#x27;s letters as a 26-bit mask; zero AND means disjoint character sets.">Bitmask per Word</span> | Time: O(n² + n·L), Space: O(n) | Medium |
| 371 | [📓 Sum of Two Integers](../leetcode/0371.ipynb) | <span title="Simulate addition with XOR for the sum bits and AND+shift for the carry; repeat until carry is zero.">Bit Manipulation (carry simulation)</span> | Time: O(1), Space: O(1) | Medium |
| 393 | [📓 UTF-8 Validation](../leetcode/0393.ipynb) | <span title="Use bitmasks (0x80, 0xC0, 0xE0, 0xF0, 0xF8) to classify each byte; track expected continuations.">Bit-Masking In-Place</span> | Time: O(n), Space: O(1) | Medium |
| 397 | [📓 Integer Replacement](../leetcode/0397.ipynb) | <span title="Of the two neighbours of an odd number, one can be divided by 4 and halved twice, so going there is never worse, except from 3.">Look at the Last Two Bits</span> | Time: O(log n), Space: O(1) | Medium |
| 401 | [📓 Binary Watch](../leetcode/0401.ipynb) | <span title="Enumerate all 720 valid watch times; filter by total set bits equaling the given number.">Bit Manipulation (enumerate all times)</span> | Time: O(1), Space: O(1) | Easy |
| 421 | [📓 Maximum XOR of Two Numbers in an Array](../leetcode/0421.ipynb) | <span title="Build the answer from the highest bit: assume the next bit is 1 and check in a set of prefixes whether two numbers can give it.">Prefix Sets, Bit by Bit</span> | Time: O(n·B), Space: O(n) | Medium |
| 461 | [📓 Hamming Distance](../leetcode/0461.ipynb) | <span title="XOR two numbers to isolate differing bits, then count set bits (popcount) for Hamming distance.">XOR + Popcount</span> | Time: O(1), Space: O(1) | Easy |
| 476 | [📓 Number Complement](../leetcode/0476.ipynb) | <span title="Build a mask of all 1s up to the highest set bit, then XOR with it to flip those bits.">Bit Mask Flip</span> | Time: O(log n), Space: O(1) | Easy |
| 477 | [📓 Total Hamming Distance](../leetcode/0477.ipynb) | <span title="For each bit, count 1-bits (k); contribution is k*(n-k) since 1s pair with 0s across all numbers.">Per-Bit Population Count</span> | Time: O(n), Space: O(1) | Medium |
| 693 | [Binary Number with Alternating Bits](https://leetcode.com/problems/binary-number-with-alternating-bits/) | Math | Time: O(1), Space: O(1) | Easy |
| 751 | [📓 IP to CIDR](../leetcode/0751.ipynb) | <span title="Greedily take the largest power-of-two-aligned CIDR block fitting the current IP and count.">Greedy Largest Aligned Block</span> | Time: O(log² n), Space: O(log n) | Medium |
| 762 | [📓 Prime Number of Set Bits in Binary Representation](../leetcode/0762.ipynb) | <span title="Count set bits (popcount); check if the count is prime using a precomputed bitmask of primes ≤ 20.">Bit Manipulation + Prime Mask</span> | Time: O(n), Space: O(1) | Easy |
| 868 | [Binary Gap](https://leetcode.com/problems/binary-gap/) | Math, Bit Manipulation | Time: O(1), Space: O(1) | Easy |
| 982 | [Triples with Bitwise AND Equal To Zero](https://leetcode.com/problems/triples-with-bitwise-and-equal-to-zero/) | Bit Manipulation, Array, Hash Table | – | Hard |
| 1009 | [Complement of Base 10 Integer](https://leetcode.com/problems/complement-of-base-10-integer/) | Math | Time: O(log n), Space: O(1) | Easy |
| 1238 | [📓 Circular Permutation in Binary Representation](../leetcode/1238.ipynb) | <span title="XOR each Gray code i^(i&gt;&gt;1) with the start offset to rebase the circular permutation.">Gray Code with Start XOR</span> | Time: O(2^n), Space: O(2^n) | Medium |
| 1256 | [📓 Encode Number](../leetcode/1256.ipynb) | <span title="n+1 in binary with the leading 1 stripped equals the encoded string">Bit Manipulation</span> | Time: O(log n), Space: O(log n) | Medium |
| 1310 | [XOR Queries of a Subarray](https://leetcode.com/problems/xor-queries-of-a-subarray/) | Bit Manipulation, Array, Prefix Sum | – | Medium |
| 1318 | [Minimum Flips to Make a OR b Equal to c](https://leetcode.com/problems/minimum-flips-to-make-a-or-b-equal-to-c/) | Bit Manipulation | – | Medium |
| 1342 | [Number of Steps to Reduce a Number to Zero](https://leetcode.com/problems/number-of-steps-to-reduce-a-number-to-zero/) | Math | Time: O(n), Space: O(n) | Easy |
| 1371 | [📓 Find the Longest Substring Containing Vowels in Even Counts](../leetcode/1371.ipynb) | <span title="Track vowel parity as a 5-bit XOR state; when state recurs, the gap has all even vowel counts.">Bitmask Prefix XOR + HashMap</span> | Time: O(n), Space: O(1) | Medium |
| 1386 | [📓 Cinema Seat Allocation](../leetcode/1386.ipynb) | <span title="Represent reserved seats per row as a 10-bit integer, then test three column-block masks to count valid groups.">Bitmask</span> | Time: O(r), Space: O(r) | Medium |
| 1404 | [📓 Number of Steps to Reduce a Number in Binary Representation to One](../leetcode/1404.ipynb) | <span title="Scan bits right-to-left with a carry variable; odd bits cost 2 steps, even bits cost 1.">Linear Scan with Carry</span> | Time: O(n), Space: O(1) | Medium |
| 1442 | [📓 Count Triplets That Can Form Two Arrays of Equal XOR](../leetcode/1442.ipynb) | <span title="Use prefix XOR; when prefix[i]==prefix[k+1] the subarray XOR is zero, giving k-i valid triplets.">Prefix XOR</span> | Time: O(n²), Space: O(n) | Medium |
| 1486 | [📓 XOR Operation in an Array](../leetcode/1486.ipynb) | <span title="Compute start+2*i on the fly and XOR into a running accumulator without building the array.">XOR Scan</span> | Time: O(n), Space: O(1) | Easy |

## Concurrency

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 1114 | [📓 Print in Order](../leetcode/1114.ipynb) | <span title="Two semaphores gate second() and third() in strict sequence.">Concurrency</span> | Time: O(1), Space: O(1) | Easy |
| 1115 | [📓 Print FooBar Alternately](../leetcode/1115.ipynb) | <span title="fooSem(1) and barSem(0) alternate; each thread releases the other&#x27;s gate after printing.">Concurrency</span> | Time: O(1), Space: O(n) | Medium |
| 1116 | [📓 Print Zero Even Odd](../leetcode/1116.ipynb) | <span title="zeroSem(1) routes to oddSem or evenSem; each number thread releases zeroSem to continue.">Concurrency</span> | Time: O(1), Space: O(n) | Medium |
| 1117 | [📓 Building H2O](../leetcode/1117.ipynb) | <span title="hSem(2) and oSem(1) control entry; Barrier(3) ensures all three rendezvous before bonding.">Concurrency</span> | Time: O(1), Space: O(n) | Medium |
| 1188 | [Design Bounded Blocking Queue](https://leetcode.com/problems/design-bounded-blocking-queue/) | Concurrency | – | Medium |
| 1195 | [📓 Fizz Buzz Multithreaded](../leetcode/1195.ipynb) | <span title="Four semaphores, one per output type; shared counter routes each turn to the correct thread.">Concurrency</span> | Time: O(1), Space: O(n) | Medium |
| 1226 | [📓 The Dining Philosophers](../leetcode/1226.ipynb) | <span title="Acquire chopsticks in ascending index order to break circular-wait and prevent deadlock.">Concurrency</span> | Time: O(1), Space: O(1) | Medium |
| 1242 | [📓 Web Crawler Multithreaded](../leetcode/1242.ipynb) | <span title="Concurrent BFS with thread-safe visited set; CountdownEvent tracks all outstanding page fetches.">Concurrency</span> | Time: O(1), Space: O(1) | Medium |
| 1279 | [📓 Traffic Light Controlled Intersection](../leetcode/1279.ipynb) | <span title="Single mutex serializes all carArrived calls; switch light only when roadId changes.">Concurrency</span> | Time: O(1), Space: O(1) | Easy |

## DFS

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 130 | [📓 Surrounded Regions](../leetcode/0130.ipynb) | DFS, BFS | Time: O(m·n), Space: O(m·n) | Medium |
| 200 | [📓 Number of Islands](../leetcode/0200.ipynb) | DFS, BFS | Time: O(m·n), Space: O(m·n) | Medium |
| 329 | [📓 Longest Increasing Path in a Matrix](../leetcode/0329.ipynb) | DFS, Topological Sort | Time: O(m·n), Space: O(m·n) | Hard |
| 339 | [📓 Nested List Weight Sum](../leetcode/0339.ipynb) | <span title="Each call gets its own depth, so nothing has to be corrected on the way back up.">Pass the Depth Down</span> | Time: O(n), Space: O(d) | Medium |
| 366 | [📓 Find Leaves of Binary Tree](../leetcode/0366.ipynb) | <span title="A node falls one round after the slower of its two sides, and that&#x27;s exactly its height.">The Height Is the Round</span> | Time: O(n), Space: O(n) | Medium |
| 386 | [📓 Lexicographical Numbers](../leetcode/0386.ipynb) | <span title="The number itself says where you are in the tree of digits, so the way back up is a division by 10 and needs no stack.">Step to the Next Number</span> | Time: O(n), Space: O(1) | Medium |
| 417 | [📓 Pacific Atlantic Water Flow](../leetcode/0417.ipynb) | DFS | Time: O(m·n), Space: O(m·n) | Medium |
| 547 | [📓 Number of Provinces](../leetcode/0547.ipynb) | <span title="A walk from an unvisited city ticks off exactly one province, so the number of walks is the answer.">One walk per province</span> | Time: O(n²), Space: O(n) | Medium |
| 694 | [Number of Distinct Islands](https://leetcode.com/problems/number-of-distinct-islands/) | DFS, Hash Set | Time: O(n), Space: O(n) | Medium |
| 695 | [📓 Max Area of Island](../leetcode/0695.ipynb) | <span title="Measure each island once with a stack, turning each square to water when it goes on, and keep the largest area.">Flood Fill with a Stack</span> | Time: O(m·n), Space: O(m·n) | Medium |
| 711 | [Number of Distinct Islands II](https://leetcode.com/problems/number-of-distinct-islands-ii/) | DFS, Union-Find | Time: O(n), Space: O(n) | Hard |
| 733 | [Flood Fill](https://leetcode.com/problems/flood-fill/) | DFS, BFS | Time: O(n), Space: O(n) | Easy |
| 797 | [All Paths From Source to Target](https://leetcode.com/problems/all-paths-from-source-to-target/) | DFS, Backtracking | Time: O(2^n), Space: O(n) | Medium |
| 936 | [Stamping The Sequence](https://leetcode.com/problems/stamping-the-sequence/) | DFS | Time: O(n²), Space: O(n) | Hard |
| 959 | [Regions Cut By Slashes](https://leetcode.com/problems/regions-cut-by-slashes/) | DFS | Time: O(n²), Space: O(n²) | Medium |
| 1020 | [📓 Number of Enclaves](../leetcode/1020.ipynb) | <span title="Flood-fill from border land cells to mark escapable regions; count remaining unvisited land cells as enclaves.">DFS, Flood-Fill</span> | Time: O(m·n), Space: O(m·n) | Medium |
| 1026 | [📓 Maximum Difference Between Node and Ancestor](../leetcode/1026.ipynb) | <span title="On one way down, the largest difference is the largest number minus the smallest, so two numbers stand for the whole way.">Carry the Smallest and Largest Down</span> | Time: O(n), Space: O(h) | Medium |
| 1254 | [📓 Number of Closed Islands](../leetcode/1254.ipynb) | <span title="Drown all border-connected land first, then count remaining enclosed land components in a single sweep.">DFS Flood Fill</span> | Time: O(m·n), Space: O(m·n) | Medium |
| 1372 | [📓 Longest ZigZag Path in a Binary Tree](../leetcode/1372.ipynb) | <span title="Each node knows the last direction and the length so far, so every step either makes the zigzag longer or starts a new one.">Turn, or Start Over With 1</span> | Time: O(n), Space: O(h) | Medium |

## Dynamic Programming

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 5 | [📓 Longest Palindromic Substring](../leetcode/0005.ipynb) | <span title="Expand palindrome outward from each center (single char or between chars); track the longest.">Expand Around Center</span> | Time: O(n²), Space: O(1) | Medium |
| 10 | [📓 Regular Expression Matching](../leetcode/0010.ipynb) | <span title="Fill a DP table iteratively from base cases upward, avoiding recursion and call-stack overhead.">Bottom-Up DP</span> | Time: O(m·n), Space: O(m·n) | Hard |
| 44 | [📓 Wildcard Matching](../leetcode/0044.ipynb) | <span title="Roll the DP match table to a single row; propagate &#x27;*&#x27; horizontally and &#x27;?&#x27;/letter diagonally.">1D DP</span> | Time: O(m·n), Space: O(n) | Hard |
| 53 | [📓 Maximum Subarray](../leetcode/0053.ipynb) | <span title="Track running subarray sum; reset to current element when the accumulated sum drops below it.">Kadane's Algorithm</span> | Time: O(n), Space: O(1) | Medium |
| 62 | [📓 Unique Paths](../leetcode/0062.ipynb) | <span title="Count paths as a binomial coefficient C(m+n-2, m-1); compute in O(min(m,n)) with O(1) space.">Math (Combinatorics)</span> | Time: O(min(m, n)), Space: O(1) | Medium |
| 63 | [📓 Unique Paths II](../leetcode/0063.ipynb) | <span title="Process the obstacle grid row by row with a 1D array; zero out obstacle cells immediately.">1D DP</span> | Time: O(m·n), Space: O(n) | Medium |
| 64 | [📓 Minimum Path Sum](../leetcode/0064.ipynb) | <span title="Carry the minimum-cost row forward; each cell takes the cheaper of above or left predecessor.">1D DP</span> | Time: O(m·n), Space: O(n) | Medium |
| 70 | [📓 Climbing Stairs](../leetcode/0070.ipynb) | <span title="Fibonacci-style DP: ways(n) = ways(n-1) + ways(n-2); track only two variables at a time.">Space-Optimized DP</span> | Time: O(n), Space: O(1) | Easy |
| 72 | [📓 Edit Distance](../leetcode/0072.ipynb) | <span title="Roll the edit-distance table to one row; track the diagonal predecessor in a temp variable.">1D DP</span> | Time: O(m·n), Space: O(n) | Medium |
| 87 | [📓 Scramble String](../leetcode/0087.ipynb) | <span title="Recurse on (i1, i2, length) sub-problems; prune with a character-frequency check before branching.">Memoized Recursion</span> | Time: O(n^4), Space: O(n³) | Hard |
| 91 | [📓 Decode Ways](../leetcode/0091.ipynb) | <span title="Fibonacci-style DP over the digit string; two variables track single- and two-digit decode counts.">Space-Optimized DP</span> | Time: O(n), Space: O(1) | Medium |
| 96 | [📓 Unique Binary Search Trees](../leetcode/0096.ipynb) | <span title="dp[i] = sum of dp[k-1]*dp[i-k] for k in 1..i; the answer is the n-th Catalan number.">Catalan Number DP</span> | Time: O(n²), Space: O(n) | Medium |
| 97 | [📓 Interleaving String](../leetcode/0097.ipynb) | <span title="Roll the interleaving DP table to one row; update from above (s1 char) or left (s2 char).">1D DP</span> | Time: O(m·n), Space: O(n) | Medium |
| 115 | [📓 Distinct Subsequences](../leetcode/0115.ipynb) | Dynamic Programming | Time: O(m·n), Space: O(m·n) | Hard |
| 120 | [📓 Triangle](../leetcode/0120.ipynb) | Dynamic Programming | Time: O(n²), Space: O(n) | Medium |
| 123 | [📓 Best Time to Buy and Sell Stock III](../leetcode/0123.ipynb) | Dynamic Programming | Time: O(n), Space: O(1) | Hard |
| 132 | [📓 Palindrome Partitioning II](../leetcode/0132.ipynb) | Dynamic Programming | Time: O(n²), Space: O(n²) | Hard |
| 139 | [📓 Word Break](../leetcode/0139.ipynb) | Dynamic Programming, Hash Set | Time: O(n³), Space: O(n) | Medium |
| 140 | [📓 Word Break II](../leetcode/0140.ipynb) | Dynamic Programming, Backtracking | Time: O(n·2^n), Space: O(n·2^n) | Hard |
| 152 | [📓 Maximum Product Subarray](../leetcode/0152.ipynb) | Dynamic Programming | Time: O(n), Space: O(1) | Medium |
| 174 | [📓 Dungeon Game](../leetcode/0174.ipynb) | Dynamic Programming | Time: O(m·n), Space: O(m·n) | Hard |
| 188 | [📓 Best Time to Buy and Sell Stock IV](../leetcode/0188.ipynb) | Dynamic Programming | Time: O(nk), Space: O(k) | Hard |
| 198 | [📓 House Robber](../leetcode/0198.ipynb) | Dynamic Programming | Time: O(n), Space: O(1) | Medium |
| 213 | [📓 House Robber II](../leetcode/0213.ipynb) | Dynamic Programming | Time: O(n), Space: O(1) | Medium |
| 221 | [📓 Maximal Square](../leetcode/0221.ipynb) | Dynamic Programming | Time: O(m·n), Space: O(n) | Medium |
| 256 | [📓 Paint House](../leetcode/0256.ipynb) | Dynamic Programming | Time: O(n), Space: O(1) | Medium |
| 264 | [📓 Ugly Number II](../leetcode/0264.ipynb) | Dynamic Programming, Min-Heap | Time: O(n), Space: O(n) | Medium |
| 265 | [📓 Paint House II](../leetcode/0265.ipynb) | Dynamic Programming | Time: O(n·k), Space: O(1) | Hard |
| 276 | [📓 Paint Fence](../leetcode/0276.ipynb) | Dynamic Programming | Time: O(n), Space: O(1) | Medium |
| 279 | [📓 Perfect Squares](../leetcode/0279.ipynb) | Dynamic Programming | Time: O(n √n), Space: O(n) | Medium |
| 294 | [📓 Flip Game II](../leetcode/0294.ipynb) | <span title="Groups of plus signs are separate games, so each length gets the smallest number that no flip reaches, and equal numbers cancel out with XOR.">One Number per Group</span> | Time: O(n²), Space: O(n) | Medium |
| 300 | [📓 Longest Increasing Subsequence](../leetcode/0300.ipynb) | <span title="Keep the smallest ending for each chain length and binary search where every new number goes.">Lowest Ending per Length</span> | Time: O(n log n), Space: O(n) | Medium |
| 309 | [📓 Best Time to Buy and Sell Stock with Cooldown](../leetcode/0309.ipynb) | <span title="Carry the best money for holding, just sold and free from day to day; no move from sold to holding is the cooldown.">Three Running Totals</span> | Time: O(n), Space: O(1) | Medium |
| 312 | [📓 Burst Balloons](../leetcode/0312.ipynb) | <span title="For every stretch, from short to long, pick the balloon that bursts last, so its two sides are separate, already solved puzzles.">Choose the Last Balloon</span> | Time: O(n³), Space: O(n²) | Hard |
| 322 | [📓 Coin Change](../leetcode/0322.ipynb) | <span title="Fill in the fewest coins for every amount from 0 up, trying each coin as the last one on top of a smaller, finished answer.">Bottom-Up Coin Table</span> | Time: O(amount·coins), Space: O(amount) | Medium |
| 337 | [📓 House Robber III](../leetcode/0337.ipynb) | <span title="If each house reports its best result robbed and its best result left alone, its parent can work out both of its own numbers.">Two Numbers per House</span> | Time: O(n), Space: O(n) | Medium |
| 338 | [Counting Bits](https://leetcode.com/problems/counting-bits/) | Dynamic Programming | Time: O(n), Space: O(n) | Easy |
| 354 | [📓 Russian Doll Envelopes](../leetcode/0354.ipynb) | Sorting, Binary Search | Time: O(n log n), Space: O(n) | Hard |
| 368 | [📓 Largest Divisible Subset](../leetcode/0368.ipynb) | <span title="In sorted order a number that the last one of a chain divides is divided by the whole chain, so one check per chain is enough.">Sort, Then Longest Chain</span> | Time: O(n²), Space: O(n) | Medium |
| 375 | [📓 Guess Number Higher or Lower II](../leetcode/0375.ipynb) | <span title="A wrong guess always leaves a shorter range, so with the short ranges solved, every guess in a longer one can be priced.">Table of Ranges, Short Ones First</span> | Time: O(n³), Space: O(n²) | Medium |
| 376 | [📓 Wiggle Subsequence](../leetcode/0376.ipynb) | <span title="A step up can only follow a step down, so each counter grows from the other one and a long climb counts once.">Two Counters, Up and Down</span> | Time: O(n), Space: O(1) | Medium |
| 377 | [📓 Combination Sum IV](../leetcode/0377.ipynb) | <span title="Every sequence has exactly one last number, and what comes before it is a sequence for a smaller total that&#x27;s already counted.">Count by the Last Number</span> | Time: O(target·n), Space: O(target) | Medium |
| 403 | [📓 Frog Jump](../leetcode/0403.ipynb) | <span title="The stone and the last jump together decide where the frog can go next, so we keep every jump that can land on a stone.">Collect the Jumps That Reach Each Stone</span> | Time: O(n²), Space: O(n²) | Hard |
| 413 | [📓 Arithmetic Slices](../leetcode/0413.ipynb) | <span title="If the step stays the same, every slice that ended at the number before gets one longer and one short one is new.">Count the Slices Ending Here</span> | Time: O(n), Space: O(1) | Medium |
| 416 | [📓 Partition Equal Subset Sum](../leetcode/0416.ipynb) | <span title="Track which sums up to half the total can be reached, walking down so each number is used once.">Reachable Sums, Walked Down</span> | Time: O(n·total), Space: O(total) | Medium |
| 446 | [📓 Arithmetic Slices II - Subsequence](../leetcode/0446.ipynb) | <span title="Everything that ends at an earlier number with the same step gets one longer, and pairs are stored because they can still grow.">Count Endings per Step, Pairs Included</span> | Time: O(n²), Space: O(n²) | Hard |
| 464 | [📓 Can I Win](../leetcode/0464.ipynb) | <span title="The free numbers alone decide who wins, so each of the at most 2^20 sets has to be worked out only once.">Play It Out, Remember Each Set</span> | Time: O(2^n·n), Space: O(2^n) | Medium |
| 465 | [📓 Optimal Account Balancing](../leetcode/0465.ipynb) | <span title="A group whose balances cancel out saves one payment, so we look for the line of people whose running sum hits 0 most often.">Line People Up, Count the Zeros</span> | Time: O(n·2^n), Space: O(2^n) | Hard |
| 466 | [📓 Count The Repetitions](../leetcode/0466.ipynb) | <span title="The rest of the walk depends only on the position in s2, and there are at most 100, so it soon repeats and can be multiplied.">Find the Round, Then Jump</span> | Time: O(m·n), Space: O(n) | Hard |
| 471 | [📓 Encode String with Shortest Length](../leetcode/0471.ipynb) | <span title="Every best form is either one repeated unit or two parts side by side, and both are made of shorter pieces that are already solved.">Best Form of Every Piece</span> | Time: O(n³), Space: O(n³) | Hard |
| 472 | [📓 Concatenated Words](../leetcode/0472.ipynb) | <span title="How you got to a place in the word doesn&#x27;t matter, so one yes or no per place replaces all the ways of splitting it.">Mark the Places You Can Get To</span> | Time: O(n·L^2), Space: O(n) | Hard |
| 474 | [📓 Ones and Zeroes](../leetcode/0474.ipynb) | <span title="For every budget of zeros and ones, a string is either left out or paid for, and going from large to small uses it only once.">Two Budgets, Filled Backwards</span> | Time: O(k·m·n), Space: O(m·n) | Medium |
| 486 | [📓 Predict the Winner](../leetcode/0486.ipynb) | <span title="What&#x27;s left is always one connected part of the row, and its best lead follows from the two parts that are one number shorter.">Best Lead for Each Part</span> | Time: O(n²), Space: O(n²) | Medium |
| 494 | [📓 Target Sum](../leetcode/0494.ipynb) | Dynamic Programming | Time: O(n·S), Space: O(S) | Medium |
| 509 | [Fibonacci Number](https://leetcode.com/problems/fibonacci-number/) | Recursion,Dynamic Programming | Time: O(n), Space: O(n) | Easy |
| 514 | [📓 Freedom Trail](../leetcode/0514.ipynb) | <span title="For each letter of the key, keep the lowest price of every place where it stands, because the nearest place isn&#x27;t always the best one.">One List of Stops per Letter</span> | Time: O(k·n2), Space: O(n) | Hard |
| 516 | [📓 Longest Palindromic Subsequence](../leetcode/0516.ipynb) | <span title="Equal ends go around the best of the inside, and with different ends, the better result without one of them counts.">Compare the Two Ends</span> | Time: O(n²), Space: O(n) | Medium |
| 518 | [📓 Coin Change II](../leetcode/0518.ipynb) | <span title="Bring out one kind of coin at a time and add the ways to pay the amount minus that coin, so each handful is counted once.">One Coin at a Time</span> | Time: O(coins·amount), Space: O(amount) | Medium |
| 526 | [📓 Beautiful Arrangement](../leetcode/0526.ipynb) | <span title="What can follow depends only on which numbers are used, so equal sets are counted together and handled once.">Count the Ways per Set</span> | Time: O(2^n·n), Space: O(2^n) | Medium |
| 542 | [📓 01 Matrix](../leetcode/0542.ipynb) | <span title="Each square is one step further than its best neighbour, and two opposite sweeps cover all four directions.">Two sweeps over the grid</span> | Time: O(m·n), Space: O(1) | Medium |
| 546 | [📓 Remove Boxes](../leetcode/0546.ipynb) | <span title="The first box either goes now or waits for an equal one, and the number of waiting boxes is the one thing that start and end of a piece can&#x27;t tell.">Go Now or Wait</span> | Time: O(n^4), Space: O(n³) | Hard |
| 548 | [Split Array with Equal Sum](https://leetcode.com/problems/split-array-with-equal-sum/) | Dynamic Programming, Prefix Sum | Time: O(n²), Space: O(n) | Hard |
| 552 | [Student Attendance Record II](https://leetcode.com/problems/student-attendance-record-ii/) | Dynamic Programming | Time: O(n), Space: O(n) | Hard |
| 568 | [Maximum Vacation Days](https://leetcode.com/problems/maximum-vacation-days/) | Dynamic Programming | Time: O(n²), Space: O(n²) | Hard |
| 576 | [Out of Boundary Paths](https://leetcode.com/problems/out-of-boundary-paths/) | Dynamic Programming, DFS | Time: O(n), Space: O(n) | Medium |
| 583 | [📓 Delete Operation for Two Strings](../leetcode/0583.ipynb) | <span title="Equal last letters can both stay for free, and otherwise one of the two has to be deleted, so each box needs only three neighbours.">Table of Fewest Deletions</span> | Time: O(m·n), Space: O(m·n) | Medium |
| 600 | [Non-negative Integers without Consecutive Ones](https://leetcode.com/problems/non-negative-integers-without-consecutive-ones/) | Dynamic Programming | Time: O(log n), Space: O(log n) | Hard |
| 629 | [K Inverse Pairs Array](https://leetcode.com/problems/k-inverse-pairs-array/) | Dynamic Programming | Time: O(n), Space: O(n) | Hard |
| 634 | [Find the Derangement of An Array](https://leetcode.com/problems/find-the-derangement-of-an-array/) | Dynamic Programming | Time: O(n), Space: O(1) | Medium |
| 638 | [Shopping Offers](https://leetcode.com/problems/shopping-offers/) | Dynamic Programming | Time: O(n), Space: O(n) | Medium |
| 639 | [Decode Ways II](https://leetcode.com/problems/decode-ways-ii/) | Dynamic Programming | Time: O(n), Space: O(1) | Hard |
| 647 | [📓 Palindromic Substrings](../leetcode/0647.ipynb) | <span title="Open outwards from every letter and every gap, counting each step that matches as one palindrome.">Expand Around Every Middle</span> | Time: O(n²), Space: O(1) | Medium |
| 650 | [2 Keys Keyboard](https://leetcode.com/problems/2-keys-keyboard/) | Dynamic Programming | Time: O(n), Space: O(n) | Medium |
| 651 | [4 Keys Keyboard](https://leetcode.com/problems/4-keys-keyboard/) | Dynamic Programming | Time: O(n²), Space: O(n) | Medium |
| 656 | [Coin Path](https://leetcode.com/problems/coin-path/) | Dynamic Programming | Time: O(n²), Space: O(n) | Hard |
| 664 | [Strange Printer](https://leetcode.com/problems/strange-printer/) | Dynamic Programming | Time: O(n³), Space: O(n²) | Hard |
| 673 | [Number of Longest Increasing Subsequence](https://leetcode.com/problems/number-of-longest-increasing-subsequence/) | DP, Segment Tree | Time: O(n²), Space: O(n) | Medium |
| 688 | [Knight Probability in Chessboard](https://leetcode.com/problems/knight-probability-in-chessboard/) | DP, Chessboard | Time: O(n²), Space: O(n²) | Medium |
| 689 | [Maximum Sum of 3 Non-Overlapping Subarrays](https://leetcode.com/problems/maximum-sum-of-3-non-overlapping-subarrays/) | DP | Time: O(n), Space: O(n) | Hard |
| 691 | [Stickers to Spell Word](https://leetcode.com/problems/stickers-to-spell-word/) | DP, Hash Map | Time: O(n), Space: O(n) | Hard |
| 698 | [📓 Partition to K Equal Sum Subsets](../leetcode/0698.ipynb) | <span title="The set of used numbers already decides how full the open group is, so it doesn&#x27;t matter who went where.">Remember Which Numbers Are Used</span> | Time: O(n·2^n), Space: O(2^n) | Medium |
| 712 | [📓 Minimum ASCII Delete Sum for Two Strings](../leetcode/0712.ipynb) | <span title="Equal last letters stay for free, and otherwise you pay for the cheaper of two deletions, which only needs the row above.">Cheapest Deletions, Two Rows</span> | Time: O(m·n), Space: O(n) | Medium |
| 714 | [📓 Best Time to Buy and Sell Stock with Transaction Fee](../leetcode/0714.ipynb) | <span title="In the evening, only two things matter: whether you own a share, and how much money you have. So one best total for each case is enough.">One Total per Situation</span> | Time: O(n), Space: O(1) | Medium |
| 718 | [📓 Maximum Length of Repeated Subarray](../leetcode/0718.ipynb) | <span title="A common stretch that ends at two equal numbers is one longer than the one that ended just before them, and a mismatch ends it.">Count the Stretch Ending Here</span> | Time: O(m·n), Space: O(n) | Medium |
| 730 | [Count Different Palindromic Subsequences](https://leetcode.com/problems/count-different-palindromic-subsequences/) | DP | Time: O(n²), Space: O(n²) | Hard |
| 740 | [📓 Delete and Earn](../leetcode/0740.ipynb) | <span title="All copies of a number are taken together, so it&#x27;s a row of piles in which no two neighbours may be taken.">Piles per Number, No Two Neighbours</span> | Time: O(n + m), Space: O(m) | Medium |
| 741 | [Cherry Pickup](https://leetcode.com/problems/cherry-pickup/) | Dynamic Programming, DP Table | Time: O(n²), Space: O(n²) | Hard |
| 746 | [Min Cost Climbing Stairs](https://leetcode.com/problems/min-cost-climbing-stairs/) | DP | Time: O(n), Space: O(n) | Easy |
| 756 | [Pyramid Transition Matrix](https://leetcode.com/problems/pyramid-transition-matrix/) | DP | Time: O(n³), Space: O(n²) | Medium |
| 764 | [Largest Plus Sign](https://leetcode.com/problems/largest-plus-sign/) | DP, 2D Array | Time: O(n²), Space: O(n²) | Medium |
| 790 | [📓 Domino and Tromino Tiling](../leetcode/0790.ipynb) | <span title="After each column, the board either ends straight or has one corner missing, and each new count is a sum of older ones.">Straight and Notched Ends</span> | Time: O(n), Space: O(1) | Medium |
| 801 | [Minimum Swaps To Make Sequences Increasing](https://leetcode.com/problems/minimum-swaps-to-make-sequences-increasing/) | Dynamic Programming, DP Table | Time: O(n²), Space: O(n) | Hard |
| 805 | [Split Array With Same Average](https://leetcode.com/problems/split-array-with-same-average/) | Dynamic Programming | Time: O(2^n), Space: O(n) | Hard |
| 808 | [Soup Servings](https://leetcode.com/problems/soup-servings/) | Dynamic Programming, DP Table | Time: O(n), Space: O(n) | Medium |
| 813 | [Largest Sum of Averages](https://leetcode.com/problems/largest-sum-of-averages/) | Dynamic Programming, DP Table | Time: O(n²), Space: O(n²) | Medium |
| 818 | [Race Car](https://leetcode.com/problems/race-car/) | Dynamic Programming | Time: O(n), Space: O(n) | Hard |
| 823 | [Binary Trees With Factors](https://leetcode.com/problems/binary-trees-with-factors/) | Dynamic Programming, DP Table | Time: O(n²), Space: O(n) | Medium |
| 837 | [New 21 Game](https://leetcode.com/problems/new-21-game/) | Dynamic Programming | Time: O(n), Space: O(n) | Medium |
| 873 | [Length of Longest Fibonacci Subsequence](https://leetcode.com/problems/length-of-longest-fibonacci-subsequence/) | DP, Hash Map | Time: O(n²), Space: O(n) | Medium |
| 877 | [Stone Game](https://leetcode.com/problems/stone-game/) | Dynamic Programming, DP Table | Time: O(n²), Space: O(n²) | Medium |
| 879 | [Profitable Schemes](https://leetcode.com/problems/profitable-schemes/) | Dynamic Programming, DP Table | Time: O(n), Space: O(n) | Hard |
| 887 | [Super Egg Drop](https://leetcode.com/problems/super-egg-drop/) | Dynamic Programming, DP Table | Time: O(n log n), Space: O(n) | Hard |
| 903 | [Valid Permutations for DI Sequence](https://leetcode.com/problems/valid-permutations-for-di-sequence/) | DP, Backtracking | Time: O(n²), Space: O(n) | Hard |
| 918 | [📓 Maximum Sum Circular Subarray](../leetcode/0918.ipynb) | <span title="A piece that runs over the end leaves out one piece in the middle, so the best one leaves out the smallest.">Largest and Smallest Piece</span> | Time: O(n), Space: O(1) | Medium |
| 920 | [Number of Music Playlists](https://leetcode.com/problems/number-of-music-playlists/) | Dynamic Programming, DP Table | Time: O(n), Space: O(n) | Hard |
| 926 | [Flip String to Monotone Increasing](https://leetcode.com/problems/flip-string-to-monotone-increasing/) | Dynamic Programming | Time: O(n), Space: O(1) | Medium |
| 931 | [📓 Minimum Falling Path Sum](../leetcode/0931.ipynb) | <span title="A path can only reach a square from three squares above, so the cheapest of their totals plus its own number is enough.">Cheapest Total per Square</span> | Time: O(n²), Space: O(n) | Medium |
| 935 | [Knight Dialer](https://leetcode.com/problems/knight-dialer/) | Dynamic Programming | Time: O(n), Space: O(1) | Medium |
| 940 | [Distinct Subsequences II](https://leetcode.com/problems/distinct-subsequences-ii/) | DP, String | Time: O(n²), Space: O(n) | Hard |
| 943 | [Find the Shortest Superstring](https://leetcode.com/problems/find-the-shortest-superstring/) | Bit Manipulation, Array, String | – | Hard |
| 956 | [Tallest Billboard](https://leetcode.com/problems/tallest-billboard/) | DP, Bitmask | Time: O(n), Space: O(n) | Hard |
| 963 | [Minimum Area Rectangle II](https://leetcode.com/problems/minimum-area-rectangle-ii/) | DP, Geometry, Sort | Time: O(n log n), Space: O(n) | Medium |
| 967 | [Numbers With Same Consecutive Differences](https://leetcode.com/problems/numbers-with-same-consecutive-differences/) | DP, Backtracking | Time: O(2^n), Space: O(1) | Medium |
| 975 | [Odd Even Jump](https://leetcode.com/problems/odd-even-jump/) | DP, Stack | Time: O(n log n), Space: O(n) | Hard |
| 983 | [📓 Minimum Cost For Tickets](../leetcode/0983.ipynb) | <span title="Some pass is valid on each travel day, and it can be treated as ending there, so the cost follows from 1, 7 or 30 days earlier.">Which Pass Ends Today</span> | Time: O(D), Space: O(D) | Medium |
| 1000 | [📓 Minimum Cost to Merge Stones](../leetcode/1000.ipynb) | <span title="Split intervals at every k-1 step and use prefix sums to accumulate merge costs in a bottom-up DP table.">Interval DP</span> | Time: O(n³ / k), Space: O(n²) | Hard |
| 1014 | [📓 Best Sightseeing Pair](../leetcode/1014.ipynb) | <span title="With every step, all earlier spots lose exactly 1, so the best one stays the best, and one remembered number is enough.">Remember the Best Left Spot</span> | Time: O(n), Space: O(1) | Medium |
| 1027 | [📓 Longest Arithmetic Subsequence](../leetcode/1027.ipynb) | <span title="dp[i] maps each arithmetic difference to the longest subsequence length ending at index i; extend for each (j,i) pair">DP with HashMap</span> | Time: O(n²), Space: O(n²) | Medium |
| 1031 | [📓 Maximum Sum of Two Non-Overlapping Subarrays](../leetcode/1031.ipynb) | <span title="Slide the second window forward while tracking the max first-window sum seen before it; try both orderings.">Prefix Sum + Rolling Max</span> | Time: O(n), Space: O(n) | Medium |
| 1035 | [📓 Uncrossed Lines](../leetcode/1035.ipynb) | <span title="Non-crossing lines correspond to matching value pairs in order — equivalent to LCS of the two arrays">LCS DP</span> | Time: O(m·n), Space: O(m·n) | Medium |
| 1039 | [📓 Minimum Score Triangulation of Polygon](../leetcode/1039.ipynb) | <span title="dp[i][j] is the min cost to triangulate vertices i..j; try every interior vertex k as the apex of the spanning triangle.">Interval DP</span> | Time: O(n³), Space: O(n²) | Medium |
| 1043 | [📓 Partition Array for Maximum Sum](../leetcode/1043.ipynb) | <span title="Slide a window of up to k elements backward from each position, filling it with its maximum, and carry the best prefix total forward.">1-D DP</span> | Time: O(n·k), Space: O(n) | Medium |
| 1048 | [📓 Longest String Chain](../leetcode/1048.ipynb) | <span title="Sort words by length; for each word try all single-deletion predecessors in a hash map to extend the longest chain.">DP + Sort + Hash Map</span> | Time: O(n·L²), Space: O(n·L) | Medium |
| 1049 | [📓 Last Stone Weight II](../leetcode/1049.ipynb) | <span title="Reduce to partition problem: maximize subset sum up to total/2 with a boolean knapsack; answer is total minus twice that max.">0/1 Knapsack DP</span> | Time: O(n·S), Space: O(S) | Medium |
| 1066 | [📓 Campus Bikes II](../leetcode/1066.ipynb) | <span title="Represent assigned bikes as a bitmask; the set-bit count determines the next worker, so each state transitions to m new states in one pass.">Bitmask DP</span> | Time: O(2^m·m), Space: O(2^m) | Medium |
| 1067 | [📓 Digit Count in Range](../leetcode/1067.ipynb) | <span title="Count digit d in [0..n] using place-value decomposition; apply prefix subtraction f(high)-f(low-1).">Digit DP</span> | Time: O(log high), Space: O(1) | Hard |
| 1092 | [📓 Shortest Common Supersequence](../leetcode/1092.ipynb) | <span title="Build LCS DP table then traceback to merge both strings around LCS characters into the shortest supersequence.">DP (LCS)</span> | Time: O(m·n), Space: O(m·n) | Hard |
| 1105 | [📓 Filling Bookcase Shelves](../leetcode/1105.ipynb) | <span title="dp[i] = min shelf height for first i books; scan backwards adding books to the current shelf until width is exceeded.">1-D DP</span> | Time: O(n²), Space: O(n) | Medium |
| 1125 | [📓 Smallest Sufficient Team](../leetcode/1125.ipynb) | <span title="Bitmask each skill set; dp[mask] tracks the smallest team covering exactly the skills in mask.">Bitmask DP over Skill Sets</span> | Time: O(2^m·n), Space: O(2^m·m) | Hard |
| 1137 | [📓 N-th Tribonacci Number](../leetcode/1137.ipynb) | <span title="Keep only the three most recent Tribonacci values and slide them forward each step, discarding the oldest.">Iterative Rolling Variables</span> | Time: O(n), Space: O(1) | Easy |
| 1139 | [📓 Largest 1-Bordered Square](../leetcode/1139.ipynb) | <span title="Precompute horizontal and vertical consecutive-1 arrays; check all four borders of each candidate square in O(1)">Prefix Sum DP</span> | Time: O(n³), Space: O(n²) | Medium |
| 1140 | [📓 Stone Game II](../leetcode/1140.ipynb) | <span title="Precompute suffix sums so any range total is O(1); dp[i][m] encodes the minimax gain as the max-of-remainder after the opponent plays optimally.">DP with Suffix Sums</span> | Time: O(n³), Space: O(n²) | Medium |
| 1143 | [📓 Longest Common Subsequence](../leetcode/1143.ipynb) | <span title="Fill a table where matching characters extend the diagonal and mismatches propagate the best of skipping one character from either string.">2-D DP Table</span> | Time: O(m·n), Space: O(m·n) | Medium |
| 1155 | [📓 Number of Dice Rolls With Target Sum](../leetcode/1155.ipynb) | <span title="dp[s] = ways to reach sum s; roll one die at a time, distributing counts across k face additions">DP Rolling Array</span> | Time: O(n·target·k), Space: O(target) | Medium |
| 1186 | [📓 Maximum Subarray Sum with One Deletion](../leetcode/1186.ipynb) | <span title="Maintain two running sums — no deletion and one deletion used — advancing together in one pass.">Dual Kadane DP</span> | Time: O(n), Space: O(1) | Medium |
| 1187 | [Make Array Strictly Increasing](https://leetcode.com/problems/make-array-strictly-increasing/) | Array, Binary Search, Dynamic Programming | – | Hard |
| 1191 | [📓 K-Concatenation Maximum Sum](../leetcode/1191.ipynb) | <span title="Run Kadane on the double copy for cross-boundary subarrays, then add (k-2) times total sum when positive.">Kadane + Math</span> | Time: O(n), Space: O(1) | Medium |
| 1216 | [📓 Valid Palindrome III](../leetcode/1216.ipynb) | <span title="Deletions needed to make s a palindrome equals n minus the LCS length of s and its reverse">LCS-based DP</span> | Time: O(n²), Space: O(n²) | Hard |
| 1218 | [📓 Longest Arithmetic Subsequence of Given Difference](../leetcode/1218.ipynb) | <span title="dp[v] = longest arithmetic subsequence with given difference ending at value v; extend in O(1) per element">DP with HashMap</span> | Time: O(n), Space: O(n) | Medium |
| 1220 | [📓 Count Vowels Permutation](../leetcode/1220.ipynb) | <span title="Track five counts (one per vowel) and propagate via fixed adjacency rules each step; only O(1) state needed.">Transition-Matrix DP</span> | Time: O(n), Space: O(1) | Hard |
| 1223 | [📓 Dice Roll Simulation](../leetcode/1223.ipynb) | <span title="dp[f][c] = ways for last face f with streak c; extend by subtracting sequences that would exceed rollMax[f]">DP with Subtraction</span> | Time: O(n·6·r), Space: O(6·r) | Hard |
| 1230 | [📓 Toss Strange Coins](../leetcode/1230.ipynb) | <span title="1D DP: dp[j] = probability of exactly j heads; update right-to-left for each coin to avoid overwrite.">1D Probability DP</span> | Time: O(n·t), Space: O(t) | Medium |
| 1235 | [📓 Maximum Profit in Job Scheduling](../leetcode/1235.ipynb) | <span title="Sort jobs by end time; for each job binary-search the latest compatible predecessor and pick skip-or-take greedily.">DP + Binary Search</span> | Time: O(n log n), Space: O(n) | Hard |
| 1246 | [📓 Palindrome Removal](../leetcode/1246.ipynb) | <span title="Interval DP: dp[i][j] = min moves to remove arr[i..j]; equal endpoints merge with the interior sub-problem.">Interval DP</span> | Time: O(n³), Space: O(n²) | Hard |
| 1255 | [📓 Maximum Score Words Formed by Letters](../leetcode/1255.ipynb) | <span title="Bitmask enumeration over all 2^w word subsets; accept subset if letter usage stays within supply.">Bitmask DP</span> | Time: O(2^w·(T + 26)), Space: O(1) | Hard |
| 1259 | [📓 Handshakes That Don't Cross](../leetcode/1259.ipynb) | <span title="Non-crossing handshakes among 2n people equal the nth Catalan number; fill via C[n]=sum C[k]*C[n-1-k]">Catalan DP</span> | Time: O(n²), Space: O(n) | Hard |
| 1262 | [📓 Greatest Sum Divisible by Three](../leetcode/1262.ipynb) | <span title="Maintain three running best-sums keyed by remainder mod 3; update each element in O(1) with a snapshot swap.">Remainder-State DP</span> | Time: O(n), Space: O(1) | Medium |
| 1269 | [📓 Number of Ways to Stay in the Same Place After Some Steps](../leetcode/1269.ipynb) | <span title="dp[i] = ways to be at index i; roll over steps, capping reachable positions at min(steps/2+1, arrLen)">DP Rolling Array</span> | Time: O(steps·min(steps, arrLen)), Space: O(min(steps, arrLen)) | Hard |
| 1277 | [📓 Count Square Submatrices with All Ones](../leetcode/1277.ipynb) | <span title="dp[i][j] = side of largest all-ones square with bottom-right at (i,j); sum all dp values to count every valid square">DP</span> | Time: O(m·n), Space: O(m·n) | Medium |
| 1278 | [📓 Palindrome Partitioning III](../leetcode/1278.ipynb) | <span title="Precompute cost[i][j] = changes to make s[i..j] palindrome; dp[i][j] = min changes to split s[:i] into j parts.">2D DP</span> | Time: O(n²·k), Space: O(n²) | Hard |
| 1289 | [📓 Minimum Falling Path Sum II](../leetcode/1289.ipynb) | <span title="Track min and second-min of each row; blocked column uses second-min, avoiding an O(n) inner scan.">Two-Min DP</span> | Time: O(n²), Space: O(1) | Hard |
| 1301 | [📓 Number of Paths with Max Score](../leetcode/1301.ipynb) | <span title="DP bottom-right to top-left storing (maxScore, pathCount); merge three predecessor directions and propagate mod 1e9+7.">2D DP</span> | Time: O(n²), Space: O(n²) | Hard |
| 1312 | [📓 Minimum Insertion Steps to Make a String Palindrome](../leetcode/1312.ipynb) | <span title="Answer = n - LCS(s, reverse(s)); characters in the LCS form the palindrome backbone requiring no insertion.">LCS-Based DP</span> | Time: O(n²), Space: O(n²) | Hard |
| 1320 | [Minimum Distance to Type a Word Using Two Fingers](https://leetcode.com/problems/minimum-distance-to-type-a-word-using-two-fingers/) | String, Dynamic Programming | – | Hard |
| 1335 | [📓 Minimum Difficulty of a Job Schedule](../leetcode/1335.ipynb) | <span title="dp[day][i] = min schedule cost for i jobs in day days; inner loop scans last-job boundary.">DP</span> | Time: O(n²·d), Space: O(n) | Hard |
| 1340 | [📓 Jump Game V](../leetcode/1340.ipynb) | <span title="Process bars shortest-first so all reachable (lower) bars are solved; scan ±d steps and take the max sub-result.">Sort + Memoized DP</span> | Time: O(n log n + n·d), Space: O(n) | Hard |
| 1349 | [📓 Maximum Students Taking Exam](../leetcode/1349.ipynb) | <span title="Encode each row as a seat-availability bitmask; DP transitions ensure no adjacent or diagonal cheating between rows.">Bitmask DP</span> | Time: O(m·4^n), Space: O(2^n) | Hard |
| 1359 | [Count All Valid Pickup and Delivery Options](https://leetcode.com/problems/count-all-valid-pickup-and-delivery-options/) | Math, Dynamic Programming | Time: O(n), Space: O(n) | Hard |
| 1387 | [Sort Integers by The Power Value](https://leetcode.com/problems/sort-integers-by-the-power-value/) | Memoization, Dynamic Programming, Sorting | – | Medium |
| 1388 | [📓 Pizza With 3n Slices](../leetcode/1388.ipynb) | <span title="Pick exactly n non-adjacent elements from a circular 3n array; run two House Robber DPs to handle circularity.">Circular House Robber DP</span> | Time: O(n²), Space: O(n²) | Hard |
| 1397 | [📓 Find All Good Strings](../leetcode/1397.ipynb) | <span title="Digit DP with tight-lo/tight-hi bounds; use KMP failure function to track evil-match state per character placed.">Digit DP + KMP</span> | Time: O(26·n·m²), Space: O(n·m) | Hard |
| 1406 | [📓 Stone Game III](../leetcode/1406.ipynb) | <span title="Compute score advantage from each position right-to-left; taking 1-3 stones, the current player maximises own lead.">Suffix DP</span> | Time: O(n), Space: O(n) | Hard |
| 1411 | [📓 Number of Ways to Paint N × 3 Grid](../leetcode/1411.ipynb) | <span title="Track only two pattern types per row (ABA and ABC); apply fixed transition counts each row for O(n) time and O(1) space.">Row-Pattern DP</span> | Time: O(n), Space: O(1) | Hard |
| 1416 | [📓 Restore The Array](../leetcode/1416.ipynb) | <span title="dp[i] = sum of dp[j] for all j where s[j..i-1] forms a valid number &lt;= k with no leading zeros.">Prefix-Sum DP</span> | Time: O(n log k), Space: O(n) | Hard |
| 1420 | [📓 Build Array Where You Can Find The Maximum Exactly K Comparisons](../leetcode/1420.ipynb) | <span title="3D DP over (position, current_max, comparisons_used); transition by placing a value &lt;= max or a new larger max.">3D DP</span> | Time: O(n·m²·k), Space: O(n·m·k) | Hard |
| 1425 | [📓 Constrained Subsequence Sum](../leetcode/1425.ipynb) | <span title="Monotonic decreasing deque tracks the max dp value in the k-window; each index pushed and popped at most once.">Monotonic Deque DP</span> | Time: O(n), Space: O(n) | Hard |
| 1444 | [Number of Ways of Cutting a Pizza](https://leetcode.com/problems/number-of-ways-of-cutting-a-pizza/) | Dynamic Programming, Prefix Sum | Time: O(n³), Space: O(n³) | Hard |
| 1449 | [📓 Form Largest Integer With Digits That Add up to Target](../leetcode/1449.ipynb) | <span title="Maximize digit count at each cost with unbounded knapsack; reconstruct greedily from largest digit downward.">Unbounded Knapsack DP</span> | Time: O(9·t), Space: O(t) | Hard |
| 1458 | [📓 Max Dot Product of Two Subsequences](../leetcode/1458.ipynb) | <span title="dp[i][j] = max dot product of non-empty subsequences of nums1[0..i] and nums2[0..j]; pair current elements or skip one.">2-D DP</span> | Time: O(m·n), Space: O(m·n) | Hard |
| 1463 | [📓 Cherry Pickup II](../leetcode/1463.ipynb) | <span title="Two robots descend row by row; dp[r][c1][c2] = max cherries with robot positions c1, c2; rolling array saves space.">3D DP</span> | Time: O(rows·cols²·9), Space: O(cols²) | Hard |
| 1473 | [📓 Paint House III](../leetcode/1473.ipynb) | <span title="dp[i][color][neighborhoods] = min cost; transition checks whether the new color matches the previous to increment neighborhoods.">3D DP</span> | Time: O(m·target·n²), Space: O(m·target·n) | Hard |
| 1478 | [📓 Allocate Mailboxes](../leetcode/1478.ipynb) | <span title="Precompute median-based single-mailbox costs for each segment; dp[i][m] = min cost for first i houses with m mailboxes.">DP + Median Cost</span> | Time: O(n³), Space: O(n²) | Hard |
| 1646 | [📓 Get Maximum in Generated Array](../leetcode/1646.ipynb) | <span title="Build the generated array bottom-up using two filling rules, then scan for the maximum value.">Dynamic Programming</span> | Time: O(n), Space: O(n) | Easy |

## Graph

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 133 | [📓 Clone Graph](../leetcode/0133.ipynb) | Graph, DFS | Time: O(n + e), Space: O(n) | Medium |
| 207 | [📓 Course Schedule](../leetcode/0207.ipynb) | Graph, Topological Sort | Time: O(V + E), Space: O(V + E) | Medium |
| 210 | [📓 Course Schedule II](../leetcode/0210.ipynb) | Graph, Topological Sort | Time: O(V + E), Space: O(V + E) | Medium |
| 269 | [📓 Alien Dictionary](../leetcode/0269.ipynb) | Graph, Topological Sort | Time: O(C), Space: O(U + E) | Hard |
| 277 | [📓 Find the Celebrity](../leetcode/0277.ipynb) | Graph, Two Pointers | Time: O(n), Space: O(1) | Medium |
| 310 | [📓 Minimum Height Trees](../leetcode/0310.ipynb) | Graph, BFS | Time: O(n), Space: O(n) | Medium |
| 332 | [📓 Reconstruct Itinerary](../leetcode/0332.ipynb) | Graph, DFS | Time: O(E log E), Space: O(E) | Hard |
| 399 | [📓 Evaluate Division](../leetcode/0399.ipynb) | Graph, DFS | Time: O(Q·(V + E)), Space: O(V + E) | Medium |
| 444 | [📓 Sequence Reconstruction](../leetcode/0444.ipynb) | <span title="Two neighbours can swap unnoticed unless a sequence has them side by side, so checking the gaps settles the whole order.">Check Each Pair of Neighbours</span> | Time: O(n + S), Space: O(n) | Medium |
| 631 | [Design Excel Sum Formula](https://leetcode.com/problems/design-excel-sum-formula/) | Graph, Topological Sort | – | Hard |
| 734 | [Sentence Similarity](https://leetcode.com/problems/sentence-similarity/) | Graph, Hash Map | Time: O(n), Space: O(n) | Easy |
| 737 | [Sentence Similarity II](https://leetcode.com/problems/sentence-similarity-ii/) | Graph, Union-Find | Time: O(n), Space: O(n) | Medium |
| 743 | [📓 Network Delay Time](../leetcode/0743.ipynb) | <span title="Always handle the signal that arrives next; a computer&#x27;s first arrival is final, and the last one&#x27;s time is the answer.">Dijkstra with a Heap</span> | Time: O(E log E), Space: O(n + E) | Medium |
| 749 | [Contain Virus](https://leetcode.com/problems/contain-virus/) | Graph, BFS | Time: O(n²), Space: O(n²) | Hard |
| 753 | [Cracking the Safe](https://leetcode.com/problems/cracking-the-safe/) | Graph, BFS | Time: O(n²), Space: O(n) | Hard |
| 778 | [📓 Swim in Rising Water](../leetcode/0778.ipynb) | <span title="Use a min-heap to greedily expand the lowest-elevation unvisited cell; track the running max elevation to reach (n-1,n-1).">Dijkstra (Min-Heap)</span> | Time: O(n² log n), Space: O(n²) | Hard |
| 785 | [📓 Is Graph Bipartite](../leetcode/0785.ipynb) | <span title="After the first node of each part, every line forces the next side, so a contradiction means there&#x27;s no split.">Two-colouring with a search</span> | Time: O(V + E), Space: O(V) | Medium |
| 787 | [📓 Cheapest Flights Within K Stops](../leetcode/0787.ipynb) | <span title="Each round allows one more flight and reads from a copy of the last round&#x27;s prices.">Bellman-Ford, k + 1 Rounds</span> | Time: O(k·E), Space: O(n) | Medium |
| 802 | [📓 Find Eventual Safe States](../leetcode/0802.ipynb) | <span title="A node is safe once all of its arrows lead to safe nodes, and nodes in a loop never get there.">Work backwards from the dead ends</span> | Time: O(V + E), Space: O(V + E) | Medium |
| 841 | [📓 Keys and Rooms](../leetcode/0841.ipynb) | <span title="Keys only count once you can get to them, so follow them from room 0 and count the rooms that open.">Search from room 0</span> | Time: O(n + k), Space: O(n) | Medium |
| 847 | [Shortest Path Visiting All Nodes](https://leetcode.com/problems/shortest-path-visiting-all-nodes/) | Graph, BFS | Time: O(n²), Space: O(n²) | Hard |
| 851 | [Loud and Rich](https://leetcode.com/problems/loud-and-rich/) | Graph, Topological Sort | Time: O(n), Space: O(n) | Medium |
| 882 | [Reachable Nodes In Subdivided Graph](https://leetcode.com/problems/reachable-nodes-in-subdivided-graph/) | Graph, DFS, BFS | Time: O(n²), Space: O(n) | Hard |
| 913 | [Cat and Mouse](https://leetcode.com/problems/cat-and-mouse/) | Dynamic Programming | Time: O(n³), Space: O(n²) | Hard |
| 924 | [Minimize Malware Spread](https://leetcode.com/problems/minimize-malware-spread/) | Graph, DFS | Time: O(n²), Space: O(n) | Hard |
| 928 | [Minimize Malware Spread II](https://leetcode.com/problems/minimize-malware-spread-ii/) | Graph, DFS, Simulation | Time: O(n²), Space: O(n) | Hard |
| 997 | [Find the Town Judge](https://leetcode.com/problems/find-the-town-judge/) | Graph, DFS, In-degree | Time: O(n), Space: O(n) | Easy |
| 1042 | [Flower Planting With No Adjacent](https://leetcode.com/problems/flower-planting-with-no-adjacent/) | Depth-First Search, Breadth-First Search, Graph | – | Medium |
| 1059 | [All Paths from Source Lead to Destination](https://leetcode.com/problems/all-paths-from-source-lead-to-destination/) | Graph, Topological Sort, Kosaraju | – | Medium |
| 1102 | [Path With Maximum Minimum Value](https://leetcode.com/problems/path-with-maximum-minimum-value/) | Depth-First Search, Breadth-First Search, Union Find | – | Medium |
| 1136 | [📓 Parallel Courses](../leetcode/1136.ipynb) | <span title="Kahn&#x27;s BFS processes courses level-by-level where each level equals one semester; a leftover course signals a cycle.">Topological Sort (Kahn's BFS)</span> | Time: O(n + m), Space: O(n + m) | Medium |
| 1153 | [String Transforms Into Another String](https://leetcode.com/problems/string-transforms-into-another-string/) | Graph, Hash Table, String | – | Hard |
| 1192 | [📓 Critical Connections in a Network](../leetcode/1192.ipynb) | <span title="One DFS pass assigns discovery and low-link times; an edge u-v is a bridge when low[v] &gt; disc[u].">Tarjan's Bridge Finding</span> | Time: O(V + E), Space: O(V + E) | Hard |
| 1203 | [📓 Sort Items by Groups Respecting Dependencies](../leetcode/1203.ipynb) | <span title="Two independent Kahn&#x27;s sorts — one for group ordering, one for item ordering — then emit items group by group.">Two-Level Topological Sort</span> | Time: O(n + m + e), Space: O(n + m + e) | Hard |
| 1257 | [Smallest Common Region](https://leetcode.com/problems/smallest-common-region/) | Graph, Tree | Time: O(n), Space: O(n) | Medium |
| 1334 | [📓 Find the City With the Smallest Number of Neighbors at a Threshold Distance](../leetcode/1334.ipynb) | <span title="Floyd-Warshall computes all-pairs shortest paths in O(n^3); count cities reachable within the threshold per node.">Floyd-Warshall</span> | Time: O(n³), Space: O(n²) | Medium |
| 1368 | [📓 Minimum Cost to Make at Least One Valid Path in a Grid](../leetcode/1368.ipynb) | <span title="0-1 BFS uses a deque: free moves (existing arrow) push front, direction-change moves push back, achieving O(nm) without a heap.">0-1 BFS (Deque)</span> | Time: O(mn), Space: O(mn) | Hard |
| 1377 | [📓 Frog Position After T Seconds](../leetcode/1377.ipynb) | <span title="BFS tracks probability at each node, splitting evenly among unvisited children; probability stays if the frog has nowhere new to jump.">BFS Probability Propagation</span> | Time: O(n), Space: O(n) | Hard |
| 1462 | [📓 Course Schedule IV](../leetcode/1462.ipynb) | <span title="Floyd-Warshall transitive closure preprocesses the DAG in O(n^3); each prerequisite query is then answered in O(1).">Floyd-Warshall Reachability</span> | Time: O(n³ + q), Space: O(n²) | Medium |
| 1466 | [📓 Reorder Routes to Make All Paths Lead to the City Zero](../leetcode/1466.ipynb) | <span title="BFS on the undirected tree from city 0; count original-direction edges (pointing away from 0) — each needs one reversal.">BFS/DFS Undirected Traversal</span> | Time: O(n), Space: O(n) | Medium |
| 1494 | [Parallel Courses II](https://leetcode.com/problems/parallel-courses-ii/) | Graph, Topological Sort | Time: O(n), Space: O(n) | Hard |
| 1584 | [📓 Min Cost to Connect All Points](../leetcode/1584.ipynb) | <span title="One group grows by its cheapest connection, and each outside point remembers its best price.">Prim Without a Heap</span> | Time: O(n²), Space: O(n) | Medium |

## Greedy

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 45 | [📓 Jump Game II](../leetcode/0045.ipynb) | Greedy | Time: O(n), Space: O(1) | Medium |
| 55 | [📓 Jump Game](../leetcode/0055.ipynb) | Greedy | Time: O(n), Space: O(1) | Medium |
| 122 | [📓 Best Time to Buy and Sell Stock II](../leetcode/0122.ipynb) | Greedy | Time: O(n), Space: O(1) | Medium |
| 134 | [📓 Gas Station](../leetcode/0134.ipynb) | Greedy | Time: O(n), Space: O(1) | Medium |
| 135 | [📓 Candy](../leetcode/0135.ipynb) | Greedy | Time: O(n), Space: O(n) | Hard |
| 280 | [📓 Wiggle Sort](../leetcode/0280.ipynb) | <span title="Swapping a pair that goes the wrong way only makes a peak higher or a valley lower, so the pair before it stays right and one walk is enough.">Fix Each Pair Once</span> | Time: O(n), Space: O(1) | Medium |
| 321 | [📓 Create Maximum Number](../leetcode/0321.ipynb) | <span title="Once we decide how many digits come from each list, the rest is two easy jobs: pick the best digits of one list, and mix two numbers.">Split, Pick, Merge</span> | Time: O(k·(m + n + k2)), Space: O(m + n) | Hard |
| 330 | [📓 Patching Array](../leetcode/0330.ipynb) | <span title="Everything below the first missing number works. A number from the list that isn&#x27;t larger pushes it forward, and if there&#x27;s none, adding the missing number itself doubles it.">Push the First Missing Number</span> | Time: O(m + logn), Space: O(1) | Hard |
| 334 | [📓 Increasing Triplet Subsequence](../leetcode/0334.ipynb) | <span title="Remember the smallest number and the smallest end of a rising pair, and any number above that end completes three.">Two Lowest Ends</span> | Time: O(n), Space: O(1) | Medium |
| 343 | [📓 Integer Break](../leetcode/0343.ipynb) | <span title="Any piece of 5 or more gets better by cutting off a 3. What&#x27;s left at the end is 2, 3 or 4, and that stays in one piece.">Cut Off 3s</span> | Time: O(n), Space: O(1) | Medium |
| 358 | [📓 Rearrange String k Distance Apart](../leetcode/0358.ipynb) | <span title="The letter with the most copies needs the most room, and a waiting line keeps it out until it&#x27;s far enough away.">Most Copies First, Then Wait</span> | Time: O(n), Space: O(n) | Hard |
| 406 | [📓 Queue Reconstruction by Height](../leetcode/0406.ipynb) | Greedy | Time: O(n²), Space: O(n) | Medium |
| 420 | [📓 Strong Password Checker](../leetcode/0420.ipynb) | <span title="A replacement can break a group and add a missing kind at once, so only the deletions come on top, and they go where they save the most.">Let Each Step Do Two Jobs</span> | Time: O(n²), Space: O(n) | Hard |
| 455 | [Assign Cookies](https://leetcode.com/problems/assign-cookies/) | Greedy | Time: O(n log n), Space: O(1) | Easy |
| 484 | [📓 Find Permutation](../leetcode/0484.ipynb) | <span title="1, 2, 3, ... is the smallest order, and each run of Ds only needs the numbers it covers turned around.">Reverse Each Run of Ds</span> | Time: O(n), Space: O(1) | Medium |
| 517 | [📓 Super Washing Machines](../leetcode/0517.ipynb) | <span title="A gap lets one dress through per move and a machine gives away one per move, so the worst of these places decides.">Busiest Gap or Fullest Machine</span> | Time: O(n), Space: O(1) | Hard |
| 605 | [📓 Can Place Flowers](../leetcode/0605.ipynb) | Array | Time: O(n), Space: O(1) | Easy |
| 621 | [📓 Task Scheduler](../leetcode/0621.ipynb) | <span title="The most frequent task sets the rounds of n + 1 slots; the answer is that frame or the number of tasks, whichever is larger.">Count, Then Calculate</span> | Time: O(n), Space: O(1) | Medium |
| 659 | [Split Array into Consecutive Subsequences](https://leetcode.com/problems/split-array-into-consecutive-subsequences/) | Greedy, Hash Map | Time: O(n), Space: O(n) | Medium |
| 667 | [Beautiful Arrangement II](https://leetcode.com/problems/beautiful-arrangement-ii/) | Greedy, Array | Time: O(n), Space: O(1) | Medium |
| 678 | [📓 Valid Parenthesis String](../leetcode/0678.ipynb) | <span title="Keep the range of possible open brackets, cut it off at 0, and check that 0 is possible at the end.">Lowest and Highest Open Count</span> | Time: O(n), Space: O(1) | Medium |
| 763 | [📓 Partition Labels](../leetcode/0763.ipynb) | <span title="Move the end of the part to the last position of every letter in it, and cut when you arrive there.">Farthest Last Position</span> | Time: O(n), Space: O(1) | Medium |
| 765 | [Couples Holding Hands](https://leetcode.com/problems/couples-holding-hands/) | Greedy, Union-Find | Time: O(n log n), Space: O(n) | Hard |
| 767 | [Reorganize String](https://leetcode.com/problems/reorganize-string/) | Greedy, Priority Queue | Time: O(n log n), Space: O(n) | Medium |
| 769 | [Max Chunks To Make Sorted](https://leetcode.com/problems/max-chunks-to-make-sorted/) | Greedy | Time: O(n), Space: O(1) | Medium |
| 826 | [Most Profit Assigning Work](https://leetcode.com/problems/most-profit-assigning-work/) | Greedy, Sorting | Time: O(n log n), Space: O(n) | Medium |
| 860 | [Lemonade Change](https://leetcode.com/problems/lemonade-change/) | Greedy | Time: O(n), Space: O(1) | Easy |
| 948 | [Bag of Tokens](https://leetcode.com/problems/bag-of-tokens/) | Greedy | Time: O(n log n), Space: O(1) | Medium |
| 1005 | [Maximize Sum Of Array After K Negations](https://leetcode.com/problems/maximize-sum-of-array-after-k-negations/) | Greedy | Time: O(n log n), Space: O(1) | Easy |
| 1007 | [Minimum Domino Rotations For Equal Row](https://leetcode.com/problems/minimum-domino-rotations-for-equal-row/) | Greedy, Sorting | Time: O(n), Space: O(1) | Medium |
| 1024 | [📓 Video Stitching](../leetcode/1024.ipynb) | <span title="Sort clips by start time; greedily pick the clip extending coverage farthest at each step, counting selections.">Greedy Interval Cover</span> | Time: O(n log n), Space: O(1) | Medium |
| 1029 | [📓 Two City Scheduling](../leetcode/1029.ipynb) | <span title="Sort people by cost difference (A minus B); send the cheapest-A half to city A and the rest to city B.">Greedy Sort</span> | Time: O(n log n), Space: O(1) | Medium |
| 1054 | [Distant Barcodes](https://leetcode.com/problems/distant-barcodes/) | Greedy, Sorting | Time: O(n log n), Space: O(n) | Medium |
| 1055 | [📓 Shortest Way to Form String](../leetcode/1055.ipynb) | <span title="Precompute nxt[i][c] = next position of char c at or after i in source; jump to it in O(1) per target character">Next-Char Index Table</span> | Time: O(26·m + n), Space: O(26·m) | Medium |
| 1057 | [Campus Bikes](https://leetcode.com/problems/campus-bikes/) | Greedy | Time: O(n log n), Space: O(1) | Medium |
| 1072 | [Flip Columns For Maximum Number of Equal Rows](https://leetcode.com/problems/flip-columns-for-maximum-number-of-equal-rows/) | Greedy, Hash Map | Time: O(n), Space: O(n) | Medium |
| 1090 | [Largest Values From Labels](https://leetcode.com/problems/largest-values-from-labels/) | Greedy, Array, Hash Table | – | Medium |
| 1144 | [📓 Decrease Elements To Make Array Zigzag](../leetcode/1144.ipynb) | <span title="For each of two valley-parity choices, sum the minimum decrements needed to push each valley strictly below both neighbors.">Greedy Per-Parity</span> | Time: O(n), Space: O(1) | Medium |
| 1147 | [Longest Chunked Palindrome Decomposition](https://leetcode.com/problems/longest-chunked-palindrome-decomposition/) | Greedy, String | Time: O(n²), Space: O(n²) | Hard |
| 1196 | [How Many Apples Can You Put into the Basket](https://leetcode.com/problems/how-many-apples-can-you-put-into-the-basket/) | Sliding Window, Array | Time: O(n), Space: O(n) | Easy |
| 1247 | [Minimum Swaps to Make Strings Equal](https://leetcode.com/problems/minimum-swaps-to-make-strings-equal/) | Greedy, Math, String | – | Medium |
| 1326 | [Minimum Number of Taps to Open to Water a Garden](https://leetcode.com/problems/minimum-number-of-taps-to-open-to-water-a-garden/) | Greedy, Array, Dynamic Programming | – | Hard |
| 1353 | [Maximum Number of Events That Can Be Attended](https://leetcode.com/problems/maximum-number-of-events-that-can-be-attended/) | Greedy, Sorting | Time: O(n), Space: O(n) | Medium |
| 1402 | [Reducing Dishes](https://leetcode.com/problems/reducing-dishes/) | Greedy, Array, Dynamic Programming | – | Hard |
| 1405 | [Longest Happy String](https://leetcode.com/problems/longest-happy-string/) | Greedy, String | Time: O(n), Space: O(n) | Medium |
| 1414 | [Find the Minimum Number of Fibonacci Numbers Whose Sum Is K](https://leetcode.com/problems/find-the-minimum-number-of-fibonacci-numbers-whose-sum-is-k/) | Greedy, Math | – | Medium |
| 1899 | [📓 Merge Triplets to Form Target Triplet](../leetcode/1899.ipynb) | <span title="A number that&#x27;s too large can never be undone, and all other triplets are harmless.">Merge Everything That Isn't Too Large</span> | Time: O(n), Space: O(1) | Medium |

## Hash Map & Set

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 1 | [📓 Two Sum](../leetcode/0001.ipynb) | <span title="Store complements (or seen elements) in a hash map; find a match in the same forward pass.">One-Pass Hash Map</span> | Time: O(n), Space: O(n) | Easy |
| 36 | [📓 Valid Sudoku](../leetcode/0036.ipynb) | Hash Set | Time: O(1), Space: O(1) | Medium |
| 49 | [📓 Group Anagrams](../leetcode/0049.ipynb) | Hash Map | Time: O(n·k), Space: O(n·k) | Medium |
| 128 | [📓 Longest Consecutive Sequence](../leetcode/0128.ipynb) | Hash Set | Time: O(n), Space: O(n) | Medium |
| 146 | [📓 LRU Cache](../leetcode/0146.ipynb) | Hash Map, Doubly Linked List | Time: O(1), Space: O(capacity) | Medium |
| 170 | [📓 Two Sum III - Data structure design](../leetcode/0170.ipynb) | Hash Map | Time: O(1), Space: O(n) | Easy |
| 187 | [📓 Repeated DNA Sequences](../leetcode/0187.ipynb) | Hash Set | Time: O(n), Space: O(n) | Medium |
| 202 | [📓 Happy Number](../leetcode/0202.ipynb) | Hash Set, Cycle Detection | Time: O(log n), Space: O(1) | Easy |
| 217 | [📓 Contains Duplicate](../leetcode/0217.ipynb) | Hash Set | Time: O(n), Space: O(n) | Easy |
| 219 | [📓 Contains Duplicate II](../leetcode/0219.ipynb) | Hash Set | Time: O(n), Space: O(n) | Easy |
| 242 | [📓 Valid Anagram](../leetcode/0242.ipynb) | Hash Map | Time: O(n), Space: O(1) | Easy |
| 244 | [📓 Shortest Word Distance II](../leetcode/0244.ipynb) | Hash Map | Time: O(n), Space: O(m + k) | Medium |
| 249 | [📓 Group Shifted Strings](../leetcode/0249.ipynb) | Hash Map | Time: O(n·k), Space: O(n·k) | Medium |
| 266 | [📓 Palindrome Permutation](../leetcode/0266.ipynb) | Hash Map | Time: O(n), Space: O(n) | Easy |
| 288 | [📓 Unique Word Abbreviation](../leetcode/0288.ipynb) | <span title="For each short form, it&#x27;s enough to remember the only word that has it, or a mark that says that different words share it.">One Owner per Short Form</span> | Time: O(n), Space: O(n) | Medium |
| 290 | [Word Pattern](https://leetcode.com/problems/word-pattern/) | Hash Map | Time: O(n), Space: O(n) | Easy |
| 299 | [📓 Bulls and Cows](../leetcode/0299.ipynb) | <span title="With the bulls gone, the places don&#x27;t matter, so each digit gives as many cows as the side with fewer of them.">Count What's Left Over</span> | Time: O(n), Space: O(1) | Medium |
| 336 | [📓 Palindrome Pairs](../leetcode/0336.ipynb) | <span title="Split each word in two. If one half is a palindrome, look up the other half reversed.">Hash Map of Reversed Words</span> | Time: O(n·k²), Space: O(n·k) | Hard |
| 347 | [📓 Top K Frequent Elements](../leetcode/0347.ipynb) | <span title="Count each number, drop it into the bucket numbered by its count, and collect from the highest bucket down until you have k.">Buckets by Count</span> | Time: O(n), Space: O(n) | Medium |
| 349 | [Intersection of Two Arrays](https://leetcode.com/problems/intersection-of-two-arrays/) | Hash Set | Time: O(n), Space: O(n) | Easy |
| 350 | [Intersection of Two Arrays II](https://leetcode.com/problems/intersection-of-two-arrays-ii/) | Hash Map | Time: O(n), Space: O(n) | Easy |
| 355 | [📓 Design Twitter](../leetcode/0355.ipynb) | <span title="The newest tweet is always the last one in somebody&#x27;s list, so a heap over the last tweets of the f people followed gives the 10 newest.">Merge Lists with a Heap</span> | Time: O(f log f), Space: O(n) | Medium |
| 356 | [📓 Line Reflection](../leetcode/0356.ipynb) | <span title="A mirror swaps the leftmost and the rightmost point, so only one line can work, and a set tells you at once if a partner is there.">Edges Give the Line, Set Checks</span> | Time: O(n), Space: O(n) | Medium |
| 359 | [Logger Rate Limiter](https://leetcode.com/problems/logger-rate-limiter/) | Hash Map | Time: O(1), Space: O(n) | Easy |
| 380 | [📓 Insert Delete GetRandom O(1)](../leetcode/0380.ipynb) | Hash Map, Array | Time: O(1), Space: O(1) | Medium |
| 381 | [📓 Insert Delete GetRandom O(1) - Duplicates allowed](../leetcode/0381.ipynb) | <span title="The last copy fills the hole, and since it knows its line in the list of positions, that line is corrected without a search.">Array With a Two-Way Link</span> | Time: O(1), Space: O(n) | Hard |
| 383 | [Ransom Note](https://leetcode.com/problems/ransom-note/) | Hash Map | Time: O(n), Space: O(n) | Easy |
| 387 | [First Unique Character in a String](https://leetcode.com/problems/first-unique-character-in-a-string/) | Hash Map | Time: O(n), Space: O(n) | Easy |
| 389 | [Find the Difference](https://leetcode.com/problems/find-the-difference/) | Hash Map | Time: O(n), Space: O(n) | Easy |
| 391 | [📓 Perfect Rectangle](../leetcode/0391.ipynb) | <span title="The areas have to add up to the outer box, and after corners cancel out in pairs, only the four corners of that box may be left.">Area and Lonely Corners</span> | Time: O(n), Space: O(n) | Hard |
| 398 | [📓 Random Pick Index](../leetcode/0398.ipynb) | <span title="The numbers never change, so the positions of each one are written down once, and every pick only rolls one entry of the right list.">Positions Listed per Number</span> | Time: O(n), Space: O(n) | Medium |
| 409 | [Longest Palindrome](https://leetcode.com/problems/longest-palindrome/) | Hash Map | Time: O(n), Space: O(n) | Easy |
| 423 | [📓 Reconstruct Original Digits from English](../leetcode/0423.ipynb) | <span title="In a fixed order, each word has a letter that no other word left has, so its count is the count of the digit.">Letters That Give the Word Away</span> | Time: O(n), Space: O(1) | Medium |
| 432 | [📓 All O`one Data Structure](../leetcode/0432.ipynb) | <span title="A count changes only by one, so one swap to the edge of its group keeps every word in order, and the answers stand at the two ends.">Row Sorted Into Groups</span> | Time: O(1), Space: O(n) | Hard |
| 447 | [📓 Number of Boomerangs](../leetcode/0447.ipynb) | <span title="Both arms start at the corner, so with the corner fixed you only need to know how often each distance comes up.">Fix the Corner, Tally Distances</span> | Time: O(n²), Space: O(n) | Medium |
| 451 | [📓 Sort Characters By Frequency](../leetcode/0451.ipynb) | <span title="Equal characters stay together anyway, so you only have to sort the few different characters and write each one out in one go.">Count, Then Sort the Groups</span> | Time: O(n), Space: O(n) | Medium |
| 454 | [📓 4Sum II](../leetcode/0454.ipynb) | <span title="Count every sum of the first two arrays, then look up the exact opposite for each sum of the other two.">Two and Two</span> | Time: O(n²), Space: O(n²) | Medium |
| 460 | [📓 LFU Cache](../leetcode/0460.ipynb) | Hash Map, Double Linked List | Time: O(1), Space: O(n) | Hard |
| 519 | [📓 Random Flip Matrix](../leetcode/0519.ipynb) | <span title="Shuffle a list that is never built: remember only the positions that were swapped.">Hash Map of Swaps</span> | Time: O(1), Space: O(n) | Medium |
| 532 | [📓 K-diff Pairs in an Array](../leetcode/0532.ipynb) | <span title="A value&#x27;s larger partner can only be the value plus k, so one lookup per different value finds every pair exactly once.">Count, Then Look Up Partners</span> | Time: O(n), Space: O(n) | Medium |
| 533 | [📓 Lonely Pixel II](../leetcode/0533.ipynb) | <span title="If target equal rows fill a column that has exactly target black pixels, no different row can be black there, so nothing has to be compared.">Count Equal Rows</span> | Time: O(m·n), Space: O(m·n) | Medium |
| 535 | [📓 Encode and Decode TinyURL](../leetcode/0535.ipynb) | <span title="A number that counts up can never be handed out twice, and with 62 signs it stays short.">Numbered Codes in Base 62</span> | Time: O(L), Space: O(n·L) | Medium |
| 554 | [Brick Wall](https://leetcode.com/problems/brick-wall/) | Hash Map | Time: O(n), Space: O(n) | Medium |
| 575 | [Distribute Candies](https://leetcode.com/problems/distribute-candies/) | Hash Set | Time: O(n), Space: O(n) | Easy |
| 594 | [Longest Harmonious Subsequence](https://leetcode.com/problems/longest-harmonious-subsequence/) | Hash Map | Time: O(n), Space: O(n) | Easy |
| 599 | [Minimum Index Sum of Two Lists](https://leetcode.com/problems/minimum-index-sum-of-two-lists/) | Hash Map | Time: O(n), Space: O(n) | Easy |
| 609 | [Find Duplicate File in System](https://leetcode.com/problems/find-duplicate-file-in-system/) | Hash Map, String | Time: O(n), Space: O(n) | Medium |
| 635 | [Design Log Storage System](https://leetcode.com/problems/design-log-storage-system/) | Hash Map | Time: O(1), Space: O(n) | Medium |
| 692 | [Top K Frequent Words](https://leetcode.com/problems/top-k-frequent-words/) | Hash Map, Heap | Time: O(n log n), Space: O(n) | Medium |
| 697 | [Degree of an Array](https://leetcode.com/problems/degree-of-an-array/) | Hash Map | Time: O(n), Space: O(n) | Easy |
| 705 | [Design HashSet](https://leetcode.com/problems/design-hashset/) | Hash Set | Time: O(1), Space: O(n) | Easy |
| 706 | [Design HashMap](https://leetcode.com/problems/design-hashmap/) | Hash Map | Time: O(1), Space: O(n) | Easy |
| 726 | [Number of Atoms](https://leetcode.com/problems/number-of-atoms/) | Hash Map, Stack | Time: O(n), Space: O(n) | Hard |
| 750 | [Number Of Corner Rectangles](https://leetcode.com/problems/number-of-corner-rectangles/) | Hash Map | Time: O(n²), Space: O(n) | Medium |
| 760 | [Find Anagram Mappings](https://leetcode.com/problems/find-anagram-mappings/) | Hash Map | Time: O(n), Space: O(n) | Easy |
| 771 | [Jewels and Stones](https://leetcode.com/problems/jewels-and-stones/) | Hash Map | Time: O(n), Space: O(n) | Easy |
| 781 | [Rabbits in Forest](https://leetcode.com/problems/rabbits-in-forest/) | Hash Map | Time: O(n), Space: O(n) | Medium |
| 792 | [Number of Matching Subsequences](https://leetcode.com/problems/number-of-matching-subsequences/) | Hash Map | Time: O(n), Space: O(n) | Medium |
| 804 | [Unique Morse Code Words](https://leetcode.com/problems/unique-morse-code-words/) | Hash Set, String | Time: O(n), Space: O(1) | Easy |
| 811 | [Subdomain Visit Count](https://leetcode.com/problems/subdomain-visit-count/) | Hash Map | Time: O(n), Space: O(n) | Medium |
| 822 | [Card Flipping Game](https://leetcode.com/problems/card-flipping-game/) | Hash Map, Set | Time: O(n), Space: O(n) | Medium |
| 846 | [📓 Hand of Straights](../leetcode/0846.ipynb) | <span title="The smallest card left has no choice, so it must begin a group.">Count, Smallest First</span> | Time: O(n log n), Space: O(n) | Medium |
| 884 | [Uncommon Words from Two Sentences](https://leetcode.com/problems/uncommon-words-from-two-sentences/) | Hash Map, String | Time: O(n), Space: O(n) | Easy |
| 888 | [Fair Candy Swap](https://leetcode.com/problems/fair-candy-swap/) | Hash Set, Array | Time: O(n), Space: O(n) | Easy |
| 890 | [Find and Replace Pattern](https://leetcode.com/problems/find-and-replace-pattern/) | Hash Map, String | Time: O(n), Space: O(n) | Medium |
| 898 | [Bitwise ORs of Subarrays](https://leetcode.com/problems/bitwise-ors-of-subarrays/) | Set, Bit Manipulation | Time: O(n), Space: O(n) | Medium |
| 914 | [X of a Kind in a Deck of Cards](https://leetcode.com/problems/x-of-a-kind-in-a-deck-of-cards/) | Hash Map, Math | Time: O(n), Space: O(n) | Easy |
| 916 | [Word Subsets](https://leetcode.com/problems/word-subsets/) | Hash Map, String | Time: O(n), Space: O(n) | Medium |
| 939 | [Minimum Area Rectangle](https://leetcode.com/problems/minimum-area-rectangle/) | Hash Set, Geometry | Time: O(n²), Space: O(n) | Medium |
| 954 | [Array of Doubled Pairs](https://leetcode.com/problems/array-of-doubled-pairs/) | Hash Map, Sorting | Time: O(n log n), Space: O(n) | Medium |
| 1001 | [📓 Grid Illumination](../leetcode/1001.ipynb) | <span title="Maintain row, col, diagonal, and anti-diagonal counts; answer illumination queries in O(1) and turn off lamps in each 3x3 neighbourhood.">Hash Map Counters</span> | Time: O(L + Q), Space: O(L) | Hard |
| 1010 | [📓 Pairs of Songs With Total Durations Divisible by 60](../leetcode/1010.ipynb) | <span title="Only the rest after full minutes matters, so for each song, count the earlier songs whose rest fills up the minute.">Count Songs by Rest</span> | Time: O(n), Space: O(1) | Medium |
| 1124 | [Longest Well-Performing Interval](https://leetcode.com/problems/longest-well-performing-interval/) | Hash Map, Array | Time: O(n), Space: O(n) | Medium |
| 1128 | [Number of Equivalent Domino Pairs](https://leetcode.com/problems/number-of-equivalent-domino-pairs/) | Hash Map | Time: O(n), Space: O(n) | Easy |
| 1133 | [📓 Largest Unique Number](../leetcode/1133.ipynb) | <span title="Count occurrences in a hash map in one pass, then return the largest key with exactly one occurrence.">Frequency Count</span> | Time: O(n), Space: O(n) | Easy |
| 1152 | [Analyze User Website Visit Pattern](https://leetcode.com/problems/analyze-user-website-visit-pattern/) | Hash Map, Sorting | – | Medium |
| 1157 | [Online Majority Element In Subarray](https://leetcode.com/problems/online-majority-element-in-subarray/) | HashMap, Queue | Time: O(n), Space: O(n) | Hard |
| 1160 | [Find Words That Can Be Formed by Characters](https://leetcode.com/problems/find-words-that-can-be-formed-by-characters/) | HashMap, Set | Time: O(n), Space: O(n) | Easy |
| 1169 | [Invalid Transactions](https://leetcode.com/problems/invalid-transactions/) | HashMap, Set | Time: O(n), Space: O(n) | Medium |
| 1189 | [Maximum Number of Balloons](https://leetcode.com/problems/maximum-number-of-balloons/) | Hash Table, String, Counting | – | Easy |
| 1198 | [Find Smallest Common Element in All Rows](https://leetcode.com/problems/find-smallest-common-element-in-all-rows/) | HashSet, Array | Time: O(n), Space: O(n) | Medium |
| 1207 | [Unique Number of Occurrences](https://leetcode.com/problems/unique-number-of-occurrences/) | HashMap, Set | Time: O(n), Space: O(n) | Easy |
| 1224 | [Maximum Equal Frequency](https://leetcode.com/problems/maximum-equal-frequency/) | HashMap, Array | Time: O(n), Space: O(n) | Hard |
| 1244 | [📓 Design A Leaderboard](../leetcode/1244.ipynb) | <span title="HashMap for O(1) score mutations; sort values descending on query to sum top-k entries.">HashMap</span> | Time: O(1), Space: O(n log n) | Medium |
| 1282 | [Group the People Given the Group Size They Belong To](https://leetcode.com/problems/group-the-people-given-the-group-size-they-belong-to/) | HashMap, Array | Time: O(n), Space: O(n) | Medium |
| 1296 | [Divide Array in Sets of K Consecutive Numbers](https://leetcode.com/problems/divide-array-in-sets-of-k-consecutive-numbers/) | HashMap, Sorting | Time: O(n), Space: O(n) | Medium |
| 1338 | [Reduce Array Size to The Half](https://leetcode.com/problems/reduce-array-size-to-the-half/) | HashMap, Sorting | Time: O(n), Space: O(n) | Medium |
| 1346 | [Check If N and Its Double Exist](https://leetcode.com/problems/check-if-n-and-its-double-exist/) | HashMap, Array | Time: O(n), Space: O(n) | Easy |
| 1347 | [Minimum Number of Steps to Make Two Strings Anagram](https://leetcode.com/problems/minimum-number-of-steps-to-make-two-strings-anagram/) | Hash Table, String, Counting | – | Medium |
| 1348 | [Tweet Counts Per Frequency](https://leetcode.com/problems/tweet-counts-per-frequency/) | HashMap, Queue | Time: O(n), Space: O(n) | Medium |
| 1394 | [Find Lucky Integer in an Array](https://leetcode.com/problems/find-lucky-integer-in-an-array/) | HashMap, Array | Time: O(n), Space: O(n) | Easy |
| 1396 | [Design Underground System](https://leetcode.com/problems/design-underground-system/) | HashMap, Queue | Time: O(n), Space: O(n) | Medium |
| 1399 | [Count Largest Group](https://leetcode.com/problems/count-largest-group/) | HashMap, Array | Time: O(n), Space: O(n) | Easy |
| 1400 | [📓 Construct K Palindrome Strings](../leetcode/1400.ipynb) | <span title="Count characters with odd frequency; answer is true iff odd_count &lt;= k &lt;= n (each odd-freq char needs its own center).">Odd-Frequency Count</span> | Time: O(n), Space: O(1) | Medium |
| 1418 | [Display Table of Food Orders in a Restaurant](https://leetcode.com/problems/display-table-of-food-orders-in-a-restaurant/) | HashMap, Sorting | Time: O(n), Space: O(n) | Medium |
| 1419 | [📓 Minimum Number of Frogs Croaking](../leetcode/1419.ipynb) | <span title="Count how many frogs are at each letter of croak. A new frog is needed only when no finished one is free.">Count the Letters</span> | Time: O(n), Space: O(1) | Medium |
| 1426 | [📓 Counting Elements](../leetcode/1426.ipynb) | <span title="Build a HashSet of all values, then count each element x whose successor x+1 is also in the set.">Array, HashSet</span> | Time: O(n), Space: O(n) | Easy |
| 1434 | [Number of Ways to Wear Different Hats to Each Other](https://leetcode.com/problems/number-of-ways-to-wear-different-hats-to-each-other/) | HashMap, Array | Time: O(n), Space: O(n) | Hard |
| 1436 | [📓 Destination City](../leetcode/1436.ipynb) | <span title="Collect all source cities in a set in one pass; the unique destination absent from that set is the terminal city.">Source Hash Set</span> | Time: O(n), Space: O(n) | Easy |
| 1452 | [People Whose List of Favorite Companies Is Not a Subset of Another List](https://leetcode.com/problems/people-whose-list-of-favorite-companies-is-not-a-subset-of-another-list/) | HashSet, Array | Time: O(n), Space: O(n) | Medium |
| 1481 | [Least Number of Unique Integers after K Removals](https://leetcode.com/problems/least-number-of-unique-integers-after-k-removals/) | HashMap, Min-Heap | Time: O(n), Space: O(n) | Medium |
| 1487 | [Making File Names Unique](https://leetcode.com/problems/making-file-names-unique/) | HashMap, Set | Time: O(n), Space: O(n) | Medium |
| 1496 | [Path Crossing](https://leetcode.com/problems/path-crossing/) | Set, Array | Time: O(n), Space: O(n) | Easy |
| 1497 | [Check If Array Pairs Are Divisible by k](https://leetcode.com/problems/check-if-array-pairs-are-divisible-by-k/) | HashMap, Array | Time: O(n), Space: O(n) | Medium |
| 1817 | [📓 Finding the Users Active Minutes](../leetcode/1817.ipynb) | <span title="Map each user to a set of unique active minutes for automatic deduplication, then tally set sizes.">Hash Map of Sets</span> | Time: O(n + k), Space: O(n + k) | Medium |
| 2013 | [📓 Detect Squares](../leetcode/2013.ipynb) | <span title="The corner across the diagonal fixes the other two, so multiply how often each of the three is stored.">Look for the Opposite Corner</span> | Time: O(n), Space: O(n) | Medium |

## Heap

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 23 | [📓 Merge k Sorted Lists](../leetcode/0023.ipynb) | Heap, Divide and Conquer | Time: O(n log k), Space: O(k) | Hard |
| 215 | [📓 Kth Largest Element in an Array](../leetcode/0215.ipynb) | Heap | Time: O(n log k), Space: O(k) | Medium |
| 218 | [📓 The Skyline Problem](../leetcode/0218.ipynb) | Heap, Sweep Line | Time: O(n log n), Space: O(n) | Hard |
| 295 | [📓 Find Median from Data Stream](../leetcode/0295.ipynb) | Heap | Time: O(log n), Space: O(1) | Hard |
| 313 | [📓 Super Ugly Number](../leetcode/0313.ipynb) | <span title="Every super ugly number is an earlier one times a prime. So each prime has a sorted row of products, and the smallest front is always next.">One Row per Prime, in a Heap</span> | Time: O(nlogk), Space: O(n + k) | Medium |
| 373 | [📓 Find K Pairs with Smallest Sums](../leetcode/0373.ipynb) | <span title="Each row of sums goes up, so only the first pair left in each row can be the next one.">Heap with One Pair per Row</span> | Time: O(k log k), Space: O(k) | Medium |
| 407 | [📓 Trapping Rain Water II](../leetcode/0407.ipynb) | <span title="Water runs off at the lowest place of the wall around it, so the squares behind that place get their final level first.">Close In From the Lowest Wall</span> | Time: O(m·n·log(m·n)), Space: O(m·n) | Hard |
| 480 | [📓 Sliding Window Median](../leetcode/0480.ipynb) | Heap | Time: O(n·k), Space: O(k) | Hard |
| 502 | [📓 IPO](../leetcode/0502.ipynb) | <span title="The capital never goes down, so affordable projects stay affordable, and the largest profit is always the best choice.">Sort by Need, Heap by Profit</span> | Time: O(n log n), Space: O(n) | Hard |
| 630 | [📓 Course Schedule III](../leetcode/0630.ipynb) | <span title="Dropping the longest course keeps the count and frees the most days, so an early choice can be corrected later.">Take It, Then Drop the Longest</span> | Time: O(n log n), Space: O(n) | Hard |
| 632 | [📓 Smallest Range Covering Elements from K Lists](../leetcode/0632.ipynb) | <span title="Only moving the smallest number can shorten the range, and a heap always knows which one that is.">One Number per List, Move the Smallest</span> | Time: O(n log k), Space: O(k) | Hard |
| 703 | [Kth Largest Element in a Stream](https://leetcode.com/problems/kth-largest-element-in-a-stream/) | Heap | Time: O(log n), Space: O(n) | Easy |
| 855 | [Exam Room](https://leetcode.com/problems/exam-room/) | Priority Queue, Heap | Time: O(log n), Space: O(n) | Medium |
| 871 | [📓 Minimum Number of Refueling Stops](../leetcode/0871.ipynb) | <span title="When the tank is empty, the station with the most fuel among those we&#x27;ve passed is the best stop to have made.">Decide Afterwards with a Heap</span> | Time: O(n log n), Space: O(n) | Hard |
| 973 | [📓 K Closest Points to Origin](../leetcode/0973.ipynb) | <span title="Keep the best k points in a heap with the farthest on top, and throw that one out whenever there is one too many.">Max-Heap of Size k</span> | Time: O(n log k), Space: O(k) | Medium |
| 1046 | [Last Stone Weight](https://leetcode.com/problems/last-stone-weight/) | Heap, Priority Queue | Time: O(n log n), Space: O(n) | Easy |
| 1167 | [Minimum Cost to Connect Sticks](https://leetcode.com/problems/minimum-cost-to-connect-sticks/) | Priority Queue, Array | Time: O(n), Space: O(n) | Medium |
| 1199 | [📓 Minimum Time to Build Blocks](../leetcode/1199.ipynb) | <span title="Repeatedly merge the two cheapest build-times via a min-heap; the last element is the minimum bottleneck time.">Huffman Greedy (Min-Heap)</span> | Time: O(n log n), Space: O(n) | Hard |
| 1354 | [Construct Target Array With Multiple Sums](https://leetcode.com/problems/construct-target-array-with-multiple-sums/) | Priority Queue, Greedy | Time: O(n), Space: O(n) | Hard |
| 1383 | [📓 Maximum Performance of a Team](../leetcode/1383.ipynb) | <span title="Going from the highest efficiency down fixes the minimum, so only the k fastest speeds seen so far matter, and a min-heap keeps them.">Sort by Efficiency, Min-Heap of Speeds</span> | Time: O(n log n), Space: O(n) | Hard |
| 1439 | [Find the Kth Smallest Sum of a Matrix With Sorted Rows](https://leetcode.com/problems/find-the-kth-smallest-sum-of-a-matrix-with-sorted-rows/) | Heap, Matrix | Time: O(n), Space: O(n) | Hard |
| 1488 | [Avoid Flood in The City](https://leetcode.com/problems/avoid-flood-in-the-city/) | Heap, HashMap | Time: O(n), Space: O(n) | Medium |
| 1500 | [Design a File Sharing System](https://leetcode.com/problems/design-a-file-sharing-system/) | Design, Hash Table, Data Stream | – | Medium |
| 1851 | [📓 Minimum Interval to Include Each Query](../leetcode/1851.ipynb) | <span title="Answer the queries from small to large, keep the started intervals in a heap by size, and throw away ended ones only when they reach the top.">Sorted Queries and a Heap</span> | Time: O(n log n + q log q), Space: O(n + q) | Hard |

## Linked List

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 2 | [📓 Add Two Numbers](../leetcode/0002.ipynb) | <span title="Walk two linked-list digits simultaneously, carrying the overflow to the next position.">Iterative Addition</span> | Time: O(max(m, n)), Space: O(max(m, n)) | Medium |
| 19 | [📓 Remove Nth Node From End of List](../leetcode/0019.ipynb) | <span title="Single left-to-right scan with two pointers; no second pass needed.">One-Pass Two Pointers</span> | Time: O(n), Space: O(1) | Medium |
| 21 | [📓 Merge Two Sorted Lists](../leetcode/0021.ipynb) | Linked List | Time: O(m+n), Space: O(1) | Easy |
| 24 | [📓 Swap Nodes in Pairs](../leetcode/0024.ipynb) | Linked List | Time: O(n), Space: O(1) | Medium |
| 25 | [📓 Reverse Nodes in k-Group](../leetcode/0025.ipynb) | Linked List | Time: O(n), Space: O(1) | Hard |
| 61 | [📓 Rotate List](../leetcode/0061.ipynb) | Linked List | Time: O(n), Space: O(1) | Medium |
| 82 | [📓 Remove Duplicates from Sorted List II](../leetcode/0082.ipynb) | Linked List | Time: O(n), Space: O(1) | Medium |
| 83 | [📓 Remove Duplicates from Sorted List](../leetcode/0083.ipynb) | Linked List | Time: O(n), Space: O(1) | Easy |
| 86 | [📓 Partition List](../leetcode/0086.ipynb) | Linked List | Time: O(n), Space: O(1) | Medium |
| 92 | [📓 Reverse Linked List II](../leetcode/0092.ipynb) | Linked List | Time: O(n), Space: O(1) | Medium |
| 109 | [📓 Convert Sorted List to Binary Search Tree](../leetcode/0109.ipynb) | Linked List, Tree | Time: O(n log n), Space: O(log n) | Medium |
| 138 | [📓 Copy List with Random Pointer](../leetcode/0138.ipynb) | Linked List | Time: O(n), Space: O(n) | Medium |
| 141 | [📓 Linked List Cycle](../leetcode/0141.ipynb) | Linked List | Time: O(n), Space: O(1) | Easy |
| 142 | [📓 Linked List Cycle II](../leetcode/0142.ipynb) | Linked List, Floyd's Cycle Detection | Time: O(n), Space: O(1) | Medium |
| 143 | [📓 Reorder List](../leetcode/0143.ipynb) | Linked List | Time: O(n), Space: O(1) | Medium |
| 147 | [📓 Insertion Sort List](../leetcode/0147.ipynb) | Linked List | Time: O(n²), Space: O(1) | Medium |
| 148 | [📓 Sort List](../leetcode/0148.ipynb) | Linked List, Merge Sort | Time: O(n log n), Space: O(log n) | Medium |
| 160 | [📓 Intersection of Two Linked Lists](../leetcode/0160.ipynb) | Linked List | Time: O(m+n), Space: O(1) | Easy |
| 203 | [📓 Remove Linked List Elements](../leetcode/0203.ipynb) | Linked List | Time: O(n), Space: O(1) | Easy |
| 206 | [📓 Reverse Linked List](../leetcode/0206.ipynb) | Linked List | Time: O(n), Space: O(1) | Easy |
| 234 | [📓 Palindrome Linked List](../leetcode/0234.ipynb) | Linked List, Stack | Time: O(n), Space: O(1) | Easy |
| 237 | [📓 Delete Node in a Linked List](../leetcode/0237.ipynb) | Linked List | Time: O(1), Space: O(1) | Medium |
| 328 | [📓 Odd Even Linked List](../leetcode/0328.ipynb) | <span title="Odd and even nodes take turns, so each pointer skips its neighbour, and the saved even chain goes behind the odd one.">Link Past the Neighbour</span> | Time: O(n), Space: O(1) | Medium |
| 369 | [📓 Plus One Linked List](../leetcode/0369.ipynb) | <span title="A carry only runs through the 9s at the end, so the digit before them is the only one that goes up.">Last Digit That Isn't a 9</span> | Time: O(n), Space: O(1) | Medium |
| 382 | [📓 Linked List Random Node](../leetcode/0382.ipynb) | <span title="The k-th node takes over with a chance of 1 in k, so the pick is fair for everything seen so far, and nobody has to know the length.">Reservoir Sampling, One Walk</span> | Time: O(n), Space: O(1) | Medium |
| 430 | [📓 Flatten a Multilevel Doubly Linked List](../leetcode/0430.ipynb) | <span title="The rest of the list goes straight behind the end of the child list, so nothing has to be remembered for later.">Splice Each Child List In</span> | Time: O(n), Space: O(1) | Medium |
| 445 | [📓 Add Two Numbers II](../leetcode/0445.ipynb) | <span title="Two stacks hand the digits back from right to left, which is the order in which we add.">Two Stacks</span> | Time: O(n + m), Space: O(n + m) | Medium |
| 707 | [📓 Design Linked List](../leetcode/0707.ipynb) | <span title="A dummy at each end gives every node two neighbours, so adding and deleting have no special cases.">Two Arrows, Two Dummies</span> | Time: O(n), Space: O(n) | Medium |
| 708 | [Insert into a Sorted Circular Linked List](https://leetcode.com/problems/insert-into-a-sorted-circular-linked-list/) | Linked List | Time: O(n), Space: O(1) | Medium |
| 725 | [📓 Split Linked List in Parts](../leetcode/0725.ipynb) | <span title="One walk gives the length, a division gives every size, and the second walk cuts the list at the right places.">Count, Divide, Cut</span> | Time: O(n + k), Space: O(1) | Medium |
| 817 | [Linked List Components](https://leetcode.com/problems/linked-list-components/) | Linked List, Hash Set | Time: O(n), Space: O(n) | Medium |
| 876 | [Middle of the Linked List](https://leetcode.com/problems/middle-of-the-linked-list/) | Linked List, Two Pointers | Time: O(n), Space: O(1) | Easy |
| 1171 | [Remove Zero Sum Consecutive Nodes from Linked List](https://leetcode.com/problems/remove-zero-sum-consecutive-nodes-from-linked-list/) | Linked List, HashMap | Time: O(n), Space: O(n) | Medium |
| 1206 | [Design Skiplist](https://leetcode.com/problems/design-skiplist/) | Design, Linked List | – | Hard |
| 1290 | [Convert Binary Number in a Linked List to Integer](https://leetcode.com/problems/convert-binary-number-in-a-linked-list-to-integer/) | Linked List, Math | Time: O(n), Space: O(n) | Easy |
| 1474 | [Delete N Nodes After M Nodes of a Linked List](https://leetcode.com/problems/delete-n-nodes-after-m-nodes-of-a-linked-list/) | Linked List, Simulation | Time: O(n), Space: O(n) | Easy |

## Math & Geometry

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 7 | [📓 Reverse Integer](../leetcode/0007.ipynb) | <span title="Extract digits with mod 10 and integer division; reassemble or compare without converting to string.">Math Digit Extraction</span> | Time: O(log n), Space: O(1) | Medium |
| 9 | [📓 Palindrome Number](../leetcode/0009.ipynb) | <span title="Reverse the second half of the digits and compare to the first half to detect palindromes.">Reverse Half the Number</span> | Time: O(log n), Space: O(1) | Easy |
| 12 | [📓 Integer to Roman](../leetcode/0012.ipynb) | <span title="Map each Roman symbol to its value; subtract when a smaller symbol precedes a larger one.">Greedy Symbol Table</span> | Time: O(1), Space: O(1) | Medium |
| 13 | [📓 Roman to Integer](../leetcode/0013.ipynb) | <span title="Scan left-to-right; look one position ahead to decide whether to add or subtract the current symbol.">Left-to-Right Lookahead</span> | Time: O(n), Space: O(1) | Easy |
| 29 | [📓 Divide Two Integers](../leetcode/0029.ipynb) | Math | Time: O(log² q), Space: O(1) | Medium |
| 50 | [📓 Pow(x, n)](../leetcode/0050.ipynb) | Math | Time: O(log n), Space: O(1) | Medium |
| 60 | [📓 Permutation Sequence](../leetcode/0060.ipynb) | <span title="Decode k into the k-th permutation one digit at a time using factorial number system quotients.">Factorial Number System</span> | Time: O(n²), Space: O(n) | Hard |
| 65 | [📓 Valid Number](../leetcode/0065.ipynb) | Math, String | Time: O(n), Space: O(1) | Hard |
| 69 | [📓 Sqrt(x)](../leetcode/0069.ipynb) | Math | Time: O(log x), Space: O(1) | Easy |
| 149 | [📓 Max Points on a Line](../leetcode/0149.ipynb) | Geometry, Hash Map | Time: O(n²), Space: O(n) | Hard |
| 166 | [📓 Fraction to Recurring Decimal](../leetcode/0166.ipynb) | Math, String | Time: O(L), Space: O(L) | Medium |
| 168 | [📓 Excel Sheet Column Title](../leetcode/0168.ipynb) | Math | Time: O(log₂₆ n), Space: O(log₂₆ n) | Easy |
| 171 | [📓 Excel Sheet Column Number](../leetcode/0171.ipynb) | Math | Time: O(n), Space: O(1) | Easy |
| 172 | [📓 Factorial Trailing Zeroes](../leetcode/0172.ipynb) | Math | Time: O(log n), Space: O(1) | Medium |
| 204 | [📓 Count Primes](../leetcode/0204.ipynb) | Sieve of Eratosthenes | Time: O(n log log n), Space: O(n) | Medium |
| 223 | [📓 Rectangle Area](../leetcode/0223.ipynb) | Geometry | Time: O(1), Space: O(1) | Medium |
| 231 | [📓 Power of Two](../leetcode/0231.ipynb) | Math | Time: O(1), Space: O(1) | Easy |
| 233 | [📓 Number of Digit One](../leetcode/0233.ipynb) | Math | Time: O(log n), Space: O(1) | Hard |
| 258 | [📓 Add Digits](../leetcode/0258.ipynb) | Math | Time: O(1), Space: O(1) | Easy |
| 263 | [📓 Ugly Number](../leetcode/0263.ipynb) | Math | Time: O(log n), Space: O(1) | Easy |
| 273 | [📓 Integer to English Words](../leetcode/0273.ipynb) | Math | Time: O(d), Space: O(d) | Hard |
| 292 | [Nim Game](https://leetcode.com/problems/nim-game/) | Game Theory | Time: O(1), Space: O(1) | Easy |
| 296 | [📓 Best Meeting Point](../leetcode/0296.ipynb) | <span title="Rows and columns can be solved separately, and on a line the total distance is smallest at the median, with as many friends on one side as on the other.">Middle Friend per Direction</span> | Time: O(m·n), Space: O(m·n) | Hard |
| 319 | [📓 Bulb Switcher](../leetcode/0319.ipynb) | <span title="The rounds that flip a bulb come in pairs and cancel out, except in a square number, where one round is its own partner.">Count the Square Numbers</span> | Time: O(√n), Space: O(1) | Medium |
| 326 | [Power of Three](https://leetcode.com/problems/power-of-three/) | Math | Time: O(log n), Space: O(1) | Easy |
| 335 | [📓 Self Crossing](../leetcode/0335.ipynb) | <span title="The path is a spiral. A new line can only hit the line three, four or five before it, and comparing a few lengths is enough to find out.">Check Three, Four and Five Back</span> | Time: O(n), Space: O(1) | Hard |
| 342 | [Power of Four](https://leetcode.com/problems/power-of-four/) | Math | Time: O(1), Space: O(1) | Easy |
| 357 | [📓 Count Numbers with Unique Digits](../leetcode/0357.ipynb) | <span title="It doesn&#x27;t matter which digits are used up, only how many, so the choices for each place can be multiplied.">Multiply the Choices</span> | Time: O(n), Space: O(1) | Medium |
| 365 | [📓 Water and Jug Problem](../leetcode/0365.ipynb) | <span title="Every amount in the jugs is a multiple of the greatest common divisor, and every multiple that fits can be reached.">Greatest Common Divisor</span> | Time: O(log min(x, y)), Space: O(1) | Medium |
| 372 | [📓 Super Pow](../leetcode/0372.ipynb) | <span title="Another digit makes the exponent ten times as large plus the digit, so the old result goes to the power of 10, times a to the digit.">One Exponent Digit at a Time</span> | Time: O(n), Space: O(1) | Medium |
| 384 | [📓 Shuffle an Array](../leetcode/0384.ipynb) | <span title="Each position draws from the numbers that are left, so there are n! runs, exactly one for each order.">Fisher-Yates Shuffle on a Copy</span> | Time: O(n), Space: O(n) | Medium |
| 390 | [📓 Elimination Game](../leetcode/0390.ipynb) | <span title="The numbers that are left stay evenly spaced, so the first one, the gap and the count describe the whole row, and each round halves the count.">Follow the First Number</span> | Time: O(log n), Space: O(1) | Medium |
| 396 | [📓 Rotate Function](../leetcode/0396.ipynb) | <span title="One rotation makes every number count once more, and the last one falls from factor n to 0, so each score comes from the one before it in constant time.">Update the Score per Rotation</span> | Time: O(n), Space: O(1) | Medium |
| 400 | [📓 Nth Digit](../leetcode/0400.ipynb) | <span title="Numbers of the same length form groups whose sizes can be calculated, so whole groups are skipped, and a division finds the number in the last one.">Skip Groups by Length</span> | Time: O(log n), Space: O(1) | Medium |
| 405 | [Convert a Number to Hexadecimal](https://leetcode.com/problems/convert-a-number-to-hexadecimal/) | Math | Time: O(1), Space: O(1) | Easy |
| 412 | [Fizz Buzz](https://leetcode.com/problems/fizz-buzz/) | Math | Time: O(n), Space: O(1) | Easy |
| 453 | [📓 Minimum Moves to Equal Array Elements](../leetcode/0453.ipynb) | <span title="Raising all but one changes the differences exactly like lowering that one, so every number just comes down to the smallest.">Come Down to the Smallest</span> | Time: O(n), Space: O(1) | Medium |
| 458 | [📓 Poor Pigs](../leetcode/0458.ipynb) | <span title="A pig can die after any round or survive, so each pig multiplies the number of buckets you can tell apart by rounds + 1.">Multiply by Rounds + 1 per Pig</span> | Time: O(log n), Space: O(1) | Hard |
| 462 | [📓 Minimum Moves to Equal Array Elements II](../leetcode/0462.ipynb) | <span title="The smallest and the largest number need exactly their distance, wherever they meet in between, and every inner pair fits inside.">Sort and Pair Up the Ends</span> | Time: O(n log n), Space: O(n) | Medium |
| 469 | [📓 Convex Polygon](../leetcode/0469.ipynb) | <span title="Without a dent, you always turn the same way. The sign of the cross product shows the direction in whole numbers.">Same Turn at Every Corner</span> | Time: O(n), Space: O(1) | Medium |
| 470 | [📓 Implement Rand10() Using Rand7()](../leetcode/0470.ipynb) | <span title="Two rolls pick one of 49 equally likely squares, 40 of them are shared out four to a number, and the other nine mean rolling again.">Two Rolls, 49 Equal Squares</span> | Time: O(1), Space: O(1) | Medium |
| 478 | [📓 Generate Random Point in a Circle](../leetcode/0478.ipynb) | <span title="A random angle fixes the direction, and the square root of a random share of the area gives the distance, because there&#x27;s more room farther out.">Random Angle, Square-Root Distance</span> | Time: O(1), Space: O(1) | Medium |
| 479 | [📓 Largest Palindrome Product](../leetcode/0479.ipynb) | <span title="Palindromes are built from the largest downward, and since 11 divides each of them, only multiples of 11 have to be tried as a factor.">Palindromes Down, Multiples of 11</span> | Time: O(10^n), Space: O(1) | Hard |
| 492 | [Construct the Rectangle](https://leetcode.com/problems/construct-the-rectangle/) | Math | Time: O(n), Space: O(1) | Easy |
| 497 | [Random Point in Non-overlapping Rectangles](https://leetcode.com/problems/random-point-in-non-overlapping-rectangles/) | Random | Time: O(1), Space: O(n) | Medium |
| 504 | [Base 7](https://leetcode.com/problems/base-7/) | Math | Time: O(n), Space: O(n) | Easy |
| 507 | [Perfect Number](https://leetcode.com/problems/perfect-number/) | Math | Time: O(n), Space: O(n) | Easy |
| 537 | [📓 Complex Number Multiplication](../leetcode/0537.ipynb) | <span title="There&#x27;s always exactly one plus between the two parts, so one split gives four whole numbers, and four products give the result.">Split at the Plus</span> | Time: O(1), Space: O(1) | Medium |
| 553 | [Optimal Division](https://leetcode.com/problems/optimal-division/) | Math | Time: O(n), Space: O(n) | Medium |
| 558 | [Logical OR of Two Binary Grids Represented as Quad-Trees](https://leetcode.com/problems/logical-or-of-two-binary-grids-represented-as-quad-trees/) | Math | Time: O(1), Space: O(1) | Medium |
| 564 | [Find the Closest Palindrome](https://leetcode.com/problems/find-the-closest-palindrome/) | Math | Time: O(n), Space: O(1) | Hard |
| 587 | [Erect the Fence](https://leetcode.com/problems/erect-the-fence/) | Geometry | Time: O(n log n), Space: O(n) | Hard |
| 592 | [Fraction Addition and Subtraction](https://leetcode.com/problems/fraction-addition-and-subtraction/) | Math, String | Time: O(n), Space: O(1) | Medium |
| 593 | [Valid Square](https://leetcode.com/problems/valid-square/) | Geometry | Time: O(1), Space: O(1) | Medium |
| 625 | [Minimum Factorization](https://leetcode.com/problems/minimum-factorization/) | Math | Time: O(n), Space: O(1) | Medium |
| 640 | [Solve the Equation](https://leetcode.com/problems/solve-the-equation/) | Math | Time: O(n), Space: O(1) | Medium |
| 660 | [Remove 9](https://leetcode.com/problems/remove-9/) | Math | Time: O(log n), Space: O(1) | Hard |
| 672 | [Bulb Switcher II](https://leetcode.com/problems/bulb-switcher-ii/) | Math | Time: O(1), Space: O(1) | Medium |
| 681 | [Next Closest Time](https://leetcode.com/problems/next-closest-time/) | Math | Time: O(1), Space: O(1) | Medium |
| 728 | [Self Dividing Numbers](https://leetcode.com/problems/self-dividing-numbers/) | Math | Time: O(n), Space: O(1) | Easy |
| 738 | [Monotone Increasing Digits](https://leetcode.com/problems/monotone-increasing-digits/) | Math | Time: O(n), Space: O(1) | Medium |
| 754 | [Reach a Number](https://leetcode.com/problems/reach-a-number/) | Math | Time: O(n), Space: O(1) | Medium |
| 780 | [Reaching Points](https://leetcode.com/problems/reaching-points/) | Math | Time: O(log n), Space: O(1) | Hard |
| 788 | [Rotated Digits](https://leetcode.com/problems/rotated-digits/) | Math | Time: O(n), Space: O(1) | Medium |
| 789 | [Escape The Ghosts](https://leetcode.com/problems/escape-the-ghosts/) | Math | Time: O(1), Space: O(1) | Medium |
| 806 | [Number of Lines To Write String](https://leetcode.com/problems/number-of-lines-to-write-string/) | Math, Array | Time: O(n), Space: O(1) | Easy |
| 810 | [Chalkboard XOR Game](https://leetcode.com/problems/chalkboard-xor-game/) | Game Theory | Time: O(n), Space: O(1) | Hard |
| 812 | [Largest Triangle Area](https://leetcode.com/problems/largest-triangle-area/) | Geometry, Math | Time: O(1), Space: O(1) | Easy |
| 828 | [Count Unique Characters of All Substrings of a Given String](https://leetcode.com/problems/count-unique-characters-of-all-substrings-of-a-given-string/) | Math, Sliding Window | Time: O(n²), Space: O(1) | Hard |
| 829 | [Consecutive Numbers Sum](https://leetcode.com/problems/consecutive-numbers-sum/) | Math | Time: O(n), Space: O(1) | Hard |
| 836 | [Rectangle Overlap](https://leetcode.com/problems/rectangle-overlap/) | Geometry, Math | Time: O(1), Space: O(1) | Easy |
| 858 | [Mirror Reflection](https://leetcode.com/problems/mirror-reflection/) | Math | Time: O(1), Space: O(1) | Medium |
| 866 | [Prime Palindrome](https://leetcode.com/problems/prime-palindrome/) | Math, Prime | Time: O(n), Space: O(1) | Medium |
| 869 | [Reordered Power of 2](https://leetcode.com/problems/reordered-power-of-2/) | Math | Time: O(n), Space: O(1) | Medium |
| 883 | [Projection Area of 3D Shapes](https://leetcode.com/problems/projection-area-of-3d-shapes/) | Math, Simulation | Time: O(n²), Space: O(1) | Easy |
| 892 | [Surface Area of 3D Shapes](https://leetcode.com/problems/surface-area-of-3d-shapes/) | Math, Geometry | Time: O(n²), Space: O(1) | Easy |
| 906 | [Super Palindromes](https://leetcode.com/problems/super-palindromes/) | Math | Time: O(n), Space: O(1) | Hard |
| 908 | [Smallest Range I](https://leetcode.com/problems/smallest-range-i/) | Math | Time: O(n), Space: O(1) | Easy |
| 910 | [Smallest Range II](https://leetcode.com/problems/smallest-range-ii/) | Math | Time: O(n log n), Space: O(1) | Medium |
| 949 | [Largest Time for Given Digits](https://leetcode.com/problems/largest-time-for-given-digits/) | Math | Time: O(1), Space: O(1) | Medium |
| 964 | [Least Operators to Express Number](https://leetcode.com/problems/least-operators-to-express-number/) | Math | Time: O(log n), Space: O(1) | Hard |
| 970 | [Powerful Integers](https://leetcode.com/problems/powerful-integers/) | Math | Time: O(log n), Space: O(1) | Medium |
| 972 | [Equal Rational Numbers](https://leetcode.com/problems/equal-rational-numbers/) | Math | Time: O(1), Space: O(1) | Hard |
| 991 | [Broken Calculator](https://leetcode.com/problems/broken-calculator/) | Math | Time: O(log n), Space: O(1) | Medium |
| 999 | [Available Captures for Rook](https://leetcode.com/problems/available-captures-for-rook/) | Math | Time: O(1), Space: O(1) | Easy |
| 1006 | [Clumsy Factorial](https://leetcode.com/problems/clumsy-factorial/) | Math | Time: O(log n), Space: O(1) | Medium |
| 1012 | [Numbers With Repeated Digits](https://leetcode.com/problems/numbers-with-repeated-digits/) | Math | Time: O(log n), Space: O(1) | Hard |
| 1015 | [Smallest Integer Divisible by K](https://leetcode.com/problems/smallest-integer-divisible-by-k/) | Math, Hash Table | Time: O(n), Space: O(1) | Medium |
| 1017 | [Convert to Base -2](https://leetcode.com/problems/convert-to-base-2/) | Math | Time: O(log n), Space: O(1) | Medium |
| 1025 | [Divisor Game](https://leetcode.com/problems/divisor-game/) | Math | Time: O(log n), Space: O(1) | Easy |
| 1033 | [Moving Stones Until Consecutive](https://leetcode.com/problems/moving-stones-until-consecutive/) | Math | Time: O(1), Space: O(1) | Medium |
| 1037 | [Valid Boomerang](https://leetcode.com/problems/valid-boomerang/) | Math, Geometry | Time: O(1), Space: O(1) | Easy |
| 1056 | [Confusing Number](https://leetcode.com/problems/confusing-number/) | Math, Simulation | Time: O(1), Space: O(1) | Easy |
| 1058 | [Minimize Rounding Error to Meet Target](https://leetcode.com/problems/minimize-rounding-error-to-meet-target/) | Math, Simulation | Time: O(n), Space: O(1) | Medium |
| 1071 | [Greatest Common Divisor of Strings](https://leetcode.com/problems/greatest-common-divisor-of-strings/) | Math, String | Time: O(n), Space: O(1) | Easy |
| 1073 | [Adding Two Negabinary Numbers](https://leetcode.com/problems/adding-two-negabinary-numbers/) | Math, Array | Time: O(n), Space: O(n) | Medium |
| 1085 | [Sum of Digits in the Minimum Number](https://leetcode.com/problems/sum-of-digits-in-the-minimum-number/) | Math, String | Time: O(1), Space: O(1) | Easy |
| 1093 | [Statistics from a Large Sample](https://leetcode.com/problems/statistics-from-a-large-sample/) | Array, Math, Probability and Statistics | – | Medium |
| 1103 | [Distribute Candies to People](https://leetcode.com/problems/distribute-candies-to-people/) | Math, Simulation | Time: O(n), Space: O(1) | Easy |
| 1118 | [Number of Days in a Month](https://leetcode.com/problems/number-of-days-in-a-month/) | Math, Array | Time: O(1), Space: O(1) | Easy |
| 1131 | [Maximum of Absolute Value Expression](https://leetcode.com/problems/maximum-of-absolute-value-expression/) | Math, Array | Time: O(n), Space: O(1) | Medium |
| 1134 | [Armstrong Number](https://leetcode.com/problems/armstrong-number/) | Math | Time: O(n), Space: O(1) | Easy |
| 1154 | [Day of the Year](https://leetcode.com/problems/day-of-the-year/) | Integer, Array | Time: O(n), Space: O(n) | Easy |
| 1175 | [Prime Arrangements](https://leetcode.com/problems/prime-arrangements/) | Math, Factorization | Time: O(n), Space: O(n) | Easy |
| 1185 | [Day of the Week](https://leetcode.com/problems/day-of-the-week/) | Integer | Time: O(n), Space: O(n) | Easy |
| 1217 | [Minimum Cost to Move Chips to The Same Position](https://leetcode.com/problems/minimum-cost-to-move-chips-to-the-same-position/) | Math | Time: O(n), Space: O(n) | Easy |
| 1227 | [Airplane Seat Assignment Probability](https://leetcode.com/problems/airplane-seat-assignment-probability/) | Probability, Simulation | Time: O(n), Space: O(n) | Medium |
| 1228 | [Missing Number In Arithmetic Progression](https://leetcode.com/problems/missing-number-in-arithmetic-progression/) | Math | Time: O(n), Space: O(n) | Easy |
| 1232 | [📓 Check If It Is a Straight Line](../leetcode/1232.ipynb) | <span title="Fix a reference direction vector; verify each subsequent point via integer cross product to avoid floating-point division.">Cross Product</span> | Time: O(n), Space: O(1) | Easy |
| 1250 | [Check If It Is a Good Array](https://leetcode.com/problems/check-if-it-is-a-good-array/) | Math, GCD | Time: O(n), Space: O(n) | Hard |
| 1266 | [📓 Minimum Time Visiting All Points](../leetcode/1266.ipynb) | <span title="Chebyshev distance max(\|dx\|, \|dy\|) between consecutive points; diagonal moves handle both axes simultaneously.">Chebyshev Distance</span> | Time: O(n), Space: O(1) | Easy |
| 1271 | [Hexspeak](https://leetcode.com/problems/hexspeak/) | Math, String | Time: O(n), Space: O(n) | Easy |
| 1276 | [Number of Burgers with No Waste of Ingredients](https://leetcode.com/problems/number-of-burgers-with-no-waste-of-ingredients/) | Math | Time: O(n), Space: O(n) | Medium |
| 1281 | [Subtract the Product and Sum of Digits of an Integer](https://leetcode.com/problems/subtract-the-product-and-sum-of-digits-of-an-integer/) | Math | Time: O(n), Space: O(n) | Easy |
| 1291 | [Sequential Digits](https://leetcode.com/problems/sequential-digits/) | Math, String | Time: O(n), Space: O(n) | Medium |
| 1295 | [Find Numbers with Even Number of Digits](https://leetcode.com/problems/find-numbers-with-even-number-of-digits/) | Math, Array | Time: O(n), Space: O(n) | Easy |
| 1317 | [Convert Integer to the Sum of Two No-Zero Integers](https://leetcode.com/problems/convert-integer-to-the-sum-of-two-no-zero-integers/) | Math | Time: O(n), Space: O(n) | Easy |
| 1323 | [Maximum 69 Number](https://leetcode.com/problems/maximum-69-number/) | Math | Time: O(n), Space: O(n) | Easy |
| 1344 | [Angle Between Hands of a Clock](https://leetcode.com/problems/angle-between-hands-of-a-clock/) | Math | Time: O(n), Space: O(n) | Medium |
| 1360 | [Number of Days Between Two Dates](https://leetcode.com/problems/number-of-days-between-two-dates/) | Math | Time: O(n), Space: O(n) | Easy |
| 1362 | [Closest Divisors](https://leetcode.com/problems/closest-divisors/) | Math | Time: O(n), Space: O(n) | Medium |
| 1390 | [Four Divisors](https://leetcode.com/problems/four-divisors/) | Math | Time: O(n), Space: O(n) | Medium |
| 1401 | [📓 Circle and Rectangle Overlapping](../leetcode/1401.ipynb) | <span title="Clamp the circle&#x27;s centre to the rectangle bounds; overlap iff squared distance to the nearest point &lt;= r^2.">Clamped Distance</span> | Time: O(1), Space: O(1) | Medium |
| 1413 | [Minimum Value to Get Positive Step by Step Sum](https://leetcode.com/problems/minimum-value-to-get-positive-step-by-step-sum/) | Math, Greedy | Time: O(n), Space: O(n) | Easy |
| 1432 | [Max Difference You Can Get From Changing an Integer](https://leetcode.com/problems/max-difference-you-can-get-from-changing-an-integer/) | Math, Greedy | Time: O(n), Space: O(n) | Medium |
| 1447 | [Simplified Fractions](https://leetcode.com/problems/simplified-fractions/) | Math, HashSet | Time: O(n), Space: O(n) | Medium |
| 1453 | [📓 Maximum Number of Darts Inside of a Circular Dartboard](../leetcode/1453.ipynb) | <span title="For each pair of darts, compute two circle centers of radius r; count darts inside each candidate center.">Geometry</span> | Time: O(n³), Space: O(1) | Hard |
| 1467 | [Probability of a Two Boxes Having The Same Number of Distinct Balls](https://leetcode.com/problems/probability-of-a-two-boxes-having-the-same-number-of-distinct-balls/) | Math, Simulation | Time: O(n), Space: O(n) | Hard |
| 1492 | [The kth Factor of n](https://leetcode.com/problems/the-kth-factor-of-n/) | Math, Array | Time: O(n), Space: O(n) | Medium |

## Prefix Sum & Range Query

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 238 | [📓 Product of Array Except Self](../leetcode/0238.ipynb) | Array | Time: O(n), Space: O(1) | Medium |
| 303 | [Range Sum Query - Immutable](https://leetcode.com/problems/range-sum-query-immutable/) | Prefix Sum Array | Time: O(1), Space: O(n) | Easy |
| 304 | [📓 Range Sum Query 2D - Immutable](../leetcode/0304.ipynb) | <span title="Precompute rectangle sums so any submatrix query is answered in O(1) with inclusion-exclusion.">2D Prefix Sum</span> | Time: O(m·n), Space: O(1) | Medium |
| 307 | [📓 Range Sum Query - Mutable](../leetcode/0307.ipynb) | <span title="Each number is in only a few blocks, and every sum from the start is made of only a few blocks, so updates and sums are both quick.">Fenwick Tree of Block Sums</span> | Time: O(log n), Space: O(n) | Medium |
| 308 | [📓 Range Sum Query 2D - Mutable](../leetcode/0308.ipynb) | <span title="Fenwick tree extended to a 2D grid; update and query in O(log m · log n) per operation.">2D Binary Indexed Tree</span> | Time: O(log m·log n), Space: O(log m·log n) | Medium |
| 315 | [📓 Count of Smaller Numbers After Self](../leetcode/0315.ipynb) | <span title="Fenwick tree: update index i with i += i &amp; -i; prefix-query with i -= i &amp; -i. O(log n) per op.">Binary Indexed Tree</span> | Time: O(n log n), Space: O(n) | Hard |
| 325 | [📓 Maximum Size Subarray Sum Equals k](../leetcode/0325.ipynb) | <span title="If the running total was k less at some earlier position, the numbers since then add up to k, and the first such position gives the longest piece.">First Position of Each Total</span> | Time: O(n), Space: O(n) | Medium |
| 327 | [📓 Count of Range Sum](../leetcode/0327.ipynb) | <span title="Merge sort to count inversions or range sums; binary search for the split boundary.">Binary Search, Merge Sort</span> | Time: O(n log n), Space: O(n) | Hard |
| 363 | [📓 Max Sum of Rectangle No Larger Than K](../leetcode/0363.ipynb) | Segment Tree, Binary Search | Time: O(n²·m log m), Space: O(m) | Hard |
| 370 | [📓 Range Addition](../leetcode/0370.ipynb) | <span title="An update changes the values only at its start and right after its end, so two notes are enough, and a running total turns the notes into values.">Note Only the Changes</span> | Time: O(n + u), Space: O(n) | Medium |
| 437 | [📓 Path Sum III](../leetcode/0437.ipynb) | <span title="A path&#x27;s sum is one running total minus an earlier one, so one lookup per node finds every path that ends there.">Running Totals on the Way Down</span> | Time: O(n), Space: O(n) | Medium |
| 493 | [📓 Reverse Pairs](../leetcode/0493.ipynb) | <span title="Fenwick tree: update index i with i += i &amp; -i; prefix-query with i -= i &amp; -i. O(log n) per op.">Binary Indexed Tree</span> | Time: O(n log n), Space: O(n) | Hard |
| 523 | [📓 Continuous Subarray Sum](../leetcode/0523.ipynb) | <span title="If the running total has the same remainder twice, the numbers in between add up to a multiple of k.">First Position of Each Remainder</span> | Time: O(n), Space: O(min(n,k)) | Medium |
| 525 | [📓 Contiguous Array](../leetcode/0525.ipynb) | <span title="Count a 1 as plus 1 and a 0 as minus 1: if the running total comes back to a value, the piece in between is even.">First Position of Each Balance</span> | Time: O(n), Space: O(n) | Medium |
| 560 | [📓 Subarray Sum Equals K](../leetcode/0560.ipynb) | Array, Hash Map | Time: O(n), Space: O(n) | Medium |
| 699 | [Falling Squares](https://leetcode.com/problems/falling-squares/) | Segment Tree | Time: O(n log n), Space: O(n) | Hard |
| 724 | [📓 Find Pivot Index](../leetcode/0724.ipynb) | <span title="Compute total sum once; at each index derive rightSum = totalSum − leftSum − nums[i] in O(1).">Prefix Sum</span> | Time: O(n), Space: O(1) | Easy |
| 732 | [My Calendar III](https://leetcode.com/problems/my-calendar-iii/) | Segment Tree | Time: O(log n), Space: O(n) | Hard |
| 798 | [Smallest Rotation with Highest Score](https://leetcode.com/problems/smallest-rotation-with-highest-score/) | Sliding Window, Greedy | Time: O(n), Space: O(n) | Hard |
| 850 | [Rectangle Area II](https://leetcode.com/problems/rectangle-area-ii/) | Segment Tree, Geometry | Time: O(n log n), Space: O(n) | Hard |
| 974 | [📓 Subarray Sums Divisible by K](../leetcode/0974.ipynb) | Prefix Sum + Hash Map | Time: O(n), Space: O(k) | Medium |
| 1013 | [📓 Partition Array Into Three Parts With Equal Sum](../leetcode/1013.ipynb) | <span title="Compute total sum divided by 3, then scan left-to-right counting how many times the running sum hits each target multiple.">Array, Prefix Sum</span> | Time: O(n), Space: O(1) | Easy |
| 1074 | [📓 Number of Submatrices That Sum to Target](../leetcode/1074.ipynb) | <span title="2D prefix sums for rectangle totals combined with a hash map to count target-sum submatrices.">2D Prefix Sum + Hash Map</span> | Time: O(m²·n), Space: O(n) | Hard |
| 1094 | [📓 Car Pooling](../leetcode/1094.ipynb) | <span title="Apply passenger deltas at trip endpoints in a difference array; prefix-sum scan detects capacity violations.">Difference Array</span> | Time: O(n + L), Space: O(L) | Medium |
| 1109 | [📓 Corporate Flight Bookings](../leetcode/1109.ipynb) | <span title="Mark +seats at booking start and -seats one past the end; a single prefix-sum pass yields per-flight counts.">Difference Array</span> | Time: O(n + m), Space: O(n) | Medium |
| 1177 | [Can Make Palindrome from Substring](https://leetcode.com/problems/can-make-palindrome-from-substring/) | String, HashMap | Time: O(n), Space: O(n) | Medium |
| 1292 | [Maximum Side Length of a Square with Sum Less than or Equal to Threshold](https://leetcode.com/problems/maximum-side-length-of-a-square-with-sum-less-than-or-equal-to-threshold/) | Matrix, Sliding Window | Time: O(n), Space: O(n) | Medium |
| 1314 | [📓 Matrix Block Sum](../leetcode/1314.ipynb) | <span title="Precompute rectangle sums so any submatrix query is answered in O(1) with inclusion-exclusion.">2D Prefix Sum</span> | Time: O(m·n), Space: O(m·n) | Medium |
| 1352 | [📓 Product of the Last K Numbers](../leetcode/1352.ipynb) | Prefix Products | Time: O(1), Space: O(n) | Medium |
| 1480 | [📓 Running Sum of 1d Array](../leetcode/1480.ipynb) | <span title="Add each element&#x27;s left neighbor cumulatively in one forward pass, turning the array into its own prefix sum.">Prefix Sum In-Place</span> | Time: O(n), Space: O(1) | Easy |

## SQL & Shell

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 175 | [📓 Combine Two Tables](../leetcode/0175.ipynb) | SQL | – | Easy |
| 176 | [📓 Second Highest Salary](../leetcode/0176.ipynb) | SQL | – | Medium |
| 177 | [📓 Nth Highest Salary](../leetcode/0177.ipynb) | SQL | – | Medium |
| 178 | [📓 Rank Scores](../leetcode/0178.ipynb) | SQL | – | Medium |
| 180 | [📓 Consecutive Numbers](../leetcode/0180.ipynb) | SQL | – | Medium |
| 181 | [📓 Employees Earning More Than Their Managers](../leetcode/0181.ipynb) | SQL | – | Easy |
| 182 | [📓 Duplicate Emails](../leetcode/0182.ipynb) | SQL | – | Easy |
| 183 | [📓 Customers Who Never Order](../leetcode/0183.ipynb) | SQL | – | Easy |
| 184 | [📓 Department Highest Salary](../leetcode/0184.ipynb) | SQL | – | Medium |
| 185 | [📓 Department Top Three Salaries](../leetcode/0185.ipynb) | SQL | – | Hard |
| 192 | [📓 Word Frequency](../leetcode/0192.ipynb) | SQL | – | Medium |
| 193 | [📓 Valid Phone Numbers](../leetcode/0193.ipynb) | Regex | Time: O(n), Space: O(1) | Easy |
| 194 | [📓 Transpose File](../leetcode/0194.ipynb) | File I/O | Time: O(n·m), Space: O(n·m) | Medium |
| 195 | [📓 Tenth Line](../leetcode/0195.ipynb) | File I/O | Time: O(n), Space: O(1) | Easy |
| 196 | [📓 Delete Duplicate Emails](../leetcode/0196.ipynb) | SQL | – | Easy |
| 197 | [📓 Rising Temperature](../leetcode/0197.ipynb) | SQL | – | Easy |
| 262 | [📓 Trips and Users](../leetcode/0262.ipynb) | SQL | – | Hard |
| 511 | [Game Play Analysis I](https://leetcode.com/problems/game-play-analysis-i/) | SQL | Time: O(n), Space: O(n) | Easy |
| 512 | [Game Play Analysis II](https://leetcode.com/problems/game-play-analysis-ii/) | SQL | Time: O(n), Space: O(n) | Easy |
| 534 | [Game Play Analysis III](https://leetcode.com/problems/game-play-analysis-iii/) | SQL | Time: O(n), Space: O(n) | Medium |
| 550 | [Game Play Analysis IV](https://leetcode.com/problems/game-play-analysis-iv/) | SQL | Time: O(n), Space: O(n) | Medium |
| 569 | [Median Employee Salary](https://leetcode.com/problems/median-employee-salary/) | SQL | Time: O(n log n), Space: O(n) | Hard |
| 570 | [Managers with at Least 5 Direct Reports](https://leetcode.com/problems/managers-with-at-least-5-direct-reports/) | SQL | – | Medium |
| 571 | [Find Median Given Frequency of Numbers](https://leetcode.com/problems/find-median-given-frequency-of-numbers/) | SQL | Time: O(n log n), Space: O(n) | Hard |
| 574 | [Winning Candidate](https://leetcode.com/problems/winning-candidate/) | SQL | Time: O(n), Space: O(n) | Medium |
| 577 | [Employee Bonus](https://leetcode.com/problems/employee-bonus/) | SQL | – | Easy |
| 578 | [Get Highest Answer Rate Question](https://leetcode.com/problems/get-highest-answer-rate-question/) | SQL | – | Medium |
| 579 | [Find Cumulative Salary of an Employee](https://leetcode.com/problems/find-cumulative-salary-of-an-employee/) | SQL | – | Hard |
| 580 | [Count Student Number in Departments](https://leetcode.com/problems/count-student-number-in-departments/) | SQL | – | Medium |
| 584 | [Find Customer Referee](https://leetcode.com/problems/find-customer-referee/) | SQL | – | Easy |
| 585 | [Investments in 2016](https://leetcode.com/problems/investments-in-2016/) | SQL | – | Medium |
| 586 | [Customer Placing the Largest Number of Orders](https://leetcode.com/problems/customer-placing-the-largest-number-of-orders/) | SQL | – | Easy |
| 595 | [Big Countries](https://leetcode.com/problems/big-countries/) | SQL | – | Easy |
| 596 | [Classes With at Least 5 Students](https://leetcode.com/problems/classes-with-at-least-5-students/) | SQL | – | Easy |
| 597 | [Friend Requests I Overall Acceptance Rate](https://leetcode.com/problems/friend-requests-i-overall-acceptance-rate/) | SQL | – | Easy |
| 601 | [Human Traffic of Stadium](https://leetcode.com/problems/human-traffic-of-stadium/) | SQL | Time: O(n), Space: O(1) | Hard |
| 602 | [Friend Requests II Who Has the Most Friends](https://leetcode.com/problems/friend-requests-ii-who-has-the-most-friends/) | SQL | Time: O(n), Space: O(n) | Medium |
| 603 | [Consecutive Available Seats](https://leetcode.com/problems/consecutive-available-seats/) | SQL | Time: O(n), Space: O(1) | Easy |
| 607 | [Sales Person](https://leetcode.com/problems/sales-person/) | SQL | – | Easy |
| 608 | [Tree Node](https://leetcode.com/problems/tree-node/) | SQL | Time: O(n), Space: O(n) | Medium |
| 610 | [Triangle Judgement](https://leetcode.com/problems/triangle-judgement/) | SQL | – | Easy |
| 612 | [Shortest Distance in a Plane](https://leetcode.com/problems/shortest-distance-in-a-plane/) | SQL, Closest Pair of Points | – | Medium |
| 613 | [Shortest Distance in a Line](https://leetcode.com/problems/shortest-distance-in-a-line/) | SQL, Closest Pair of Points | – | Easy |
| 614 | [Second Degree Follower](https://leetcode.com/problems/second-degree-follower/) | SQL | – | Medium |
| 615 | [Average Salary Departments VS Company](https://leetcode.com/problems/average-salary-departments-vs-company/) | SQL | Time: O(n), Space: O(1) | Hard |
| 618 | [Students Report By Geography](https://leetcode.com/problems/students-report-by-geography/) | SQL | – | Hard |
| 619 | [Biggest Single Number](https://leetcode.com/problems/biggest-single-number/) | SQL | – | Easy |
| 620 | [Not Boring Movies](https://leetcode.com/problems/not-boring-movies/) | SQL | – | Easy |
| 626 | [Exchange Seats](https://leetcode.com/problems/exchange-seats/) | SQL | – | Medium |
| 627 | [Swap Sex of Employees](https://leetcode.com/problems/swap-sex-of-employees/) | SQL | – | Easy |
| 1045 | [Customers Who Bought All Products](https://leetcode.com/problems/customers-who-bought-all-products/) | SQL | – | Medium |
| 1050 | [Actors and Directors Who Cooperated At Least Three Times](https://leetcode.com/problems/actors-and-directors-who-cooperated-at-least-three-times/) | SQL | – | Easy |
| 1068 | [Product Sales Analysis I](https://leetcode.com/problems/product-sales-analysis-i/) | SQL | – | Easy |
| 1069 | [Product Sales Analysis II](https://leetcode.com/problems/product-sales-analysis-ii/) | SQL | – | Easy |
| 1070 | [Product Sales Analysis III](https://leetcode.com/problems/product-sales-analysis-iii/) | SQL | – | Medium |
| 1075 | [Project Employees I](https://leetcode.com/problems/project-employees-i/) | SQL | Time: O(n), Space: O(n) | Easy |
| 1076 | [📓 Project Employees II](../leetcode/1076.ipynb) | <span title="Group employees by project, find the maximum count, then return all projects tied at that count.">Aggregation JOIN</span> | Time: O(n log n), Space: O(n) | Easy |
| 1077 | [Project Employees III](https://leetcode.com/problems/project-employees-iii/) | SQL | – | Medium |
| 1082 | [Sales Analysis I](https://leetcode.com/problems/sales-analysis-i/) | SQL | – | Easy |
| 1083 | [Sales Analysis II](https://leetcode.com/problems/sales-analysis-ii/) | SQL | – | Easy |
| 1084 | [Sales Analysis III](https://leetcode.com/problems/sales-analysis-iii/) | SQL | – | Easy |
| 1097 | [Game Play Analysis V](https://leetcode.com/problems/game-play-analysis-v/) | SQL | – | Hard |
| 1098 | [Unpopular Books](https://leetcode.com/problems/unpopular-books/) | SQL | – | Medium |
| 1107 | [New Users Daily Count](https://leetcode.com/problems/new-users-daily-count/) | SQL | – | Medium |
| 1112 | [Highest Grade For Each Student](https://leetcode.com/problems/highest-grade-for-each-student/) | SQL | – | Medium |
| 1113 | [Reported Posts](https://leetcode.com/problems/reported-posts/) | SQL | – | Easy |
| 1126 | [Active Businesses](https://leetcode.com/problems/active-businesses/) | SQL | Time: O(n), Space: O(n) | Medium |
| 1127 | [User Purchase Platform](https://leetcode.com/problems/user-purchase-platform/) | SQL | – | Hard |
| 1132 | [Reported Posts II](https://leetcode.com/problems/reported-posts-ii/) | SQL | – | Medium |
| 1141 | [User Activity for the Past 30 Days I](https://leetcode.com/problems/user-activity-for-the-past-30-days-i/) | SQL | – | Easy |
| 1142 | [User Activity for the Past 30 Days II](https://leetcode.com/problems/user-activity-for-the-past-30-days-ii/) | SQL | – | Easy |
| 1148 | [Article Views I](https://leetcode.com/problems/article-views-i/) | SQL | – | Easy |
| 1149 | [Article Views II](https://leetcode.com/problems/article-views-ii/) | SQL | – | Medium |
| 1158 | [Market Analysis I](https://leetcode.com/problems/market-analysis-i/) | SQL | Time: O(n), Space: O(n) | Medium |
| 1159 | [Market Analysis II](https://leetcode.com/problems/market-analysis-ii/) | SQL | Time: O(n), Space: O(n) | Hard |
| 1164 | [Product Price at a Given Date](https://leetcode.com/problems/product-price-at-a-given-date/) | SQL | Time: O(n), Space: O(n) | Medium |
| 1173 | [Immediate Food Delivery I](https://leetcode.com/problems/immediate-food-delivery-i/) | SQL | Time: O(n), Space: O(n) | Easy |
| 1174 | [Immediate Food Delivery II](https://leetcode.com/problems/immediate-food-delivery-ii/) | SQL | Time: O(n), Space: O(n) | Medium |
| 1179 | [Reformat Department Table](https://leetcode.com/problems/reformat-department-table/) | SQL | – | Easy |
| 1193 | [Monthly Transactions I](https://leetcode.com/problems/monthly-transactions-i/) | SQL | – | Medium |
| 1194 | [Tournament Winners](https://leetcode.com/problems/tournament-winners/) | SQL | – | Hard |
| 1204 | [Last Person to Fit in the Bus](https://leetcode.com/problems/last-person-to-fit-in-the-bus/) | SQL | – | Medium |
| 1205 | [Monthly Transactions II](https://leetcode.com/problems/monthly-transactions-ii/) | SQL | – | Medium |
| 1211 | [Queries Quality and Percentage](https://leetcode.com/problems/queries-quality-and-percentage/) | SQL | – | Easy |
| 1212 | [Team Scores in Football Tournament](https://leetcode.com/problems/team-scores-in-football-tournament/) | SQL | – | Medium |
| 1225 | [Report Contiguous Dates](https://leetcode.com/problems/report-contiguous-dates/) | SQL | – | Hard |
| 1241 | [Number of Comments per Post](https://leetcode.com/problems/number-of-comments-per-post/) | SQL | – | Easy |
| 1251 | [Average Selling Price](https://leetcode.com/problems/average-selling-price/) | SQL | Time: O(n), Space: O(n) | Easy |
| 1264 | [Page Recommendations](https://leetcode.com/problems/page-recommendations/) | SQL | Time: O(n), Space: O(n) | Medium |
| 1270 | [All People Report to the Given Manager](https://leetcode.com/problems/all-people-report-to-the-given-manager/) | SQL | – | Medium |
| 1280 | [Students and Examinations](https://leetcode.com/problems/students-and-examinations/) | SQL | – | Easy |
| 1285 | [Find the Start and End Number of Continuous Ranges](https://leetcode.com/problems/find-the-start-and-end-number-of-continuous-ranges/) | SQL | – | Medium |
| 1294 | [📓 Weather Type in Each Country](../leetcode/1294.ipynb) | <span title="Join Countries with November Day rows, average weather_state per country, then classify by threshold.">Aggregation JOIN</span> | Time: O(n + m), Space: O(n) | Easy |
| 1303 | [📓 Find the Team Size](../leetcode/1303.ipynb) | <span title="Build a frequency map of team sizes in one pass, then look up each employee&#x27;s team count directly.">Group Count with Hash Map</span> | Time: O(n), Space: O(n) | Easy |
| 1308 | [Running Total for Different Genders](https://leetcode.com/problems/running-total-for-different-genders/) | SQL | – | Medium |
| 1321 | [Restaurant Growth](https://leetcode.com/problems/restaurant-growth/) | SQL | Time: O(n), Space: O(n) | Medium |
| 1322 | [Ads Performance](https://leetcode.com/problems/ads-performance/) | SQL | – | Easy |
| 1327 | [List the Products Ordered in a Period](https://leetcode.com/problems/list-the-products-ordered-in-a-period/) | SQL | – | Easy |
| 1336 | [Number of Transactions per Visit](https://leetcode.com/problems/number-of-transactions-per-visit/) | SQL | – | Hard |
| 1341 | [📓 Movie Rating](../leetcode/1341.ipynb) | <span title="Aggregate user rating counts and Feb-2020 movie sums in one pass, then pick the top entries from each map.">Dual Hash Map</span> | Time: O(n), Space: O(n) | Medium |
| 1350 | [Students With Invalid Departments](https://leetcode.com/problems/students-with-invalid-departments/) | SQL | – | Easy |
| 1355 | [Activity Participants](https://leetcode.com/problems/activity-participants/) | SQL | – | Medium |
| 1364 | [Number of Trusted Contacts of a Customer](https://leetcode.com/problems/number-of-trusted-contacts-of-a-customer/) | SQL | – | Medium |
| 1369 | [Get the Second Most Recent Activity](https://leetcode.com/problems/get-the-second-most-recent-activity/) | SQL | – | Hard |
| 1378 | [Replace Employee ID With The Unique Identifier](https://leetcode.com/problems/replace-employee-id-with-the-unique-identifier/) | SQL | – | Easy |
| 1384 | [Total Sales Amount by Year](https://leetcode.com/problems/total-sales-amount-by-year/) | SQL | – | Hard |
| 1393 | [Capital GainLoss](https://leetcode.com/problems/capital-gainloss/) | SQL | Time: O(n), Space: O(n) | Medium |
| 1398 | [Customers Who Bought Products A and B but Not C](https://leetcode.com/problems/customers-who-bought-products-a-and-b-but-not-c/) | SQL | – | Medium |
| 1407 | [Top Travellers](https://leetcode.com/problems/top-travellers/) | SQL | – | Easy |
| 1412 | [Find the Quiet Students in All Exams](https://leetcode.com/problems/find-the-quiet-students-in-all-exams/) | SQL | – | Hard |
| 1421 | [NPV Queries](https://leetcode.com/problems/npv-queries/) | SQL | – | Easy |
| 1435 | [Create a Session Bar Chart](https://leetcode.com/problems/create-a-session-bar-chart/) | SQL | – | Easy |
| 1440 | [Evaluate Boolean Expression](https://leetcode.com/problems/evaluate-boolean-expression/) | SQL | Time: O(n), Space: O(n) | Medium |
| 1445 | [Apples & Oranges](https://leetcode.com/problems/apples-oranges/) | SQL | – | Medium |
| 1454 | [Active Users](https://leetcode.com/problems/active-users/) | SQL | – | Medium |
| 1459 | [Rectangles Area](https://leetcode.com/problems/rectangles-area/) | SQL | – | Medium |
| 1468 | [Calculate Salaries](https://leetcode.com/problems/calculate-salaries/) | SQL | – | Medium |
| 1479 | [Sales by Day of the Week](https://leetcode.com/problems/sales-by-day-of-the-week/) | SQL | – | Hard |
| 1484 | [Group Sold Products By The Date](https://leetcode.com/problems/group-sold-products-by-the-date/) | SQL | – | Easy |
| 1495 | [Friendly Movies Streamed Last Month](https://leetcode.com/problems/friendly-movies-streamed-last-month/) | SQL | – | Easy |

## Sliding Window

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 3 | [📓 Longest Substring Without Repeating Characters](../leetcode/0003.ipynb) | <span title="Expand/shrink a window tracking character frequencies in a hash map to satisfy a constraint.">Sliding Window with HashMap</span> | Time: O(n), Space: O(min(n, m)) | Medium |
| 30 | [📓 Substring with Concatenation of All Words](../leetcode/0030.ipynb) | Hash Map, Sliding Window | Time: O(n·k + m·k), Space: O(m·k) | Hard |
| 76 | [📓 Minimum Window Substring](../leetcode/0076.ipynb) | Hash Map, Sliding Window | Time: O(m + n), Space: O(k) | Hard |
| 159 | [📓 Longest Substring with At Most Two Distinct Characters](../leetcode/0159.ipynb) | Sliding Window | Time: O(n), Space: O(1) | Medium |
| 209 | [📓 Minimum Size Subarray Sum](../leetcode/0209.ipynb) | Sliding Window | Time: O(n), Space: O(1) | Medium |
| 340 | [📓 Longest Substring with At Most K Distinct Characters](../leetcode/0340.ipynb) | Sliding Window | Time: O(n), Space: O(k) | Medium |
| 424 | [📓 Longest Repeating Character Replacement](../leetcode/0424.ipynb) | <span title="The window only grows when a letter&#x27;s count breaks the record; otherwise it moves along.">Sliding Window with a Record</span> | Time: O(n), Space: O(1) | Medium |
| 438 | [📓 Find All Anagrams in a String](../leetcode/0438.ipynb) | <span title="A window as long as p moves over s, and whenever no letter is missing, its first position is an answer.">Fixed Window, One Missing Number</span> | Time: O(m + n), Space: O(1) | Medium |
| 487 | [Max Consecutive Ones II](https://leetcode.com/problems/max-consecutive-ones-ii/) | Sliding Window | Time: O(n), Space: O(1) | Medium |
| 567 | [📓 Permutation in String](../leetcode/0567.ipynb) | <span title="A window as long as s1 moves over s2, and one number says how many letters are still missing.">Fixed Window, One Missing Number</span> | Time: O(m + n), Space: O(1) | Medium |
| 643 | [📓 Maximum Average Subarray I](../leetcode/0643.ipynb) | Array | Time: O(n), Space: O(1) | Easy |
| 683 | [K Empty Slots](https://leetcode.com/problems/k-empty-slots/) | Array, Sliding Window | Time: O(n), Space: O(1) | Hard |
| 713 | [📓 Subarray Product Less Than K](../leetcode/0713.ipynb) | <span title="The window is the longest good piece that ends here, and each shorter one with the same end is good too.">Window Length Counts the Pieces</span> | Time: O(n), Space: O(1) | Medium |
| 727 | [📓 Minimum Window Subsequence](../leetcode/0727.ipynb) | Sliding Window, Two Pointer | Time: O(m·n), Space: O(1) | Hard |
| 795 | [Number of Subarrays with Bounded Maximum](https://leetcode.com/problems/number-of-subarrays-with-bounded-maximum/) | Sliding Window, Two Pointers | Time: O(n), Space: O(1) | Medium |
| 904 | [📓 Fruit Into Baskets](../leetcode/0904.ipynb) | <span title="When a third kind comes in, items leave on the left until one kind is gone, so the window is always the longest that fits.">Window with at Most Two Kinds</span> | Time: O(n), Space: O(1) | Medium |
| 930 | [📓 Binary Subarrays With Sum](../leetcode/0930.ipynb) | <span title="Pieces with at most a given number of 1s are easy to count with a window, and the difference of two such counts is the pieces with exactly the goal.">At Most Goal, Minus One Less</span> | Time: O(n), Space: O(1) | Medium |
| 978 | [Longest Turbulent Subarray](https://leetcode.com/problems/longest-turbulent-subarray/) | Two Pointers, Sliding Window | Time: O(n), Space: O(1) | Medium |
| 992 | [📓 Subarrays with K Different Integers](../leetcode/0992.ipynb) | <span title="The starts with exactly k kinds lie between the left edges of two windows, one with at most k kinds and one with fewer than k.">One Pass, Two Left Edges</span> | Time: O(n), Space: O(n) | Hard |
| 995 | [Minimum Number of K Consecutive Bit Flips](https://leetcode.com/problems/minimum-number-of-k-consecutive-bit-flips/) | Greedy, Sliding Window | Time: O(n), Space: O(1) | Hard |
| 1004 | [📓 Max Consecutive Ones III](../leetcode/1004.ipynb) | <span title="Nothing gets flipped: the longest piece with at most k zeros is the answer, and a window finds it in one pass.">Window with at Most k Zeros</span> | Time: O(n), Space: O(1) | Medium |
| 1040 | [Moving Stones Until Consecutive II](https://leetcode.com/problems/moving-stones-until-consecutive-ii/) | Array, Math, Sorting | – | Medium |
| 1052 | [Grumpy Bookstore Owner](https://leetcode.com/problems/grumpy-bookstore-owner/) | Sliding Window, Greedy | Time: O(n), Space: O(1) | Medium |
| 1100 | [Find K-Length Substrings With No Repeated Characters](https://leetcode.com/problems/find-k-length-substrings-with-no-repeated-characters/) | Hash Table, String, Sliding Window | – | Medium |
| 1151 | [📓 Minimum Swaps to Group All 1's Together](../leetcode/1151.ipynb) | <span title="The 1s end up in a block as long as their number, and each 0 in that place costs one swap, so look for the window with the most 1s.">Window as Wide as the 1s</span> | Time: O(n), Space: O(1) | Medium |
| 1176 | [📓 Diet Plan Performance](../leetcode/1176.ipynb) | <span title="Compute the first k-day window sum once, then slide by adding the incoming day and subtracting the outgoing day.">Sliding Window</span> | Time: O(n), Space: O(1) | Easy |
| 1208 | [📓 Get Equal Substrings Within Budget](../leetcode/1208.ipynb) | <span title="Prices are never negative, so when a window gets too expensive, its start is useless for every later end and can leave for good.">Window Within the Budget</span> | Time: O(n), Space: O(1) | Medium |
| 1234 | [Replace the Substring for Balanced String](https://leetcode.com/problems/replace-the-substring-for-balanced-string/) | Sliding Window, String | Time: O(n), Space: O(n) | Medium |
| 1248 | [📓 Count Number of Nice Subarrays](../leetcode/1248.ipynb) | <span title="The number of good starts is only counted again when an odd number comes in, and even numbers reuse it.">Window That Remembers Good Starts</span> | Time: O(n), Space: O(1) | Medium |
| 1297 | [Maximum Number of Occurrences of a Substring](https://leetcode.com/problems/maximum-number-of-occurrences-of-a-substring/) | HashMap, Sliding Window | Time: O(n), Space: O(n) | Medium |
| 1343 | [Number of Sub-arrays of Size K and Average Greater than or Equal to Threshold](https://leetcode.com/problems/number-of-sub-arrays-of-size-k-and-average-greater-than-or-equal-to-threshold/) | Sliding Window, Array | Time: O(n), Space: O(n) | Medium |
| 1358 | [Number of Substrings Containing All Three Characters](https://leetcode.com/problems/number-of-substrings-containing-all-three-characters/) | Sliding Window, HashMap | Time: O(n), Space: O(n) | Medium |
| 1423 | [📓 Maximum Points You Can Obtain from Cards](../leetcode/1423.ipynb) | <span title="The order doesn&#x27;t matter, only how many cards come from each side, so start with all from the left and trade one card at a time.">Swap Left Cards for Right Cards</span> | Time: O(k), Space: O(1) | Medium |
| 1438 | [📓 Longest Continuous Subarray With Absolute Diff Less Than or Equal to Limit](../leetcode/1438.ipynb) | <span title="Only the largest and the smallest number matter, and two deques always have them at their fronts.">Window with Two Monotonic Deques</span> | Time: O(n), Space: O(n) | Medium |
| 1456 | [📓 Maximum Number of Vowels in a Substring of Given Length](../leetcode/1456.ipynb) | <span title="When a window of k letters moves on by one, only the letter that comes in and the one that leaves can change the count.">Fixed Window, Running Vowel Count</span> | Time: O(n), Space: O(1) | Medium |
| 1461 | [Check If a String Contains All Binary Codes of Size K](https://leetcode.com/problems/check-if-a-string-contains-all-binary-codes-of-size-k/) | HashSet, Sliding Window | Time: O(n), Space: O(n) | Medium |
| 1477 | [📓 Find Two Non-overlapping Sub-arrays Each With Target Sum](../leetcode/1477.ipynb) | <span title="Sliding window finds all target-sum subarrays; a prefix-min array stores the shortest left-side window for O(1) pairing.">Sliding Window + Prefix Min</span> | Time: O(n), Space: O(n) | Medium |
| 1493 | [📓 Longest Subarray of 1's After Deleting One Element](../leetcode/1493.ipynb) | <span title="Expand a window allowing at most one zero; shrink from the left when a second zero appears, answer is window size minus one.">Array, Sliding Window</span> | Time: O(n), Space: O(1) | Medium |
| 2444 | [📓 Count Subarrays With Fixed Bounds](../leetcode/2444.ipynb) | Sliding Window | Time: O(n), Space: O(1) | Hard |

## Sorting & Intervals

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 56 | [📓 Merge Intervals](../leetcode/0056.ipynb) | Sorting | Time: O(n log n), Space: O(1) | Medium |
| 57 | [📓 Insert Interval](../leetcode/0057.ipynb) | Sorting | Time: O(n), Space: O(n) | Medium |
| 164 | [📓 Maximum Gap](../leetcode/0164.ipynb) | Sorting | Time: O(n), Space: O(n) | Medium |
| 179 | [📓 Largest Number](../leetcode/0179.ipynb) | Sorting | Time: O(n log n·k), Space: O(n·k) | Medium |
| 220 | [📓 Contains Duplicate III](../leetcode/0220.ipynb) | Bucket Sort | Time: O(n), Space: O(min(n, k)) | Hard |
| 252 | [📓 Meeting Rooms](../leetcode/0252.ipynb) | Greedy | Time: O(n log n), Space: O(1) | Easy |
| 253 | [📓 Meeting Rooms II](../leetcode/0253.ipynb) | <span title="Sort the start times and the end times apart, then walk both: a start before the earliest end needs another room.">Two Sorted Lists</span> | Time: O(n log n), Space: O(n) | Medium |
| 274 | [📓 H-Index](../leetcode/0274.ipynb) | Sorting | Time: O(n), Space: O(n) | Medium |
| 324 | [📓 Wiggle Sort II](../leetcode/0324.ipynb) | <span title="Deal the numbers from large to small, first to all peaks and then to all valleys. That keeps equal numbers as far apart as possible.">Count, Then Deal From the Top</span> | Time: O(n + V), Space: O(V) | Medium |
| 352 | [📓 Data Stream as Disjoint Intervals](../leetcode/0352.ipynb) | <span title="A new number can only touch the range just before it and the range just after it, so the finished summary can be kept all the time.">Sorted Ranges, Two Neighbours</span> | Time: O(k), Space: O(k) | Hard |
| 414 | [Third Maximum Number](https://leetcode.com/problems/third-maximum-number/) | Sorting | Time: O(n log n), Space: O(1) | Easy |
| 435 | [📓 Non-overlapping Intervals](../leetcode/0435.ipynb) | <span title="Keep the interval that ends first, because it leaves the most room, and count the ones that start before the last kept end.">Earliest End First</span> | Time: O(n log n), Space: O(1) | Medium |
| 452 | [📓 Minimum Number of Arrows to Burst Balloons](../leetcode/0452.ipynb) | <span title="The balloon that ends first needs an arrow, and at its right end that arrow reaches the most others.">Shoot at the Earliest End</span> | Time: O(n log n), Space: O(1) | Medium |
| 506 | [Relative Ranks](https://leetcode.com/problems/relative-ranks/) | Sorting | Time: O(n), Space: O(n) | Easy |
| 561 | [📓 Array Partition](../leetcode/0561.ipynb) | Array | Time: O(n log n), Space: O(1) | Easy |
| 646 | [Maximum Length of Pair Chain](https://leetcode.com/problems/maximum-length-of-pair-chain/) | Greedy, Sorting | Time: O(n log n), Space: O(1) | Medium |
| 715 | [Range Module](https://leetcode.com/problems/range-module/) | Interval | Time: O(n), Space: O(n) | Hard |
| 729 | [📓 My Calendar I](../leetcode/0729.ipynb) | <span title="Keep the bookings sorted, binary search for where the new one belongs, and check only its two neighbours.">Sorted List + Binary Search</span> | Time: O(log n), Space: O(n) | Medium |
| 731 | [📓 My Calendar II](../leetcode/0731.ipynb) | <span title="Add 1 where a booking starts and take 1 away where it ends. Reading the times in order gives how many overlap at once.">Count the Changes</span> | Time: O(n), Space: O(n) | Medium |
| 757 | [Set Intersection Size At Least Two](https://leetcode.com/problems/set-intersection-size-at-least-two/) | Greedy, Sorting | Time: O(n log n), Space: O(n) | Hard |
| 759 | [Employee Free Time](https://leetcode.com/problems/employee-free-time/) | Interval, Priority Queue | Time: O(n log n), Space: O(n) | Hard |
| 791 | [Custom Sort String](https://leetcode.com/problems/custom-sort-string/) | Sorting, Hash Map | Time: O(n log n), Space: O(n) | Medium |
| 853 | [📓 Car Fleet](../leetcode/0853.ipynb) | <span title="From front to back, a car starts a new fleet only if it would arrive later than the fleet ahead.">Sort, Remember the Last Fleet</span> | Time: O(n log n), Space: O(n) | Medium |
| 857 | [Minimum Cost to Hire K Workers](https://leetcode.com/problems/minimum-cost-to-hire-k-workers/) | Sorting, Greedy | Time: O(n log n), Space: O(n) | Hard |
| 870 | [Advantage Shuffle](https://leetcode.com/problems/advantage-shuffle/) | Sorting, Two Pointers | Time: O(n log n), Space: O(n) | Medium |
| 891 | [Sum of Subsequence Widths](https://leetcode.com/problems/sum-of-subsequence-widths/) | Sorting, Math | Time: O(n log n), Space: O(n) | Hard |
| 912 | [Sort an Array](https://leetcode.com/problems/sort-an-array/) | Sorting, Quick Sort | Time: O(n log n), Space: O(1) | Medium |
| 937 | [Reorder Data in Log Files](https://leetcode.com/problems/reorder-data-in-log-files/) | Sorting, String | Time: O(n log n), Space: O(1) | Medium |
| 969 | [Pancake Sorting](https://leetcode.com/problems/pancake-sorting/) | Sorting, Stack | Time: O(n²), Space: O(n) | Medium |
| 1051 | [Height Checker](https://leetcode.com/problems/height-checker/) | Sorting | Time: O(n log n), Space: O(1) | Easy |
| 1086 | [📓 High Five](../leetcode/1086.ipynb) | <span title="Sort by (id asc, score desc), then take the first 5 scores per student in one linear pass">Sort + Group</span> | Time: O(n log n), Space: O(n) | Easy |
| 1122 | [Relative Sort Array](https://leetcode.com/problems/relative-sort-array/) | Sorting, Hash Map | Time: O(n log n), Space: O(n) | Easy |
| 1200 | [Minimum Absolute Difference](https://leetcode.com/problems/minimum-absolute-difference/) | Sorting, Array | Time: O(n), Space: O(n) | Easy |
| 1229 | [Meeting Scheduler](https://leetcode.com/problems/meeting-scheduler/) | Interval, Sorting | Time: O(n), Space: O(n) | Medium |
| 1233 | [📓 Remove Sub-Folders from the Filesystem](../leetcode/1233.ipynb) | <span title="Sort the folders, so a parent comes right before its sub-folders. Skip one that starts with the last folder kept plus a slash.">Sort, Compare with the Last Kept</span> | Time: O(n log n·L), Space: O(n) | Medium |
| 1272 | [Remove Interval](https://leetcode.com/problems/remove-interval/) | Array | – | Medium |
| 1288 | [📓 Remove Covered Intervals](../leetcode/1288.ipynb) | <span title="Sorted by start, everything that could cover an interval comes before it, so only the furthest end so far matters.">Sort, Remember the Furthest End</span> | Time: O(n log n), Space: O(1) | Medium |
| 1331 | [Rank Transform of an Array](https://leetcode.com/problems/rank-transform-of-an-array/) | Sorting, HashMap | Time: O(n), Space: O(n) | Easy |
| 1337 | [The K Weakest Rows in a Matrix](https://leetcode.com/problems/the-k-weakest-rows-in-a-matrix/) | Sorting, Array | Time: O(n), Space: O(n) | Easy |
| 1356 | [📓 Sort Integers by The Number of 1 Bits](../leetcode/1356.ipynb) | <span title="Precompute popcount for each element once, then sort by (popcount, value) as a composite key.">Precomputed Popcount + Stable Sort</span> | Time: O(n log n), Space: O(n) | Easy |
| 1363 | [Largest Multiple of Three](https://leetcode.com/problems/largest-multiple-of-three/) | Sorting, Array | Time: O(n), Space: O(n) | Hard |
| 1365 | [How Many Numbers Are Smaller Than the Current Number](https://leetcode.com/problems/how-many-numbers-are-smaller-than-the-current-number/) | Sorting, Array | Time: O(n), Space: O(n) | Easy |
| 1366 | [Rank Teams by Votes](https://leetcode.com/problems/rank-teams-by-votes/) | Sorting, HashMap | Time: O(n), Space: O(n) | Medium |
| 1370 | [Increasing Decreasing String](https://leetcode.com/problems/increasing-decreasing-string/) | Sorting, String | Time: O(n), Space: O(n) | Easy |
| 1385 | [Find the Distance Value Between Two Arrays](https://leetcode.com/problems/find-the-distance-value-between-two-arrays/) | Sorting, Binary Search | Time: O(n), Space: O(n) | Easy |
| 1403 | [Minimum Subsequence in Non-Increasing Order](https://leetcode.com/problems/minimum-subsequence-in-non-increasing-order/) | Sorting, Array | Time: O(n), Space: O(n) | Easy |
| 1433 | [Check If a String Can Break Another String](https://leetcode.com/problems/check-if-a-string-can-break-another-string/) | Sorting, String | Time: O(n), Space: O(n) | Medium |
| 1460 | [📓 Make Two Arrays Equal by Reversing Subarrays](../leetcode/1460.ipynb) | <span title="Sort both arrays; any permutation is reachable via reversals, so equality of sorted forms implies transformability.">Array, Sorting</span> | Time: O(n log n), Space: O(1) | Easy |
| 1464 | [Maximum Product of Two Elements in an Array](https://leetcode.com/problems/maximum-product-of-two-elements-in-an-array/) | Sorting, Array | Time: O(n), Space: O(n) | Easy |
| 1465 | [Maximum Area of a Piece of Cake After Horizontal and Vertical Cuts](https://leetcode.com/problems/maximum-area-of-a-piece-of-cake-after-horizontal-and-vertical-cuts/) | Sorting, Math | Time: O(n), Space: O(n) | Medium |

## Stack & Queue

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 20 | [📓 Valid Parentheses](../leetcode/0020.ipynb) | <span title="LIFO structure; push on open events, pop and process on close events.">Stack</span> | Time: O(n), Space: O(n) | Easy |
| 32 | [📓 Longest Valid Parentheses](../leetcode/0032.ipynb) | Stack, Dynamic Programming | Time: O(n), Space: O(n) | Hard |
| 71 | [📓 Simplify Path](../leetcode/0071.ipynb) | Stack | Time: O(n), Space: O(n) | Medium |
| 84 | [📓 Largest Rectangle in Histogram](../leetcode/0084.ipynb) | Stack | Time: O(n), Space: O(n) | Hard |
| 85 | [📓 Maximal Rectangle](../leetcode/0085.ipynb) | <span title="Treat each row as a histogram and use a monotonic stack to find the largest rectangle in O(n) per row.">Histogram Stack</span> | Time: O(m n), Space: O(n) | Hard |
| 150 | [📓 Evaluate Reverse Polish Notation](../leetcode/0150.ipynb) | Stack | Time: O(n), Space: O(n) | Medium |
| 155 | [📓 Min Stack](../leetcode/0155.ipynb) | Stack | Time: O(1), Space: O(n) | Medium |
| 224 | [📓 Basic Calculator](../leetcode/0224.ipynb) | Stack | Time: O(n), Space: O(n) | Hard |
| 225 | [📓 Implement Stack using Queues](../leetcode/0225.ipynb) | Queue, Stack | Time: O(1), Space: O(n) | Easy |
| 227 | [📓 Basic Calculator II](../leetcode/0227.ipynb) | Stack | Time: O(n), Space: O(n) | Medium |
| 232 | [📓 Implement Queue using Stacks](../leetcode/0232.ipynb) | Stack | Time: O(1), Space: O(n) | Easy |
| 239 | [📓 Sliding Window Maximum](../leetcode/0239.ipynb) | Deque | Time: O(n), Space: O(k) | Hard |
| 255 | [📓 Verify Preorder Sequence in Binary Search Tree](../leetcode/0255.ipynb) | <span title="A larger number means the walk turned right, so the last smaller node on the stack becomes a floor that no later number may go below.">Stack Inside the List</span> | Time: O(n), Space: O(1) | Medium |
| 281 | [📓 Zigzag Iterator](../leetcode/0281.ipynb) | <span title="Only lists with something left are in the line, so nobody has to search for the next one.">Lists Standing in Line</span> | Time: O(1), Space: O(k) | Medium |
| 284 | [📓 Peeking Iterator](../leetcode/0284.ipynb) | <span title="The next value is taken out early and held in a variable, so peek only has to show it.">Always One Ahead</span> | Time: O(1), Space: O(1) | Medium |
| 316 | [📓 Remove Duplicate Letters](../leetcode/0316.ipynb) | <span title="A larger letter can leave the stack for a smaller one, but only if it comes again later.">Stack with Last Positions</span> | Time: O(n), Space: O(1) | Medium |
| 341 | [📓 Flatten Nested List Iterator](../leetcode/0341.ipynb) | <span title="The stack holds the lists we&#x27;ve entered, each with the place where we carry on once the inner one is finished.">Stack of Open Lists</span> | Time: O(n), Space: O(d) | Medium |
| 346 | [Moving Average from Data Stream](https://leetcode.com/problems/moving-average-from-data-stream/) | Queue | Time: O(1), Space: O(n) | Easy |
| 353 | [📓 Design Snake Game](../leetcode/0353.ipynb) | <span title="A move changes only the two ends of the snake, so a queue moves it, and a set with the same squares finds a crash in one step.">Queue and Set of Squares</span> | Time: O(1), Space: O(k) | Medium |
| 362 | [📓 Design Hit Counter](../leetcode/0362.ipynb) | <span title="Fixed 300 slots indexed by timestamp % 300; overwrite stale slots on hit() and sum valid slots on getHits().">Circular Buffer</span> | Time: O(1), Space: O(1) | Medium |
| 379 | [📓 Design Phone Directory](../leetcode/0379.ipynb) | <span title="With all the free numbers on a stack, there&#x27;s nothing to search for, and a flag for each number stops it from going out twice.">Stack of Free Numbers</span> | Time: O(1), Space: O(n) | Medium |
| 385 | [📓 Mini Parser](../leetcode/0385.ipynb) | <span title="The last list opened is the first one to close, so a stack always has the right list on top.">Stack of Open Lists</span> | Time: O(n), Space: O(n) | Medium |
| 388 | [📓 Longest Absolute File Path](../leetcode/0388.ipynb) | <span title="The tabs say how many folders are open, so a stack with one length per open folder gives the length of every path in one step.">Stack of Path Lengths</span> | Time: O(n), Space: O(n) | Medium |
| 394 | [📓 Decode String](../leetcode/0394.ipynb) | Stack | Time: O(M), Space: O(M) | Medium |
| 402 | [📓 Remove K Digits](../leetcode/0402.ipynb) | <span title="The front digits decide, so each new digit pushes out the larger ones right before it.">Greedy Monotonic Stack</span> | Time: O(n), Space: O(n) | Medium |
| 456 | [📓 132 Pattern](../leetcode/0456.ipynb) | <span title="Read from the right, the small number comes last, and it only has to be less than the best middle one.">Monotonic Stack from the Right</span> | Time: O(n), Space: O(n) | Medium |
| 496 | [Next Greater Element I](https://leetcode.com/problems/next-greater-element-i/) | Stack | Time: O(n), Space: O(n) | Easy |
| 503 | [📓 Next Greater Element II](../leetcode/0503.ipynb) | <span title="After two laps around the circle, every waiting number has had a full round ahead of it.">Monotonic Stack over Two Laps</span> | Time: O(n), Space: O(n) | Medium |
| 591 | [Tag Validator](https://leetcode.com/problems/tag-validator/) | Stack | Time: O(n), Space: O(n) | Hard |
| 622 | [📓 Design Circular Queue](../leetcode/0622.ipynb) | <span title="The values stay in their slots, only the head moves on, and freed slots are used again after the end of the array.">Ring With Head and Count</span> | Time: O(1), Space: O(k) | Medium |
| 636 | [Exclusive Time of Functions](https://leetcode.com/problems/exclusive-time-of-functions/) | Stack | Time: O(n), Space: O(n) | Medium |
| 641 | [📓 Design Circular Deque](../leetcode/0641.ipynb) | <span title="In a ring there is always a slot before the front, so both ends can grow without moving a single value.">Ring With Front and Count</span> | Time: O(1), Space: O(k) | Medium |
| 649 | [Dota2 Senate](https://leetcode.com/problems/dota2-senate/) | Queue, String | Time: O(n), Space: O(n) | Medium |
| 682 | [Baseball Game](https://leetcode.com/problems/baseball-game/) | Stack | Time: O(n), Space: O(n) | Easy |
| 716 | [📓 Max Stack](../leetcode/0716.ipynb) | <span title="The stack gives the last number and the heap the biggest. What one hands out is noted, and the other drops it when it gets to the top.">Stack, Heap and Tickets</span> | Time: O(log n), Space: O(n) | Hard |
| 735 | [📓 Asteroid Collision](../leetcode/0735.ipynb) | <span title="An asteroid that flies left meets the newest survivor first, so all the crashes happen at the top of a stack.">Stack of Survivors</span> | Time: O(n), Space: O(n) | Medium |
| 736 | [Parse Lisp Expression](https://leetcode.com/problems/parse-lisp-expression/) | Stack | Time: O(n), Space: O(n) | Hard |
| 739 | [📓 Daily Temperatures](../leetcode/0739.ipynb) | <span title="Keep days still waiting for a warmer one on a stack; each new day answers every colder day on top and then joins the stack.">Stack of Waiting Days</span> | Time: O(n), Space: O(n) | Medium |
| 768 | [Max Chunks To Make Sorted II](https://leetcode.com/problems/max-chunks-to-make-sorted-ii/) | Greedy, Stack | Time: O(n), Space: O(n) | Hard |
| 770 | [Basic Calculator IV](https://leetcode.com/problems/basic-calculator-iv/) | Stack, Recursion | Time: O(n), Space: O(n) | Hard |
| 772 | [Basic Calculator III](https://leetcode.com/problems/basic-calculator-iii/) | Stack, Recursion | Time: O(n), Space: O(n) | Hard |
| 844 | [Backspace String Compare](https://leetcode.com/problems/backspace-string-compare/) | Stack, String | Time: O(n), Space: O(n) | Easy |
| 856 | [Score of Parentheses](https://leetcode.com/problems/score-of-parentheses/) | Stack | Time: O(n), Space: O(n) | Medium |
| 862 | [📓 Shortest Subarray with Sum at Least K](../leetcode/0862.ipynb) | <span title="A start with a larger sum before it is useless once a later one has less, so the line stays sorted and only its front matters.">Prefix Sums with a Monotonic Deque</span> | Time: O(n), Space: O(n) | Hard |
| 895 | [📓 Maximum Frequency Stack](../leetcode/0895.ipynb) | <span title="The n-th copy of a number goes on stack n, so the top of the highest stack is the most frequent number that came last.">One Stack per Count</span> | Time: O(1), Space: O(n) | Hard |
| 901 | [📓 Online Stock Span](../leetcode/0901.ipynb) | <span title="Today&#x27;s price swallows the earlier ones that aren&#x27;t higher, together with all the days they cover.">Stack of Prices with Spans</span> | Time: O(1), Space: O(n) | Medium |
| 907 | [📓 Sum of Subarray Minimums](../leetcode/0907.ipynb) | <span title="Every piece ends in one place, and a stack of groups keeps the sum of their minimums up to date.">Running Sum with Grouped Minimums</span> | Time: O(n), Space: O(n) | Medium |
| 921 | [Minimum Add to Make Parentheses Valid](https://leetcode.com/problems/minimum-add-to-make-parentheses-valid/) | Stack, String | Time: O(n), Space: O(1) | Medium |
| 933 | [Number of Recent Calls](https://leetcode.com/problems/number-of-recent-calls/) | Queue | Time: O(1), Space: O(n) | Easy |
| 946 | [📓 Validate Stack Sequences](../leetcode/0946.ipynb) | <span title="If the next number is on top, it has to come off now, so there&#x27;s only one possible move at any moment.">Replay on a Real Stack</span> | Time: O(n), Space: O(n) | Medium |
| 950 | [Reveal Cards In Increasing Order](https://leetcode.com/problems/reveal-cards-in-increasing-order/) | Queue | Time: O(n log n), Space: O(n) | Medium |
| 962 | [Maximum Width Ramp](https://leetcode.com/problems/maximum-width-ramp/) | Stack | Time: O(n), Space: O(n) | Medium |
| 1003 | [Check If Word Is Valid After Substitutions](https://leetcode.com/problems/check-if-word-is-valid-after-substitutions/) | Stack | Time: O(n), Space: O(n) | Medium |
| 1019 | [Next Greater Node In Linked List](https://leetcode.com/problems/next-greater-node-in-linked-list/) | Stack | Time: O(n), Space: O(n) | Medium |
| 1047 | [Remove All Adjacent Duplicates In String](https://leetcode.com/problems/remove-all-adjacent-duplicates-in-string/) | Stack, String | – | Easy |
| 1063 | [Number of Valid Subarrays](https://leetcode.com/problems/number-of-valid-subarrays/) | Monotonic Stack | Time: O(n), Space: O(n) | Hard |
| 1081 | [Smallest Subsequence of Distinct Characters](https://leetcode.com/problems/smallest-subsequence-of-distinct-characters/) | Stack, Greedy, String | – | Medium |
| 1106 | [Parsing A Boolean Expression](https://leetcode.com/problems/parsing-a-boolean-expression/) | Stack, String | Time: O(n), Space: O(n) | Hard |
| 1111 | [Maximum Nesting Depth of Two Valid Parentheses Strings](https://leetcode.com/problems/maximum-nesting-depth-of-two-valid-parentheses-strings/) | Stack, String, Parentheses | – | Medium |
| 1130 | [📓 Minimum Cost Tree From Leaf Values](../leetcode/1130.ipynb) | <span title="Keep a decreasing stack; pair each local-minimum leaf with its smaller neighbour to minimise the parent node cost">Monotonic Stack</span> | Time: O(n), Space: O(n) | Medium |
| 1172 | [Dinner Plate Stacks](https://leetcode.com/problems/dinner-plate-stacks/) | Stack, Priority Queue | Time: O(n), Space: O(n) | Hard |
| 1190 | [Reverse Substrings Between Each Pair of Parentheses](https://leetcode.com/problems/reverse-substrings-between-each-pair-of-parentheses/) | Stack, String | Time: O(n), Space: O(n) | Medium |
| 1209 | [📓 Remove All Adjacent Duplicates in String II](../leetcode/1209.ipynb) | <span title="When a full group vanishes, the one before it is on top again and still knows its count.">Stack of Letters with Counts</span> | Time: O(n), Space: O(n) | Medium |
| 1249 | [📓 Minimum Remove to Make Valid Parentheses](../leetcode/1249.ipynb) | <span title="Keep the positions of the open brackets on a stack, and remove exactly the brackets that never find a partner.">Stack of Open Brackets</span> | Time: O(n), Space: O(n) | Medium |
| 1265 | [Print Immutable Linked List in Reverse](https://leetcode.com/problems/print-immutable-linked-list-in-reverse/) | Stack, Linked List | Time: O(n), Space: O(n) | Medium |
| 1357 | [Apply Discount Every n Orders](https://leetcode.com/problems/apply-discount-every-n-orders/) | Queue, Array | Time: O(n), Space: O(n) | Medium |
| 1381 | [Design a Stack With Increment Operation](https://leetcode.com/problems/design-a-stack-with-increment-operation/) | Stack, Array | Time: O(n), Space: O(n) | Medium |
| 1429 | [First Unique Number](https://leetcode.com/problems/first-unique-number/) | Queue, HashMap | Time: O(n), Space: O(n) | Medium |
| 1441 | [Build an Array With Stack Operations](https://leetcode.com/problems/build-an-array-with-stack-operations/) | Stack, Array | Time: O(n), Space: O(n) | Medium |
| 1472 | [Design Browser History](https://leetcode.com/problems/design-browser-history/) | Stack, Linked List | Time: O(n), Space: O(n) | Medium |
| 1475 | [Final Prices With a Special Discount in a Shop](https://leetcode.com/problems/final-prices-with-a-special-discount-in-a-shop/) | Stack, Array | Time: O(n), Space: O(n) | Easy |
| 1499 | [Max Value of Equation](https://leetcode.com/problems/max-value-of-equation/) | Stack, Sliding Window | Time: O(n), Space: O(n) | Hard |

## String

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 6 | [📓 Zigzag Conversion](../leetcode/0006.ipynb) | <span title="Process the matrix one row at a time, applying local rules to update state.">Row-by-Row Simulation</span> | Time: O(n), Space: O(n) | Medium |
| 8 | [📓 String to Integer (atoi)](../leetcode/0008.ipynb) | <span title="Single left-to-right scan; update a running answer (min, max, count, etc.) at each step.">Linear Scanning</span> | Time: O(n), Space: O(1) | Medium |
| 14 | [📓 Longest Common Prefix](../leetcode/0014.ipynb) | <span title="Compare characters column by column across all strings; stop at the first mismatch.">Vertical Scanning</span> | Time: O(S), Space: O(1) | Easy |
| 28 | [📓 Find the Index of the First Occurrence in a String](../leetcode/0028.ipynb) | String | Time: O(n+m), Space: O(m) | Easy |
| 38 | [📓 Count and Say](../leetcode/0038.ipynb) | String | Time: O(1.3^n), Space: O(1.3^n) | Medium |
| 43 | [📓 Multiply Strings](../leetcode/0043.ipynb) | String | Time: O(m·n), Space: O(m+n) | Medium |
| 58 | [📓 Length of Last Word](../leetcode/0058.ipynb) | String | Time: O(n), Space: O(1) | Easy |
| 67 | [📓 Add Binary](../leetcode/0067.ipynb) | String | Time: O(max(m,n)), Space: O(max(m,n)) | Easy |
| 68 | [📓 Text Justification](../leetcode/0068.ipynb) | String | Time: O(n + L·W), Space: O(n·W) | Hard |
| 151 | [📓 Reverse Words in a String](../leetcode/0151.ipynb) | String | Time: O(n), Space: O(n) | Medium |
| 157 | [📓 Read N Characters Given Read4](../leetcode/0157.ipynb) | String | Time: O(n), Space: O(1) | Easy |
| 158 | [📓 Read N Characters Given read4 II - Call Multiple Times](../leetcode/0158.ipynb) | String | Time: O(n), Space: O(1) | Hard |
| 161 | [📓 One Edit Distance](../leetcode/0161.ipynb) | String | Time: O(n), Space: O(1) | Medium |
| 165 | [📓 Compare Version Numbers](../leetcode/0165.ipynb) | String | Time: O(n + m), Space: O(n + m) | Medium |
| 186 | [📓 Reverse Words in a String II](../leetcode/0186.ipynb) | String | Time: O(n), Space: O(1) | Medium |
| 205 | [📓 Isomorphic Strings](../leetcode/0205.ipynb) | String, Hash Map | Time: O(n), Space: O(1) | Easy |
| 214 | [📓 Shortest Palindrome](../leetcode/0214.ipynb) | String, KMP Algorithm | Time: O(n), Space: O(n) | Hard |
| 246 | [📓 Strobogrammatic Number](../leetcode/0246.ipynb) | String | Time: O(n), Space: O(1) | Easy |
| 247 | [📓 Strobogrammatic Number II](../leetcode/0247.ipynb) | String | Time: O(n·5^n/2), Space: O(n·5^n/2) | Medium |
| 248 | [📓 Strobogrammatic Number III](../leetcode/0248.ipynb) | String | Time: O(L·5^L/2), Space: O(L·5^L/2) | Hard |
| 271 | [📓 Encode and Decode Strings](../leetcode/0271.ipynb) | String | Time: O(n), Space: O(n) | Medium |
| 293 | [📓 Flip Game](../leetcode/0293.ipynb) | <span title="One sweep through the data, typically updating a counter or maximum in place.">Single Scan</span> | Time: O(n²), Space: O(n) | Easy |
| 306 | [📓 Additive Number](../leetcode/0306.ipynb) | <span title="The first two numbers decide all the others, so there are only two ends to choose. After that, we just look whether each sum is there.">Choose Two, Check the Rest</span> | Time: O(n³), Space: O(n) | Medium |
| 408 | [Valid Word Abbreviation](https://leetcode.com/problems/valid-word-abbreviation/) | String | Time: O(n), Space: O(1) | Easy |
| 415 | [Add Strings](https://leetcode.com/problems/add-strings/) | String | Time: O(n), Space: O(1) | Easy |
| 418 | [📓 Sentence Screen Fitting](../leetcode/0418.ipynb) | <span title="Only the word at the edge of a line can fail to fit, so each line is one jump and a few steps back to a space.">Cut One Endless Text into Lines</span> | Time: O(rows·w), Space: O(L) | Medium |
| 434 | [Number of Segments in a String](https://leetcode.com/problems/number-of-segments-in-a-string/) | String | Time: O(n), Space: O(1) | Easy |
| 439 | [📓 Ternary Expression Parser](../leetcode/0439.ipynb) | <span title="A true condition leads straight inside, and for a false one, a counter finds the colon that belongs to it.">Skip to the Matching Colon</span> | Time: O(n), Space: O(1) | Medium |
| 459 | [Repeated Substring Pattern](https://leetcode.com/problems/repeated-substring-pattern/) | String | Time: O(n), Space: O(1) | Easy |
| 467 | [📓 Unique Substrings in Wraparound String](../leetcode/0467.ipynb) | <span title="A piece of the alphabet is fixed by its last letter and its length, so the longest run for each letter is also the count.">Longest Run per Last Letter</span> | Time: O(n), Space: O(1) | Medium |
| 468 | [📓 Validate IP Address](../leetcode/0468.ipynb) | <span title="After cutting at the dots or colons, each rule is one small question about a short part.">Split, Then Check Each Part</span> | Time: O(n), Space: O(n) | Medium |
| 482 | [License Key Formatting](https://leetcode.com/problems/license-key-formatting/) | String | Time: O(n), Space: O(1) | Easy |
| 500 | [Keyboard Row](https://leetcode.com/problems/keyboard-row/) | String | Time: O(n), Space: O(1) | Easy |
| 520 | [Detect Capital](https://leetcode.com/problems/detect-capital/) | String | Time: O(n), Space: O(1) | Easy |
| 521 | [Longest Uncommon Subsequence I](https://leetcode.com/problems/longest-uncommon-subsequence-i/) | String | Time: O(n), Space: O(1) | Easy |
| 522 | [📓 Longest Uncommon Subsequence II](../leetcode/0522.ipynb) | <span title="If a piece of a word is uncommon, the whole word is too, so only whole words have to be checked, the longest first.">Longest Whole Words First</span> | Time: O(n2·L), Space: O(n) | Medium |
| 527 | [📓 Word Abbreviation](../leetcode/0527.ipynb) | <span title="Only words with the same length and ends can clash, and in sorted order the most similar word is always a neighbor.">Sort Groups, Compare Neighbors</span> | Time: O(n log n·L), Space: O(n) | Hard |
| 541 | [Reverse String II](https://leetcode.com/problems/reverse-string-ii/) | String | Time: O(n), Space: O(n) | Easy |
| 544 | [📓 Output Contest Matches](../leetcode/0544.ipynb) | <span title="A finished match is just a longer name in the next round, and the pairs come out in order of strength, so every round does the same thing.">Fold the List</span> | Time: O(n log n), Space: O(n) | Medium |
| 551 | [Student Attendance Record I](https://leetcode.com/problems/student-attendance-record-i/) | String | Time: O(n), Space: O(1) | Easy |
| 555 | [Split Concatenated Strings](https://leetcode.com/problems/split-concatenated-strings/) | String | Time: O(n), Space: O(n) | Medium |
| 557 | [Reverse Words in a String III](https://leetcode.com/problems/reverse-words-in-a-string-iii/) | String | Time: O(n), Space: O(n) | Easy |
| 604 | [Design Compressed String Iterator](https://leetcode.com/problems/design-compressed-string-iterator/) | String, Iterator | Time: O(1), Space: O(1) | Easy |
| 616 | [Add Bold Tag in String](https://leetcode.com/problems/add-bold-tag-in-string/) | String, Dynamic Programming | Time: O(n), Space: O(n) | Medium |
| 657 | [Robot Return to Origin](https://leetcode.com/problems/robot-return-to-origin/) | String | Time: O(n), Space: O(1) | Easy |
| 686 | [Repeated String Match](https://leetcode.com/problems/repeated-string-match/) | String | Time: O(n), Space: O(1) | Medium |
| 696 | [Count Binary Substrings](https://leetcode.com/problems/count-binary-substrings/) | String, Counting | Time: O(n), Space: O(1) | Easy |
| 709 | [To Lower Case](https://leetcode.com/problems/to-lower-case/) | String | Time: O(n), Space: O(1) | Easy |
| 722 | [Remove Comments](https://leetcode.com/problems/remove-comments/) | String | Time: O(n), Space: O(1) | Medium |
| 748 | [Shortest Completing Word](https://leetcode.com/problems/shortest-completing-word/) | String, Hash Map | Time: O(n), Space: O(n) | Easy |
| 758 | [Bold Words in String](https://leetcode.com/problems/bold-words-in-string/) | String, Hash Set | Time: O(n), Space: O(n) | Medium |
| 761 | [Special Binary String](https://leetcode.com/problems/special-binary-string/) | String, Recursion | Time: O(n), Space: O(n) | Hard |
| 796 | [Rotate String](https://leetcode.com/problems/rotate-string/) | String, Array | Time: O(n), Space: O(1) | Easy |
| 800 | [Similar RGB Color](https://leetcode.com/problems/similar-rgb-color/) | String, Math | Time: O(1), Space: O(1) | Easy |
| 809 | [Expressive Words](https://leetcode.com/problems/expressive-words/) | String, Trie | Time: O(n), Space: O(n) | Medium |
| 816 | [Ambiguous Coordinates](https://leetcode.com/problems/ambiguous-coordinates/) | String | Time: O(n³), Space: O(n³) | Medium |
| 819 | [Most Common Word](https://leetcode.com/problems/most-common-word/) | String, Hash Map | Time: O(n), Space: O(n) | Easy |
| 824 | [Goat Latin](https://leetcode.com/problems/goat-latin/) | String | Time: O(n), Space: O(1) | Easy |
| 830 | [Positions of Large Groups](https://leetcode.com/problems/positions-of-large-groups/) | String, Array | Time: O(n), Space: O(1) | Easy |
| 831 | [Masking Personal Information](https://leetcode.com/problems/masking-personal-information/) | String | Time: O(n), Space: O(1) | Medium |
| 833 | [Find And Replace in String](https://leetcode.com/problems/find-and-replace-in-string/) | String, Hash Map | Time: O(n), Space: O(n) | Medium |
| 843 | [Guess the Word](https://leetcode.com/problems/guess-the-word/) | String, Game Theory | Time: O(n²), Space: O(1) | Hard |
| 859 | [Buddy Strings](https://leetcode.com/problems/buddy-strings/) | String, Hash Set | Time: O(n), Space: O(n) | Easy |
| 880 | [Decoded String at Index](https://leetcode.com/problems/decoded-string-at-index/) | String, Simulation | Time: O(n), Space: O(1) | Medium |
| 893 | [Groups of Special-Equivalent Strings](https://leetcode.com/problems/groups-of-special-equivalent-strings/) | String, Hash Set | Time: O(n), Space: O(n) | Medium |
| 899 | [Orderly Queue](https://leetcode.com/problems/orderly-queue/) | String, Sorting | Time: O(n log n), Space: O(n) | Hard |
| 925 | [Long Pressed Name](https://leetcode.com/problems/long-pressed-name/) | String | Time: O(n), Space: O(1) | Easy |
| 929 | [Unique Email Addresses](https://leetcode.com/problems/unique-email-addresses/) | String, Hash Set | Time: O(n), Space: O(n) | Easy |
| 953 | [Verifying an Alien Dictionary](https://leetcode.com/problems/verifying-an-alien-dictionary/) | String | Time: O(n), Space: O(1) | Easy |
| 966 | [Vowel Spellchecker](https://leetcode.com/problems/vowel-spellchecker/) | String, Hash Set | Time: O(n), Space: O(n) | Medium |
| 984 | [String Without AAA or BBB](https://leetcode.com/problems/string-without-aaa-or-bbb/) | String | Time: O(n), Space: O(1) | Medium |
| 1002 | [Find Common Characters](https://leetcode.com/problems/find-common-characters/) | String | Time: O(n), Space: O(1) | Easy |
| 1016 | [Binary String With Substrings Representing 1 To N](https://leetcode.com/problems/binary-string-with-substrings-representing-1-to-n/) | String, Hash Set | Time: O(n), Space: O(n) | Medium |
| 1018 | [Binary Prefix Divisible By 5](https://leetcode.com/problems/binary-prefix-divisible-by-5/) | String | Time: O(n), Space: O(1) | Easy |
| 1021 | [Remove Outermost Parentheses](https://leetcode.com/problems/remove-outermost-parentheses/) | String | Time: O(n), Space: O(1) | Easy |
| 1023 | [Camelcase Matching](https://leetcode.com/problems/camelcase-matching/) | String, Array | Time: O(n), Space: O(1) | Medium |
| 1078 | [Occurrences After Bigram](https://leetcode.com/problems/occurrences-after-bigram/) | String | – | Easy |
| 1108 | [Defanging an IP Address](https://leetcode.com/problems/defanging-an-ip-address/) | String | Time: O(n), Space: O(n) | Easy |
| 1119 | [Remove Vowels from a String](https://leetcode.com/problems/remove-vowels-from-a-string/) | String | Time: O(n), Space: O(1) | Easy |
| 1156 | [Swap For Longest Repeated Character Substring](https://leetcode.com/problems/swap-for-longest-repeated-character-substring/) | String, HashMap | Time: O(n), Space: O(n) | Medium |
| 1163 | [Last Substring in Lexicographical Order](https://leetcode.com/problems/last-substring-in-lexicographical-order/) | String, Stack | Time: O(n), Space: O(n) | Hard |
| 1165 | [Single-Row Keyboard](https://leetcode.com/problems/single-row-keyboard/) | String, HashMap | Time: O(n), Space: O(n) | Easy |
| 1170 | [Compare Strings by Frequency of the Smallest Character](https://leetcode.com/problems/compare-strings-by-frequency-of-the-smallest-character/) | String, HashMap | Time: O(n), Space: O(n) | Medium |
| 1180 | [Count Substrings with Only One Distinct Letter](https://leetcode.com/problems/count-substrings-with-only-one-distinct-letter/) | String, HashMap | Time: O(n), Space: O(n) | Easy |
| 1181 | [Before and After Puzzle](https://leetcode.com/problems/before-and-after-puzzle/) | String, HashMap | Time: O(n), Space: O(n) | Medium |
| 1221 | [Split a String in Balanced Strings](https://leetcode.com/problems/split-a-string-in-balanced-strings/) | String | Time: O(n), Space: O(n) | Easy |
| 1258 | [Synonymous Sentences](https://leetcode.com/problems/synonymous-sentences/) | String, Sorting | Time: O(n), Space: O(n) | Medium |
| 1309 | [Decrypt String from Alphabet to Integer Mapping](https://leetcode.com/problems/decrypt-string-from-alphabet-to-integer-mapping/) | String | – | Easy |
| 1324 | [Print Words Vertically](https://leetcode.com/problems/print-words-vertically/) | String | Time: O(n), Space: O(n) | Medium |
| 1328 | [Break a Palindrome](https://leetcode.com/problems/break-a-palindrome/) | String | Time: O(n), Space: O(n) | Medium |
| 1332 | [Remove Palindromic Subsequences](https://leetcode.com/problems/remove-palindromic-subsequences/) | String | Time: O(n), Space: O(n) | Easy |
| 1374 | [Generate a String With Characters That Have Odd Counts](https://leetcode.com/problems/generate-a-string-with-characters-that-have-odd-counts/) | String, Math | Time: O(n), Space: O(n) | Easy |
| 1392 | [Longest Happy Prefix](https://leetcode.com/problems/longest-happy-prefix/) | String, KMP | Time: O(n), Space: O(n) | Hard |
| 1410 | [HTML Entity Parser](https://leetcode.com/problems/html-entity-parser/) | String, Stack | Time: O(n), Space: O(n) | Medium |
| 1417 | [Reformat The String](https://leetcode.com/problems/reformat-the-string/) | String | – | Easy |
| 1422 | [Maximum Score After Splitting a String](https://leetcode.com/problems/maximum-score-after-splitting-a-string/) | String, Greedy | Time: O(n), Space: O(n) | Easy |
| 1427 | [Perform String Shifts](https://leetcode.com/problems/perform-string-shifts/) | Array, Math, String | – | Easy |
| 1446 | [Consecutive Characters](https://leetcode.com/problems/consecutive-characters/) | String | – | Easy |
| 1451 | [Rearrange Words in a Sentence](https://leetcode.com/problems/rearrange-words-in-a-sentence/) | String, Sorting | Time: O(n), Space: O(n) | Medium |
| 1455 | [Check If a Word Occurs As a Prefix of Any Word in a Sentence](https://leetcode.com/problems/check-if-a-word-occurs-as-a-prefix-of-any-word-in-a-sentence/) | String, Array | Time: O(n), Space: O(n) | Easy |

## Tree

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 94 | [📓 Binary Tree Inorder Traversal](../leetcode/0094.ipynb) | Tree, Stack | Time: O(n), Space: O(n) | Easy |
| 95 | [📓 Unique Binary Search Trees II](../leetcode/0095.ipynb) | Tree, Dynamic Programming | Time: O(n·C_n), Space: O(n·C_n) | Medium |
| 98 | [📓 Validate Binary Search Tree](../leetcode/0098.ipynb) | Tree, DFS | Time: O(n), Space: O(h) | Medium |
| 99 | [📓 Recover Binary Search Tree](../leetcode/0099.ipynb) | Tree, DFS | Time: O(n), Space: O(h) | Medium |
| 100 | [📓 Same Tree](../leetcode/0100.ipynb) | Tree, DFS | Time: O(n), Space: O(h) | Easy |
| 101 | [📓 Symmetric Tree](../leetcode/0101.ipynb) | Tree, DFS | Time: O(n), Space: O(n) | Easy |
| 102 | [📓 Binary Tree Level Order Traversal](../leetcode/0102.ipynb) | Tree, BFS | Time: O(n), Space: O(w) | Medium |
| 103 | [📓 Binary Tree Zigzag Level Order Traversal](../leetcode/0103.ipynb) | Tree, BFS | Time: O(n), Space: O(n) | Medium |
| 104 | [📓 Maximum Depth of Binary Tree](../leetcode/0104.ipynb) | Tree, DFS | Time: O(n), Space: O(h) | Easy |
| 105 | [📓 Construct Binary Tree from Preorder and Inorder Traversal](../leetcode/0105.ipynb) | Tree, Recursion | Time: O(n), Space: O(n) | Medium |
| 106 | [📓 Construct Binary Tree from Inorder and Postorder Traversal](../leetcode/0106.ipynb) | Tree, Recursion | Time: O(n), Space: O(n) | Medium |
| 107 | [📓 Binary Tree Level Order Traversal II](../leetcode/0107.ipynb) | Tree, BFS | Time: O(n), Space: O(n) | Medium |
| 108 | [📓 Convert Sorted Array to Binary Search Tree](../leetcode/0108.ipynb) | Tree, Recursion | Time: O(n), Space: O(log n) | Easy |
| 110 | [📓 Balanced Binary Tree](../leetcode/0110.ipynb) | Tree, DFS | Time: O(n), Space: O(h) | Easy |
| 111 | [📓 Minimum Depth of Binary Tree](../leetcode/0111.ipynb) | Tree, DFS | Time: O(n), Space: O(n) | Easy |
| 112 | [📓 Path Sum](../leetcode/0112.ipynb) | Tree, DFS | Time: O(n), Space: O(n) | Easy |
| 113 | [📓 Path Sum II](../leetcode/0113.ipynb) | Tree, DFS | Time: O(n²), Space: O(n) | Medium |
| 114 | [📓 Flatten Binary Tree to Linked List](../leetcode/0114.ipynb) | Tree, DFS | Time: O(n), Space: O(1) | Medium |
| 116 | [📓 Populating Next Right Pointers in Each Node](../leetcode/0116.ipynb) | Tree, BFS | Time: O(n), Space: O(1) | Medium |
| 117 | [📓 Populating Next Right Pointers in Each Node II](../leetcode/0117.ipynb) | Tree, BFS | Time: O(n), Space: O(1) | Medium |
| 124 | [📓 Binary Tree Maximum Path Sum](../leetcode/0124.ipynb) | Tree, DFS | Time: O(n), Space: O(h) | Hard |
| 129 | [📓 Sum Root to Leaf Numbers](../leetcode/0129.ipynb) | Tree, DFS | Time: O(n), Space: O(h) | Medium |
| 144 | [📓 Binary Tree Preorder Traversal](../leetcode/0144.ipynb) | Tree, DFS | Time: O(n), Space: O(h) | Easy |
| 145 | [📓 Binary Tree Postorder Traversal](../leetcode/0145.ipynb) | Tree, DFS | Time: O(n), Space: O(h) | Easy |
| 156 | [📓 Binary Tree Upside Down](../leetcode/0156.ipynb) | Tree, Recursion | Time: O(n), Space: O(1) | Medium |
| 173 | [📓 Binary Search Tree Iterator](../leetcode/0173.ipynb) | Tree, Stack | Time: O(1), Space: O(1) | Medium |
| 199 | [📓 Binary Tree Right Side View](../leetcode/0199.ipynb) | Tree, BFS | Time: O(n), Space: O(w) | Medium |
| 222 | [📓 Count Complete Tree Nodes](../leetcode/0222.ipynb) | Tree | Time: O(log² n), Space: O(log n) | Medium |
| 226 | [📓 Invert Binary Tree](../leetcode/0226.ipynb) | Tree | Time: O(n), Space: O(h) | Easy |
| 230 | [📓 Kth Smallest Element in a BST](../leetcode/0230.ipynb) | Tree, Inorder Traversal | Time: O(H + k), Space: O(H) | Medium |
| 235 | [📓 Lowest Common Ancestor of a Binary Search Tree](../leetcode/0235.ipynb) | Tree, Binary Search | Time: O(h), Space: O(1) | Medium |
| 236 | [📓 Lowest Common Ancestor of a Binary Tree](../leetcode/0236.ipynb) | Tree, DFS | Time: O(n), Space: O(h) | Medium |
| 250 | [📓 Count Univalue Subtrees](../leetcode/0250.ipynb) | Tree, DFS | Time: O(n), Space: O(h) | Medium |
| 257 | [📓 Binary Tree Paths](../leetcode/0257.ipynb) | Tree, DFS | Time: O(n), Space: O(n) | Easy |
| 270 | [📓 Closest Binary Search Tree Value](../leetcode/0270.ipynb) | Tree, Binary Search | Time: O(h), Space: O(1) | Easy |
| 272 | [📓 Closest Binary Search Tree Value II](../leetcode/0272.ipynb) | Tree, BFS | Time: O(n), Space: O(h + k) | Hard |
| 285 | [📓 Inorder Successor in BST](../leetcode/0285.ipynb) | <span title="Every node larger than p could be the answer, and a better one can only be on its left.">One Walk With a Candidate</span> | Time: O(h), Space: O(1) | Medium |
| 297 | [📓 Serialize and Deserialize Binary Tree](../leetcode/0297.ipynb) | Tree, DFS | Time: O(n), Space: O(n) | Hard |
| 298 | [📓 Binary Tree Longest Consecutive Sequence](../leetcode/0298.ipynb) | <span title="A node has only one parent, so the parent&#x27;s count is all it needs to know how long the path is that ends there.">Carry the Count Down</span> | Time: O(n), Space: O(n) | Medium |
| 331 | [📓 Verify Preorder Serialization of a Binary Tree](../leetcode/0331.ipynb) | <span title="Every value fills one free place and opens two, every # only fills one. No place may be missing, and none may be left over.">Count the Free Places</span> | Time: O(n), Space: O(1) | Medium |
| 333 | [📓 Largest BST Subtree](../leetcode/0333.ipynb) | <span title="The largest value on the left and the smallest on the right speak for all the others, so no node is read again.">Three Numbers From Each Side</span> | Time: O(n), Space: O(n) | Medium |
| 404 | [Sum of Left Leaves](https://leetcode.com/problems/sum-of-left-leaves/) | Tree | Time: O(n), Space: O(n) | Easy |
| 426 | [📓 Convert Binary Search Tree to Sorted Doubly Linked List](../leetcode/0426.ipynb) | <span title="An in-order walk calls the nodes from the smallest to the largest, so each one only has to be linked with the one before it.">In-Order Walk, Link With the Last One</span> | Time: O(n), Space: O(h) | Medium |
| 427 | [📓 Construct Quad Tree](../leetcode/0427.ipynb) | <span title="The four quarters are built first, so four comparisons tell whether a whole area has only one value.">Glue Four Equal Leaves Together</span> | Time: O(n²), Space: O(log n) | Medium |
| 428 | [📓 Serialize and Deserialize N-ary Tree](../leetcode/0428.ipynb) | <span title="With the number of children behind each value, a queue knows exactly which of the next nodes in the text belong to whom.">Write the Number of Children</span> | Time: O(n), Space: O(n) | Hard |
| 431 | [📓 Encode N-ary Tree to Binary Tree](../leetcode/0431.ipynb) | <span title="A node only has to know its first child, because that child knows the next one, so two pointers are enough for any family.">First Child Left, Next Sibling Right</span> | Time: O(n), Space: O(n) | Hard |
| 449 | [📓 Serialize and Deserialize BST](../leetcode/0449.ipynb) | <span title="In a search tree, the size of each value tells where it belongs, so the empty places need no mark.">Preorder Values, Rebuilt With a Stack</span> | Time: O(n), Space: O(n) | Medium |
| 450 | [📓 Delete Node in a BST](../leetcode/0450.ipynb) | <span title="A node with two children takes the next larger value, and that value&#x27;s old node has at most one child, so one link is enough.">Let the Next Larger Value Move In</span> | Time: O(h), Space: O(1) | Medium |
| 501 | [Find Mode in Binary Search Tree](https://leetcode.com/problems/find-mode-in-binary-search-tree/) | Tree,Depth-First Search | Time: O(n), Space: O(n) | Easy |
| 508 | [📓 Most Frequent Subtree Sum](../leetcode/0508.ipynb) | <span title="Children are finished before their parent, so each node only counts its sum and hands it one step up.">Read the Node List Backwards</span> | Time: O(n), Space: O(n) | Medium |
| 510 | [📓 Inorder Successor in BST II](../leetcode/0510.ipynb) | <span title="Use BST ordering property to search, insert, or traverse in O(h) time.">Binary Search Tree (BST)</span> | Time: O(h), Space: O(1) | Medium |
| 513 | [📓 Find Bottom Left Tree Value](../leetcode/0513.ipynb) | <span title="Queue-based BFS; collect all nodes at each depth before advancing to the next level.">BFS Level Order</span> | Time: O(n), Space: O(w) | Medium |
| 515 | [📓 Find Largest Value in Each Tree Row](../leetcode/0515.ipynb) | <span title="Queue-based BFS; collect all nodes at each depth before advancing to the next level.">BFS Level Order</span> | Time: O(n), Space: O(w) | Medium |
| 530 | [📓 Minimum Absolute Difference in BST](../leetcode/0530.ipynb) | <span title="Use BST ordering property to search, insert, or traverse in O(h) time.">Binary Search Tree (BST)</span> | Time: O(n), Space: O(h) | Easy |
| 536 | [📓 Construct Binary Tree from String](../leetcode/0536.ipynb) | <span title="Recursively parse a string into a tree by tracking an index through the input character by character.">Recursive Parsing</span> | Time: O(n), Space: O(h) | Medium |
| 538 | [📓 Convert BST to Greater Tree](../leetcode/0538.ipynb) | <span title="Use BST ordering property to search, insert, or traverse in O(h) time.">Binary Search Tree (BST)</span> | Time: O(n), Space: O(h) | Medium |
| 543 | [📓 Diameter of Binary Tree](../leetcode/0543.ipynb) | <span title="Recursive DFS over a binary tree; return values up the call stack to accumulate the answer.">Binary Tree</span> | Time: O(n), Space: O(h) | Easy |
| 545 | [📓 Boundary of Binary Tree](../leetcode/0545.ipynb) | <span title="Three separate DFS passes: left boundary top-down, all leaves, right boundary bottom-up.">DFS Three-pass Boundary</span> | Time: O(n), Space: O(h) | Medium |
| 549 | [📓 Binary Tree Longest Consecutive Sequence II](../leetcode/0549.ipynb) | <span title="Visit left, right, then root; aggregate subtree results on the way back up.">DFS Post-order</span> | Time: O(n), Space: O(h) | Medium |
| 559 | [Maximum Depth of N-ary Tree](https://leetcode.com/problems/maximum-depth-of-n-ary-tree/) | Tree (DFS) | Time: O(n), Space: O(n) | Easy |
| 563 | [📓 Binary Tree Tilt](../leetcode/0563.ipynb) | <span title="Pre/in/post-order recursive traversal; propagate depth, sums, or lengths up from leaves.">Binary Tree (DFS)</span> | Time: O(n), Space: O(h) | Easy |
| 572 | [Subtree of Another Tree](https://leetcode.com/problems/subtree-of-another-tree/) | Tree, DFS | Time: O(n), Space: O(n) | Easy |
| 582 | [Kill Process](https://leetcode.com/problems/kill-process/) | Tree, DFS, BFS | Time: O(n), Space: O(n) | Medium |
| 589 | [N-ary Tree Preorder Traversal](https://leetcode.com/problems/n-ary-tree-preorder-traversal/) | Tree (Preorder) | Time: O(n), Space: O(n) | Easy |
| 590 | [N-ary Tree Postorder Traversal](https://leetcode.com/problems/n-ary-tree-postorder-traversal/) | Tree (Postorder) | Time: O(n), Space: O(n) | Easy |
| 606 | [📓 Construct String from Binary Tree](../leetcode/0606.ipynb) | <span title="Visit root first, then recurse into children, adding parentheses around non-empty subtrees.">DFS Pre-order with Parentheses</span> | Time: O(n·h), Space: O(n) | Medium |
| 617 | [📓 Merge Two Binary Trees](../leetcode/0617.ipynb) | <span title="Recursive DFS over a binary tree; return values up the call stack to accumulate the answer.">Binary Tree</span> | Time: O(n), Space: O(h) | Easy |
| 623 | [📓 Add One Row to Tree](../leetcode/0623.ipynb) | <span title="Recursive DFS over a binary tree; return values up the call stack to accumulate the answer.">Binary Tree</span> | Time: O(n), Space: O(w) | Medium |
| 637 | [📓 Average of Levels in Binary Tree](../leetcode/0637.ipynb) | <span title="Level-order traversal with a queue; process all nodes at each depth before moving deeper.">Binary Tree (BFS)</span> | Time: O(n), Space: O(n) | Easy |
| 652 | [📓 Find Duplicate Subtrees](../leetcode/0652.ipynb) | Tree, Hash Map | Time: O(n), Space: O(n) | Medium |
| 653 | [Two Sum IV - Input is a BST](https://leetcode.com/problems/two-sum-iv-input-is-a-bst/) | Tree, Hash Set | Time: O(n), Space: O(n) | Easy |
| 654 | [Maximum Binary Tree](https://leetcode.com/problems/maximum-binary-tree/) | Tree | Time: O(n), Space: O(n) | Medium |
| 655 | [Print Binary Tree](https://leetcode.com/problems/print-binary-tree/) | Tree | Time: O(n), Space: O(n) | Medium |
| 663 | [Equal Tree Partition](https://leetcode.com/problems/equal-tree-partition/) | Tree | Time: O(n), Space: O(n) | Medium |
| 666 | [Path Sum IV](https://leetcode.com/problems/path-sum-iv/) | Tree | Time: O(n), Space: O(n) | Medium |
| 669 | [📓 Trim a Binary Search Tree](../leetcode/0669.ipynb) | <span title="Nodes outside the limits lie along one path on the left and one on the right, and a child on the inner side takes their place.">Walk Along the Two Borders</span> | Time: O(h), Space: O(1) | Medium |
| 671 | [Second Minimum Node In a Binary Tree](https://leetcode.com/problems/second-minimum-node-in-a-binary-tree/) | Tree | Time: O(n), Space: O(n) | Easy |
| 687 | [📓 Longest Univalue Path](../leetcode/0687.ipynb) | <span title="Each node joins both of its arms for the answer, but passes only the longer one up, because a path can&#x27;t fork.">One Arm for the Parent</span> | Time: O(n), Space: O(n) | Medium |
| 690 | [Employee Importance](https://leetcode.com/problems/employee-importance/) | Tree, Hash Map | Time: O(n), Space: O(n) | Medium |
| 700 | [📓 Search in a Binary Search Tree](../leetcode/0700.ipynb) | <span title="Iterative BST traversal using the ordering property: go left if val &lt; node, else right.">Iterative (BST property)</span> | Time: O(h), Space: O(1) | Easy |
| 701 | [📓 Insert into a Binary Search Tree](../leetcode/0701.ipynb) | <span title="Exploit BST ordering: go left when target &lt; node, right when target &gt; node.">Binary Search Tree</span> | Time: O(h), Space: O(1) | Medium |
| 742 | [Closest Leaf in a Binary Tree](https://leetcode.com/problems/closest-leaf-in-a-binary-tree/) | Tree, BFS, DFS | Time: O(n), Space: O(n) | Medium |
| 776 | [Split BST](https://leetcode.com/problems/split-bst/) | Tree | Time: O(n), Space: O(n) | Medium |
| 783 | [Minimum Distance Between BST Nodes](https://leetcode.com/problems/minimum-distance-between-bst-nodes/) | Tree | Time: O(n), Space: O(n) | Easy |
| 814 | [Binary Tree Pruning](https://leetcode.com/problems/binary-tree-pruning/) | Tree, DFS | Time: O(n), Space: O(n) | Medium |
| 834 | [Sum of Distances in Tree](https://leetcode.com/problems/sum-of-distances-in-tree/) | Tree, DFS | Time: O(n), Space: O(n) | Hard |
| 865 | [Smallest Subtree with all the Deepest Nodes](https://leetcode.com/problems/smallest-subtree-with-all-the-deepest-nodes/) | Tree, DFS | Time: O(n), Space: O(n) | Medium |
| 872 | [Leaf-Similar Trees](https://leetcode.com/problems/leaf-similar-trees/) | Tree, DFS, BFS | Time: O(n), Space: O(n) | Easy |
| 889 | [Construct Binary Tree from Preorder and Postorder Traversal](https://leetcode.com/problems/construct-binary-tree-from-preorder-and-postorder-traversal/) | Tree, Recursion | Time: O(n), Space: O(n) | Medium |
| 894 | [All Possible Full Binary Trees](https://leetcode.com/problems/all-possible-full-binary-trees/) | Tree, DP | Time: O(2^n), Space: O(2^n) | Medium |
| 897 | [Increasing Order Search Tree](https://leetcode.com/problems/increasing-order-search-tree/) | Tree, Recursion | Time: O(n), Space: O(n) | Easy |
| 919 | [📓 Complete Binary Tree Inserter](../leetcode/0919.ipynb) | <span title="The next parent is always the first node in reading order with a free place, so a queue of these nodes has it at the front.">Queue of Free Places</span> | Time: O(1), Space: O(n) | Medium |
| 938 | [Range Sum of BST](https://leetcode.com/problems/range-sum-of-bst/) | Tree, DFS, BST | Time: O(n), Space: O(n) | Easy |
| 951 | [📓 Flip Equivalent Binary Trees](../leetcode/0951.ipynb) | <span title="At each pair of equal nodes, the children match as they are or swapped, and different values rule out one way at once.">Straight or Crossed</span> | Time: O(n), Space: O(h) | Medium |
| 965 | [Univalued Binary Tree](https://leetcode.com/problems/univalued-binary-tree/) | Tree, DFS | Time: O(n), Space: O(n) | Easy |
| 968 | [Binary Tree Cameras](https://leetcode.com/problems/binary-tree-cameras/) | Tree, DP | Time: O(n), Space: O(n) | Hard |
| 971 | [Flip Binary Tree To Match Preorder Traversal](https://leetcode.com/problems/flip-binary-tree-to-match-preorder-traversal/) | Tree, Recursion | Time: O(n), Space: O(n) | Medium |
| 979 | [Distribute Coins in Binary Tree](https://leetcode.com/problems/distribute-coins-in-binary-tree/) | Tree, DFS | Time: O(n), Space: O(n) | Medium |
| 987 | [Vertical Order Traversal of a Binary Tree](https://leetcode.com/problems/vertical-order-traversal-of-a-binary-tree/) | Tree, BFS | Time: O(n log n), Space: O(n) | Hard |
| 988 | [Smallest String Starting From Leaf](https://leetcode.com/problems/smallest-string-starting-from-leaf/) | Tree, DFS | Time: O(n), Space: O(n) | Medium |
| 993 | [Cousins in Binary Tree](https://leetcode.com/problems/cousins-in-binary-tree/) | Tree, BFS, DFS | Time: O(n), Space: O(n) | Easy |
| 998 | [Maximum Binary Tree II](https://leetcode.com/problems/maximum-binary-tree-ii/) | Tree | Time: O(n), Space: O(n) | Medium |
| 1008 | [Construct Binary Search Tree from Preorder Traversal](https://leetcode.com/problems/construct-binary-search-tree-from-preorder-traversal/) | Tree, BST | Time: O(n), Space: O(n) | Medium |
| 1022 | [Sum of Root To Leaf Binary Numbers](https://leetcode.com/problems/sum-of-root-to-leaf-binary-numbers/) | Tree, DFS | Time: O(n), Space: O(n) | Easy |
| 1028 | [Recover a Tree From Preorder Traversal](https://leetcode.com/problems/recover-a-tree-from-preorder-traversal/) | Tree, Depth-First Search, String | – | Hard |
| 1038 | [Binary Search Tree to Greater Sum Tree](https://leetcode.com/problems/binary-search-tree-to-greater-sum-tree/) | Tree, DFS | Time: O(n), Space: O(n) | Medium |
| 1080 | [📓 Insufficient Nodes in Root to Leaf Paths](../leetcode/1080.ipynb) | <span title="Subtract each node&#x27;s value from the limit as DFS descends, then prune leaves and childless internals that can never satisfy the threshold.">DFS Post-Order Pruning</span> | Time: O(n), Space: O(h) | Medium |
| 1104 | [Path In Zigzag Labelled Binary Tree](https://leetcode.com/problems/path-in-zigzag-labelled-binary-tree/) | Tree, BFS | Time: O(log n), Space: O(log n) | Medium |
| 1110 | [Delete Nodes And Return Forest](https://leetcode.com/problems/delete-nodes-and-return-forest/) | Tree, Depth-First Search, Array | – | Medium |
| 1120 | [Maximum Average Subtree](https://leetcode.com/problems/maximum-average-subtree/) | Tree, Depth-First Search, Binary Tree | – | Medium |
| 1123 | [Lowest Common Ancestor of Deepest Leaves](https://leetcode.com/problems/lowest-common-ancestor-of-deepest-leaves/) | Tree, DFS | Time: O(n), Space: O(n) | Medium |
| 1145 | [📓 Binary Tree Coloring Game](../leetcode/1145.ipynb) | <span title="One DFS counts left and right subtree sizes of x; the parent component is n minus those two minus one; player 2 wins if any component exceeds n/2.">DFS Subtree Count</span> | Time: O(n), Space: O(h) | Medium |
| 1161 | [📓 Maximum Level Sum of a Binary Tree](../leetcode/1161.ipynb) | <span title="Queue-based BFS; collect all nodes at each depth before advancing to the next level.">BFS Level Order</span> | Time: O(n), Space: O(n) | Medium |
| 1214 | [Two Sum BSTs](https://leetcode.com/problems/two-sum-bsts/) | Stack, Tree, Depth-First Search | – | Medium |
| 1245 | [Tree Diameter](https://leetcode.com/problems/tree-diameter/) | Tree, DFS | Time: O(n), Space: O(n) | Medium |
| 1261 | [Find Elements in a Contaminated Binary Tree](https://leetcode.com/problems/find-elements-in-a-contaminated-binary-tree/) | Tree, BFS, HashSet | Time: O(n), Space: O(n) | Medium |
| 1273 | [Delete Tree Nodes](https://leetcode.com/problems/delete-tree-nodes/) | Tree, Depth-First Search, Breadth-First Search | – | Medium |
| 1302 | [Deepest Leaves Sum](https://leetcode.com/problems/deepest-leaves-sum/) | Tree, BFS | Time: O(n), Space: O(n) | Medium |
| 1305 | [All Elements in Two Binary Search Trees](https://leetcode.com/problems/all-elements-in-two-binary-search-trees/) | Tree, Sorting, Merge | Time: O(n), Space: O(n) | Medium |
| 1315 | [Sum of Nodes with Even-Valued Grandparent](https://leetcode.com/problems/sum-of-nodes-with-even-valued-grandparent/) | Tree, DFS | Time: O(n), Space: O(n) | Medium |
| 1325 | [Delete Leaves With a Given Value](https://leetcode.com/problems/delete-leaves-with-a-given-value/) | Tree, DFS | Time: O(n), Space: O(n) | Medium |
| 1339 | [Maximum Product of Splitted Binary Tree](https://leetcode.com/problems/maximum-product-of-splitted-binary-tree/) | Tree, DFS | Time: O(n), Space: O(n) | Medium |
| 1367 | [Linked List in Binary Tree](https://leetcode.com/problems/linked-list-in-binary-tree/) | Tree, Linked List | Time: O(n), Space: O(n) | Medium |
| 1373 | [Maximum Sum BST in Binary Tree](https://leetcode.com/problems/maximum-sum-bst-in-binary-tree/) | Tree, Depth-First Search, Binary Search Tree | – | Hard |
| 1376 | [Time Needed to Inform All Employees](https://leetcode.com/problems/time-needed-to-inform-all-employees/) | Tree, BFS, DFS | Time: O(n), Space: O(n) | Medium |
| 1379 | [Find a Corresponding Node of a Binary Tree in a Clone of That Tree](https://leetcode.com/problems/find-a-corresponding-node-of-a-binary-tree-in-a-clone-of-that-tree/) | Tree, DFS | Time: O(n), Space: O(n) | Easy |
| 1382 | [Balance a Binary Search Tree](https://leetcode.com/problems/balance-a-binary-search-tree/) | Tree, DFS | Time: O(n), Space: O(n) | Medium |
| 1430 | [Check If a String Is a Valid Sequence from Root to Leaves Path in a Binary Tree](https://leetcode.com/problems/check-if-a-string-is-a-valid-sequence-from-root-to-leaves-path-in-a-binary-tree/) | Tree, DFS, String | Time: O(n), Space: O(n) | Medium |
| 1443 | [Minimum Time to Collect All Apples in a Tree](https://leetcode.com/problems/minimum-time-to-collect-all-apples-in-a-tree/) | Tree, DFS | Time: O(n), Space: O(n) | Medium |
| 1448 | [📓 Count Good Nodes in Binary Tree](../leetcode/1448.ipynb) | <span title="Each waiting node carries the largest number above it, so one comparison decides.">Carry the Largest Value Down</span> | Time: O(n), Space: O(h) | Medium |
| 1457 | [Pseudo-Palindromic Paths in a Binary Tree](https://leetcode.com/problems/pseudo-palindromic-paths-in-a-binary-tree/) | Math, HashSet | Time: O(n), Space: O(n) | Medium |
| 1469 | [Find All The Lonely Nodes](https://leetcode.com/problems/find-all-the-lonely-nodes/) | Tree, Depth-First Search | Time: O(n), Space: O(n) | Easy |
| 1483 | [Kth Ancestor of a Tree Node](https://leetcode.com/problems/kth-ancestor-of-a-tree-node/) | Tree, Binary Lifting | Time: O(n), Space: O(n) | Hard |
| 1485 | [Clone Binary Tree With Random Pointer](https://leetcode.com/problems/clone-binary-tree-with-random-pointer/) | Tree, Depth-First Search, Breadth-First Search | – | Medium |
| 1490 | [Clone N-ary Tree](https://leetcode.com/problems/clone-n-ary-tree/) | Tree, DFS | Time: O(n), Space: O(n) | Medium |

## Trie

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 208 | [📓 Implement Trie (Prefix Tree)](../leetcode/0208.ipynb) | Trie | Time: O(L), Space: O(T) | Medium |
| 211 | [📓 Design Add and Search Words Data Structure](../leetcode/0211.ipynb) | Trie | Time: O(L), Space: O(26²·L) | Medium |
| 212 | [📓 Word Search II](../leetcode/0212.ipynb) | Trie, Backtracking | Time: O(m·n·3^L), Space: O(W·L) | Hard |
| 440 | [📓 K-th Smallest in Lexicographical Order](../leetcode/0440.ipynb) | <span title="All numbers with the same beginning stand together, and their number can be calculated, so a whole block can be skipped at once.">Skip or Enter Each Prefix Block</span> | Time: O(log² n), Space: O(1) | Hard |
| 588 | [📓 Design In-Memory File System](../leetcode/0588.ipynb) | <span title="Every directory maps names to the entries inside it, so all four operations are one walk along the path and a small step at the end.">Tree of Names</span> | Time: O(m + klogk), Space: O(n) | Hard |
| 642 | [📓 Design Search Autocomplete System](../leetcode/0642.ipynb) | <span title="Each node keeps its three hottest sentences, so a letter is one step down, and only the # has to update the lists on one path.">Trie With Top Three</span> | Time: O(1), Space: O(n * m) | Hard |
| 648 | [Replace Words](https://leetcode.com/problems/replace-words/) | Trie, String | Time: O(n), Space: O(n) | Medium |
| 676 | [Implement Magic Dictionary](https://leetcode.com/problems/implement-magic-dictionary/) | Trie, Hash Map | Time: O(n), Space: O(n) | Medium |
| 677 | [Map Sum Pairs](https://leetcode.com/problems/map-sum-pairs/) | Trie | Time: O(1), Space: O(n) | Medium |
| 720 | [Longest Word in Dictionary](https://leetcode.com/problems/longest-word-in-dictionary/) | Trie | Time: O(n), Space: O(n) | Medium |
| 745 | [Prefix and Suffix Search](https://leetcode.com/problems/prefix-and-suffix-search/) | Trie | Time: O(n), Space: O(n) | Hard |
| 820 | [Short Encoding of Words](https://leetcode.com/problems/short-encoding-of-words/) | Trie | Time: O(n), Space: O(n) | Medium |
| 1032 | [📓 Stream of Characters](../leetcode/1032.ipynb) | <span title="Insert reversed words into a Trie; on each query advance all active suffix-match states one step, returning true if any reaches a terminal node.">Reverse Trie</span> | Time: O(L), Space: O(W·L) | Hard |
| 1065 | [📓 Index Pairs of a String](../leetcode/1065.ipynb) | <span title="Build a trie from all words, then walk the trie from each start index in text to collect all matching index pairs in O(n*L).">Trie</span> | Time: O(n²), Space: O(n) | Easy |
| 1166 | [Design File System](https://leetcode.com/problems/design-file-system/) | Trie, HashMap | Time: O(n), Space: O(n) | Medium |
| 1178 | [Number of Valid Words for Each Puzzle](https://leetcode.com/problems/number-of-valid-words-for-each-puzzle/) | Trie, Bitmasking | Time: O(n), Space: O(n) | Hard |
| 1316 | [Distinct Echo Substrings](https://leetcode.com/problems/distinct-echo-substrings/) | Trie, String, Suffix Array | – | Hard |
| 1408 | [String Matching in an Array](https://leetcode.com/problems/string-matching-in-an-array/) | Trie, Array | Time: O(n), Space: O(n) | Easy |

## Two Pointers

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 11 | [📓 Container With Most Water](../leetcode/0011.ipynb) | <span title="Left and right pointers converge; move the pointer that makes progress toward the target.">Two Pointers</span> | Time: O(n), Space: O(1) | Medium |
| 15 | [📓 3Sum](../leetcode/0015.ipynb) | <span title="Sort first, then use two pointers from both ends to find pairs or triplets in a single sweep.">Sorting + Two Pointers</span> | Time: O(n²), Space: O(1) | Medium |
| 16 | [📓 3Sum Closest](../leetcode/0016.ipynb) | <span title="Sort first, then use two pointers from both ends to find pairs or triplets in a single sweep.">Sorting + Two Pointers</span> | Time: O(n²), Space: O(1) | Medium |
| 18 | [📓 4Sum](../leetcode/0018.ipynb) | <span title="Sort first, then use two pointers from both ends to find pairs or triplets in a single sweep.">Sorting + Two Pointers</span> | Time: O(n³), Space: O(1) | Medium |
| 26 | [📓 Remove Duplicates from Sorted Array](../leetcode/0026.ipynb) | <span title="Left and right pointers converge; move the pointer that makes progress toward the target.">Two Pointers</span> | Time: O(n), Space: O(1) | Easy |
| 27 | [📓 Remove Element](../leetcode/0027.ipynb) | <span title="Left and right pointers converge; move the pointer that makes progress toward the target.">Two Pointers</span> | Time: O(n), Space: O(1) | Easy |
| 42 | [📓 Trapping Rain Water](../leetcode/0042.ipynb) | Two Pointers, Dynamic Programming | Time: O(n), Space: O(1) | Hard |
| 75 | [📓 Sort Colors](../leetcode/0075.ipynb) | Sorting, Two Pointers | Time: O(n), Space: O(1) | Medium |
| 80 | [📓 Remove Duplicates from Sorted Array II](../leetcode/0080.ipynb) | <span title="Advance a write pointer, admitting each element only if it differs from the value two slots behind the write head.">Two Pointers</span> | Time: O(n), Space: O(1) | Medium |
| 88 | [📓 Merge Sorted Array](../leetcode/0088.ipynb) | <span title="Merge two sorted arrays in-place from the back using three index pointers.">Three Pointers (Merge from End)</span> | Time: O(m+n), Space: O(1) | Easy |
| 125 | [📓 Valid Palindrome](../leetcode/0125.ipynb) | String | Time: O(n), Space: O(1) | Easy |
| 167 | [📓 Two Sum II - Input Array Is Sorted](../leetcode/0167.ipynb) | Two Pointers | Time: O(n), Space: O(1) | Medium |
| 259 | [📓 3Sum Smaller](../leetcode/0259.ipynb) | Sorting, Two Pointers | Time: O(n²), Space: O(1) | Medium |
| 283 | [📓 Move Zeroes](../leetcode/0283.ipynb) | <span title="Write pointer fills valid elements in-place; fill pointer finishes trailing padding.">Two Pointers (Write + Fill)</span> | Time: O(n), Space: O(1) | Easy |
| 287 | [📓 Find the Duplicate Number](../leetcode/0287.ipynb) | <span title="Read each number as an arrow to a position and use two walkers to find where the loop begins, which is the duplicate.">Follow the Arrows (Floyd)</span> | Time: O(n), Space: O(1) | Medium |
| 344 | [Reverse String](https://leetcode.com/problems/reverse-string/) | Two Pointers | Time: O(n), Space: O(1) | Easy |
| 345 | [Reverse Vowels of a String](https://leetcode.com/problems/reverse-vowels-of-a-string/) | Two Pointers | Time: O(n), Space: O(1) | Easy |
| 360 | [📓 Sort Transformed Array](../leetcode/0360.ipynb) | <span title="In a valley the largest value is always at one of the two ends, and in a hill the smallest one is.">Compare the Two Ends</span> | Time: O(n), Space: O(1) | Medium |
| 392 | [Is Subsequence](https://leetcode.com/problems/is-subsequence/) | Two Pointers | Time: O(n), Space: O(1) | Easy |
| 443 | [📓 String Compression](../leetcode/0443.ipynb) | <span title="Count a whole group ahead, then write its short form behind; it&#x27;s never longer than the group, so nothing unread is lost.">One Finger Reads, One Writes</span> | Time: O(n), Space: O(1) | Medium |
| 457 | [📓 Circular Array Loop](../leetcode/0457.ipynb) | <span title="Every index has one next index, so a fast walker catches a slow one in a loop, and a failed path can be erased for good.">Slow and Fast Walker, Erase Dead Ends</span> | Time: O(n), Space: O(1) | Medium |
| 481 | [📓 Magical String](../leetcode/0481.ipynb) | <span title="The string holds its own group lengths, so one position reads the next length while the matching group is written at the end.">Read Lengths, Write Groups</span> | Time: O(n), Space: O(n) | Medium |
| 524 | [📓 Longest Word in Dictionary through Deleting](../leetcode/0524.ipynb) | <span title="Taking each letter at its first chance is always safe, so one walk through s tells whether a word fits.">One Walk per Word</span> | Time: O(n·m), Space: O(1) | Medium |
| 611 | [📓 Valid Triangle Number](../leetcode/0611.ipynb) | Sorting, Two Pointers | Time: O(n²), Space: O(1) | Medium |
| 633 | [Sum of Square Numbers](https://leetcode.com/problems/sum-of-square-numbers/) | Math, Two Pointer | Time: O(n), Space: O(1) | Medium |
| 680 | [Valid Palindrome II](https://leetcode.com/problems/valid-palindrome-ii/) | String | Time: O(n), Space: O(1) | Easy |
| 777 | [Swap Adjacent in LR String](https://leetcode.com/problems/swap-adjacent-in-lr-string/) | Two Pointer | Time: O(n), Space: O(1) | Medium |
| 881 | [📓 Boats to Save People](../leetcode/0881.ipynb) | <span title="If the lightest person doesn&#x27;t fit in with the heaviest, nobody does, so the heaviest has to go alone.">Heaviest with Lightest</span> | Time: O(n log n), Space: O(1) | Medium |
| 905 | [📓 Sort Array By Parity](../leetcode/0905.ipynb) | Two Pointers | Time: O(n), Space: O(1) | Easy |
| 917 | [Reverse Only Letters](https://leetcode.com/problems/reverse-only-letters/) | String, Two Pointers | Time: O(n), Space: O(1) | Easy |
| 922 | [Sort Array By Parity II](https://leetcode.com/problems/sort-array-by-parity-ii/) | Array | Time: O(n), Space: O(1) | Easy |
| 923 | [3Sum With Multiplicity](https://leetcode.com/problems/3sum-with-multiplicity/) | Array, Hash Map | Time: O(n²), Space: O(n) | Medium |
| 977 | [Squares of a Sorted Array](https://leetcode.com/problems/squares-of-a-sorted-array/) | Two Pointers, Array | Time: O(n), Space: O(1) | Easy |
| 986 | [📓 Interval List Intersections](../leetcode/0986.ipynb) | <span title="The interval that ends first can&#x27;t meet anything later in the other list, so each step finishes one for good.">Drop the One That Ends First</span> | Time: O(n + m), Space: O(1) | Medium |
| 1099 | [Two Sum Less Than K](https://leetcode.com/problems/two-sum-less-than-k/) | Array, Two Pointers, Binary Search | – | Easy |
| 1213 | [📓 Intersection of Three Sorted Arrays](../leetcode/1213.ipynb) | <span title="Advance the pointer pointing at the smallest value; record and advance all three when they agree.">Three Pointers</span> | Time: O(n1 + n2 + n3), Space: O(1) | Easy |
| 1237 | [Find Positive Integer Solution for a Given Equation](https://leetcode.com/problems/find-positive-integer-solution-for-a-given-equation/) | Math, Two Pointers, Binary Search | – | Medium |
| 1268 | [📓 Search Suggestions System](../leetcode/1268.ipynb) | <span title="In a sorted list, all the words with the same beginning stand together, and each new letter only pushes the two ends inwards.">Sort, Then Narrow the Range</span> | Time: O(S log n + m), Space: O(1) | Medium |
| 1471 | [The k Strongest Values in an Array](https://leetcode.com/problems/the-k-strongest-values-in-an-array/) | Array, Two Pointers, Sorting | – | Medium |

## Union Find

| # | Problem | Approach | Complexity | Level |
|:---:|---|---|---|---|
| 261 | [📓 Graph Valid Tree](../leetcode/0261.ipynb) | Union Find, DFS | Time: O(n·α(n)), Space: O(n) | Medium |
| 305 | [📓 Number of Islands II](../leetcode/0305.ipynb) | <span title="A new square adds one island and takes off one for each different island it touches, and the leaders tell which neighbors belong together.">One Leader per Island</span> | Time: O(m·n + k·log(m·n)), Space: O(m·n) | Hard |
| 323 | [📓 Number of Connected Components in an Undirected Graph](../leetcode/0323.ipynb) | <span title="Start with n groups and take one off for every line that joins two different groups.">Union-Find, Counting Down</span> | Time: O(n + E), Space: O(n) | Medium |
| 684 | [📓 Redundant Connection](../leetcode/0684.ipynb) | Union-Find | Time: O(n·α(n)), Space: O(n) | Medium |
| 685 | [📓 Redundant Connection II](../leetcode/0685.ipynb) | Union-Find | Time: O(n·α(n)), Space: O(n) | Hard |
| 721 | [📓 Accounts Merge](../leetcode/0721.ipynb) | <span title="Each email remembers its first account, so a second sighting joins two accounts without comparing any pairs.">Join accounts by shared emails</span> | Time: O(E log E), Space: O(E) | Medium |
| 803 | [Bricks Falling When Hit](https://leetcode.com/problems/bricks-falling-when-hit/) | Union-Find, Graph | Time: O(n), Space: O(n) | Hard |
| 827 | [Making A Large Island](https://leetcode.com/problems/making-a-large-island/) | Union-Find, DFS | Time: O(n²), Space: O(n²) | Hard |
| 839 | [Similar String Groups](https://leetcode.com/problems/similar-string-groups/) | Union-Find | Time: O(n²), Space: O(n) | Hard |
| 886 | [📓 Possible Bipartition](../leetcode/0886.ipynb) | <span title="With only two groups, everybody that one person can&#x27;t be with has to be in the same one.">Join the enemies of each person</span> | Time: O(n + E log n), Space: O(n) | Medium |
| 947 | [📓 Most Stones Removed with Same Row or Column](../leetcode/0947.ipynb) | <span title="Each stone ties its row to its column, and in every connected group all stones can go except the last one.">Connect Rows with Columns</span> | Time: O(n log n), Space: O(n) | Medium |
| 952 | [Largest Component Size by Common Factor](https://leetcode.com/problems/largest-component-size-by-common-factor/) | Union Find | Time: O(n log n), Space: O(n) | Hard |
| 990 | [📓 Satisfiability of Equality Equations](../leetcode/0990.ipynb) | <span title="Once all the == equations have filled the bags, a != fails exactly if both of its letters are in the same bag.">Equal First, Unequal Later</span> | Time: O(n), Space: O(1) | Medium |
| 1061 | [Lexicographically Smallest Equivalent String](https://leetcode.com/problems/lexicographically-smallest-equivalent-string/) | Union Find | Time: O(n), Space: O(n) | Medium |
| 1101 | [The Earliest Moment When Everyone Become Friends](https://leetcode.com/problems/the-earliest-moment-when-everyone-become-friends/) | Union Find, Array, Sorting | – | Medium |
| 1135 | [📓 Connecting Cities With Minimum Cost](../leetcode/1135.ipynb) | <span title="Sort edges by cost and greedily union components; stop as soon as n-1 edges span all cities or declare disconnected.">Kruskal's MST (Union-Find)</span> | Time: O(m log m), Space: O(n) | Medium |
| 1168 | [Optimize Water Distribution in a Village](https://leetcode.com/problems/optimize-water-distribution-in-a-village/) | Union-Find, Graph | Time: O(n), Space: O(n) | Hard |
| 1202 | [📓 Smallest String With Swaps](../leetcode/1202.ipynb) | <span title="Linked positions can put their letters into any order, so each group just hands out its letters from the smallest to the largest.">Group Positions, Sort Each Group</span> | Time: O(n log n), Space: O(n) | Medium |
| 1319 | [📓 Number of Operations to Make Network Connected](../leetcode/1319.ipynb) | <span title="With at least n - 1 cables there are always enough spare ones, and each move joins two networks, so the answer is the number of networks minus 1.">Count Networks, Don't Rewire</span> | Time: O(n), Space: O(n) | Medium |
| 1361 | [Validate Binary Tree Nodes](https://leetcode.com/problems/validate-binary-tree-nodes/) | Union-Find, Graph | Time: O(n), Space: O(n) | Medium |
| 1489 | [Find Critical and Pseudo-Critical Edges in Minimum Spanning Tree](https://leetcode.com/problems/find-critical-and-pseudo-critical-edges-in-minimum-spanning-tree/) | Union Find, Graph, Kruskal | – | Hard |
