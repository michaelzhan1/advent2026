from itertools import permutations

from utils import read_lines

COLORS = "roygbv"
PERMUTATIONS = map(''.join, permutations(COLORS)) # TODO: need to find all subsets instead


def find_seed(s):
    # find the shortest substring that, when repeated, satisfies the input
    for perm in PERMUTATIONS:



def part1(lines):
    res = 0
    for line in lines:
        res += len(find_seed(line))
    print(res)


def part2(lines):
    pass


def main():
    lines = read_lines(__file__, "04.in")
    part1(lines)
    part2(lines)


if __name__ == "__main__":
    main()
