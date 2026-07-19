# Assignment 4: Heap Data Structures: Implementation, Analysis, and Applications

## Part 1: Heapsort

### Implementation notes

The sort in `heapsort.py` runs on an array-based max-heap: the input list itself is the heap, with the children of index i at 2i + 1 and 2i + 2. `build_max_heap` uses Floyd's bottom-up method, sifting down every internal node from the last one to the root. After that, the sort loop swaps the root (the current maximum) to the end of the active region, shrinks the region by one, and sifts the new root down. The sift-down is iterative, so there is no recursion depth to worry about on large inputs. The self-test covers empty arrays, single elements, sorted and reverse-sorted input, and heavy duplicates.

### Time complexity: why Θ(n log n) in all cases

The sort has two phases. Building the heap costs O(n), not O(n log n) as a naive count suggests. A node at height h needs at most h swaps to sift down, and a heap of n elements has at most ⌈n / 2^(h+1)⌉ nodes at height h. Summing h · n / 2^(h+1) over all heights gives n times a series that converges to a constant, so the total is O(n) (Floyd, 1964).

The extraction phase dominates. It runs n - 1 times, and each extraction sifts the new root down a heap whose height is ⌊log n⌋, so each costs O(log n) and the phase costs O(n log n) in the worst case.

The important property is that this bound holds in the best and average cases too, not just the worst. The reason is that the input's initial order stops mattering the moment `build_max_heap` finishes: sorted, reverse-sorted, and random arrays all become max-heaps, and from that point the algorithm does the same kind of work regardless of where it started. Each extraction places a leaf value at the root, and a value taken from the bottom of the heap is small, so it almost always sifts all the way back down. Most of the n - 1 extractions therefore do Θ(log n) work even on friendly input, which makes the total Θ(n log n) for best, average, and worst case alike. The one exception is degenerate input such as all-equal elements, where every sift-down stops immediately and the sort finishes in O(n); for arrays with distinct keys the Θ(n log n) bound is tight in every case.

### Space complexity and overheads

Heapsort sorts in place: the heap and the sorted output share the input array, and the only extra state is a handful of index variables, so auxiliary space is O(1). With the iterative sift-down there is no recursion stack at all. The tradeoff is constant-factor overhead. Sift-down jumps between index i and 2i + 1, so successive memory accesses land far apart, which is unfriendly to CPU caches compared with quicksort's linear partition scans. Heapsort is also not stable: the root-to-end swaps reorder equal elements.

## Comparison with Quicksort and Merge Sort

I benchmarked heapsort against my own from-scratch implementations of randomized quicksort (uniform random pivot, three-way partition) and top-down merge sort, on three distributions at five sizes from 1,000 to 16,000 elements, averaging five trials per point, on a MacBook Pro running Python 3.11 (random seed 42). Times are milliseconds; full numbers are in `results.txt` and `results.xlsx`.

| Input | Heapsort (n = 16,000) | Quicksort | Merge Sort |
|---|---|---|---|
| Random | 13.4 | 10.0 | 10.9 |
| Sorted | 13.3 | 10.3 | 6.9 |
| Reverse-sorted | 11.7 | 10.2 | 6.7 |

Three observations, all consistent with the theory.

**Heapsort is the flattest of the three.** Its time at n = 16,000 varies by only about 12 percent across the distributions, and doubling n slightly more than doubles the time. That is Θ(n log n) in all cases showing up directly: after build_max_heap, the original order is gone, so the input distribution has almost nothing left to influence.

**Quicksort edges heapsort on every distribution.** Both are Θ(n log n) here (the random pivot protects quicksort from its ordered-input worst case), so the gap is pure constant factor: quicksort's partition scans an array left to right, which caches well, while heapsort's sift-downs hop across the array. The 15 to 25 percent advantage matches that explanation.

**Merge sort wins on ordered input in this Python setup.** On sorted and reverse-sorted arrays it runs in roughly half heapsort's time. Merge sort does the same Θ(n log n) comparison count regardless of order, but when the input is ordered, each merge takes one branch direction almost every time and drains one side in bulk through list `extend`, which Python executes at C speed. That is an implementation-level effect rather than an asymptotic one, and it comes at a cost heapsort never pays: merge sort allocates Θ(n) auxiliary space per merge, while heapsort stays in place.

The overall picture matches the standard tradeoff. Heapsort buys a guaranteed Θ(n log n) with O(1) extra space, and pays a constant factor for it. Quicksort is the fastest on typical data but leans on randomization for its guarantee. Merge sort is predictable and stable but pays Θ(n) memory.

## Part 2: Priority Queue

### Data structure choice

The queue in `priority_queue.py` is a binary max-heap stored in a plain Python list. I chose the array over an explicit node-and-pointer tree for three reasons. Navigation is pure index arithmetic: parent (i - 1) // 2, children 2i + 1 and 2i + 2, with no pointer fields to maintain. The tree stays complete by construction, since inserts append at the end and removals pop from the end, which is exactly the shape that keeps the height at ⌊log n⌋. And the elements sit contiguously in memory, which is cheaper than chasing pointers.

