"""
day_11.py

Day 11: Sprawling Warehouse

https://adventofcode.com/2026/day/11
"""

from pathlib import Path

DATA_PATH: Path = Path(__file__).parent / "data"


class Solution:
    def __init__(self) -> None:
        """initiation"""

        self.instructions: list[tuple[str, ...]] = []

        with DATA_PATH.joinpath("11.txt").open(mode="r", encoding="utf-8") as file:
            for line in file:
                ins: str = line.strip().removeprefix("acc = ")

                if " if " not in ins:
                    self.instructions.append((ins,))
                else:
                    self.instructions.append(tuple(ins.split(" if ")))

    def part1(self) -> int:
        """part1"""

        acc: int = 2026

        for ins in self.instructions:
            if len(ins) == 1 or len(ins) == 2 and eval(ins[1]):  # noqa: S307
                acc: int = eval(ins[0])  # noqa: S307

        return acc

    def part2(self) -> int:
        """part2"""

        def clip(
            ranges: list[tuple[int, int]], symbol: str, bound: int
        ) -> list[tuple[int, int]]:
            """keep the values that satisfy `value < bound` or `value > bound`"""

            clipped: list[tuple[int, int]] = []

            for low, high in ranges:
                if symbol == "<":
                    high = min(high, bound - 1)
                else:
                    low = max(low, bound + 1)

                if low <= high:
                    clipped.append((low, high))

            return clipped

        def fuse(ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
            """sort the ranges and join the ones that overlap or touch"""

            fused: list[tuple[int, int]] = []

            for low, high in sorted(ranges):
                if fused and low <= fused[-1][1] + 1:
                    fused[-1] = (fused[-1][0], max(fused[-1][1], high))
                else:
                    fused.append((low, high))

            return fused

        # every value that still lands on the target once the instructions read
        # so far have run. it always stays a union of integer ranges, and that is
        # what keeps this cheap: a whole range moves and clips in one go instead
        # of every single value wandering down its own branch.
        ranges: list[tuple[int, int]] = [(2026, 2026)]

        for ins in reversed(self.instructions):
            if ins[0].startswith("acc + "):
                offset: int = int(ins[0].removeprefix("acc + "))
                moved: list[tuple[int, int]] = [
                    (low - offset, high - offset) for low, high in ranges
                ]
            else:  # `acc = <constant> - acc` is its own inverse
                constant: int = int(ins[0].partition(" - acc")[0])
                moved: list[tuple[int, int]] = [
                    (constant - high, constant - low) for low, high in ranges
                ]

            if len(ins) == 1:
                ranges: list[tuple[int, int]] = moved
                continue

            symbol, _, limit = ins[1].removeprefix("acc ").partition(" ")
            bound: int = int(limit)

            # the guard held, so the update ran: invert it, keep the side of the
            # ranges where the value entering the line satisfies the guard
            taken: list[tuple[int, int]] = clip(
                ranges=moved, symbol=symbol, bound=bound
            )

            # the guard failed, so the value that entered the line is the one that
            # left it: keep the opposite side of the current ranges
            if symbol == ">":
                skipped: list[tuple[int, int]] = clip(
                    ranges, symbol="<", bound=bound + 1
                )
            else:
                skipped: list[tuple[int, int]] = clip(
                    ranges, symbol=">", bound=bound - 1
                )

            ranges: list[tuple[int, int]] = fuse(ranges=taken + skipped)

        return sum(high - low + 1 for low, high in ranges)


def main() -> None:
    """main"""

    solution = Solution()

    print(f"Answer for part 1 is {solution.part1()}")
    print(f"Answer for part 2 is {solution.part2()}")


if __name__ == "__main__":
    main()
