"""
day_04.py

Day 4: Perilous Pier

https://adventofcode.com/2026/day/4
"""

from pathlib import Path

DATA_PATH: Path = Path(__file__).parent / "data"


class Solution:
    def __init__(self) -> None:
        """initiation"""

        with DATA_PATH.joinpath("04.txt").open(mode="r", encoding="utf-8") as file:
            self.barcodes: list[str] = [line.strip() for line in file]

    def part1(self) -> int:
        """part1"""

        out: int = 0

        for barcode in self.barcodes:
            for sub_length in range(1, len(barcode) + 1):
                for idx in range(sub_length):
                    color_set: set[str] = set(barcode[idx::sub_length])

                    if len(color_set) == 1 or (
                        len(color_set) == 2 and "?" in color_set
                    ):
                        continue

                    break
                else:
                    out += sub_length
                    break

        return out

    def part2(self) -> int:
        """part2"""

        whole_barcode: str = "".join(self.barcodes)

        for sub_length in range(1, len(whole_barcode) + 1):
            for idx in range(sub_length):
                color_set: set[str] = set(whole_barcode[idx::sub_length])

                if len(color_set) == 1 or (len(color_set) == 2 and "?" in color_set):
                    continue

                break
            else:
                return sub_length

        return -1


def main() -> None:
    """main"""

    solution = Solution()

    print(f"Answer for part 1 is {solution.part1()}")
    print(f"Answer for part 2 is {solution.part2()}")


if __name__ == "__main__":
    main()
