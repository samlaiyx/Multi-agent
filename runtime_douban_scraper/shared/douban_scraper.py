from __future__ import annotations

"""Scrape the first 100 entries from Douban Top 250 into a UTF-8 JSON file."""

from dataclasses import asdict, dataclass
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import time
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


@dataclass
class Movie:
    """Movie data extracted from a Douban Top 250 list page."""

    rank: int
    title: str
    title_en: str
    rating: float
    rating_count: int
    year: int
    director: str
    actors: list[str]
    genres: list[str]
    quote: str
    url: str


class DoubanMovieParser(HTMLParser):
    """Parse Douban Top 250 HTML and build movie objects from list items."""

    def __init__(self) -> None:
        super().__init__()
        self.movies: list[Movie] = []
        self.errors: list[str] = []
        self._current: dict[str, Any] | None = None
        self._item_depth = 0
        self._capture: str | None = None
        self._in_info = False
        self._info_seen = False
        self._in_quote = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {key: value or "" for key, value in attrs}
        classes = set(attr_map.get("class", "").split())
        if tag == "div" and "item" in classes and self._item_depth == 0:
            self._current = {"titles": [], "other": [], "info": [], "quote": "", "url": "", "rank": "", "rating": "", "rating_count": ""}
            self._item_depth = 1
            self._capture = None
            self._in_info = False
            self._info_seen = False
            return
        if self._item_depth == 0 or self._current is None:
            return
        if tag == "div":
            self._item_depth += 1
        href = attr_map.get("href", "")
        if tag == "a" and href.startswith("https://movie.douban.com/subject/") and not self._current["url"]:
            self._current["url"] = href
        if tag == "em" and not self._current["rank"]:
            self._capture = "rank"
        elif tag == "span" and "title" in classes:
            self._capture = "title"
        elif tag == "span" and "other" in classes:
            self._capture = "other"
        elif tag == "span" and "rating_num" in classes:
            self._capture = "rating"
        elif tag == "span" and "inq" in classes:
            self._capture = "quote"
        elif tag == "p" and not self._info_seen:
            self._in_info = True
            self._info_seen = True
        elif tag == "p" and "quote" in classes:
            self._in_quote = True
        elif tag == "br" and self._in_info:
            self._current["info"].append("\n")

    def handle_endtag(self, tag: str) -> None:
        if self._item_depth == 0 or self._current is None:
            return
        if tag in {"em", "span"}:
            self._capture = None
        elif tag == "p":
            self._in_info = False
            self._in_quote = False
        elif tag == "div":
            self._item_depth -= 1
            if self._item_depth == 0:
                self._finish_item()

    def handle_data(self, data: str) -> None:
        if self._item_depth == 0 or self._current is None:
            return
        if self._capture == "rank":
            self._current["rank"] += data
        elif self._capture == "title":
            self._current["titles"].append(data)
        elif self._capture == "other":
            self._current["other"].append(data)
        elif self._capture == "rating":
            self._current["rating"] += data
        elif self._capture == "quote":
            self._current["quote"] += data
        elif self._in_info:
            self._current["info"].append(data)
        elif self._in_quote:
            self._current["quote"] += data
        elif "\u4eba\u8bc4\u4ef7" in data:
            self._current["rating_count"] += data

    def _finish_item(self) -> None:
        try:
            movie = self._build_movie(self._current or {})
            if movie.title:
                self.movies.append(movie)
        except Exception as exc:
            self.errors.append(f"parse item failed: {exc}")
        finally:
            self._current = None
            self._capture = None
            self._in_info = False
            self._info_seen = False
            self._in_quote = False

    def _build_movie(self, data: dict[str, Any]) -> Movie:
        titles = [self._clean_text(text) for text in data.get("titles", []) if self._clean_text(text)]
        aliases = [self._clean_text(part) for part in "/".join(data.get("other", [])).split("/") if self._clean_text(part)]
        info_lines = [self._clean_text(line) for line in "".join(data.get("info", [])).splitlines() if self._clean_text(line)]
        credits = info_lines[0] if info_lines else ""
        meta = info_lines[1] if len(info_lines) > 1 else ""
        director, actors = self._parse_credits(credits)
        year, genres = self._parse_meta(meta)
        return Movie(
            rank=self._parse_int(data.get("rank", "")),
            title=titles[0] if titles else "",
            title_en=self._pick_english_title(titles[1:] + aliases),
            rating=self._parse_float(data.get("rating", "")),
            rating_count=self._parse_int(data.get("rating_count", "")),
            year=year,
            director=director,
            actors=actors,
            genres=genres,
            quote=self._clean_text(data.get("quote", "")),
            url=self._clean_text(data.get("url", "")),
        )

    @staticmethod
    def _clean_text(text: str) -> str:
        return re.sub(r"\s+", " ", text.replace("\xa0", " ")).strip(" /")

    @classmethod
    def _parse_int(cls, text: str) -> int:
        match = re.search(r"\d+", cls._clean_text(text))
        return int(match.group()) if match else 0

    @classmethod
    def _parse_float(cls, text: str) -> float:
        match = re.search(r"\d+(?:\.\d+)?", cls._clean_text(text))
        return float(match.group()) if match else 0.0

    @classmethod
    def _pick_english_title(cls, candidates: list[str]) -> str:
        for item in candidates:
            if re.search(r"[A-Za-z]", item):
                return cls._clean_text(item)
        return ""

    @classmethod
    def _parse_credits(cls, text: str) -> tuple[str, list[str]]:
        clean = cls._clean_text(text)
        director = clean
        actors: list[str] = []
        director_key = "\u5bfc\u6f14:"
        actors_key = "\u4e3b\u6f14:"
        if director_key in clean:
            director = clean.split(director_key, 1)[1]
        if actors_key in director:
            director, actor_text = director.split(actors_key, 1)
            actors = [cls._clean_text(part) for part in actor_text.split("/") if cls._clean_text(part)]
        return cls._clean_text(director), actors

    @classmethod
    def _parse_meta(cls, text: str) -> tuple[int, list[str]]:
        parts = [cls._clean_text(part) for part in text.split("/") if cls._clean_text(part)]
        year = cls._parse_int(parts[0]) if parts else 0
        genres = parts[-1].split() if len(parts) >= 3 else []
        return year, genres


