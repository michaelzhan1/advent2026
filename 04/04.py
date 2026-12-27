from utils import read_lines

COLORS = "roygbv"


def check(s, pattern):
    n = len(pattern)

    if n == 0:
        return False

    for i in range(len(s)):
        if s[i] != '?' and s[i] != pattern[i%n]:
            return False
    return True


def find_seed(s):
    idxs = {}
    for i, c in enumerate(s):
        if c == '?':
            continue
        if c not in idxs:
            idxs[c] = []
        idxs[c].append(i)

    def dfs(cur):
        if check(s, cur):
            return cur, len(cur)

        i = len(cur)
        if s[i] != '?':
            return dfs(cur + s[i])
        else:
            best = ''
            best_len = float('inf')
            for c in COLORS:
                tmp, tmp_len = dfs(cur + c)
                if tmp_len < best_len:
                    best_len = tmp_len
                    best = tmp
            return best, best_len

    best, _ = dfs('')
    return best
    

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
