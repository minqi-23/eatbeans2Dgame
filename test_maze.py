"""
测试文件：验证基础迷宫的地图连通性
确保所有豆子（0）和出口（2）都能从玩家出生点 (1,1) 到达。
"""

from collections import deque

# 复制 eaddor.py 中的 BASE_MAZE
BASE_MAZE = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 2, 1],
    [1, 0, 1, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1, 1, 0, 1],
    [1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 1],
    [1, 0, 1, 0, 1, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1],
    [1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1],
    [1, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1, 0, 1, 1, 1, 1],
    [1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1],
    [1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 1, 0, 1, 1, 0, 1],
    [1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1],
    [1, 1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1],
    [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
]

COLS, ROWS = 16, 16

def test_maze_connectivity():
    """使用 BFS 算法验证迷宫连通性"""
    start = (1, 1)
    queue = deque([start])
    visited = set([start])

    # 统计地图中所有的豆子(0)和出口(2)的总数
    total_targets = sum(row.count(0) + row.count(2) for row in BASE_MAZE)

    # BFS 遍历所有可达的格子
    while queue:
        cx, cy = queue.popleft()
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < COLS and 0 <= ny < ROWS and BASE_MAZE[ny][nx] != 1:
                if (nx, ny) not in visited:
                    visited.add((nx, ny))
                    queue.append((nx, ny))

    # 统计玩家实际能走到的豆子和出口的数量
    reachable_targets = 0
    for y in range(ROWS):
        for x in range(COLS):
            if BASE_MAZE[y][x] in (0, 2) and (x, y) in visited:
                reachable_targets += 1

    # 断言：如果可达数量等于总数量，说明迷宫是完美连通的！
    assert reachable_targets == total_targets, f"迷宫不连通！有 {total_targets - reachable_targets} 个豆子无法到达。"
    print(f"✅ 测试通过：迷宫完全连通！玩家可以到达所有 {total_targets} 个目标点。")

if __name__ == "__main__":
    test_maze_connectivity()
