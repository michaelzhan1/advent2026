from utils import read_lines

POS = {c: i for i, c in enumerate('roygbv')}


def part1(lines):
    line = lines[0]
    res = 0
    for c in line:
        if res % 6 == POS[c]:
            res += 6
        else:
            res += (POS[c] - res%6) % 6
    print(res)


def part2(lines):
    pass


def main():
    lines = read_lines(__file__, "02.in")
    part1(lines)
    part2(lines)


if __name__ == "__main__":
    main()
