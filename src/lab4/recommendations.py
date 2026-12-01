import argparse
from collections import Counter
from collections.abc import Iterable
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent
MOVIES_PATH = DATA_DIR / "movies.csv"
HISTORIES_PATH = DATA_DIR / "histories.csv"


def parse_history(line: str) -> list[int]:
    return [int(movie_id) for movie_id in line.split(",")] if line.strip() else []


class MovieRecommender:
    def __init__(
        self, movies: dict[int, str], histories: Iterable[Iterable[int]]
    ) -> None:
        self._movies = movies.copy()
        self._histories = [Counter(history) for history in histories]

    @classmethod
    def from_files(cls, movies_path: Path, histories_path: Path) -> "MovieRecommender":
        movies = {}
        with movies_path.open(encoding="utf-8-sig") as file:
            for line in file:
                if line.strip():
                    movie_id, title = line.strip().split(",", maxsplit=1)
                    movies[int(movie_id)] = title.strip()

        with histories_path.open(encoding="utf-8-sig") as file:
            return cls(movies, (parse_history(line) for line in file if line.strip()))

    def recommend(self, watched: Iterable[int], *, weighted: bool = False) -> str | None:
        watched_ids = set(watched)
        if not watched_ids:
            return None

        scores: Counter[int] = Counter()
        for history in self._histories:
            common_count = len(watched_ids.intersection(history))
            if common_count * 2 < len(watched_ids):
                continue

            # The denominator is the same for every history, so it cannot change the ranking.
            weight = common_count if weighted else 1
            for movie_id, views in history.items():
                if movie_id not in watched_ids and movie_id in self._movies:
                    scores[movie_id] += views * weight

        if not scores:
            return None
        movie_id, _ = scores.most_common(1)[0]
        return self._movies[movie_id]


def main() -> None:
    parser = argparse.ArgumentParser(description="Рекомендации фильмов")
    parser.add_argument("--weighted", action="store_true", help="учитывать сходство историй")
    args = parser.parse_args()

    recommender = MovieRecommender.from_files(MOVIES_PATH, HISTORIES_PATH)
    try:
        watched = parse_history(input())
    except EOFError:
        watched = []
    except ValueError:
        parser.error("Введите числовые идентификаторы фильмов через запятую.")
    recommendation = recommender.recommend(watched, weighted=args.weighted)
    print(recommendation if recommendation is not None else "Нет рекомендаций")


if __name__ == "__main__":
    main()
