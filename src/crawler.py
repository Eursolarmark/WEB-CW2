"""Website crawler for quotes.toscrape.com."""

from __future__ import annotations

import time
from collections import deque
from dataclasses import dataclass
from typing import Callable
from urllib.parse import urldefrag, urljoin, urlparse

import requests
from bs4 import BeautifulSoup


@dataclass(frozen=True)
class CrawledPage:
    """Text and metadata extracted from one crawled page."""

    url: str
    title: str
    text: str
    status_code: int


class WebCrawler:
    """Crawl pages from one website while respecting a politeness delay."""

    def __init__(
        self,
        base_url: str = "https://quotes.toscrape.com/",
        politeness_delay: float = 6.0,
        timeout: float = 10.0,
        crawl_quote_pages_only: bool = True,
        session: requests.Session | None = None,
        sleep_func: Callable[[float], None] = time.sleep,
    ) -> None:
        self.base_url = self._normalise_url(base_url)
        self.domain = urlparse(self.base_url).netloc
        self.politeness_delay = politeness_delay
        self.timeout = timeout
        self.crawl_quote_pages_only = crawl_quote_pages_only
        self.session = session or requests.Session()
        self.sleep_func = sleep_func
        self._request_count = 0

    def crawl(self, max_pages: int | None = None) -> dict[str, CrawledPage]:
        """Crawl reachable internal pages and return them by URL."""

        pages: dict[str, CrawledPage] = {}
        visited: set[str] = set()
        queue: deque[str] = deque([self.base_url])

        while queue:
            url = queue.popleft()
            if url in visited:
                continue
            if max_pages is not None and len(pages) >= max_pages:
                break

            visited.add(url)
            html, status_code = self._fetch(url)
            if html is None:
                continue

            page, links = self._parse_page(url, html, status_code)
            pages[url] = page

            for link in sorted(links):
                if link not in visited and link not in queue:
                    queue.append(link)

        return pages

    def _fetch(self, url: str) -> tuple[str | None, int]:
        if self._request_count > 0:
            self.sleep_func(self.politeness_delay)
        self._request_count += 1

        try:
            response = self.session.get(
                url,
                timeout=self.timeout,
                headers={"User-Agent": "XJCO3011-coursework-search-tool/1.0"},
            )
            response.raise_for_status()
        except requests.RequestException as exc:
            print(f"Warning: failed to fetch {url}: {exc}")
            return None, 0

        content_type = response.headers.get("Content-Type", "")
        if "text/html" not in content_type and content_type:
            return None, response.status_code
        return response.text, response.status_code

    def _parse_page(self, url: str, html: str, status_code: int) -> tuple[CrawledPage, set[str]]:
        soup = BeautifulSoup(html, "html.parser")

        for element in soup(["script", "style", "noscript"]):
            element.decompose()

        title = soup.title.get_text(" ", strip=True) if soup.title else url
        text = soup.get_text(" ", strip=True)
        links = {
            normalised
            for tag in soup.find_all("a", href=True)
            if (normalised := self._normalise_link(url, tag["href"])) is not None
        }

        return CrawledPage(url=url, title=title, text=text, status_code=status_code), links

    def _normalise_link(self, current_url: str, href: str) -> str | None:
        parsed_href = urlparse(href)
        if parsed_href.scheme and parsed_href.scheme not in {"http", "https"}:
            return None

        absolute = self._normalise_url(urljoin(current_url, href))
        parsed = urlparse(absolute)
        if parsed.netloc != self.domain:
            return None
        if self.crawl_quote_pages_only and parsed.path not in {"/"} and not parsed.path.startswith("/page/"):
            return None
        return absolute

    @staticmethod
    def _normalise_url(url: str) -> str:
        without_fragment, _fragment = urldefrag(url)
        parsed = urlparse(without_fragment)
        path = parsed.path or "/"
        if path == "/page/1/":
            path = "/"
        normalised = parsed._replace(path=path, fragment="")
        return normalised.geturl()
