from collections import defaultdict
from dataclasses import dataclass, field
from enum import Enum

from utils import read_lines


class UnknownNodeException(Exception):
    pass


class PointType(Enum):
    KNOWN = "known"
    RELATIVE = "relative"
    BETWEEN = "between"
    EDGE = "EDGE"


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


@dataclass(kw_only=True)
class BetweenPointEdge(_BasePoint):
    type: PointType = field(default=PointType.EDGE, init=False)
    middle: str
    far: str


Point = KnownPoint | RelativePoint | BetweenPoint | BetweenPointEdge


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

def parse2(lines: list[str]) -> list[Point]:
    res: list[Point] = []
    for line in lines:
        tokens = line.split()
        if "between" in line:
            res.append(BetweenPoint(id=tokens[0], between=(tokens[-1], tokens[-3])))
            res.append(
                BetweenPointEdge(
                    id=tokens[-1],
                    middle=tokens[0],
                    far=tokens[-3],
                )
            )
            res.append(
                BetweenPointEdge(
                    id=tokens[-3],
                    middle=tokens[0],
                    far=tokens[-1],
                )
            )
        elif "from" in line:
            offset_toks = list(map(int, tokens[2].split(",")))
            res.append(
                RelativePoint(
                    id=tokens[0],
                    relative_to=tokens[-1],
                    offset=(offset_toks[0], offset_toks[1]),
                )
            )
            res.append(
                RelativePoint(
                    id=tokens[-1],
                    relative_to=tokens[0],
                    offset=(-offset_toks[0], -offset_toks[1]),
                )
            )
        else:
            loc_toks = list(map(int, tokens[-1].split(",")))
            res.append(KnownPoint(id=tokens[0], coords=(loc_toks[0], loc_toks[1])))
    return res


def part2(lines: list[str]) -> None:
    # parse into point types
    knowns: dict[str, KnownPoint] = {}
    relatives: dict[tuple[str, str], RelativePoint] = {}
    triangles: dict[tuple[str, str], list[str]] = defaultdict(list)
    points: dict[str, list[Point]] = defaultdict(list)
    for p in parse2(lines):
        points[p.id].append(p)
        match p:
            case KnownPoint():
                knowns[p.id] = p
            case RelativePoint(relative_to=other):
                relatives[(p.id, other.id)] = p
            case BetweenPoint(between=(x, y)):
                [a, b, c] = sorted([p.id, x, y])
                triangles[(a, b)].append(c)
                triangles[(a, c)].append(b)
                triangles[(b, c)].append(a)

    # build a directed graph for a dependency matrix
    graph_set: dict[str, set[str]] = defaultdict(set)
    for id, pointlist in points.items():
        for point in pointlist:
            match point:
                case RelativePoint(relative_to=dep):
                    graph_set[id].add(dep)
                    graph_set[dep].add(id)
                case BetweenPoint(between=(a, b)) | BetweenPointEdge(middle=a, far=b):
                    graph_set[a].add(id)
                    graph_set[b].add(id)

    graph: dict[str, list[str]] = {}
    for a, bset in graph_set.items():
        graph[a] = list(bset)

    stack: list[StackItem] = [StackItem(id, 0) for id in knowns]
    while stack:
        cur = stack[-1]

        if cur.i < len(graph[cur.node]):
            nxt = graph[cur.node][cur.i]
            if nxt not in knowns:
                # try and resolve nxt as soon as possible
                for point in points[nxt]:
                    match point:
                        case RelativePoint(relative_to=a):
                            if a == cur.node:
                                x = point.offset[0] + knowns[cur.node].coords[0]
                                y = point.offset[1] + knowns[cur.node].coords[1]
                                knowns[nxt] == 

                stack.append(StackItem(nxt, 0))
            cur.i += 1
            continue

        stack.pop()

    if "H" not in knowns: # TODO: move this back to 'X' on the actual run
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
