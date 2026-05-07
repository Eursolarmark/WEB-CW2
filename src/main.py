"""Command-line interface for the coursework search tool."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable

from .crawler import WebCrawler
from .indexer import build_index, load_index, save_index
from .search import SearchEngine

DEFAULT_INDEX_PATH = Path("data/index.json")


class SearchShell:
    """Small command shell supporting build, load, print and find."""

    def __init__(
        self,
        index_path: Path = DEFAULT_INDEX_PATH,
        base_url: str = "https://quotes.toscrape.com/",
        politeness_delay: float = 6.0,
        max_pages: int | None = None,
        crawl_quote_pages_only: bool = True,
    ) -> None:
        self.index_path = index_path
        self.base_url = base_url
        self.politeness_delay = politeness_delay
        self.max_pages = max_pages
        self.crawl_quote_pages_only = crawl_quote_pages_only
        self.index: dict | None = None
        self.engine: SearchEngine | None = None

    def execute(self, line: str) -> bool:
        """Execute one shell command. Return False when the shell should exit."""

        parts = line.strip().split()
        if not parts:
            print("Please enter a command. Try: build, load, print <word>, find <terms>, help, exit")
            return True

        command, args = parts[0].lower(), parts[1:]
        if command in {"exit", "quit"}:
            return False
        if command == "help":
            self.print_help()
        elif command == "build":
            self.build()
        elif command == "load":
            self.load()
        elif command == "print":
            self.print_word(args)
        elif command == "find":
            self.find(args)
        else:
            print(f"Unknown command: {command}. Try 'help'.")
        return True

    def build(self) -> None:
        crawler = WebCrawler(
            self.base_url,
            politeness_delay=self.politeness_delay,
            crawl_quote_pages_only=self.crawl_quote_pages_only,
        )
        print(f"Crawling {self.base_url} with {self.politeness_delay:g}s politeness delay...")
        pages = crawler.crawl(max_pages=self.max_pages)
        self.index = build_index(pages)
        save_index(self.index, self.index_path)
        self.engine = SearchEngine(self.index)
        metadata = self.index["metadata"]
        print(
            f"Built index: {metadata['document_count']} pages, "
            f"{metadata['term_count']} terms. Saved to {self.index_path}"
        )

    def load(self) -> None:
        try:
            self.index = load_index(self.index_path)
        except FileNotFoundError as exc:
            print(exc)
            return
        self.engine = SearchEngine(self.index)
        metadata = self.index.get("metadata", {})
        print(
            f"Loaded index: {metadata.get('document_count', 0)} pages, "
            f"{metadata.get('term_count', 0)} terms."
        )

    def print_word(self, args: list[str]) -> None:
        if not self._ensure_engine():
            return
        if len(args) != 1:
            print("Usage: print <word>")
            return

        assert self.engine is not None
        postings = self.engine.postings_for(args[0])
        if not postings:
            print(f"No index entries for '{args[0]}'.")
            return

        print(f"Inverted index for '{args[0].lower()}':")
        for url, stats in sorted(postings.items()):
            positions = ", ".join(str(position) for position in stats["positions"][:12])
            suffix = "..." if len(stats["positions"]) > 12 else ""
            print(f"- {url}")
            print(f"  frequency={stats['frequency']} positions=[{positions}{suffix}]")

    def find(self, args: list[str]) -> None:
        if not self._ensure_engine():
            return
        if not args:
            print("Usage: find <word or words>")
            return

        assert self.engine is not None
        query = " ".join(args)
        results = self.engine.find(query)
        if not results:
            print(f"No pages found for '{query}'.")
            return

        print(f"Found {len(results)} page(s) for '{query}':")
        for result in results:
            print(f"- {result['url']} (score={result['score']}, title={result['title']})")

    def _ensure_engine(self) -> bool:
        if self.engine is None:
            if self.index_path.exists():
                self.load()
            else:
                print("No index loaded. Run 'build' or 'load' first.")
                return False
        return True

    @staticmethod
    def print_help() -> None:
        print("Commands:")
        print("  build              Crawl the website, build the index, and save it")
        print("  load               Load the saved index from disk")
        print("  print <word>       Print the inverted index entry for one word")
        print("  find <terms>       Find pages containing all query terms")
        print("  exit               Leave the shell")


def run_interactive(shell: SearchShell) -> None:
    print("Search engine shell. Type 'help' for commands.")
    while True:
        try:
            if not shell.execute(input("> ")):
                break
        except KeyboardInterrupt:
            print("\nUse 'exit' to quit.")
        except EOFError:
            break


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Coursework search engine tool")
    parser.add_argument("--index", default=str(DEFAULT_INDEX_PATH), help="Path to the saved index file")
    parser.add_argument("--base-url", default="https://quotes.toscrape.com/", help="Website to crawl")
    parser.add_argument(
        "--politeness-delay",
        type=float,
        default=6.0,
        help="Seconds to wait between requests. Keep the default for assessed crawling.",
    )
    parser.add_argument("--max-pages", type=int, default=None, help="Optional page limit for testing")
    parser.add_argument(
        "--crawl-all-internal",
        action="store_true",
        help="Follow all internal links. This is much slower with the 6 second delay.",
    )
    parser.add_argument("command", nargs="*", help="Optional one-shot command, e.g. find good friends")
    return parser.parse_args(argv)


def main(argv: Iterable[str] | None = None) -> None:
    args = parse_args(argv)
    shell = SearchShell(
        index_path=Path(args.index),
        base_url=args.base_url,
        politeness_delay=args.politeness_delay,
        max_pages=args.max_pages,
        crawl_quote_pages_only=not args.crawl_all_internal,
    )
    if args.command:
        shell.execute(" ".join(args.command))
    else:
        run_interactive(shell)


if __name__ == "__main__":
    main()
