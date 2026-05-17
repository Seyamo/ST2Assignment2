# DP problems for Phase 3. Grid is 0 = free, 1 = obstacle. Moves are right or
# down only.

from __future__ import annotations


def grid_path_counts(grid):
    # dp[r][c] = number of right/down paths from (0,0) to (r,c)
    if not grid or not grid[0]:
        return []
    rows, cols = len(grid), len(grid[0])
    dp = [[0] * cols for _ in range(rows)]

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1:
                dp[r][c] = 0           # obstacle blocks everything through it
                continue
            if r == 0 and c == 0:
                dp[r][c] = 1
                continue
            from_top = dp[r - 1][c] if r > 0 else 0
            from_left = dp[r][c - 1] if c > 0 else 0
            dp[r][c] = from_top + from_left
    return dp


def reconstruct_path(grid, dp):
    # walk back from the goal, always stepping to a predecessor that actually
    # has paths through it
    if not dp or not dp[0]:
        return []
    rows, cols = len(dp), len(dp[0])
    if dp[rows - 1][cols - 1] == 0:
        return []                      # goal unreachable

    path = []
    r, c = rows - 1, cols - 1
    while (r, c) != (0, 0):
        path.append((r, c))
        top = dp[r - 1][c] if r > 0 else -1
        left = dp[r][c - 1] if c > 0 else -1
        if top >= left and r > 0 and dp[r - 1][c] > 0:
            r -= 1
        elif c > 0 and dp[r][c - 1] > 0:
            c -= 1
        else:
            r -= 1 if r > 0 else 0
    path.append((0, 0))
    path.reverse()
    return path


def coin_change(coins, amount):
    # min coins to make `amount`; return the full table for visualising
    INF = float("inf")
    dp = [0] + [INF] * amount
    for a in range(1, amount + 1):
        for coin in coins:
            if coin <= a and dp[a - coin] + 1 < dp[a]:
                dp[a] = dp[a - coin] + 1
    best = dp[amount]
    return (best if best != INF else -1), dp
