"""
day_09.py

Day 09: Marble Mania

https://adventofcode.com/2018/day/09
"""

import re
from collections import defaultdict, deque
from pathlib import Path

DATA_PATH: Path = Path(__file__).parent / "data"

PATTERN: re.Pattern[str] = re.compile(
    pattern=r"(\d+) players; last marble is worth (\d+) points"
)


class Solution:
    def __init__(self) -> None:
        """initiation"""

        with DATA_PATH.joinpath("09.txt").open(mode="r", encoding="utf-8") as file:
            match: re.Match[str] | None = PATTERN.search(file.readline().strip())
            if match is None:
                raise ValueError("Invalid input")

        self.players: int = int(match.group(1))
        self.last_marble: int = int(match.group(2))

    @staticmethod
    def high_score(players: int, last_marble: int) -> int:
        cycle: deque[int] = deque([0])

        leaderboard: defaultdict[int, int] = defaultdict(int)

        for val in range(1, last_marble + 1):
            if val % 23:
                cycle.rotate(-2)
                cycle.appendleft(val)
            else:
                cycle.rotate(6)
                leaderboard[val % players] += val + cycle.pop()

        return max(leaderboard.values())

    def part1(self) -> int:
        """part1"""

        return self.high_score(players=self.players, last_marble=self.last_marble)

    def part2(self) -> int:
        """part2"""

        return self.high_score(players=self.players, last_marble=self.last_marble * 100)


def main() -> None:
    """main"""

    solution = Solution()

    print(f"Answer for part 1 is {solution.part1()}")
    print(f"Answer for part 2 is {solution.part2()}")


if __name__ == "__main__":
    main()
