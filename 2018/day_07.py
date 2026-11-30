"""
day_07.py

Day 7: The Sum of Its Parts

https://adventofcode.com/2018/day/7
"""

import re
from collections import defaultdict
from pathlib import Path

DATA_PATH: Path = Path(__file__).parent / "data"
PATTERN: re.Pattern[str] = re.compile(
    r"Step ([A-Z]) must be finished before step ([A-Z])"
)

NUM_OF_WORKERS: int = 5
BASE_SECONDS: int = 60


class Solution:
    def __init__(
        self,
        filename: str = "07.txt",
        num_of_workers: int = NUM_OF_WORKERS,
        base_seconds: int = BASE_SECONDS,
    ) -> None:
        """initiation"""

        self.num_of_workers: int = num_of_workers
        self.base_seconds: int = base_seconds

        self.parents: defaultdict[str, set[str]] = defaultdict(set)
        self.children: defaultdict[str, set[str]] = defaultdict(set)
        self.labels: set[str] = set()

        # findall ignores blank lines and CRLF line endings
        with DATA_PATH.joinpath(filename).open("r", encoding="utf-8") as file:
            for left, right in PATTERN.findall(file.read()):
                self.parents[right].add(left)
                self.children[left].add(right)
                self.labels.update((left, right))

        # steps without prerequisites, including isolated steps having no edges at all
        self.roots: set[str] = self.labels - set(self.parents)

    def part1(self) -> str:
        """part1"""

        sequence: list[str] = []
        done: set[str] = set()

        pool: set[str] = set(self.roots)

        while pool:
            for label in sorted(pool):
                if self.parents.get(label, set()).issubset(done):
                    sequence.append(label)
                    done.add(label)
                    pool.remove(label)
                    pool |= self.children.get(label, set())
                    break
            else:
                raise RuntimeError(f"no runnable step in pool: {sorted(pool)}")

        return "".join(sequence)

    def part2(self) -> int:
        """part2"""

        processed: set[str] = set()

        pool: set[str] = set(self.roots)

        workers: list[tuple[str, int] | None] = [None] * self.num_of_workers

        timer: int = 0

        while len(processed) < len(self.labels):
            # dispatch first: every idle worker sees the same snapshot, so the result
            # no longer depends on the order the workers happen to be scanned in
            for idx in range(self.num_of_workers):
                if workers[idx] is not None:
                    continue

                for label in sorted(pool):
                    if self.parents.get(label, set()).issubset(processed):
                        workers[idx] = (label, self._duration(label))
                        pool.remove(label)
                        pool |= self.children.get(label, set())
                        break

            if all(worker is None for worker in workers):
                raise RuntimeError(f"no runnable step in pool: {sorted(pool)}")

            # then work for one second, completions become visible next second
            for idx, worker in enumerate(workers):
                if worker is None:
                    continue

                if worker[1] == 1:
                    processed.add(worker[0])
                    workers[idx] = None
                else:
                    workers[idx] = (worker[0], worker[1] - 1)

            timer += 1

        return timer

    def _duration(self, label: str) -> int:
        """seconds needed to complete a step"""

        return ord(label) - ord("A") + 1 + self.base_seconds


def main() -> None:
    """main"""

    solution = Solution()

    print(f"Answer for part 1 is {solution.part1()}")
    print(f"Answer for part 2 is {solution.part2()}")


if __name__ == "__main__":
    main()
