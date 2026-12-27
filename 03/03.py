from utils import read_lines


def part1(lines):
    n = len(lines)
    m = len(lines[0])

    res = 0
    for i in range(n):
        for j in range(m):
            if lines[i][j] != '#':
                continue

            for sz in range(2, min(i, j) + 2):
                if lines[i][j-sz+1] == '#' and lines[i-sz+1][j] == '#' and lines[i-sz+1][j-sz+1] == '#':
                    res += 1
    print(res)


def part2(lines):
    n = len(lines)
    m = len(lines[0])

    # take values pairwise, and see if there's a matching on the other side
    res = 0
    points = []
    for i in range(n):
        for j in range(m):
            if lines[i][j] == '#':
                points.append((i, j))
    points.sort()
    for i in range(len(points)):
        for j in range(i):
            if points[j][1] >= points[i][1]: # prevent double counting: only slopes of <= 0
                continue

            di = points[i][0] - points[j][0]
            dj = points[i][1] - points[j][1]

            x1 = points[j][0] - dj
            y1 = points[j][1] + di

            x2 = points[i][0] - dj
            y2 = points[i][1] + di


            if 0 <= x1 < n and 0 <= y1 < m and 0 <= x2 < n and 0 <= y2 < m and lines[x1][y1] == '#' and lines[x2][y2] == '#':
                res += 1
    print(res)


def main():
    lines = read_lines(__file__, "03.in")
    part1(lines)
    part2(lines)


if __name__ == "__main__":
    main()
