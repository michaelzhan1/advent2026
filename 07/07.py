from collections import defaultdict, deque
from dataclasses import dataclass, field
from enum import Enum

from utils import read_lines


class UnknownNodeException(Exception):
    pass


class PointType(Enum):
    KNOWN = "known"
    RELATIVE = "relative"
    BETWEEN = "between"


@dataclass(kw_only=True)
class _BasePoint:
    id: str
    type: PointType


@dataclass(kw_only=True)
class KnownPoint(_BasePoint):
    type: PointType = field(default=PointType.KNOWN, init=False)
    coords: tuple[int, int]


@dataclass(kw_only=True)
class RelativePoint(_BasePoint):
    type: PointType = field(default=PointType.RELATIVE, init=False)
    relative_to: str
    offset: tuple[int, int]

    def get_all(self) -> tuple[str, str]:
        return (self.id, self.relative_to)

    def resolve(self, knowns: dict[str, KnownPoint]) -> bool:
        other = self.relative_to
        if self.id not in knowns and other not in knowns:
            print(
                f'Failed to resolve relative point "{self.id}" with relative "{other}" because neither are known'
            )
            return False

        if self.id in knowns and other in knowns:
            print(
                f'Warning: relative point "{self.id}" with relative "{other}" is already known, skipping'
            )
            return False

        print(f'Resolving relative point "{self.id}" with relative "{other}"')
        if self.id in knowns:
            # resolve other
            known = knowns[self.id]
            x = known.coords[0] - self.offset[0]
            y = known.coords[1] - self.offset[1]
            knowns[other] = KnownPoint(id=other, coords=(x, y))
        else:
            # resolve point.id
            known = knowns[other]
            x = known.coords[0] + self.offset[0]
            y = known.coords[1] + self.offset[1]
            knowns[self.id] = KnownPoint(id=self.id, coords=(x, y))
        return True


@dataclass(kw_only=True)
class BetweenPoint(_BasePoint):
    type: PointType = field(default=PointType.BETWEEN, init=False)
    between: tuple[str, str]

    def get_all(self) -> tuple[str, str, str]:
        return (self.id, self.between[0], self.between[1])

    def resolve(self, knowns: dict[str, KnownPoint]) -> bool:
        a, b = self.between
        p_known, a_known, b_known = self.id in knowns, a in knowns, b in knowns

        if not (p_known or a_known or b_known):
            print(
                f'Failed to resolve between point "{self.id}" because neither it nor its between points "{a}" and "{b}" are known'
            )
            return False

        if sum([p_known, a_known, b_known]) == 1:
            print(
                f'Failed to resolve between point "{self.id}" because there is not enough information.'
            )
            return False

        if p_known and a_known and b_known:
            print(
                f'Warning: between point "{self.id}" with between points "{a}" and "{b}" is already known, skipping'
            )
            return False

        if self.id in knowns:
            # resolve a or b
            known = knowns[self.id]
            if a not in knowns:
                x = 2 * known.coords[0] - knowns[b].coords[0]
                y = 2 * known.coords[1] - knowns[b].coords[1]
                knowns[a] = KnownPoint(id=a, coords=(x, y))
            else:
                x = 2 * known.coords[0] - knowns[a].coords[0]
                y = 2 * known.coords[1] - knowns[a].coords[1]
                knowns[b] = KnownPoint(id=b, coords=(x, y))
        else:
            # resolve point.id
            x = (knowns[a].coords[0] + knowns[b].coords[0]) // 2
            y = (knowns[a].coords[1] + knowns[b].coords[1]) // 2
            knowns[self.id] = KnownPoint(id=self.id, coords=(x, y))
        return True


Point = KnownPoint | RelativePoint | BetweenPoint


@dataclass
class StackItem:
    node: str
    i: int


def parse(lines: list[str]) -> list[Point]:
    res: list[Point] = []
    for line in lines:
        tokens = line.split()
        if "between" in line:
            res.append(BetweenPoint(id=tokens[0], between=(tokens[-1], tokens[-3])))
        elif "from" in line:
            offset_toks = list(map(int, tokens[2].split(",")))
            res.append(
                RelativePoint(
                    id=tokens[0],
                    relative_to=tokens[-1],
                    offset=(offset_toks[0], offset_toks[1]),
                )
            )
        else:
            loc_toks = list(map(int, tokens[-1].split(",")))
            res.append(KnownPoint(id=tokens[0], coords=(loc_toks[0], loc_toks[1])))
    return res