class DoubanScraper:
    """Fetch Douban Top 250 pages, parse movie data, and write a JSON export."""

    base_url = "https://movie.douban.com/top250?start={start}"
    output_path = Path(__file__).with_name("douban_top100.json")

    def __init__(self, limit: int = 100, page_size: int = 25, timeout: float = 15.0) -> None:
        self.limit = limit
        self.page_size = page_size
        self.timeout = timeout
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/123.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        }

    def fetch_page(self, start: int) -> str:
        """Fetch a single Top 250 page and return decoded HTML text."""
        request = Request(self.base_url.format(start=start), headers=self.headers)
        try:
            with urlopen(request, timeout=self.timeout) as response:
                charset = response.headers.get_content_charset() or "utf-8"
                return response.read().decode(charset, errors="ignore")
        except HTTPError as exc:
            print(f"HTTP error {exc.code} for start={start}: {exc.reason}", file=sys.stderr)
        except URLError as exc:
            print(f"URL error for start={start}: {exc.reason}", file=sys.stderr)
        except Exception as exc:
            print(f"Unexpected fetch error for start={start}: {exc}", file=sys.stderr)
        return ""

    def parse_movies(self, html: str) -> list[Movie]:
        """Parse a page of HTML into movie objects."""
        if not html:
            return []
        parser = DoubanMovieParser()
        try:
            parser.feed(html)
            parser.close()
        except Exception as exc:
            print(f"Parser error: {exc}", file=sys.stderr)
        for error in parser.errors:
            print(error, file=sys.stderr)
        return parser.movies

    def scrape(self) -> dict[str, Any]:
        """Scrape four pages and build the final JSON payload."""
        movies: list[Movie] = []
        total_pages = self.limit // self.page_size
        for page_index in range(total_pages):
            start = page_index * self.page_size
            page_movies = self.parse_movies(self.fetch_page(start))
            if not page_movies:
                print(f"No movie data parsed for start={start}", file=sys.stderr)
            movies.extend(page_movies)
            if page_index < total_pages - 1:
                time.sleep(2.0 + page_index * 0.2)
        movies = movies[: self.limit]
        return {
            "metadata": {
                "scraped_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "source": "https://movie.douban.com/top250",
                "total": len(movies),
            },
            "movies": [asdict(movie) for movie in movies],
        }

    def write_json(self, payload: dict[str, Any], output_path: Path | None = None) -> Path:
        """Write JSON payload as UTF-8 and return the written path."""
        target = output_path or self.output_path
        target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return target


def main() -> int:
    """Run the scraper, write JSON output, and return a process exit code."""
    scraper = DoubanScraper()
    payload = scraper.scrape()
    output = scraper.write_json(payload)
    print(f"Wrote {payload['metadata']['total']} movies to {output}")
    return 0 if payload["movies"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
