# Phase 3 tests: graph, heap/event simulator, DP, plus benchmarks.

import time
import unittest

from modules.graph import Graph, SAMPLE_GRAPH
from modules.heap import MinHeap, EventSimulator
from modules.dynamic_programming import (
    grid_path_counts, reconstruct_path, coin_change)


class TestGraph(unittest.TestCase):

    def test_bfs_order_from_A(self):
        g = Graph(SAMPLE_GRAPH)
        order = Graph.traversal_order(g.bfs("A"))
        self.assertEqual(order[0], "A")
        self.assertEqual(set(order), {"A", "B", "C", "D", "E", "F"})
        # neighbours of A come before nodes two hops out
        self.assertLess(order.index("B"), order.index("D"))

    def test_dfs_order_from_C(self):
        g = Graph(SAMPLE_GRAPH)
        order = Graph.traversal_order(g.dfs("C"))
        self.assertEqual(order[0], "C")
        self.assertEqual(set(order), {"A", "B", "C", "D", "E", "F"})

    def test_restart_from_chosen_node(self):
        g = Graph(SAMPLE_GRAPH)
        self.assertEqual(Graph.traversal_order(g.bfs("E"))[0], "E")
        self.assertEqual(Graph.traversal_order(g.dfs("F"))[0], "F")


class TestMinHeap(unittest.TestCase):

    def test_extract_min_sorted(self):
        h = MinHeap()
        for v in (5, 2, 8, 1, 9, 3):
            h.insert(v)
        out = [h.extract_min() for _ in range(h.size())]
        self.assertEqual(out, [1, 2, 3, 5, 8, 9])

    def test_empty_raises(self):
        h = MinHeap()
        with self.assertRaises(IndexError):
            h.extract_min()
        with self.assertRaises(IndexError):
            h.peek()

    def test_heap_property_after_ops(self):
        h = MinHeap()
        for v in (10, 4, 7, 1, 12, 3, 8):
            h.insert(v)
        self.assertEqual(h.peek(), 1)
        h.extract_min()
        self.assertEqual(h.peek(), 3)


class TestEventSimulator(unittest.TestCase):

    def test_events_processed_earliest_first(self):
        sim = EventSimulator()
        sim.schedule(5, "late")
        sim.schedule(1, "first")
        sim.schedule(3, "middle")
        self.assertEqual(sim.process_next().description, "first")
        self.assertEqual(sim.process_next().description, "middle")
        self.assertEqual(sim.process_next().description, "late")
        self.assertIsNone(sim.process_next())

    def test_upcoming_sorted(self):
        sim = EventSimulator()
        sim.schedule(4, "d")
        sim.schedule(2, "b")
        sim.schedule(1, "a")
        times = [e.time for e in sim.upcoming()]
        self.assertEqual(times, [1, 2, 4])


class TestDynamicProgramming(unittest.TestCase):

    def test_open_grid_path_count(self):
        grid = [[0] * 3 for _ in range(3)]
        dp = grid_path_counts(grid)
        self.assertEqual(dp[2][2], 6)

    def test_obstacle_blocks_paths(self):
        grid = [[0, 0, 0],
                [0, 1, 0],
                [0, 0, 0]]
        dp = grid_path_counts(grid)
        self.assertEqual(dp[2][2], 2)

    def test_fully_blocked_unreachable(self):
        grid = [[0, 1],
                [1, 0]]
        dp = grid_path_counts(grid)
        self.assertEqual(dp[1][1], 0)
        self.assertEqual(reconstruct_path(grid, dp), [])

    def test_reconstructed_path_is_valid(self):
        grid = [[0, 0, 0],
                [0, 1, 0],
                [0, 0, 0]]
        dp = grid_path_counts(grid)
        path = reconstruct_path(grid, dp)
        self.assertEqual(path[0], (0, 0))
        self.assertEqual(path[-1], (2, 2))
        # every step is one cell right or down and never an obstacle
        for (r1, c1), (r2, c2) in zip(path, path[1:]):
            self.assertIn((r2 - r1, c2 - c1), [(0, 1), (1, 0)])
            self.assertEqual(grid[r2][c2], 0)

    def test_coin_change(self):
        best, table = coin_change([1, 3, 4], 6)
        self.assertEqual(best, 2)   # 3 + 3
        self.assertEqual(table[0], 0)
        self.assertEqual(table[4], 1)
        impossible, _ = coin_change([2], 3)
        self.assertEqual(impossible, -1)


class TestPhase3Benchmark(unittest.TestCase):

    def test_benchmark_heap_vs_graph(self):
        n = 100000
        h = MinHeap()
        start = time.time()
        for i in range(n, 0, -1):
            h.insert(i)
        for _ in range(n):
            h.extract_min()
        heap_t = time.time() - start

        g = Graph(SAMPLE_GRAPH)
        start = time.time()
        for _ in range(10000):
            Graph.traversal_order(g.bfs("A"))
        bfs_t = time.time() - start

        print(f"[benchmark] MinHeap insert+extract {n}: {heap_t:.4f} s | "
              f"BFS x10000 on sample graph: {bfs_t:.4f} s")
        self.assertTrue(h.is_empty())

    def test_benchmark_dp_grid(self):
        size = 200
        grid = [[0] * size for _ in range(size)]
        start = time.time()
        dp = grid_path_counts(grid)
        reconstruct_path(grid, dp)
        elapsed = time.time() - start
        print(f"[benchmark] DP {size}x{size} grid + reconstruct: "
              f"{elapsed:.4f} s")
        self.assertGreater(dp[size - 1][size - 1], 0)


if __name__ == "__main__":
    unittest.main()
