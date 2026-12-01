import unittest

from src.lab4.age_groups import AgeGroups, Respondent


class AgeGroupsTests(unittest.TestCase):
    def test_boundary_ages_belong_to_the_group_ending_at_that_age(self):
        groups = AgeGroups([18, 25])
        for age in (0, 18, 19, 25, 26, 123):
            groups.add(Respondent(f"Участник {age}", age))

        self.assertEqual(
            list(groups.lines()),
            [
                "26+: Участник 123 (123), Участник 26 (26)",
                "19-25: Участник 25 (25), Участник 19 (19)",
                "0-18: Участник 18 (18), Участник 0 (0)",
            ],
        )

    def test_sorts_equal_ages_by_name_and_omits_empty_groups(self):
        groups = AgeGroups([18, 25, 35, 45, 60, 80, 100])
        for line in (
            "Иванов Варлам Якунович,88",
            "Егоров Алан Петрович,7",
            "Кошельков Захар Брониславович,105",
            "Дьячков Нисон Иринеевич,88",
            "Соколов Андрей Сергеевич,15",
        ):
            groups.add(Respondent.from_line(line))

        self.assertEqual(
            list(groups.lines()),
            [
                "101+: Кошельков Захар Брониславович (105)",
                "81-100: Дьячков Нисон Иринеевич (88), Иванов Варлам Якунович (88)",
                "0-18: Соколов Андрей Сергеевич (15), Егоров Алан Петрович (7)",
            ],
        )

    def test_empty_input_produces_no_lines(self):
        self.assertEqual(list(AgeGroups([18, 25]).lines()), [])

    def test_rejects_unsorted_or_duplicate_bounds(self):
        for bounds in ([25, 18], [18, 18], [-1, 18]):
            with self.subTest(bounds=bounds):
                with self.assertRaises(ValueError):
                    AgeGroups(bounds)