def part1(lines: list[str]) -> None:
    # parse into point types
    points = {p.id: p for p in parse(lines)}

    # build known points and dependency graphs
    knowns: dict[str, KnownPoint] = {}
    dependency: dict[str, list[str]] = {}
    for id, point in points.items():
        match point:
            case KnownPoint():
                knowns[id] = point
            case RelativePoint(relative_to=dep):
                dependency[id] = [dep]
            case BetweenPoint(between=(a, b)):
                dependency[id] = [a, b]

    stack: list[StackItem] = [StackItem("SHOVEL", 0)]
    while stack:
        cur = stack[-1]
        if cur.node not in dependency:
            raise UnknownNodeException(
                f'Unknown node "{cur.node}" not found in dependency graph'
            )

        # process child, leave current in, and go next
        if cur.i < len(dependency[cur.node]):
            nxt = dependency[cur.node][cur.i]
            if nxt not in knowns:
                stack.append(StackItem(nxt, 0))
            cur.i += 1
            continue

        # after resolving all children, then resolve the parent
        point = points[cur.node]
        match point:
            case RelativePoint(relative_to=dep, offset=(dx, dy)):
                relative = knowns[dep]
                x = relative.coords[0] + dx
                y = relative.coords[1] + dy
                knowns[point.id] = KnownPoint(id=point.id, coords=(x, y))
            case BetweenPoint(between=(a, b)):
                point1 = knowns[a]
                point2 = knowns[b]
                x = (point1.coords[0] + point2.coords[0]) // 2
                y = (point1.coords[1] + point2.coords[1]) // 2
                knowns[point.id] = KnownPoint(id=point.id, coords=(x, y))

        stack.pop()

    res = knowns["SHOVEL"].coords
    print(f"{res[0]},{res[1]}")


def parse2(lines: list[str]) -> dict[str, list[Point]]:
    res: dict[str, list[Point]] = defaultdict(list)
    for line in lines:
        tokens = line.split()
        if "between" in line:
            mid, a, b = tokens[0], tokens[-3], tokens[-1]
            betweenPt = BetweenPoint(id=mid, between=(a, b))

            res[mid].append(betweenPt)
            res[a].append(betweenPt)
            res[b].append(betweenPt)
        elif "from" in line:
            a, b = tokens[0], tokens[-1]
            [dx, dy] = list(map(int, tokens[2].split(",")))
            relPt = RelativePoint(id=a, relative_to=b, offset=(dx, dy))

            res[a].append(relPt)
            res[b].append(relPt)
        else:
            a = tokens[0]
            [x, y] = list(map(int, tokens[-1].split(",")))
            res[a].append(KnownPoint(id=a, coords=(x, y)))
    return res


def part2(lines: list[str]) -> None:
    knowns: dict[str, KnownPoint] = {}

    points = parse2(lines)
    for id, pts in points.items():
        for p in pts:
            if isinstance(p, KnownPoint):
                knowns[id] = p

    # bfs using the edges inherent in the Point types, with `knowns` as the visited/seen set
    queue: deque[str] = deque(knowns.keys())
    while queue:
        cur = queue.popleft()
        print(f"evaluating {cur}")

        # iterate through all types of points cur is, and try and resolve and expand graph
        for pt in points[cur]:
            match pt:
                case RelativePoint():
                    [a, b] = pt.get_all()
                    a_known = a in knowns
                    b_known = b in knowns
                    if pt.resolve(knowns):
                        if not a_known:
                            queue.append(a)
                        if not b_known:
                            queue.append(b)
                case BetweenPoint():
                    a, b, c = pt.get_all()
                    a_known = a in knowns
                    b_known = b in knowns
                    c_known = c in knowns
                    if pt.resolve(knowns):
                        if not a_known:
                            queue.append(a)
                        if not b_known:
                            queue.append(b)
                        if not c_known:
                            queue.append(c)

    for id, known in knowns.items():
        print(f"{id}: {known.coords}")

    if "X" not in knowns:
        print("gg")
    else:
        res = knowns["X"].coords
        print(f"{res[0]},{res[1]}")


def main():
    lines = read_lines(__file__, "07.in")
    part1(lines)
    part2(lines)


if __name__ == "__main__":
    main()
