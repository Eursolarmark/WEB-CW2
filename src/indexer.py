"""Inverted index creation and persistence."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from .crawler import CrawledPage

TOKEN_RE = re.compile(r"[a-z0-9]+(?:'[a-z0-9]+)?", re.IGNORECASE)


def tokenise(text: str) -> list[str]:
    """Split text into lower-case searchable words."""

    return [match.group(0).lower() for match in TOKEN_RE.finditer(text)]


def build_index(pages: Mapping[str, CrawledPage]) -> dict[str, Any]:
    """Build a JSON-serialisable inverted index from crawled pages."""

    terms: dict[str, dict[str, dict[str, Any]]] = {}
    documents: dict[str, dict[str, Any]] = {}

    for url, page in pages.items():
        words = tokenise(page.text)
        documents[url] = {
            "title": page.title,
            "word_count": len(words),
            "status_code": page.status_code,
        }

        for position, word in enumerate(words):
            posting = terms.setdefault(word, {}).setdefault(
                url,
                {"frequency": 0, "positions": []},
            )
            posting["frequency"] += 1
            posting["positions"].append(position)

    return {
        "metadata": {
            "created_at": datetime.now(timezone.utc).isoformat(),
            "document_count": len(documents),
            "term_count": len(terms),
        },
        "documents": documents,
        "terms": terms,
    }


def save_index(index: Mapping[str, Any], path: str | Path) -> None:
    """Save the inverted index as readable JSON."""

    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(index, indent=2, sort_keys=True), encoding="utf-8")


def load_index(path: str | Path) -> dict[str, Any]:
    """Load an index previously produced by save_index."""

    source = Path(path)
    if not source.exists():
        raise FileNotFoundError(f"Index file not found: {source}")
    return json.loads(source.read_text(encoding="utf-8"))
