import argparse
import sys
from bisect import bisect_left
from collections.abc import Iterable, Iterator
from dataclasses import dataclass


@dataclass(frozen=True)
class Respondent:
    full_name: str
    age: int

    def __post_init__(self) -> None:
        if self.age < 0:
            raise ValueError("Возраст должен быть неотрицательным.")

    @classmethod
    def from_line(cls, line: str) -> "Respondent":
        full_name, age = line.rsplit(",", maxsplit=1)
        return cls(full_name.strip(), int(age))


class AgeGroups:
    def __init__(self, upper_bounds: Iterable[int]) -> None:
        self._upper_bounds = tuple(upper_bounds)
        if any(bound < 0 for bound in self._upper_bounds) or any(
            left >= right
            for left, right in zip(self._upper_bounds, self._upper_bounds[1:])
        ):
            raise ValueError("Границы групп должны быть неотрицательными и возрастать.")

        self._groups: list[list[Respondent]] = [[] for _ in range(len(self._upper_bounds) + 1)]

    def add(self, respondent: Respondent) -> None:
        index = bisect_left(self._upper_bounds, respondent.age)
        self._groups[index].append(respondent)

    def lines(self) -> Iterator[str]:
        for index in reversed(range(len(self._groups))):
            respondents = self._groups[index]
            if not respondents:
                continue

            lower = self._upper_bounds[index - 1] + 1 if index > 0 else 0
            if index < len(self._upper_bounds):
                label = f"{lower}-{self._upper_bounds[index]}"
            else:
                label = f"{lower}+"

            ordered = sorted(respondents, key=lambda person: (-person.age, person.full_name))
            people = ", ".join(f"{person.full_name} ({person.age})" for person in ordered)
            yield f"{label}: {people}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Разбивка респондентов по возрасту")
    parser.add_argument("boundaries", type=int, nargs="+", help="верхние границы групп")
    args = parser.parse_args()

    try:
        groups = AgeGroups(args.boundaries)
        for raw_line in sys.stdin:
            line = raw_line.strip()
            if line == "END":
                break
            if line:
                groups.add(Respondent.from_line(line))
    except ValueError as error:
        parser.error(str(error))

    for line in groups.lines():
        print(line)


if __name__ == "__main__":
    main()
