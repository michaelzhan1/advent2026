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


@dataclass(kw_only=True)
class BetweenPoint(_BasePoint):
    type: PointType = field(default=PointType.BETWEEN, init=False)
    between: tuple[str, str]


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


def part2(lines):
    pass


def main():
    lines = read_lines(__file__, "07.in")
    part1(lines)
    part2(lines)


if __name__ == "__main__":
    main()
