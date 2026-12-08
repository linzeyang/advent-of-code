"""
day_08.py

Day 8: Word Pass

https://adventofcode.com/2026/day/8
"""

from math import isqrt
from pathlib import Path

DATA_PATH: Path = Path(__file__).parent / "data"


class Solution:
    def __init__(self) -> None:
        """initiation"""

        with DATA_PATH.joinpath("08.txt").open(mode="r", encoding="utf-8") as file:
            self.seed: str = file.readline().strip()[6:]
            self.start: int = int(file.readline().strip()[16:])
            self.length: int = int(file.readline().strip()[17:])

    def part1(self) -> str:
        """part1"""

        pool: list[str] = list(self.seed)

        idx: int = 0

        while len(pool) < self.start + self.length - 1:
            pool.extend(reversed(pool[idx : idx * 2 + 1]))
            idx += 1

        return "".join(pool[self.start - 1 : self.start - 1 + self.length])

    def part2(self) -> str:
        """part2"""

        offset: int = 100_000_000_000_000
        start: int = offset + self.start - 1

        def p(n: int) -> int:
            """Length of the string after n extension steps."""

            return len(self.seed) + n * (n + 1) // 2

        def char_at(k: int) -> str:
            """Fold k back through the appended blocks until it lands in the seed."""

            while k >= len(self.seed):
                # Smallest n such that p(n) > k, i.e. k sits inside block n.
                distance: int = k - len(self.seed)
                n: int = (1 + isqrt(8 * distance + 1)) // 2

                # Block n holds the reversed copy of the n letters starting at n.
                k = 2 * n - 2 - (k - p(n=n - 1))

            return self.seed[k]

        return "".join(char_at(k=start + i) for i in range(self.length))


def main() -> None:
    """main"""

    solution = Solution()

    print(f"Answer for part 1 is {solution.part1()}")
    print(f"Answer for part 2 is {solution.part2()}")


if __name__ == "__main__":
    main()
