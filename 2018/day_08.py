"""
day_08.py

Day 08: Memory Maneuver

https://adventofcode.com/2018/day/08
"""

from collections import Counter, deque
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Node:
    children: tuple["Node", ...]
    metadata: tuple[int, ...]


DATA_PATH: Path = Path(__file__).parent / "data"


class Solution:
    def __init__(self) -> None:
        """initiation"""

        with DATA_PATH.joinpath("08.txt").open(mode="r", encoding="utf-8") as file:
            self.numbers: deque[int] = deque(int(num) for num in file.read().split())

        self.tree: Node = self.generate()

    def generate(self) -> Node:
        num_of_children: int = self.numbers.popleft()
        num_of_metadata: int = self.numbers.popleft()

        return Node(
            children=tuple(self.generate() for _ in range(num_of_children)),
            metadata=tuple(self.numbers.popleft() for _ in range(num_of_metadata)),
        )

    def part1(self) -> int:
        """part1"""

        def metadata_sum(node: Node) -> int:
            return sum(node.metadata) + sum(
                metadata_sum(node=child) for child in node.children
            )

        return metadata_sum(node=self.tree)

    def part2(self) -> int:
        """part2"""

        def get_value(node: Node) -> int:
            if not node.children:
                return sum(node.metadata)

            value: int = 0

            for meta_idx, freq in Counter(node.metadata).items():
                if meta_idx < 1 or meta_idx > len(node.children):
                    continue

                value += freq * get_value(node=node.children[meta_idx - 1])

            return value

        return get_value(node=self.tree)


def main() -> None:
    """main"""

    solution = Solution()

    print(f"Answer for part 1 is {solution.part1()}")
    print(f"Answer for part 2 is {solution.part2()}")


if __name__ == "__main__":
    main()
