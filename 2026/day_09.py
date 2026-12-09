"""
day_09.py

Day 9: Peaceful Parlor

https://adventofcode.com/2026/day/9
"""

from collections import deque
from collections.abc import Iterator
from pathlib import Path

DATA_PATH: Path = Path(__file__).parent / "data"

TIMES: dict[str, int] = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

DIRECTIONS: dict[str, tuple[int, int]] = {
    "up": (-1, 0),
    "down": (1, 0),
    "left": (0, -1),
    "right": (0, 1),
}

OPPOSITES: dict[str, str] = {
    "up": "down",
    "down": "up",
    "left": "right",
    "right": "left",
}

# The two directions every trace shape connects to.
LINKS: dict[str, frozenset[str]] = {
    "|": frozenset({"up", "down"}),
    "-": frozenset({"left", "right"}),
    "F": frozenset({"down", "right"}),
    "7": frozenset({"down", "left"}),
    "L": frozenset({"up", "right"}),
    "J": frozenset({"up", "left"}),
}

# Shape implied by a pair of connected directions (inverse of LINKS).
SHAPES: dict[frozenset[str], str] = {
    directions: tile for tile, directions in LINKS.items()
}

NO_DIRECTIONS: frozenset[str] = frozenset()

Cell = tuple[int, int]
PocketOption = dict[Cell, str]


def wire(left: int, right: int) -> tuple[int, int]:
    """Canonical key for the undirected link between two tiles."""

    return (left, right) if left < right else (right, left)


