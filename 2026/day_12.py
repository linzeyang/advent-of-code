"""
day_12.py

Day 12: Unfathomable Workshop

https://adventofcode.com/2026/day/12
"""

from __future__ import annotations

from collections import deque
from heapq import heappop, heappush
from pathlib import Path

DATA_PATH: Path = Path(__file__).parent / "data"

# the whole workshop is one recursive deployment of this room, expanded this often
START: str = "T"
EXPANSIONS: int = 8
SIDES: tuple[str, str, str, str] = ("N", "S", "W", "E")
STEPS: tuple[tuple[int, int], ...] = ((1, 0), (-1, 0), (0, 1), (0, -1))

Cell = tuple[int, int]
Node = tuple[int, int, str]
Table = dict[str, dict[str, int]]


def parse_rooms(lines: list[str]) -> dict[str, tuple[list[str], list[str]]]:
    """map every room name to its name grid and its mundane wall grid"""

    rooms: dict[str, tuple[list[str], list[str]]] = {}
    index: int = 0

    while index < len(lines):
        if not lines[index].startswith('Room "'):
            index += 1
            continue

        name: str = lines[index][6]
        cursor: int = index + 1

        while cursor < len(lines) and not lines[cursor].strip():
            cursor += 1

        names: list[str] = []

        while cursor < len(lines) and lines[cursor].strip():
            names.append(lines[cursor].strip())
            cursor += 1

        while cursor < len(lines) and not lines[cursor].strip():
            cursor += 1

        walls: list[str] = []

        while cursor < len(lines) and lines[cursor].strip():
            walls.append(lines[cursor].strip())
            cursor += 1

        rooms[name] = (names, walls)
        index = cursor

    return rooms


def doorways(walls: list[str]) -> dict[str, Cell]:
    """the single empty cell in the middle of each outer wall of a mundane room"""

    size: int = len(walls)
    middle: int = (size - 1) // 2
    doors: dict[str, Cell] = {
        "N": (0, middle),
        "S": (size - 1, middle),
        "W": (middle, 0),
        "E": (middle, size - 1),
    }

    for side, door in doors.items():
        if walls[door[0]][door[1]] != ".":
            raise ValueError(f"the {side} wall of this room has no doorway")

    return doors


def mundane_table(walls: list[str]) -> Table:
    """walking distances between the four doorways of one mundane room"""

    size: int = len(walls)
    doors: dict[str, Cell] = doorways(walls)
    table: Table = {}

    for side in SIDES:
        start: Cell = doors[side]
        walked: dict[Cell, int] = {start: 0}
        queue: deque[Cell] = deque([start])

        while queue:
            row, column = queue.popleft()

            for dr, dc in STEPS:
                cell: tuple[int, int] = (row + dr, column + dc)

                if (
                    0 <= cell[0] < size
                    and 0 <= cell[1] < size
                    and walls[cell[0]][cell[1]] == "."
                    and cell not in walked
                ):
                    walked[cell] = walked[(row, column)] + 1
                    queue.append(cell)

        table[side] = {other: walked.get(doors[other], -1) for other in SIDES}

    return table


def composite_table(
    grid: list[str], smaller: dict[str, Table], sources: list[Node]
) -> list[dict[Node, int]]:
    """
    cheapest ways between outward doorways of one grid of rooms

    every room in the grid is already known by its four doorway distances
    (`smaller`), so a whole copy of a room costs four numbers instead of a
    second of walking, no matter how deep the recursion goes. `-1` in a
    doorway table means those two doorways of that room are not connected.
    """

    size: int = len(grid)

    def neighbours(node: Node) -> list[tuple[Node, int]]:
        row, column, side = node
        room: Table = smaller[grid[row][column]]
        options: list[tuple[Node, int]] = [
            ((row, column, other), cost)
            for other, cost in room[side].items()
            if cost >= 0
        ]

        # two rooms side by side touch at their doorways, one step apart
        if side == "E" and column + 1 < size:
            options.append(((row, column + 1, "W"), 1))
        elif side == "W" and column:
            options.append(((row, column - 1, "E"), 1))
        elif side == "S" and row + 1 < size:
            options.append(((row + 1, column, "N"), 1))
        elif side == "N" and row:
            options.append(((row - 1, column, "S"), 1))

        return options

    found: list[dict[Node, int]] = []

    for source in sources:
        distance: dict[Node, int] = {source: 0}
        heap: list[tuple[int, Node]] = [(0, source)]
        settled: set[Node] = set()

        while heap:
            cost, node = heappop(heap)
            if node in settled:
                continue

            settled.add(node)

            for nxt, weight in neighbours(node):
                candidate: int = cost + weight
                if nxt not in distance or candidate < distance[nxt]:
                    distance[nxt] = candidate
                    heappush(heap, (candidate, nxt))

        found.append(distance)

    return found


def middle_ports(size: int) -> dict[str, Node]:
    """the four doorways a composite room offers to the grid above it"""

    middle: int = (size - 1) // 2
    return {
        "N": (0, middle, "N"),
        "S": (size - 1, middle, "S"),
        "W": (middle, 0, "W"),
        "E": (middle, size - 1, "E"),
    }


def edge_ports(size: int) -> dict[str, list[Node]]:
    """every doorway on the outer wall of a composite room"""

    span = range(size)
    return {
        "N": [(0, column, "N") for column in span],
        "S": [(size - 1, column, "S") for column in span],
        "W": [(row, 0, "W") for row in span],
        "E": [(row, size - 1, "E") for row in span],
    }


def fewest_steps(
    rooms: dict[str, tuple[list[str], list[str]]], start: str, expansions: int
) -> int:
    """fewest steps through the map that `expansions` expansions produce"""

    tables: dict[str, Table] = {
        name: mundane_table(walls) for name, (_, walls) in rooms.items()
    }

    # build the distance tables bottom up: one level of name grids per expansion
    for _ in range(expansions):
        promoted: dict[str, Table] = {}

        for name, (grid, _) in rooms.items():
            ports: dict[str, Node] = middle_ports(len(grid))
            found: list[dict[tuple[int, int, str], int]] = composite_table(
                grid, tables, [ports[side] for side in SIDES]
            )
            promoted[name] = {
                side: {other: found[position].get(ports[other], -1) for other in SIDES}
                for position, side in enumerate(SIDES)
            }

        tables = promoted

    # the top level is entered anywhere on the left wall and left anywhere on the
    # right wall, so this one keeps every doorway instead of only the middle ones
    grid, _ = rooms[start]
    edges: dict[str, list[Node]] = edge_ports(len(grid))
    enters: list[Node] = [*edges["W"], *edges["E"]]
    found = composite_table(grid, tables, enters)

    best: int = -1

    for west in range(len(edges["W"])):
        for east in range(len(edges["W"]), len(enters)):
            cost: int = found[west].get(enters[east], -1)

            if cost >= 0 and (best < 0 or cost < best):
                best = cost

    return best


class Solution:
    def __init__(self) -> None:
        """initiation"""

        with DATA_PATH.joinpath("12.txt").open(mode="r", encoding="utf-8") as file:
            self.rooms: dict[str, tuple[list[str], list[str]]] = parse_rooms(
                lines=file.read().splitlines()
            )

    def part1(self) -> int:
        """part1"""

        return fewest_steps(self.rooms, START, EXPANSIONS)


def main() -> None:
    """main"""

    solution = Solution()

    print(f"Answer for part 1 is {solution.part1()}")
    # Part 2 of day 12 (final day) does not include a problem to solve


if __name__ == "__main__":
    main()
