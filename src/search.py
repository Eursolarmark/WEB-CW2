"""Search operations over the inverted index."""

from __future__ import annotations

from typing import Any

from .indexer import tokenise


class SearchEngine:
    """Query helper for a loaded inverted index."""

    def __init__(self, index: dict[str, Any]) -> None:
        self.index = index
        self.terms: dict[str, dict[str, dict[str, Any]]] = index.get("terms", {})
        self.documents: dict[str, dict[str, Any]] = index.get("documents", {})

    def postings_for(self, word: str) -> dict[str, dict[str, Any]]:
        """Return the inverted-index postings for a single word."""

        words = tokenise(word)
        if len(words) != 1:
            return {}
        return self.terms.get(words[0], {})

    def find(self, query: str) -> list[dict[str, Any]]:
        """Find pages containing every query term, ranked by frequency."""

        query_terms = tokenise(query)
        if not query_terms:
            return []

        postings = [self.terms.get(term, {}) for term in query_terms]
        if any(not posting for posting in postings):
            return []

        matching_urls = set(postings[0])
        for posting in postings[1:]:
            matching_urls.intersection_update(posting)

        results: list[dict[str, Any]] = []
        for url in matching_urls:
            frequencies = {
                term: self.terms[term][url]["frequency"]
                for term in query_terms
            }
            phrase_matches = self._count_phrase_matches(url, query_terms)
            score = sum(frequencies.values()) + (phrase_matches * len(query_terms))
            results.append(
                {
                    "url": url,
                    "title": self.documents.get(url, {}).get("title", url),
                    "score": score,
                    "frequencies": frequencies,
                    "phrase_matches": phrase_matches,
                }
            )

        return sorted(results, key=lambda result: (-result["score"], result["url"]))

    def _count_phrase_matches(self, url: str, query_terms: list[str]) -> int:
        if len(query_terms) < 2:
            return 0

        position_sets = [
            set(self.terms[term][url]["positions"])
            for term in query_terms
        ]
        matches = 0
        for start_position in position_sets[0]:
            if all(start_position + offset in positions for offset, positions in enumerate(position_sets[1:], 1)):
                matches += 1
        return matches
