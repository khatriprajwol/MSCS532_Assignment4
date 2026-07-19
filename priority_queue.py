"""
Priority Queue for Task Scheduling
MSCS-532 Assignment 4, Part 2

An array-based binary MAX-heap of Task objects: the scheduler always
runs the highest-priority task next, and extract_max hands it over in
O(log n).

Design choices:
  - The heap lives in a plain Python list. The array representation
    makes parent/child navigation pure index arithmetic ((i - 1) // 2,
    2i + 1, 2i + 2), keeps the tree complete by construction, and
    stores everything contiguously with no pointer overhead.
  - A position map (task_id -> current index) rides along with the
    heap. Without it, increase_key/decrease_key would need an O(n)
    scan just to find the task; with it, locating the task is O(1)
    and the whole operation is O(log n).
  - Ties on priority are broken by earlier arrival_time, so the
    scheduler is fair among equal-priority tasks.

Operation costs (n tasks in the queue):
  insert          O(log n)   append + sift up
  extract_max     O(log n)   swap root/last, pop, sift down
  increase_key    O(log n)   update + sift up
  decrease_key    O(log n)   update + sift down
  is_empty        O(1)
"""


class Task:
    """One schedulable unit of work."""

    __slots__ = ("task_id", "priority", "arrival_time", "deadline", "payload")

    def __init__(self, task_id, priority, arrival_time=0, deadline=None,
                 payload=None):
        self.task_id = task_id
        self.priority = priority
        self.arrival_time = arrival_time
        self.deadline = deadline
        self.payload = payload

    def __repr__(self):
        return (f"Task(id={self.task_id!r}, priority={self.priority}, "
                f"arrival={self.arrival_time}, deadline={self.deadline})")


class MaxHeapPriorityQueue:
    """Binary max-heap of Tasks keyed on (priority, -arrival_time)."""

    def __init__(self):
        self._heap = []        # the array IS the heap
        self._index = {}       # task_id -> position in self._heap

    # ---------- ordering ----------

    @staticmethod
    def _beats(a, b):
        """True if task a should sit above task b in the heap."""
        if a.priority != b.priority:
            return a.priority > b.priority
        return a.arrival_time < b.arrival_time   # earlier arrival wins ties

    # ---------- public operations ----------

    def is_empty(self):
        """O(1)."""
        return len(self._heap) == 0

    def __len__(self):
        return len(self._heap)

    def insert(self, task):
        """Add a task. O(log n): one append plus a sift up."""
        if task.task_id in self._index:
            raise KeyError(f"task_id {task.task_id!r} already in queue")
        self._heap.append(task)
        self._index[task.task_id] = len(self._heap) - 1
        self._sift_up(len(self._heap) - 1)

    def peek_max(self):
        """Return (without removing) the highest-priority task. O(1)."""
        if self.is_empty():
            raise IndexError("peek from empty priority queue")
        return self._heap[0]

    def extract_max(self):
        """Remove and return the highest-priority task. O(log n)."""
        if self.is_empty():
            raise IndexError("extract from empty priority queue")
        top = self._heap[0]
        last = self._heap.pop()
        del self._index[top.task_id]
        if self._heap:
            self._heap[0] = last
            self._index[last.task_id] = 0
            self._sift_down(0)
        return top

    def increase_key(self, task_id, new_priority):
        """Raise a task's priority. O(log n): O(1) lookup + sift up."""
        i = self._index[task_id]
        task = self._heap[i]
        if new_priority < task.priority:
            raise ValueError("increase_key called with a lower priority")
        task.priority = new_priority
        self._sift_up(i)

    def decrease_key(self, task_id, new_priority):
        """Lower a task's priority. O(log n): O(1) lookup + sift down."""
        i = self._index[task_id]
        task = self._heap[i]
        if new_priority > task.priority:
            raise ValueError("decrease_key called with a higher priority")
        task.priority = new_priority
        self._sift_down(i)

    # ---------- internal heap mechanics ----------

    def _swap(self, i, j):
        h = self._heap
        h[i], h[j] = h[j], h[i]
        self._index[h[i].task_id] = i
        self._index[h[j].task_id] = j

    def _sift_up(self, i):
        while i > 0:
            parent = (i - 1) // 2
            if self._beats(self._heap[i], self._heap[parent]):
                self._swap(i, parent)
                i = parent
            else:
                return

    def _sift_down(self, i):
        n = len(self._heap)
        while True:
            left = 2 * i + 1
            right = 2 * i + 2
            best = i
            if left < n and self._beats(self._heap[left], self._heap[best]):
                best = left
            if right < n and self._beats(self._heap[right], self._heap[best]):
                best = right
            if best == i:
                return
            self._swap(i, best)
            i = best


def _self_test():
    import random

    pq = MaxHeapPriorityQueue()
    assert pq.is_empty()

    # Insert tasks with random priorities, extract in sorted order.
    n = 1000
    tasks = [Task(task_id=i, priority=random.randint(0, 10 ** 6),
                  arrival_time=i) for i in range(n)]
    for t in tasks:
        pq.insert(t)
    assert len(pq) == n and not pq.is_empty()

    out = [pq.extract_max().priority for _ in range(n)]
    assert out == sorted(out, reverse=True), "extract order broken"
    assert pq.is_empty()

    # Key updates move tasks correctly.
    for t in [Task("a", 5, 0), Task("b", 3, 1), Task("c", 8, 2)]:
        pq.insert(t)
    pq.increase_key("b", 100)
    assert pq.peek_max().task_id == "b"
    pq.decrease_key("b", 1)
    assert pq.peek_max().task_id == "c"

    # Ties break by earlier arrival.
    pq2 = MaxHeapPriorityQueue()
    pq2.insert(Task("late", 7, arrival_time=10))
    pq2.insert(Task("early", 7, arrival_time=1))
    assert pq2.extract_max().task_id == "early"

    # Errors on bad usage.
    try:
        pq.increase_key("a", 0)
        raise AssertionError("should have rejected lowering via increase_key")
    except ValueError:
        pass

    print("All correctness tests passed.")


if __name__ == "__main__":
    _self_test()
