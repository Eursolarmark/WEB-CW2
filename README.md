# XJCO3011 Coursework 2: Search Engine Tool

This project is a Python command-line search tool for `https://quotes.toscrape.com/`.
It crawls the website, builds an inverted index, saves/loads the index from disk,
and lets users search for pages containing one or more query terms.

## Requirements

- Python 3.10 or newer
- `requests`
- `beautifulsoup4`
- `pytest`

Install dependencies:

```bash
pip install -r requirements.txt
```

## Project Structure

```text
src/
  crawler.py   # Fetches and parses quote-list pages, with a 6 second politeness delay
  indexer.py   # Tokenises text, builds the inverted index, saves/loads JSON
  search.py    # Implements word lookup and multi-word search
  main.py      # Command-line shell
tests/
  test_crawler.py
  test_indexer.py
  test_search.py
data/
  index.json   # Created by the build command
```

## Usage

Start the interactive shell:

```bash
python -m src.main
```

Inside the shell, use the required commands:

```text
> build
> load
> print nonsense
> find indifference
> find good friends
```

You can also run one command directly:

```bash
python -m src.main build
python -m src.main load
python -m src.main print nonsense
python -m src.main find good friends
```

The assessed `build` command uses a 6 second politeness delay between requests.
For local testing only, you can reduce the delay:

```bash
python -m src.main --politeness-delay 0 --max-pages 3 build
```

By default the crawler follows the quote listing pages: the home page and
paginated `/page/n/` pages. This focuses the index on the quote collection and
keeps the assessed 6 second politeness delay practical. To follow every internal
link, including author and tag pages, use:

```bash
python -m src.main --crawl-all-internal build
```

## Inverted Index Design

The index is stored as JSON in `data/index.json`.
It contains:

- `metadata`: creation time, number of documents, and number of terms
- `documents`: page title, word count, and HTTP status code for each URL
- `terms`: each word maps to the pages where it appears

Each posting stores:

- `frequency`: how many times the word appears on that page
- `positions`: zero-based word positions in the page text

Search is case-insensitive. Multi-word `find` queries return pages that contain
all query terms, ranked by a simple score based on term frequency and exact
phrase matches.

## Testing

Run the test suite:

```bash
pytest
```

The tests cover:

- crawler link filtering and text extraction
- tokenisation, case-insensitivity, frequency, and positions
- saving/loading the index file
- single-word and multi-word search edge cases

## GenAI Declaration

Generative AI was used as a development assistant for planning the project
structure, implementing draft code, and suggesting tests/documentation. The code
was reviewed, adjusted, and tested locally. In the video demonstration, discuss
specific examples of where AI helped, what needed checking, and how debugging the
suggestions affected your learning.
