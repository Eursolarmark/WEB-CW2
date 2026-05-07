from src.search import SearchEngine


def make_engine():
    return SearchEngine(
        {
            "metadata": {"document_count": 2, "term_count": 3},
            "documents": {
                "https://example.test/a": {"title": "A"},
                "https://example.test/b": {"title": "B"},
            },
            "terms": {
                "good": {
                    "https://example.test/a": {"frequency": 2, "positions": [0, 4]},
                    "https://example.test/b": {"frequency": 1, "positions": [0]},
                },
                "friends": {
                    "https://example.test/a": {"frequency": 1, "positions": [1]},
                },
                "hope": {
                    "https://example.test/b": {"frequency": 1, "positions": [1]},
                },
            },
        }
    )


def test_postings_for_is_case_insensitive():
    postings = make_engine().postings_for("GOOD")

    assert set(postings) == {"https://example.test/a", "https://example.test/b"}


def test_find_requires_all_terms_and_ranks_results():
    results = make_engine().find("good friends")

    assert [result["url"] for result in results] == ["https://example.test/a"]
    assert results[0]["phrase_matches"] == 1


def test_find_returns_empty_list_for_missing_or_empty_queries():
    engine = make_engine()

    assert engine.find("missing") == []
    assert engine.find("   ") == []