class Solution:
    def __init__(self) -> None:
        """initiation"""

        with DATA_PATH.joinpath("09.txt").open(mode="r", encoding="utf-8") as file:
            self.board: list[list[str]] = [list(line.strip()) for line in file]

        self.height: int = len(self.board)
        self.width: int = len(self.board[0])

    @staticmethod
    def calc_time(tile: str, height_offset: int, width_offset: int) -> int:
        return TIMES[tile] * (1 + height_offset + width_offset * 1_000)

    def part1(self) -> int:
        """part1"""

        self._explore()

        out: int = 0

        for hdx, row in enumerate(self.board):
            for wdx, tile in enumerate(row):
                if tile in TIMES:
                    out += self.calc_time(tile, height_offset=hdx, width_offset=wdx)

        return out

    def _explore(self) -> None:
        """Fill in every damaged trace that only one shape can explain, in place."""

        while True:
            revealed_this_round: int = 0

            for hdx, row in enumerate(self.board):
                for wdx, tile in enumerate(row):
                    if tile != ".":
                        continue

                    can: set[str] = set()
                    pending: set[str] = set()

                    # check above
                    if hdx > 0:
                        tile_above: str = self.board[hdx - 1][wdx]

                        if "down" in LINKS.get(tile_above, NO_DIRECTIONS):
                            can.add("up")
                        elif tile_above == ".":
                            pending.add("up")

                    # check below
                    if hdx < self.height - 1:
                        tile_below: str = self.board[hdx + 1][wdx]

                        if "up" in LINKS.get(tile_below, NO_DIRECTIONS):
                            can.add("down")
                        elif tile_below == ".":
                            pending.add("down")

                    # check left
                    if wdx > 0:
                        tile_left: str = self.board[hdx][wdx - 1]

                        if "right" in LINKS.get(tile_left, NO_DIRECTIONS):
                            can.add("left")
                        elif tile_left == ".":
                            pending.add("left")

                    # check right
                    if wdx < self.width - 1:
                        tile_right: str = self.board[hdx][wdx + 1]

                        if "left" in LINKS.get(tile_right, NO_DIRECTIONS):
                            can.add("right")
                        elif tile_right == ".":
                            pending.add("right")

                    # Two confirmed links leave no room for a third one, even if
                    # some neighbour is still a damaged trace; with nothing else
                    # left to pick from, the remaining pair is forced as well.
                    if len(can) == 2:
                        self.board[hdx][wdx] = SHAPES[frozenset(can)]
                    elif len(can) + len(pending) == 2:
                        self.board[hdx][wdx] = SHAPES[frozenset(can | pending)]
                    else:
                        continue

                    revealed_this_round += 1

            if revealed_this_round == 0:
                return

    def part2(self) -> int:
        """part2"""

        # Every trace has to end up on one single closed loop, so the whole board
        # gets repaired: start from whatever Part 1 could already pin down.
        pockets: list[list[Cell]] = self._pockets()

        # Small pockets first: they fix the most structure per decision, and the
        # repair of a pocket only depends on the traces around it.
        pockets.sort(key=len)

        inside: list[set[Cell]] = [set(pocket) for pocket in pockets]
        streams: list[Iterator[PocketOption]] = [
            self._pocket_options(pocket) for pocket in pockets
        ]
        seen: list[list[PocketOption]] = [[] for _ in pockets]

        size: int = self.height * self.width
        parent: list[int] = list(range(size))
        weight: list[int] = [1] * size
        history: list[tuple[int, int]] = []
        wires: list[int] = []
        fixed: int = 0

        def find(node: int) -> int:
            while parent[node] != node:
                node = parent[node]

            return node

        def join(left: int, right: int) -> bool:
            """Join two tiles; False when they were already part of the same chain."""

            left, right = find(left), find(right)

            if left == right:
                return False

            if weight[left] < weight[right]:
                left, right = right, left

            parent[right] = left
            weight[left] += weight[right]
            history.append((right, left))

            return True

        # Everything Part 1 already repaired is fixed input for the search.
        for hdx, row in enumerate(self.board):
            for wdx, tile in enumerate(row):
                if tile == "#":
                    continue

                here: int = hdx * self.width + wdx
                wires.append(here)

                if tile in TIMES:
                    fixed += self.calc_time(tile, hdx, wdx)

                for direction in LINKS.get(tile, NO_DIRECTIONS):
                    dh, dw = DIRECTIONS[direction]
                    join(here, (hdx + dh) * self.width + (wdx + dw))

        def damaged_links(
            pocket_index: int, option: PocketOption
        ) -> list[tuple[int, int]]:
            """Links between two still damaged tiles; the rest are already joined."""

            pocket: set[Cell] = inside[pocket_index]
            links: set[tuple[int, int]] = set()

            for (hdx, wdx), tile in option.items():
                here: int = hdx * self.width + wdx

                for direction in LINKS[tile]:
                    dh, dw = DIRECTIONS[direction]
                    neighbour: Cell = (hdx + dh, wdx + dw)

                    if neighbour in pocket:
                        links.add(wire(here, neighbour[0] * self.width + neighbour[1]))

            return sorted(links)

        def repair_time(option: PocketOption) -> int:
            return sum(
                self.calc_time(tile, cell[0], cell[1]) for cell, tile in option.items()
            )

        def place(pocket_index: int, undone: int) -> int | None:
            """Fill every pocket; return the repair time, or None if impossible."""

            if pocket_index == len(pockets):
                root: int = find(wires[0])

                for node in wires:
                    if find(node) != root:
                        return None

                return 0

            # Options are produced on demand and kept: the search usually settles
            # for the first few, so most pockets are never fully enumerated.
            cache: list[PocketOption] = seen[pocket_index]
            stream: Iterator[PocketOption] = streams[pocket_index]
            pockets_here: int = len(pockets[pocket_index])
            last: bool = pocket_index == len(pockets) - 1
            position: int = 0

            while True:
                if position < len(cache):
                    option = cache[position]
                else:
                    option = next(stream, None)

                    if option is None:
                        return None

                    cache.append(option)

                position += 1
                mark: int = len(history)
                closures: int = 0

                for left, right in damaged_links(pocket_index, option):
                    if not join(left, right):
                        closures += 1

                # A loop may only close on the very last pocket: closing it any
                # earlier seals off a small separate loop instead of one loop.
                if closures <= (1 if last else 0):
                    deeper: int | None = place(pocket_index + 1, undone - pockets_here)

                    if deeper is not None:
                        return repair_time(option) + deeper

                while len(history) > mark:
                    child, head = history.pop()
                    weight[head] -= weight[child]
                    parent[child] = child

            return None

        repaired: int | None = place(
            pocket_index=0, undone=sum(len(pocket) for pocket in pockets)
        )

        return -1 if repaired is None else fixed + repaired

    def _pockets(self) -> list[list[Cell]]:
        """Split the traces Part 1 left undecided into 4-connected pockets."""

        remaining: set[Cell] = {
            (hdx, wdx)
            for hdx in range(self.height)
            for wdx in range(self.width)
            if self.board[hdx][wdx] == "."
        }

        pockets: list[list[Cell]] = []

        while remaining:
            start: Cell = remaining.pop()
            pocket: list[Cell] = [start]
            queue: deque[Cell] = deque([start])

            while queue:
                hdx, wdx = queue.popleft()

                for dh, dw in DIRECTIONS.values():
                    neighbour: Cell = (hdx + dh, wdx + dw)

                    if neighbour in remaining:
                        remaining.remove(neighbour)
                        pocket.append(neighbour)
                        queue.append(neighbour)

            pockets.append(pocket)

        return pockets

    def _pocket_options(self, pocket: list[Cell]) -> Iterator[PocketOption]:
        """Every way this pocket can be repaired without touching its neighbours.

        A pocket is surrounded by traces that are already decided, so its options
        never change while other pockets are being filled in. Options are yielded
        lazily: most searches never look at the tail of a long list.
        """

        inside: set[Cell] = set(pocket)
        ports: dict[Cell, set[str]] = {}
        internal: dict[Cell, set[str]] = {}

        for cell in pocket:
            hdx, wdx = cell
            ports[cell] = set()
            internal[cell] = set()

            for direction, (dh, dw) in DIRECTIONS.items():
                neighbour: Cell = (hdx + dh, wdx + dw)

                if neighbour in inside:
                    internal[cell].add(direction)
                    continue

                nh, nw = neighbour

                if (
                    0 <= nh < self.height
                    and 0 <= nw < self.width
                    and OPPOSITES[direction]
                    in LINKS.get(self.board[nh][nw], NO_DIRECTIONS)
                ):
                    ports[cell].add(direction)

        assignment: dict[Cell, frozenset[str]] = {}

        def open_links(cell: Cell) -> tuple[set[str], set[str]]:
            """Directions forced on a cell, and directions still up for grabs."""

            hdx, wdx = cell
            forced: set[str] = set(ports[cell])
            opened: set[str] = set()

            for direction in internal[cell]:
                dh, dw = DIRECTIONS[direction]
                neighbour: Cell = (hdx + dh, wdx + dw)
                chosen: frozenset[str] | None = assignment.get(neighbour)

                if chosen is None:
                    opened.add(direction)
                elif OPPOSITES[direction] in chosen:
                    forced.add(direction)

            return forced, opened

        def sealed_off() -> bool:
            """True when a group of pocket tiles loops back on itself."""

            ported: set[Cell] = {cell for cell in pocket if ports[cell]}
            seen: set[Cell] = set()

            for start in pocket:
                if start in seen:
                    continue

                group: list[Cell] = []
                queue: deque[Cell] = deque([start])
                seen.add(start)

                while queue:
                    hdx, wdx = queue.popleft()
                    group.append((hdx, wdx))

                    for direction in assignment[(hdx, wdx)]:
                        dh, dw = DIRECTIONS[direction]
                        neighbour: Cell = (hdx + dh, wdx + dw)

                        if neighbour in inside and neighbour not in seen:
                            seen.add(neighbour)
                            queue.append(neighbour)

                if not set(group) & ported:
                    return True

            return False

        def search() -> Iterator[PocketOption]:
            while True:
                progressed: bool = False

                for cell in pocket:
                    if cell in assignment:
                        continue

                    forced, opened = open_links(cell)

                    if len(forced) > 2 or len(forced) + len(opened) < 2:
                        return

                    if len(forced) == 2:
                        assignment[cell] = frozenset(forced)
                        progressed = True
                    elif len(forced) + len(opened) == 2:
                        assignment[cell] = frozenset(forced | opened)
                        progressed = True

                if not progressed:
                    break

            free: list[Cell] = [cell for cell in pocket if cell not in assignment]

            if not free:
                if not sealed_off():
                    yield {cell: SHAPES[links] for cell, links in assignment.items()}

                return

            # Branch on the most constrained tile first.
            best: Cell = free[0]
            best_options: set[str] = set()

            for cell in free:
                forced, opened = open_links(cell)
                candidates: set[str] = forced | opened

                if len(candidates) < len(best_options) or not best_options:
                    best, best_options = cell, candidates

            ordered: list[str] = sorted(best_options)
            snapshot: dict[Cell, frozenset[str]] = dict(assignment)

            for first in range(len(ordered)):
                for second in range(first + 1, len(ordered)):
                    assignment[best] = frozenset({ordered[first], ordered[second]})
                    yield from search()
                    assignment.clear()
                    assignment.update(snapshot)

        yield from search()


def main() -> None:
    """main"""

    solution = Solution()

    print(f"Answer for part 1 is {solution.part1()}")
    print(f"Answer for part 2 is {solution.part2()}")


if __name__ == "__main__":
    main()
