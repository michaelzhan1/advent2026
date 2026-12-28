from collections import defaultdict, deque

import numpy as np

from utils import read_lines


def part1(lines):
    graph = defaultdict(set)
    for line in lines:
        a, bs = line.split("-")
        for b in bs.split(","):
            graph[a].add(b)
            graph[b].add(a)

    seen = set()
    queue = deque()

    for v in graph:
        if len(graph[v]) == 2:
            seen.add(v)
            queue.append(v)

    while len(queue) > 1:
        size = len(queue)
        for _ in range(size):
            cur = queue.popleft()
            for nxt in graph[cur]:
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
    print(queue.popleft())


def part2(lines):
    graph = defaultdict(set)
    for line in lines:
        a, bs = line.split("-")
        for b in bs.split(","):
            graph[a].add(b)
            graph[b].add(a)

    # try to reconstruct the grid from the graph, from one edge moving "downwards"
    cur = None
    for v in graph:
        if len(graph[v]) == 2:
            cur = v
            break

    seen = set()
    seen.add(cur)
    edge = [cur]
    done = False
    while not done:
        for nxt in graph[cur]:
            if len(graph[nxt]) == 2 and nxt not in seen:
                seen.add(nxt)
                edge.append(nxt)
                done = True
                break
            if len(graph[nxt]) == 3 and nxt not in seen:
                seen.add(nxt)
                edge.append(nxt)
                cur = nxt
                break

    grid = [edge]
    done = False
    while not done:
        row = []
        for cur in grid[-1]:
            for nxt in graph[cur]:
                if nxt not in seen:
                    seen.add(nxt)
                    row.append(nxt)
                    break
        if not row:
            done = True
            break
        grid.append(row)

    actual_points = np.array(
        [
            [47, 30],
            [29, 59],
            [56, 35],
        ]
    )

    # actual_points = np.array([
    #     [11, 20],
    #     [10, 22],
    #     [12, 20],
    # ])

    grid_points = np.array(
        [
            [-1, -1],
            [-1, -1],
            [-1, -1],
        ]
    )

    for i in range(len(grid)):
        for j in range(len(grid[0])):
            if grid[i][j] == "1":
                grid_points[0, 0] = i
                grid_points[0, 1] = j
            elif grid[i][j] == "2":
                grid_points[1, 0] = i
                grid_points[1, 1] = j
            elif grid[i][j] == "3":
                grid_points[2, 0] = i
                grid_points[2, 1] = j

    M = np.column_stack([np.ones(3), grid_points])

    solution = np.linalg.solve(M, actual_points)
    origin = solution[0]
    u = solution[1]
    v = solution[2]

    for i in range(len(grid)):
        for j in range(len(grid[0])):
            if grid[i][j] == "2026":
                # if grid[i][j] == '7':
                coords = origin + i * u + j * v
                print(f'{int(coords[0])},{int(coords[1])}')
                return


def main():
    lines = read_lines(__file__, "06.in")
    part1(lines)
    part2(lines)


if __name__ == "__main__":
    main()
