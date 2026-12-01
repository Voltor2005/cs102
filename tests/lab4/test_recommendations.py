import tempfile
import unittest
from pathlib import Path

from src.lab4.recommendations import (
    HISTORIES_PATH,
    MOVIES_PATH,
    MovieRecommender,
    parse_history,
)


class MovieRecommenderTests(unittest.TestCase):
    def test_example_with_both_modes(self):
        recommender = MovieRecommender.from_files(MOVIES_PATH, HISTORIES_PATH)
        for weighted in (False, True):
            with self.subTest(weighted=weighted):
                self.assertEqual(recommender.recommend([2, 4], weighted=weighted), "Дюна")

    def test_half_matches_but_duplicates_do_not_increase_overlap(self):
        recommender = MovieRecommender(
            {5: "Подходит", 6: "Лишний"},
            [[1, 2, 5], [1, 1, 1, 6, 6]],
        )
        self.assertEqual(recommender.recommend([1, 2, 3, 4]), "Подходит")

    def test_odd_number_of_watched_movies_requires_rounding_up(self):
        recommender = MovieRecommender({4: "Подходит", 5: "Лишний"}, [[1, 2, 4], [3, 5, 5]])
        self.assertEqual(recommender.recommend([1, 2, 3]), "Подходит")

    def test_repeated_views_are_counted_and_watched_movies_are_excluded(self):
        recommender = MovieRecommender(
            {1: "Просмотрен", 2: "Три просмотра", 3: "Два просмотра"},
            [[1, 1, 1, 1, 2, 2, 3], [1, 2, 3]],
        )
        self.assertEqual(recommender.recommend([1, 1]), "Три просмотра")

    def test_weight_changes_the_winner(self):
        recommender = MovieRecommender(
            {5: "Частые просмотры", 6: "Больше общих"},
            [[1, 3, 5, 5, 5], [1, 2, 3, 4, 6, 6]],
        )
        self.assertEqual(recommender.recommend([1, 2, 3, 4]), "Частые просмотры")
        self.assertEqual(recommender.recommend([1, 2, 3, 4], weighted=True), "Больше общих")

    def test_no_recommendation_without_an_unwatched_candidate(self):
        recommender = MovieRecommender({1: "Просмотрен", 2: "Другой"}, [[1, 1, 9], [2]])
        for watched in ([], [1], [3]):
            with self.subTest(watched=watched):
                self.assertIsNone(recommender.recommend(watched))

    def test_loads_blank_lines_bom_and_title_with_comma(self):
        with tempfile.TemporaryDirectory() as directory:
            movies_path = Path(directory) / "movies.csv"
            histories_path = Path(directory) / "histories.csv"
            movies_path.write_text("1,Первый\n\n2,Название, с запятой\n", encoding="utf-8-sig")
            histories_path.write_text("\n1, 2\n\n", encoding="utf-8-sig")
            recommender = MovieRecommender.from_files(movies_path, histories_path)

        self.assertEqual(recommender.recommend(parse_history(" 1 ")), "Название, с запятой")
