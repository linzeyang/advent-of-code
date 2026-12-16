"""
day_10.py

Day 10: The Stars Align

https://adventofcode.com/2018/day/10
"""

import re
from pathlib import Path

DATA_PATH: Path = Path(__file__).parent / "data"

PATTERN: re.Pattern = re.compile(
    pattern=r"position=<\s*(-?\d+),\s*(-?\d+)> velocity=<\s*(-?\d+),\s*(-?\d+)>"
)


class Solution:
    def __init__(self) -> None:
        """initiation"""

        self.data: list[list[int]] = []

        data_file: Path = DATA_PATH.joinpath("10.txt")

        with data_file.open(mode="r", encoding="utf-8") as file:
            for line in file:
                match: re.Match | None = PATTERN.match(string=line.strip())
                if match:
                    self.data.append([int(x) for x in match.groups()])

    def part1(self) -> int:
        """part1"""

        data: list[list[int]] = self.data.copy()

        DELTA = 10500

        for group in data:
            group[0] += DELTA * group[2]
            group[1] += DELTA * group[3]

        left: int = min(group[0] for group in data)
        right: int = max(group[0] for group in data)

        top: int = min(group[1] for group in data)
        bottom: int = max(group[1] for group in data)

        min_area: int = (right - left) * (bottom - top)

        counter: int = DELTA

        while True:
            for group in data:
                group[0] += group[2]
                group[1] += group[3]

            left = min(group[0] for group in data)
            right = max(group[0] for group in data)

            top = min(group[1] for group in data)
            bottom = max(group[1] for group in data)

            area: int = (right - left) * (bottom - top)

            if area < min_area:
                min_area = area
                counter += 1
            else:
                for group in data:
                    group[0] -= group[2]
                    group[1] -= group[3]
                break

        grid: list[list[str]] = [
            [" "] * (right - left + 1) for _ in range(bottom - top + 1)
        ]

        # y grows downward, so row order must follow y directly (no flipping)
        for group in data:
            grid[group[1] - top][group[0] - left] = "*"

        print("Answer for part 1 is:")

        for row in grid:
            print("".join(row))

        return counter


def main() -> None:
    """main"""

    solution = Solution()

    # The answer to part 2 is achievable in part 1
    print(f"Answer for part 2 is {solution.part1()}")


if __name__ == "__main__":
    main()
