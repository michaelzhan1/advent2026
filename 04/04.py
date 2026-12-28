from utils import read_lines

COLORS = "roygbv"

def shortest_pattern(s):
    n = len(s)

    for p in range(1, n + 1):
        pattern = [None] * p

        for i, c in enumerate(s):
            if c == '?':
                continue

            j = i % p

            if pattern[j] is not None and pattern[j] != c:
                break

            pattern[j] = c
        else:
            return ''.join(c if c is not None else 'r'
                           for c in pattern)

    return s
    

def part1(lines):
    res = 0
    for line in lines:
        res += len(shortest_pattern(line))
    print(res)


def part2(lines):
    s = ''.join(lines)
    res = len(shortest_pattern(s))
    print(res)


def main():
    lines = read_lines(__file__, "04.in")
    part1(lines)
    part2(lines)


if __name__ == "__main__":
    main()
