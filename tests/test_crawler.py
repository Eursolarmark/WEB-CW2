from src.crawler import WebCrawler


class FakeResponse:
    def __init__(self, text, status_code=200):
        self.text = text
        self.status_code = status_code
        self.headers = {"Content-Type": "text/html"}

    def raise_for_status(self):
        return None


class FakeSession:
    def __init__(self):
        self.urls = []
        self.pages = {
            "https://quotes.toscrape.com/": """
                <html><head><title>Home</title></head>
                <body><a href="/page/2/">Next</a><a href="https://external.test/">External</a>
                <a href="/author/Albert-Einstein">Author</a>
                <p>Good friends</p></body></html>
            """,
            "https://quotes.toscrape.com/page/2/": """
                <html><head><title>Second</title></head>
                <body><p>Another quote</p></body></html>
            """,
        }

    def get(self, url, timeout, headers):
        self.urls.append(url)
        return FakeResponse(self.pages[url])


def test_crawler_follows_internal_links_and_extracts_text():
    session = FakeSession()
    sleeps = []
    crawler = WebCrawler(
        session=session,
        politeness_delay=6,
        sleep_func=sleeps.append,
    )

    pages = crawler.crawl()

    assert set(pages) == {
        "https://quotes.toscrape.com/",
        "https://quotes.toscrape.com/page/2/",
    }
    assert pages["https://quotes.toscrape.com/"].title == "Home"
    assert "Good friends" in pages["https://quotes.toscrape.com/"].text
    assert sleeps == [6]


def test_page_one_is_normalised_to_home_page():
    assert WebCrawler._normalise_url("https://quotes.toscrape.com/page/1/") == "https://quotes.toscrape.com/"
