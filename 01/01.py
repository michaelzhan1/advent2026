from collections import Counter

from utils import read_lines


def part1(lines):
    count = Counter(map(int, lines))
    vals = sorted(count.keys(), key=lambda x: count[x])
    print(vals[-1] * vals[-2] * vals[-3])


def part2(lines):
    count = Counter(map(int, lines))
    vals = sorted(count.keys(), key=lambda x: count[x])
    print(vals[0] * vals[1] * vals[2])


def main():
    lines = read_lines(__file__, "01.in")
    part1(lines)
    part2(lines)


if __name__ == "__main__":
    main()