Tasks are instances of a `Task` class carrying `task_id`, `priority`, `arrival_time`, `deadline`, and an optional payload. I chose a **max-heap** because the scheduling policy is highest-priority-first: the scheduler repeatedly asks for the most urgent task, which is exactly what `extract_max` returns in O(log n). Ties on priority break toward the earlier `arrival_time`, so equal-priority tasks run first-come-first-served rather than in arbitrary heap order.

One design decision matters more than it looks: a position map (`task_id` to current array index) is maintained alongside the heap, updated inside every swap. Without it, `increase_key` and `decrease_key` would need an O(n) scan just to find the task before doing an O(log n) fix-up. With it, the lookup is O(1) and the whole operation is O(log n).

### Core operations and their costs

**insert(task)** appends the task at the end of the array (index n, keeping the tree complete) and sifts it up: while it beats its parent, swap. The path to the root has length at most ⌊log n⌋, so insert is O(log n). Worst case is a new maximum, which climbs the full height.

**extract_max()** saves the root, moves the last element into the root slot, pops the array, and sifts the new root down, swapping with the larger child until the heap property holds. Again one root-to-leaf path at most, so O(log n).

**increase_key(task_id, p)** finds the task through the position map in O(1), raises its priority, and sifts up, since a larger key can only need to move toward the root. **decrease_key** is symmetric and sifts down. Both are O(log n). Both also validate direction and raise an error if called with a key change in the wrong direction.

**is_empty()** checks the array length: O(1).

### Empirical check

I timed the operations at queue sizes from 5,000 to 80,000 tasks with random priorities. Times are average microseconds per operation.

| Queue size n | Insert | Extract max | Increase key |
|---|---|---|---|
| 5,000 | 0.28 | 1.91 | 0.55 |
| 20,000 | 0.31 | 2.51 | 1.01 |
| 80,000 | 0.30 | 3.26 | 1.16 |

Extract max and increase key grow with log n: a 16x increase in n (5,000 to 80,000) raises their cost by only about 70 to 110 percent, the slow growth a logarithmic curve predicts. Insert stays near constant, and that is expected rather than a contradiction: a randomly valued new task usually beats only a few ancestors before stopping, so the average sift-up is O(1) even though the worst case is O(log n). Extract max has no such luck, because the element it sifts down came from the bottom of the heap and almost always travels the full height. The scheduler consequence is direct: even with 80,000 pending tasks, picking the next task to run costs about 8 microseconds.

### Scheduler simulation

`scheduler.py` drives the queue as a discrete-time, non-preemptive scheduler: 500 tasks with random priorities, durations, and deadlines arrive over 1,000 ticks, carrying 1,237 ticks of total work, so the system is under sustained overload and choices matter. The CPU always runs the highest-priority ready task next. The same task set runs twice: once with static priorities, and once with aging, where any task that has waited 50 ticks gets its priority bumped by one through `increase_key`, which is exactly the O(log n) in-place promotion that operation exists for.

| Run | Band | Avg wait | Max wait | Deadline met |
|---|---|---|---|---|
| Aging off | high (8-10) | 1.6 | 9 | 100.0% |
| | mid (4-7) | 13.5 | 100 | 98.6% |
| | low (1-3) | 435.6 | 1,127 | 31.5% |
| Aging on | high (8-10) | 17.8 | 106 | 98.8% |
| | mid (4-7) | 121.5 | 287 | 73.1% |
| | low (1-3) | 279.4 | 414 | 36.2% |

The static run shows the classic failure of pure priority scheduling: high-priority tasks are served almost instantly while low-priority tasks starve, with a worst wait of 1,127 ticks, longer than the entire arrival window. Aging fixes exactly that: the worst low-priority wait drops to 414 ticks, because a task that waits long enough eventually outranks the fresh arrivals above it.

The honest part of the result is what aging costs. Overall deadline compliance falls from 81.6 percent to 71.8 percent, with the mid band paying most of it (98.6 to 73.1 percent). Under overload, someone must miss deadlines; static priorities concentrate all the missing on the low band, while aging spreads the pain upward to buy a bounded worst case. Which policy is right depends on the system: a hard-real-time controller wants the static behavior for its critical tasks, while a shared job server usually prefers aging, since unbounded starvation is worse than a lower aggregate hit rate. The data structure supports either policy at O(log n) per decision.

## Closing observations

The heap earns its place by making a weak promise cheaply. It does not keep everything sorted, only the maximum instantly available, and that weaker invariant is exactly why every operation stays logarithmic. Heapsort leans on it for a distribution-proof Θ(n log n) sort in O(1) space, and the task scheduler leans on it to always know the most urgent task without paying to order the rest.
