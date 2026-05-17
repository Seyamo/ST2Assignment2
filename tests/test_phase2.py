# Phase 2 tests: linked list, BST, sorting, plus benchmarks.

import random
import time
import unittest

from modules.linked_list import LinkedList
from modules.bst import BST
from modules.sorting import selection_sort, merge_sort, bubble_sort


class TestLinkedList(unittest.TestCase):

    def test_append_and_to_list(self):
        ll = LinkedList()
        for v in (1, 2, 3):
            ll.append(v)
        self.assertEqual(ll.to_list(), [1, 2, 3])

    def test_insert_at_position(self):
        ll = LinkedList()
        for v in (10, 20, 30):
            ll.append(v)
        ll.insert_at_position(1, 15)
        self.assertEqual(ll.to_list(), [10, 15, 20, 30])
        ll.insert_at_position(0, 5)
        self.assertEqual(ll.to_list(), [5, 10, 15, 20, 30])
        ll.insert_at_position(99, 40)   # past the end -> tail
        self.assertEqual(ll.to_list(), [5, 10, 15, 20, 30, 40])

    def test_insert_value10_pos2(self):
        # assignment test plan: insert value 10 at position 2
        ll = LinkedList()
        for v in (1, 2, 3, 4):
            ll.append(v)
        ll.insert_at_position(2, 10)
        self.assertEqual(ll.to_list()[2], 10)

    def test_reverse(self):
        ll = LinkedList()
        for v in (1, 2, 3, 4):
            ll.append(v)
        ll.reverse()
        self.assertEqual(ll.to_list(), [4, 3, 2, 1])

    def test_reverse_snapshots(self):
        ll = LinkedList()
        for v in (1, 2, 3, 4):
            ll.append(v)
        snaps = ll.reverse_snapshots()
        self.assertEqual(ll.to_list(), [4, 3, 2, 1])
        self.assertEqual(snaps[0], [1, 2, 3, 4])
        self.assertEqual(snaps[-1], [4, 3, 2, 1])

    def test_delete(self):
        ll = LinkedList()
        for v in (1, 2, 3):
            ll.append(v)
        self.assertTrue(ll.delete(2))
        self.assertEqual(ll.to_list(), [1, 3])
        self.assertFalse(ll.delete(99))


class TestBST(unittest.TestCase):

    def _sample(self):
        b = BST()
        for v in (50, 30, 70, 20, 40, 60, 80):
            b.insert(v)
        return b

    def test_traversals(self):
        b = self._sample()
        self.assertEqual(b.inorder(), [20, 30, 40, 50, 60, 70, 80])
        self.assertEqual(b.preorder(), [50, 30, 20, 40, 70, 60, 80])
        self.assertEqual(b.postorder(), [20, 40, 30, 60, 80, 70, 50])

    def test_insert_inorder(self):
        # assignment test plan: insert [50,30,70]; inorder 30,50,70
        b = BST()
        for v in (50, 30, 70):
            b.insert(v)
        self.assertEqual(b.inorder(), [30, 50, 70])

    def test_search_path(self):
        b = self._sample()
        found, path = b.search(60)
        self.assertTrue(found)
        self.assertEqual(path, [50, 70, 60])
        found, path = b.search(99)
        self.assertFalse(found)
        self.assertEqual(path, [50, 70, 80])

    def test_delete_zero_one_two_children(self):
        b = self._sample()
        b.delete(20)   # leaf
        self.assertEqual(b.inorder(), [30, 40, 50, 60, 70, 80])
        b.delete(30)   # one child
        self.assertEqual(b.inorder(), [40, 50, 60, 70, 80])
        b.delete(50)   # two children (root)
        self.assertEqual(b.inorder(), [40, 60, 70, 80])
        self.assertNotIn(50, b.inorder())


class TestSorting(unittest.TestCase):

    def _run(self, gen_func, data):
        last = list(data)
        for frame in gen_func(data):
            last = frame["array"]
        return last

    def test_selection_sort_correct(self):
        data = [5, 3, 8, 1, 2]
        self.assertEqual(self._run(selection_sort, data), sorted(data))

    def test_merge_sort_correct(self):
        data = [5, 3, 8, 1, 2]
        self.assertEqual(self._run(merge_sort, data), sorted(data))

    def test_bubble_sort(self):
        # assignment test plan: [5,3,8,1,2] -> [1,2,3,5,8]
        self.assertEqual(self._run(bubble_sort, [5, 3, 8, 1, 2]),
                         [1, 2, 3, 5, 8])

    def test_sorts_match_python_on_random(self):
        for _ in range(20):
            data = [random.randint(0, 200) for _ in range(40)]
            expected = sorted(data)
            self.assertEqual(self._run(selection_sort, data), expected)
            self.assertEqual(self._run(merge_sort, data), expected)


class TestPhase2Benchmark(unittest.TestCase):

    def test_benchmark_linked_list_reverse(self):
        # append is O(n) (no tail pointer in the taught list); reverse is O(n)
        ll = LinkedList()
        n = 5000
        start = time.time()
        for i in range(n):
            ll.append(i)
        append_t = time.time() - start
        start = time.time()
        ll.reverse()
        reverse_t = time.time() - start
        print(f"[benchmark] LinkedList append x{n}: {append_t:.4f} s "
              f"| pure reverse: {reverse_t:.5f} s")
        self.assertEqual(ll.to_list()[0], n - 1)

    def test_benchmark_bst_vs_merge_sort(self):
        n = 1500
        data = [random.randint(0, 10 ** 6) for _ in range(n)]

        b = BST()
        start = time.time()
        for v in data:
            b.insert(v)
        b.inorder()
        bst_t = time.time() - start

        start = time.time()
        for _ in merge_sort(list(data)):
            pass
        merge_t = time.time() - start

        print(f"[benchmark] BST build+inorder n={n}: {bst_t:.4f} s | "
              f"merge_sort generator n={n}: {merge_t:.4f} s")
        self.assertTrue(bst_t >= 0 and merge_t >= 0)


if __name__ == "__main__":
    unittest.main()
