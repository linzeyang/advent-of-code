"""
day_10.py

Day 10: Icy Expanse

https://adventofcode.com/2026/day/10
"""

from collections import deque
from heapq import heappop, heappush
from math import inf, prod
from pathlib import Path

DATA_PATH: Path = Path(__file__).parent / "data"


class Solution:
    def __init__(self) -> None:
        """initiation"""

        self.regions: list[tuple[str, ...]] = []

        region: list[str] = []

        with DATA_PATH.joinpath("10.txt").open(mode="r", encoding="utf-8") as file:
            for line in file:
                line: str = line.strip()

                if not line:
                    self.regions.append(tuple(region))
                    region = []
                else:
                    region.append(line)

        if region:
            self.regions.append(tuple(region))

        self.robots_by_region: list[list[tuple[int, int]]] = [
            [
                (hdx, wdx)
                for hdx, row in enumerate(region)
                for wdx, char in enumerate(row)
                if char == "@"
            ]
            for region in self.regions
        ]

    @staticmethod
    def robot_shortest_path(region: tuple[str, ...], robot: tuple[int, int]) -> int:
        """
        For the given region and a robot's starting position, return the length of
        shortest path for the robot to reach its only reachable 'S' in that region.
        """

        visited: set[tuple[int, int]] = {robot}

        def traverse(
            robot: tuple[int, int], visited: set[tuple[int, int]]
        ) -> list[int]:
            if region[robot[0]][robot[1]] == "S":
                return [0]

            candidates: list[tuple[int, int]] = [
                (hdx, wdx)
                for hdx, wdx in (
                    (robot[0] + 1, robot[1]),
                    (robot[0] - 1, robot[1]),
                    (robot[0], robot[1] + 1),
                    (robot[0], robot[1] - 1),
                )
                if region[hdx][wdx] != "#" and (hdx, wdx) not in visited
            ]

            return [
                1 + length
                for candidate in candidates
                for length in traverse(robot=candidate, visited=visited | {candidate})
            ]

        return min(traverse(robot=robot, visited=visited))

    def part1(self) -> int:
        """part1"""

        return prod(
            sum(
                self.robot_shortest_path(region=region, robot=robot) for robot in robots
            )
            for region, robots in zip(self.regions, self.robots_by_region)
        )

    @staticmethod
    def least_robots_common_steps(
        region: tuple[str, ...], robots: list[tuple[int, int]]
    ) -> int:
        """
        For the given region and robots' starting positions, return the least number
        of steps for all robots to reach their respective shelters.
        """

        State = tuple[int, ...]

        directions: tuple[tuple[int, int], ...] = (
            (1, 0),
            (-1, 0),
            (0, 1),
            (0, -1),
        )

        height: int = len(region)
        width: int = max(len(row) for row in region)

        # number every walkable tile once, so a whole position becomes a single int
        tile_ids: list[list[int]] = [[-1] * width for _ in range(height)]

        tiles: int = 0

        for row in range(height):
            line: str = region[row]

            for column in range(len(line)):
                if line[column] != "#":
                    tile_ids[row][column] = tiles
                    tiles += 1

        def tile_id(row: int, column: int) -> int:
            """The id of a walkable tile, or -1 when it falls outside the maze."""

            if 0 <= row < height and 0 <= column < len(region[row]):
                return tile_ids[row][column]

            return -1

        # moves[tile][direction] is the tile a robot ends up on, so a blocked robot
        # keeps its own id and the whole rule collapses into one table lookup
        moves: list[list[int]] = [[tile] * 4 for tile in range(tiles)]

        for row in range(height):
            for column in range(len(region[row])):
                here: int = tile_ids[row][column]

                if here < 0:
                    continue

                for direction, (delta_row, delta_column) in enumerate(directions):
                    neighbour: int = tile_id(
                        row=row + delta_row, column=column + delta_column
                    )

                    if neighbour >= 0:
                        moves[here][direction] = neighbour

        def shelter_distances(shelter: int) -> list[float]:
            """Breadth first distances from one shelter to every reachable tile."""

            distance: list[float] = [inf] * tiles
            distance[shelter] = 0

            queue: deque[int] = deque([shelter])

            while queue:
                current: int = queue.popleft()

                for neighbour in moves[current]:
                    if neighbour != current and distance[neighbour] == inf:
                        distance[neighbour] = distance[current] + 1
                        queue.append(neighbour)

            return distance

        shelters: list[int] = [
            tile_ids[row][column]
            for row, line in enumerate(region)
            for column, char in enumerate(line)
            if char == "S"
        ]

        tables: list[list[float]] = [
            shelter_distances(shelter=shelter) for shelter in shelters
        ]

        start: State = tuple(tile_ids[row][column] for row, column in robots)
        count: int = len(start)

        # each robot is sealed inside its own maze together with a single shelter
        distances: list[list[float]] = []

        for tile in start:
            table: list[float] | None = next(
                (table for table in tables if table[tile] < inf), None
            )

            if table is None:
                raise RuntimeError("a robot cannot reach any shelter")

            distances.append(table)

        def remaining(state: State) -> float:
            """One instruction closes at most one gap, so the max is admissible."""

            return max(
                distance[tile] for distance, tile in zip(distances, state, strict=True)
            )

        # with few robots this tie-break drags the search sideways, so gate it
        tie_break: bool = count >= 4

        def priority(steps: int, state: State) -> tuple[tuple[float, ...], float]:
            """Value the state: the A* estimate first, then the tightest spread."""

            farthest: float = remaining(state=state)

            if not tie_break:
                return (steps + farthest, steps), farthest

            spread: float = sum(
                distance[tile] for distance, tile in zip(distances, state, strict=True)
            )

            return (steps + farthest, spread, steps), farthest

        best: dict[State, int] = {start: 0}

        first, first_remaining = priority(steps=0, state=start)

        frontier: list[tuple[tuple[float, ...], float, int, State]] = [
            (first, first_remaining, 0, start)
        ]

        while frontier:
            _, still_remaining, steps, state = heappop(frontier)

            if best[state] < steps:
                continue

            if still_remaining == 0:
                return steps

            for direction in range(len(directions)):
                following: State = tuple(moves[tile][direction] for tile in state)

                if count > 1 and len(set(following)) < count:
                    continue  # two robots may not share the same tile

                if steps + 1 < best.get(following, inf):
                    best[following] = steps + 1

                    key, following_remaining = priority(
                        steps=steps + 1, state=following
                    )

                    heappush(
                        frontier,
                        (key, following_remaining, steps + 1, following),
                    )

        raise RuntimeError("no broadcast sequence moves every robot into a shelter")

    def part2(self) -> int:
        """part2"""

        return prod(
            self.least_robots_common_steps(region=region, robots=robots)
            for region, robots in zip(self.regions, self.robots_by_region)
        )


def main() -> None:
    """main"""

    solution = Solution()

    print(f"Answer for part 1 is {solution.part1()}")
    print(f"Answer for part 2 is {solution.part2()}")


if __name__ == "__main__":
    main()
