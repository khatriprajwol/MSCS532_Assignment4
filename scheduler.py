"""
Task Scheduler Simulation
MSCS-532 Assignment 4, Part 2

A discrete-time, non-preemptive scheduler driven by the max-heap
priority queue. Tasks arrive over time, wait in the queue, and the CPU
always runs the highest-priority ready task next (ties go to the
earlier arrival).

The simulation runs twice on the same task set:

  1. aging OFF: pure highest-priority-first. Under sustained load this
     starves low-priority tasks, which is the classic failure mode of
     static priority scheduling.
  2. aging ON: every time the CPU picks a task, any task that has been
     waiting longer than AGING_INTERVAL gets its priority bumped
     through increase_key. Long waits therefore convert into priority,
     which bounds starvation. This is also the operation increase_key
     exists for: an O(log n) in-place promotion of a queued task.

Reported per run: average and maximum wait split by priority band, and
the percentage of tasks that finished before their deadline.
"""

import random

from priority_queue import MaxHeapPriorityQueue, Task

NUM_TASKS = 500
ARRIVAL_WINDOW = 1000     # arrivals spread over ticks [0, 1000)
DURATION_RANGE = (1, 4)   # each task runs 1..4 ticks
PRIORITY_RANGE = (1, 10)
DEADLINE_SLACK = (50, 400)
AGING_INTERVAL = 50       # bump priority after this many ticks waiting
AGING_STEP = 1


def make_tasks(seed):
    rng = random.Random(seed)
    tasks = []
    for i in range(NUM_TASKS):
        arrival = rng.randrange(ARRIVAL_WINDOW)
        tasks.append({
            "task_id": i,
            "priority": rng.randint(*PRIORITY_RANGE),
            "arrival_time": arrival,
            "duration": rng.randint(*DURATION_RANGE),
            "deadline": arrival + rng.randint(*DEADLINE_SLACK),
        })
    tasks.sort(key=lambda t: t["arrival_time"])
    return tasks


def simulate(tasks, aging):
    pq = MaxHeapPriorityQueue()
    waiting = {}          # task_id -> spec, for tasks currently queued
    last_aged = {}        # task_id -> last tick its priority was bumped
    finished = []
    clock = 0
    next_arrival = 0

    def admit_arrivals(now):
        nonlocal next_arrival
        while next_arrival < len(tasks) and \
                tasks[next_arrival]["arrival_time"] <= now:
            spec = tasks[next_arrival]
            pq.insert(Task(task_id=spec["task_id"],
                           priority=spec["priority"],
                           arrival_time=spec["arrival_time"],
                           deadline=spec["deadline"]))
            waiting[spec["task_id"]] = spec
            last_aged[spec["task_id"]] = spec["arrival_time"]
            next_arrival += 1

    def apply_aging(now):
        for tid, spec in waiting.items():
            if now - last_aged[tid] >= AGING_INTERVAL:
                current = pq._heap[pq._index[tid]].priority
                pq.increase_key(tid, current + AGING_STEP)
                last_aged[tid] = now

    while len(finished) < len(tasks):
        admit_arrivals(clock)
        if pq.is_empty():
            # CPU idle: jump to the next arrival.
            clock = tasks[next_arrival]["arrival_time"]
            continue
        if aging:
            apply_aging(clock)
        task = pq.extract_max()
        spec = waiting.pop(task.task_id)
        last_aged.pop(task.task_id, None)
        start = clock
        clock += spec["duration"]
        finished.append({
            "base_priority": spec["priority"],   # priority before any aging
            "wait": start - spec["arrival_time"],
            "met_deadline": clock <= spec["deadline"],
        })
    return finished


def band(p):
    if p >= 8:
        return "high (8-10)"
    if p >= 4:
        return "mid (4-7)"
    return "low (1-3)"


def report(label, finished):
    print(f"\n--- {label} ---")
    print(f"{'priority band':>14} {'tasks':>6} {'avg wait':>9} "
          f"{'max wait':>9} {'deadline met':>13}")
    for b in ["high (8-10)", "mid (4-7)", "low (1-3)"]:
        rows = [f for f in finished if band(f["base_priority"]) == b]
        avg_wait = sum(f["wait"] for f in rows) / len(rows)
        max_wait = max(f["wait"] for f in rows)
        met = 100.0 * sum(f["met_deadline"] for f in rows) / len(rows)
        print(f"{b:>14} {len(rows):>6} {avg_wait:>9.1f} "
              f"{max_wait:>9} {met:>12.1f}%")
    overall = 100.0 * sum(f["met_deadline"] for f in finished) / len(finished)
    print(f"{'overall':>14} {len(finished):>6} "
          f"{sum(f['wait'] for f in finished)/len(finished):>9.1f} "
          f"{max(f['wait'] for f in finished):>9} {overall:>12.1f}%")


if __name__ == "__main__":
    tasks = make_tasks(seed=42)
    total_work = sum(t["duration"] for t in tasks)
    print("Scheduler simulation: "
          f"{NUM_TASKS} tasks, {total_work} ticks of work arriving over "
          f"{ARRIVAL_WINDOW} ticks (sustained overload)")
    report("Aging OFF (static priorities)", simulate(tasks, aging=False))
    report(f"Aging ON (+{AGING_STEP} priority per {AGING_INTERVAL} "
           "ticks waited, via increase_key)", simulate(tasks, aging=True))
