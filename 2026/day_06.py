"""
day_06.py

Day 6: Obscured Airfield

https://adventofcode.com/2026/day/6
"""

from collections import defaultdict
from fractions import Fraction
from pathlib import Path

DATA_PATH: Path = Path(__file__).parent / "data"


class Solution:
    def __init__(self) -> None:
        """initiation"""

        self.mapping: dict[int, set[int]] = defaultdict(set)

        with DATA_PATH.joinpath("06.txt").open(mode="r", encoding="utf-8") as file:
            for line in file:
                parts: list[str] = line.split("-")

                a: int = int(parts[0])

                for light in parts[1].split(","):
                    self.mapping[int(light)].add(a)
                    self.mapping[a].add(int(light))

    def part1(self) -> int:
        """part1"""

        edge_length: int = int(len(self.mapping) ** 0.5)

        four_corners: list[int] = [
            light for light in self.mapping if len(self.mapping[light]) == 2
        ]

        top_left: int = four_corners[0]

        seen: set[int] = {top_left}

        row: list[int] = list(self.mapping[top_left])

        while len(row) < edge_length:
            new_row: list[int] = [(self.mapping[row[0]] - self.mapping[row[1]]).pop()]

            for idx in range(len(row) - 1):
                new_row.append(
                    (self.mapping[row[idx]] & self.mapping[row[idx + 1]] - seen).pop()
                )

            new_row.append((self.mapping[row[-1]] - self.mapping[row[-2]]).pop())

            seen |= set(new_row)

            row = new_row

        return row[edge_length // 2]

    def part2(self) -> str:
        """part2"""

        edge_length: int = int(len(self.mapping) ** 0.5)

        four_corners: list[int] = [
            light for light in self.mapping if len(self.mapping[light]) == 2
        ]

        top_left: int = four_corners[0]

        seen: set[int] = {top_left}

        row: list[int] = list(self.mapping[top_left])

        rows: list[list[int]] = [[top_left], row]

        while len(rows) < 2 * edge_length - 1:
            new_row: list[int] = []

            if len(rows) < edge_length:
                new_row.append((self.mapping[row[0]] - self.mapping[row[1]]).pop())

            for idx in range(len(row) - 1):
                new_row.append(
                    (self.mapping[row[idx]] & self.mapping[row[idx + 1]] - seen).pop()
                )

            if len(rows) < edge_length:
                new_row.append((self.mapping[row[-1]] - self.mapping[row[-2]]).pop())

            seen |= set(new_row)

            row = new_row

            rows.append(row)

        # diagonal index + position inside that diagonal -> (row, col)
        coords: dict[int, tuple[int, int]] = {}

        for total, diagonal in enumerate(rows):
            start: int = max(0, total - edge_length + 1)

            for idx, light in enumerate(diagonal):
                coords[light] = (start + idx, total - start - idx)

        anchors: dict[int, tuple[int, int]] = {
            1: (47, 30),
            2: (29, 59),
            3: (56, 35),
        }

        (p_a, p_b, p_c) = (coords[1], coords[2], coords[3])
        (w_a, w_b, w_c) = (anchors[1], anchors[2], anchors[3])

        # grid displacements and the matching real-world displacements
        grid_u: tuple[int, int] = (p_b[0] - p_a[0], p_b[1] - p_a[1])
        grid_v: tuple[int, int] = (p_c[0] - p_a[0], p_c[1] - p_a[1])
        real_u: tuple[int, int] = (w_b[0] - w_a[0], w_b[1] - w_a[1])
        real_v: tuple[int, int] = (w_c[0] - w_a[0], w_c[1] - w_a[1])

        # express light 2026's displacement from light 1 as a combination of
        # grid_u and grid_v
        delta: tuple[int, int] = (
            coords[2026][0] - p_a[0],
            coords[2026][1] - p_a[1],
        )

        det: int = grid_u[0] * grid_v[1] - grid_u[1] * grid_v[0]

        alpha: Fraction = Fraction(delta[0] * grid_v[1] - delta[1] * grid_v[0], det)
        beta: Fraction = Fraction(delta[1] * grid_u[0] - delta[0] * grid_u[1], det)

        x: Fraction = w_a[0] + alpha * real_u[0] + beta * real_v[0]
        y: Fraction = w_a[1] + alpha * real_u[1] + beta * real_v[1]

        return f"{int(x)},{int(y)}"


def main() -> None:
    """main"""

    solution = Solution()

    print(f"Answer for part 1 is {solution.part1()}")
    print(f"Answer for part 2 is {solution.part2()}")


if __name__ == "__main__":
    main()
