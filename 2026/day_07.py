# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "z3-solver>=5.5.0.0",
# ]
# ///
# usage: uv run 2026/day_07.py

"""
day_07.py

Day 7: Lava Flows

https://adventofcode.com/2026/day/7
"""

import re
from pathlib import Path
from typing import TypedDict, cast

# pyrefly: ignore[missing-import]
import z3

# pyrefly: ignore[missing-import]
from z3.z3 import BoolRef, ModelRef

DATA_PATH: Path = Path(__file__).parent / "data"

LINE_PATTERN: re.Pattern[str] = re.compile(
    pattern=r"^(?P<subject>[A-Z]+) is (?:"
    r"at (?P<at>[+-]?\d+,[+-]?\d+)"
    r"|(?P<offset>[+-]?\d+,[+-]?\d+) from (?P<source>[A-Z]+)"
    r"|between (?P<left>[A-Z]+) and (?P<right>[A-Z]+)"
    r")$"
)


class Location(TypedDict):
    """One named place from the instruction sheet."""

    coords: tuple[int, int] | None
    offset: list[tuple[str, tuple[int, int]]]
    between: list[tuple[str, str]]


def conjunction(*parts: z3.BoolRef | bool) -> z3.BoolRef:
    """Build ``And(...)`` narrowed back to a Boolean.

    z3's stubs type ``And`` as returning ``BoolRef | Probe | Unknown`` because it
    doubles as a Probe combinator; every call here passes Boolean formulas.
    """

    return cast(z3.BoolRef, z3.And(*parts))


class Solution:
    def __init__(self) -> None:
        """initiation"""

        self.mapping: dict[str, Location] = {}

        with DATA_PATH.joinpath("07.txt").open(mode="r", encoding="utf-8") as file:
            for line in file:
                match: re.Match[str] | None = LINE_PATTERN.match(line.strip())

                if match is None:
                    raise ValueError(f"unparsed instruction: {line!r}")

                entry: Location = self.mapping.setdefault(
                    match["subject"],
                    {"coords": None, "offset": [], "between": []},
                )

                at: str | None = match["at"]
                offset: str | None = match["offset"]

                if at is not None:
                    x, y = at.split(",")
                    entry["coords"] = (int(x), int(y))
                elif offset is not None:
                    dx, dy = offset.split(",")
                    entry["offset"].append((match["source"], (int(dx), int(dy))))
                else:
                    entry["between"].append((match["left"], match["right"]))

    def part1(self) -> str:
        """part1"""

        coords: tuple[int, int] | None = self.locate(subject="SHOVEL")

        if coords is None:
            return "Failed to locate 'SHOVEL'"

        return f"{coords[0]},{coords[1]}"

    def part2(self) -> str:
        """part2"""

        variables: dict[str, tuple[z3.ArithRef, z3.ArithRef]] = {}

        def coordinates(name: str) -> tuple[z3.ArithRef, z3.ArithRef]:
            if name not in variables:
                variables[name] = (z3.Int(f"{name}_x"), z3.Int(f"{name}_y"))

            return variables[name]

        constraints: list[z3.BoolRef] = []

        for subject, entry in self.mapping.items():
            x, y = coordinates(subject)

            if entry["coords"] is not None:
                at_x, at_y = entry["coords"]
                constraints.append(conjunction(x == at_x, y == at_y))

            for source, (dx, dy) in entry["offset"]:
                source_x, source_y = coordinates(source)
                constraints.append(conjunction(x - source_x == dx, y - source_y == dy))

            for left, right in entry["between"]:
                left_x, left_y = coordinates(left)
                right_x, right_y = coordinates(right)
                constraints.append(
                    conjunction(2 * x == left_x + right_x, 2 * y == left_y + right_y)
                )

        solver = z3.Solver()
        solver.add(*constraints)

        if solver.check() == z3.sat:
            model: ModelRef = solver.model()
        else:
            # The sheet mixes several unrelated documents, so conflicting lines are likely.
            # Keep the largest consistent subset and read X from that model.
            optimizer = z3.Optimize()
            keep: list[BoolRef] = [
                z3.Bool(f"keep_{index}") for index in range(len(constraints))
            ]

            for tag, constraint in zip(keep, constraints, strict=True):
                optimizer.add(z3.Implies(tag, constraint))

            optimizer.maximize(z3.Sum([z3.If(tag, 1, 0) for tag in keep]))

            if optimizer.check() != z3.sat:
                return "Failed to find a consistent subset of constraints"

            model = optimizer.model()

        if "X" not in variables:
            return "Failed to locate 'X'"

        target_x, target_y = variables["X"]

        return f"{model.eval(target_x).as_long()},{model.eval(target_y).as_long()}"

    def locate(self, subject: str) -> tuple[int, int] | None:
        """Locate the coordinates of a given subject."""

        if self.mapping[subject]["coords"] is not None:
            return self.mapping[subject]["coords"]

        if self.mapping[subject]["offset"]:
            for offset_subject, offset in self.mapping[subject]["offset"]:
                offset_coords: tuple[int, int] | None = self.locate(
                    subject=offset_subject
                )

                if offset_coords:
                    return offset_coords[0] + offset[0], offset_coords[1] + offset[1]

        if self.mapping[subject]["between"]:
            for subject1, subject2 in self.mapping[subject]["between"]:
                subject1_coords: tuple[int, int] | None = self.locate(subject=subject1)
                subject2_coords: tuple[int, int] | None = self.locate(subject=subject2)

                if subject1_coords and subject2_coords:
                    return (subject1_coords[0] + subject2_coords[0]) // 2, (
                        subject1_coords[1] + subject2_coords[1]
                    ) // 2


def main() -> None:
    """main"""

    solution = Solution()

    print(f"Answer for part 1 is {solution.part1()}")
    print(f"Answer for part 2 is {solution.part2()}")


if __name__ == "__main__":
    main()
