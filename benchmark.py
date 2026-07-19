"""
Empirical benchmarks for Assignment 4.

Part 1: Heapsort vs Randomized Quicksort vs Merge Sort on three input
        distributions (random, sorted, reverse-sorted) at several sizes.
        The comparison sorts are implemented here, from scratch, so the
        race is between my own implementations, not Python built-ins.
Part 2: Average cost of priority queue operations (insert, extract_max,
        increase_key) at growing queue sizes, to show the O(log n) trend.

Times are wall-clock, averaged over several trials.
"""

import random
import time

from heapsort import heapsort
from priority_queue import MaxHeapPriorityQueue, Task

TRIALS = 5
SIZES = [1000, 2000, 4000, 8000, 16000]


# ---------- comparison sorts, from scratch ----------

def randomized_quicksort(arr):
    """In-place quicksort with a uniformly random pivot (three-way)."""
    _rqs(arr, 0, len(arr) - 1)
    return arr


def _rqs(arr, low, high):
    while low < high:
        r = random.randint(low, high)
        arr[low], arr[r] = arr[r], arr[low]
        pivot = arr[low]
        lt, i, gt = low, low + 1, high
        while i <= gt:
            if arr[i] < pivot:
                arr[lt], arr[i] = arr[i], arr[lt]
                lt += 1
                i += 1
            elif arr[i] > pivot:
                arr[i], arr[gt] = arr[gt], arr[i]
                gt -= 1
            else:
                i += 1
        if lt - low < high - gt:
            _rqs(arr, low, lt - 1)
            low = gt + 1
        else:
            _rqs(arr, gt + 1, high)
            high = lt - 1


def merge_sort(arr):
    """Top-down merge sort. Returns a new sorted list."""
    n = len(arr)
    if n <= 1:
        return list(arr)
    mid = n // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


# ---------- Part 1 ----------

def make_input(kind, n):
    if kind == "random":
        return [random.randint(0, n) for _ in range(n)]
    if kind == "sorted":
        return list(range(n))
    if kind == "reverse":
        return list(range(n, 0, -1))
    raise ValueError(kind)


def time_sort(sort_fn, data):
    arr = list(data)
    start = time.perf_counter()
    sort_fn(arr)
    return (time.perf_counter() - start) * 1000.0


def run_sorting_benchmarks():
    print("=" * 72)
    print("Part 1: Heapsort vs Quicksort vs Merge Sort (times in ms)")
    print("=" * 72)
    for kind in ["random", "sorted", "reverse"]:
        print(f"\nInput distribution: {kind}")
        print(f"{'n':>8} {'heapsort':>10} {'quicksort':>10} {'merge sort':>11}")
        for n in SIZES:
            totals = {"heap": 0.0, "quick": 0.0, "merge": 0.0}
            for _ in range(TRIALS):
                data = make_input(kind, n)
                totals["heap"] += time_sort(heapsort, data)
                totals["quick"] += time_sort(randomized_quicksort, data)
                totals["merge"] += time_sort(merge_sort, data)
            print(f"{n:>8} {totals['heap']/TRIALS:>10.3f} "
                  f"{totals['quick']/TRIALS:>10.3f} "
                  f"{totals['merge']/TRIALS:>11.3f}")


# ---------- Part 2 ----------

def run_pq_benchmarks():
    print()
    print("=" * 72)
    print("Part 2: Priority queue operation cost vs queue size "
          "(avg microseconds per op)")
    print("=" * 72)
    print(f"\n{'n':>8} {'insert':>10} {'extract_max':>12} {'increase_key':>13}")
    for n in [5000, 10000, 20000, 40000, 80000]:
        pq = MaxHeapPriorityQueue()
        tasks = [Task(task_id=i, priority=random.randint(0, 10 ** 6),
                      arrival_time=i) for i in range(n)]

        start = time.perf_counter()
        for t in tasks:
            pq.insert(t)
        insert_us = (time.perf_counter() - start) / n * 1e6

        # increase_key on a sample of live tasks
        sample = random.sample(range(n), 2000)
        start = time.perf_counter()
        for tid in sample:
            pq.increase_key(tid, pq._heap[pq._index[tid]].priority
                            + random.randint(1, 10 ** 6))
        inc_us = (time.perf_counter() - start) / len(sample) * 1e6

        start = time.perf_counter()
        while not pq.is_empty():
            pq.extract_max()
        extract_us = (time.perf_counter() - start) / n * 1e6

        print(f"{n:>8} {insert_us:>10.3f} {extract_us:>12.3f} {inc_us:>13.3f}")


if __name__ == "__main__":
    random.seed(42)
    run_sorting_benchmarks()
    run_pq_benchmarks()
