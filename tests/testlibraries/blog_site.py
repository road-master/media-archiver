# SPDX-FileCopyrightText: Copyright (c) 2026 Master
# SPDX-License-Identifier: MIT
"""Minimum implementations of the extension points for blog sites."""

from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING
from typing import override

from mediaarchiver.config import SiteConfig
from mediaarchiver.htmlanalyzer.article_analyzer import DatetimeExtractor
from mediaarchiver.htmlanalyzer.article_page_url_analyzer import ArticlePageUrlAnalyzer
from mediaarchiver.models import Account
from mediaarchiver.models import AccountIterator
from mediaarchiver.sites import BlogHomeUrlBuilder
from mediaarchiver.sites import BlogSite
from mediaarchiver.sites import MonthlyArchiveHomePageUrlExtractor
from mediaarchiver.sites import MonthlyArchiveUrlAnalyzer
from mediaarchiver.sites import WebSiteContext

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from bs4 import BeautifulSoup
    from bs4 import Tag

    from mediaarchiver.article import Article


def extract_links(soup: BeautifulSoup, class_: str) -> list[str]:
    return [str(tag["href"]) for tag in soup.find_all("a", class_=class_)]


class AttributeDatetimeExtractor(DatetimeExtractor):
    @classmethod
    @override
    def execute(cls, soup: BeautifulSoup, tag_article_area: Tag) -> datetime:
        return datetime.fromisoformat(str(tag_article_area["data-created"]))


class IdHomeUrlBuilder(BlogHomeUrlBuilder[Account]):
    @classmethod
    def build_blog_home_url(cls, account: Account) -> str:
        return f"/{account.id}"


class YearLinkExtractor(MonthlyArchiveHomePageUrlExtractor[Account]):
    @override
    def execute(self, soup: BeautifulSoup, account: Account) -> list[str]:
        return extract_links(soup, "year")


class MonthLinkAnalyzer(MonthlyArchiveUrlAnalyzer):
    async def execute(self, soup: BeautifulSoup) -> list[str]:
        return extract_links(soup, "month")


class ArticleLinkAnalyzer(ArticlePageUrlAnalyzer[Account]):
    async def execute(self, soup: BeautifulSoup) -> list[str]:
        return extract_links(soup, "article")


class NamedAccountIterator(AccountIterator):
    """Iterates accounts whose ID and name are the same."""

    def __init__(self, names: list[str], directory_download: Path) -> None:
        super().__init__([], directory_download)
        self.names = names

    def __iter__(self) -> Iterator[Account]:
        for name in self.names:
            yield Account(self.directory_download, name, name)


@dataclass
class NamedAccountConfig(SiteConfig):
    names: list[str]

    def account_iterator(self, directory_download: Path) -> AccountIterator:
        return NamedAccountIterator(self.names, directory_download)


class ArticlesBlogSite(BlogSite[Account]):
    """Blog site which has articles by name of account, and fails for unknown accounts."""

    def __init__(self, names: list[str], articles: dict[str, list[Article]]) -> None:
        super().__init__(WebSiteContext(lambda: NamedAccountConfig(names), "https://example.com"))
        self.articles = articles

    def list_up_article(self, account: Account) -> list[Article]:
        return self.articles[account.name]
