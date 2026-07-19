# MSCS-532 Assignment 4: Heap Data Structures

Heapsort and an array-based max-heap priority queue for task scheduling, implemented from scratch in Python, with benchmarks against Quicksort and Merge Sort and a written analysis.

## Files

| File | What it is |
|---|---|
| `heapsort.py` | In-place heapsort on an array-based max-heap (Floyd bottom-up build) |
| `priority_queue.py` | Max-heap priority queue with a Task class and O(log n) key updates |
| `benchmark.py` | Runs all timing experiments; includes from-scratch quicksort and merge sort for the comparison |
| `scheduler.py` | Discrete-time scheduler simulation on the priority queue, with and without aging |
| `results.txt` | Raw output from the benchmark run used in the report |
| `results.xlsx` | Benchmark results in Excel, one tab per part |
| `REPORT.md` | Design choices, complexity analysis, empirical results, and discussion |

## How to run

Requires Python 3.10+. No external packages.

```bash
# Correctness self-tests
python3 heapsort.py
python3 priority_queue.py

# Full benchmark suite (about a minute)
python3 benchmark.py

# Scheduler simulation (static priorities vs aging)
python3 scheduler.py
```

## Using the priority queue

```python
from priority_queue import MaxHeapPriorityQueue, Task

pq = MaxHeapPriorityQueue()
pq.insert(Task(task_id="backup", priority=3, arrival_time=0, deadline=100))
pq.insert(Task(task_id="alert", priority=9, arrival_time=1, deadline=5))

pq.increase_key("backup", 10)   # backup is now most urgent
next_task = pq.extract_max()    # -> the "backup" task
pq.is_empty()                   # False
```

## Summary of findings

- Heapsort ran in Θ(n log n) on every distribution: its time at n = 16,000 varied by under 12 percent across random, sorted, and reverse-sorted input, because build_max_heap erases the input order before extraction begins.
- Randomized Quicksort was 15 to 25 percent faster than heapsort on all three distributions, a pure constant-factor gap from cache-friendly linear partition scans versus heapsort's strided sift-downs.
- Merge Sort matched quicksort on random input and was fastest on ordered input in Python, at the cost of Θ(n) auxiliary space; heapsort is the only one of the three that sorts in O(1) extra space.
- The scheduler simulation under sustained overload showed pure priority scheduling starving low-priority tasks (worst wait 1,127 ticks, 31.5% deadlines met), while aging via increase_key bounded the worst wait at 414 ticks at the cost of overall deadline compliance, an explicit fairness-versus-throughput tradeoff.
- Priority queue insert, extract_max, and increase_key/decrease_key are all O(log n), with an O(1) position map making the key updates possible without an O(n) search. Measured: extract_max grew from 1.91 to 3.26 microseconds as the queue grew 16x (5,000 to 80,000 tasks), the slow growth a logarithmic curve predicts, while random inserts stayed near constant at about 0.3 microseconds.
