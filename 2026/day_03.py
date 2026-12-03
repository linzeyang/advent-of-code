"""
day_03.py

Day 3: Foggy Forest

https://adventofcode.com/2026/day/3
"""

from pathlib import Path

DATA_PATH: Path = Path(__file__).parent / "data"


class Solution:
    def __init__(self) -> None:
        """initiation"""

        with DATA_PATH.joinpath("03.txt").open(mode="r", encoding="utf-8") as file:
            self.grid: list[set[int]] = [
                {idx for idx, char in enumerate(line.strip()) if char == "#"}
                for line in file
            ]

        self.height: int = len(self.grid)

    def part1(self) -> int:
        """part1"""

        out: int = 0

        for row_idx in range(self.height - 1):
            for x in self.grid[row_idx]:
                for row2_idx in range(row_idx + 1, self.height):
                    if (
                        x in self.grid[row2_idx]
                        and (x + row2_idx - row_idx in self.grid[row2_idx])
                        and (x + row2_idx - row_idx in self.grid[row_idx])
                    ):
                        out += 1

        return out

    def part2(self) -> int:
        """part2"""

        out: int = 0

        for row_idx in range(self.height - 1):
            for x in self.grid[row_idx]:
                for row2_idx in range(row_idx + 1, self.height):
                    # Same as part 1
                    if (
                        x in self.grid[row2_idx]
                        and (x + row2_idx - row_idx in self.grid[row2_idx])
                        and (x + row2_idx - row_idx in self.grid[row_idx])
                    ):
                        out += 1

                    # For part 2: check rotated squares
                    for x2 in self.grid[row2_idx]:
                        if x2 <= x:
                            continue

                        bottom: tuple[int, int] = (
                            x2 - row2_idx + row_idx,
                            row2_idx + x2 - x,
                        )

                        if (
                            bottom[1] >= self.height
                            or bottom[0] not in self.grid[bottom[1]]
                        ):
                            continue

                        left: tuple[int, int] = (
                            x - row2_idx + row_idx,
                            row_idx + x2 - x,
                        )

                        if left[0] not in self.grid[left[1]]:
                            continue

                        out += 1

        return out


def main() -> None:
    """main"""

    solution = Solution()

    print(f"Answer for part 1 is {solution.part1()}")
    print(f"Answer for part 2 is {solution.part2()}")


if __name__ == "__main__":
    main()
