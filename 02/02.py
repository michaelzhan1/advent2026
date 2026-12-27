from collections import Counter

from utils import read_lines

POS = {c: i for i, c in enumerate('roygbv')}


def part1(lines):
    line = lines[0]
    res = 0
    for c in line:
        res += (POS[c] - res%6 - 1) % 6 + 1
    print(res)


def part2(lines):
    line = lines[0]

    count = Counter(line)
    colors = sorted(count.keys(), key=lambda x: -POS[x])

    res = 0
    if 'r' in count:
        res += 6*count['r']
        colors = list(filter(lambda c: c != 'r', colors))

    prev_i = 0
    for c in colors:
        diff = (POS[c] - prev_i - 1) % 6 + 1
        res += diff + 6*(count[c] - 1)
        prev_i = (prev_i + diff) % 6
    print(res)



def main():
    lines = read_lines(__file__, "02.in")
    part1(lines)
    part2(lines)


if __name__ == "__main__":
    main()
