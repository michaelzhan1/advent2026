from enum import Enum
from functools import cache

from utils import read_lines


class Token(Enum):
    BKSP = 'bksp'
    OCT = 'oct'
    CHANGE = 'change'
    DIV = 'div'
    MULT = 'mult'
    INT = 'int'


def parse(line):
    tokens = line.split()

    res = []
    for tok in tokens:
        match tok:
            case '[bksp]':
                res.append((Token.BKSP,))
            case '[oct]':
                res.append((Token.OCT,))
            case _:
                if '->' in tok:
                    tmp = tok[1:-1].split('->')
                    res.append((Token.CHANGE, int(tmp[0]), int(tmp[1])))
                elif '/' in tok:
                    res.append((Token.DIV, int(tok[2:-1])))
                elif '*' in tok:
                    res.append((Token.MULT, int(tok[2:-1])))
                else:
                    res.append((Token.INT, int(tok[1:-1])))
    return res

def digit_swap(x, old, new):
    return int(str(x).replace(str(old), str(new)))
                

def part1(lines):
    tokens = parse(lines[0])

    res = set()
    @cache
    def dfs(rem, cur):
        res.add(cur)
        if rem == 0:
            return

        for tok in tokens:
            match tok[0]:
                case Token.BKSP:
                    dfs(rem - 1, cur // 10)
                case Token.OCT:
                    dfs(rem - 1, int(oct(cur)[2:]))
                case Token.CHANGE:
                    dfs(rem - 1, digit_swap(cur, tok[1], tok[2]))
                case Token.DIV:
                    dfs(rem - 1, cur // tok[1])
                case Token.MULT:
                    dfs(rem - 1, cur * tok[1])
                case Token.INT:
                    dfs(rem - 1, cur * 10 + tok[1])
        
    dfs(3, 0)
    print(sum(res))


def part2(lines):
    tokens = parse(lines[0])
    
    res = set()
    stack = []

    stack.append(0)
    res.add(0)

    while stack:
        cur = stack.pop()

        for tok in tokens:
            match tok[0]:
                case Token.BKSP:
                    nxt = cur // 10
                case Token.OCT:
                    nxt = int(oct(cur)[2:])
                case Token.CHANGE:
                    nxt = digit_swap(cur, tok[1], tok[2])
                case Token.DIV:
                    nxt = cur // tok[1]
                case Token.MULT:
                    nxt = cur * tok[1]
                case Token.INT:
                    nxt = cur * 10 + tok[1]

            if nxt not in res and nxt <= 9999:
                res.add(nxt)
                stack.append(nxt)

    print(sum(res))


def main():
    lines = read_lines(__file__, "05.in")
    part1(lines)
    part2(lines)


if __name__ == "__main__":
    main()
