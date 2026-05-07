from src.crawler import CrawledPage
from src.indexer import build_index, load_index, save_index, tokenise


def test_tokenise_is_case_insensitive_and_ignores_punctuation():
    assert tokenise("Good, good FRIENDS!") == ["good", "good", "friends"]


def test_build_index_stores_frequency_and_positions():
    pages = {
        "https://example.test/": CrawledPage(
            url="https://example.test/",
            title="Example",
            text="Good friends are good.",
            status_code=200,
        )
    }

    index = build_index(pages)

    assert index["terms"]["good"]["https://example.test/"]["frequency"] == 2
    assert index["terms"]["good"]["https://example.test/"]["positions"] == [0, 3]
    assert index["documents"]["https://example.test/"]["word_count"] == 4


def test_save_and_load_index_round_trip():
    index = {
        "metadata": {"document_count": 0, "term_count": 0},
        "documents": {},
        "terms": {},
    }
    path = "data/test_index_round_trip.json"

    try:
        save_index(index, path)

        assert load_index(path) == index
    finally:
        from pathlib import Path

        Path(path).unlink(missing_ok=True)
