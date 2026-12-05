"""
day_05.py

Day 5: Rhythmic Factory

https://adventofcode.com/2026/day/5
"""

from itertools import product
from pathlib import Path

DATA_PATH: Path = Path(__file__).parent / "data"


class Solution:
    def __init__(self) -> None:
        """initiation"""

        with DATA_PATH.joinpath("05.txt").open(mode="r", encoding="utf-8") as file:
            self.instructions: tuple[str, ...] = tuple(
                part[1:-1] for part in file.readline().strip().split(" ")
            )

    def part1(self) -> int:
        """part1"""

        candidate_set: set[int] = set()

        for num in range(1, 4):
            for inss in product(self.instructions, repeat=num):
                current: int = 0

                for ins in inss:
                    current = self.transform(current, ins)

                candidate_set.add(current)

        return sum(candidate_set)

    def part2(self) -> int:
        """part2"""

        candidate_set: set[int] = {0}
        stack: list[int] = [0]

        while stack:
            current: int = stack.pop()

            for ins in self.instructions:
                _next: int = self.transform(current, ins)

                if _next in candidate_set or len(str(_next)) > 4:
                    continue

                candidate_set.add(_next)
                stack.append(_next)

        return sum(candidate_set)

    @staticmethod
    def transform(current: int, ins: str) -> int:
        if len(ins) == 1:
            current = current * 10 + int(ins)
        elif ins.startswith("*"):
            current *= int(ins[1:])
        elif ins.startswith("/"):
            current //= int(ins[1:])
        elif ins == "oct":
            current = int(oct(current)[2:])
        elif ins == "bksp":
            current //= 10
        else:
            current = int(str(current).replace(ins[0], ins[-1]))

        return current


def main() -> None:
    """main"""

    solution = Solution()

    print(f"Answer for part 1 is {solution.part1()}")
    print(f"Answer for part 2 is {solution.part2()}")


if __name__ == "__main__":
    main()
