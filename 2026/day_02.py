"""
day_02.py

Day 2: Fulminating Farmland

https://adventofcode.com/2026/day/2
"""

from collections import Counter
from pathlib import Path

DATA_PATH: Path = Path(__file__).parent / "data"

MAPPING: dict[str, int] = {"r": 0, "o": 1, "y": 2, "g": 3, "b": 4, "v": 5}


class Solution:
    def __init__(self) -> None:
        """initiation"""

        with DATA_PATH.joinpath("02.txt").open("r", encoding="utf-8") as file:
            self.program: str = file.readline().strip()

    def part1(self) -> int:
        """part1"""

        out: int = 0
        current: str = "r"

        for char in self.program:
            if char != current:
                out += (MAPPING[char] - MAPPING[current]) % 6
            else:
                out += 6

            current = char

        return out

    def part2(self) -> int:
        """part2"""

        counter: Counter[str] = Counter(self.program)

        out: int = 0
        current: str = "r"

        for char in "rvbgyo":
            if not counter[char]:
                continue

            if char != current:
                out += (MAPPING[char] - MAPPING[current]) % 6
            else:
                out += 6

            out += (counter[char] - 1) * 6

            current = char

        return out


def main() -> None:
    """main"""

    solution = Solution()

    print(f"Answer for part 1 is {solution.part1()}")
    print(f"Answer for part 2 is {solution.part2()}")


if __name__ == "__main__":
    main()
