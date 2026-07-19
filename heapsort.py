"""
Heapsort
MSCS-532 Assignment 4, Part 1

An in-place heapsort built on an array-based max-heap. The array itself
is the heap: for a node at index i, the children live at 2i + 1 and
2i + 2, so no pointers or node objects are needed.

Steps:
  1. build_max_heap turns the raw array into a max-heap in O(n) using
     Floyd's bottom-up method: sift down every internal node, starting
     from the last one.
  2. Repeatedly swap the root (the maximum) to the end of the active
     region, shrink the region by one, and sift the new root down.
     Each of the n - 1 extractions costs O(log n).

The sift-down (_max_heapify) is iterative, so there is no recursion
depth to worry about on large inputs.
"""


def _max_heapify(arr, heap_size, i):
    """Sift arr[i] down until the subtree rooted at i is a max-heap.

    Assumes the subtrees under i's children already satisfy the heap
    property. Iterative version of the textbook MAX-HEAPIFY.
    """
    while True:
        left = 2 * i + 1
        right = 2 * i + 2
        largest = i
        if left < heap_size and arr[left] > arr[largest]:
            largest = left
        if right < heap_size and arr[right] > arr[largest]:
            largest = right
        if largest == i:
            return
        arr[i], arr[largest] = arr[largest], arr[i]
        i = largest


def build_max_heap(arr):
    """Turn arr into a max-heap in place, in O(n) total time.

    Indices n//2 .. n-1 are leaves and already trivial heaps, so only
    the internal nodes need a sift-down, processed bottom-up.
    """
    n = len(arr)
    for i in range(n // 2 - 1, -1, -1):
        _max_heapify(arr, n, i)


def heapsort(arr):
    """Sort a list in place in ascending order. Returns the same list.

    Handles empty arrays, single elements, sorted and reverse-sorted
    input, and repeated elements.
    """
    n = len(arr)
    build_max_heap(arr)
    for end in range(n - 1, 0, -1):
        arr[0], arr[end] = arr[end], arr[0]   # move current max to the end
        _max_heapify(arr, end, 0)             # restore heap on the rest
    return arr


def _self_test():
    import random
    cases = [
        [],
        [7],
        [3, 1, 2],
        [1, 2, 3, 4, 5],
        [5, 4, 3, 2, 1],
        [2, 2, 2, 2, 2],
        [4, 1, 4, 2, 4, 3, 4],
        [random.randint(0, 100) for _ in range(1000)],
    ]
    for case in cases:
        a = list(case)
        heapsort(a)
        assert a == sorted(case), f"failed on {case[:10]}..."
    print("All correctness tests passed.")


if __name__ == "__main__":
    _self_test()
