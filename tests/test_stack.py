# Stack tests + a push/pop benchmark.

import time
import unittest

from modules.stack import Stack


class TestStack(unittest.TestCase):

    def test_push_pop(self):
        s = Stack()
        for i in range(1000):
            s.push(i)
        self.assertEqual(s.size(), 1000)
        for i in reversed(range(1000)):
            self.assertEqual(s.pop(), i)
        self.assertTrue(s.is_empty())

    def test_peek_and_exceptions(self):
        s = Stack()
        with self.assertRaises(IndexError):
            s.pop()
        with self.assertRaises(IndexError):
            s.peek()
        s.push(42)
        self.assertEqual(s.peek(), 42)
        self.assertEqual(s.size(), 1)

    def test_push3_pop2(self):
        # the push 3 / pop 2 case from the assignment test plan
        s = Stack()
        for v in (10, 20, 30):
            s.push(v)
        self.assertEqual(s.pop(), 30)
        self.assertEqual(s.pop(), 20)
        self.assertEqual(s.size(), 1)
        self.assertEqual(s.peek(), 10)

    def test_benchmark(self):
        s = Stack()
        n = 10 ** 6
        start = time.time()
        for i in range(n):
            s.push(i)
        for _ in range(n):
            s.pop()
        elapsed = time.time() - start
        print(f"[benchmark] Stack push/pop {n} items: {elapsed:.4f} s")
        self.assertTrue(s.is_empty())


if __name__ == "__main__":
    unittest.main()
