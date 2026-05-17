# Sorting algorithms written as generators - each yields a "frame" describing
# what to highlight, so the visualiser can step through one frame per tick
# instead of blocking. Red = comparing, green = writing.

from __future__ import annotations


def _frame(array, compare=None, swap=None, sorted_idx=None, note=""):
    return {
        "array": list(array),
        "compare": list(compare or []),
        "swap": list(swap or []),
        "sorted": list(sorted_idx or []),
        "note": note,
    }


def bubble_sort(array):
    a = list(array)
    n = len(a)
    done = []
    for i in range(n):
        for j in range(0, n - i - 1):
            yield _frame(a, compare=[j, j + 1], sorted_idx=done,
                         note=f"Bubble: compare idx {j} & {j+1}")
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                yield _frame(a, swap=[j, j + 1], sorted_idx=done,
                             note=f"Bubble: swap idx {j} & {j+1}")
        done = list(range(n - i - 1, n))
    yield _frame(a, sorted_idx=list(range(n)), note="Bubble sort complete")


def selection_sort(array):
    a = list(array)
    n = len(a)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            yield _frame(a, compare=[min_idx, j], sorted_idx=list(range(i)),
                         note=f"Selection: scanning for min, checking idx {j}")
            if a[j] < a[min_idx]:
                min_idx = j
        if min_idx != i:
            a[i], a[min_idx] = a[min_idx], a[i]
            yield _frame(a, swap=[i, min_idx], sorted_idx=list(range(i)),
                         note=f"Selection: place min at idx {i}")
    yield _frame(a, sorted_idx=list(range(n)), note="Selection sort complete")


def merge_sort(array):
    # work on index ranges over one shared list so the bars stay in place
    a = list(array)

    def _msort(lo, hi):
        if hi - lo <= 1:
            return
        mid = (lo + hi) // 2
        yield _frame(a, compare=list(range(lo, hi)),
                     note=f"Split [{lo}:{hi}] into [{lo}:{mid}] & [{mid}:{hi}]")
        yield from _msort(lo, mid)
        yield from _msort(mid, hi)
        left = a[lo:mid]
        right = a[mid:hi]
        i = j = 0
        k = lo
        while i < len(left) and j < len(right):
            yield _frame(a, compare=[lo + i, mid + j],
                         note=f"Merge: compare {left[i]} & {right[j]}")
            if left[i] <= right[j]:
                a[k] = left[i]
                i += 1
            else:
                a[k] = right[j]
                j += 1
            yield _frame(a, swap=[k], note=f"Merge: write idx {k}")
            k += 1
        while i < len(left):
            a[k] = left[i]
            yield _frame(a, swap=[k], note=f"Merge: copy left -> idx {k}")
            i += 1
            k += 1
        while j < len(right):
            a[k] = right[j]
            yield _frame(a, swap=[k], note=f"Merge: copy right -> idx {k}")
            j += 1
            k += 1

    yield from _msort(0, len(a))
    yield _frame(a, sorted_idx=list(range(len(a))), note="Merge sort complete")


ALGORITHMS = {
    "Bubble": bubble_sort,
    "Selection": selection_sort,
    "Merge": merge_sort,
}
