# Queue tests + an enqueue/dequeue benchmark.

import time
import unittest

from modules.queue import Queue


class TestQueue(unittest.TestCase):

    def test_enqueue_dequeue_fifo(self):
        q = Queue()
        for i in range(1000):
            q.enqueue(i)
        self.assertEqual(q.size(), 1000)
        for i in range(1000):
            self.assertEqual(q.dequeue(), i)
        self.assertTrue(q.is_empty())

    def test_peek_and_exceptions(self):
        q = Queue()
        with self.assertRaises(IndexError):
            q.dequeue()
        with self.assertRaises(IndexError):
            q.peek()
        q.enqueue(7)
        self.assertEqual(q.peek(), 7)
        self.assertEqual(q.size(), 1)

    def test_enqueue4_dequeue3(self):
        # the enqueue 4 / dequeue 3 case from the assignment test plan
        q = Queue()
        for v in (1, 2, 3, 4):
            q.enqueue(v)
        self.assertEqual(q.dequeue(), 1)
        self.assertEqual(q.dequeue(), 2)
        self.assertEqual(q.dequeue(), 3)
        self.assertEqual(q.size(), 1)
        self.assertEqual(q.peek(), 4)

    def test_benchmark(self):
        q = Queue()
        n = 10 ** 6
        start = time.time()
        for i in range(n):
            q.enqueue(i)
        for _ in range(n):
            q.dequeue()
        elapsed = time.time() - start
        print(f"[benchmark] Queue enqueue/dequeue {n} items: {elapsed:.4f} s")
        self.assertTrue(q.is_empty())


if __name__ == "__main__":
    unittest.main()
