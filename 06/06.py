from collections import defaultdict, deque

from utils import read_lines


def part1(lines):
    graph = defaultdict(set)
    for line in lines:
        a, bs = line.split('-')
        for b in bs.split(','):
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
    pass


def main():
    lines = read_lines(__file__, "06.in")
    part1(lines)
    part2(lines)


if __name__ == "__main__":
    main()
