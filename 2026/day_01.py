"""
day_01.py

Day 1: Dusty Shed

https://adventofcode.com/2026/day/1
"""

from collections import Counter
from pathlib import Path

DATA_PATH: Path = Path(__file__).parent / "data"


class Solution:
    def __init__(self) -> None:
        """initiation"""

        with DATA_PATH.joinpath("01.txt").open("r", encoding="utf-8") as file:
            self.counter: Counter[int] = Counter(int(line) for line in file)

    def part1(self) -> int:
        """part1"""

        three_most_common: list[tuple[int, int]] = self.counter.most_common(3)

        return (
            three_most_common[0][0] * three_most_common[1][0] * three_most_common[2][0]
        )

    def part2(self) -> int:
        """part2"""

        three_least_common: list[tuple[int, int]] = self.counter.most_common()[-3:]

        return (
            three_least_common[0][0]
            * three_least_common[1][0]
            * three_least_common[2][0]
        )


def main() -> None:
    """main"""

    solution = Solution()

    print(f"Answer for part 1 is {solution.part1()}")
    print(f"Answer for part 2 is {solution.part2()}")


if __name__ == "__main__":
    main()
