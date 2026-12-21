# SPDX-FileCopyrightText: Copyright (c) 2019 Master
# SPDX-License-Identifier: MIT
"""This module implements archiving steps for media files at some of web site."""

from __future__ import annotations

import copy
from abc import ABC
from abc import abstractmethod
from dataclasses import dataclass
from enum import Enum
from http import HTTPStatus
from logging import getLogger
from typing import TYPE_CHECKING
from urllib.error import HTTPError

from bs4 import BeautifulSoup
from parallelhtmlscraper.html_analyzer import HtmlAnalyzer

from mediaarchiver import CONFIG
from mediaarchiver.article import Article
from mediaarchiver.htmlanalyzer.article_analyzer import ArticleAnalyzer
from mediaarchiver.http_opener import create_http_opener
from mediaarchiver.models import Account
from mediaarchiver.parallel_html_scraper_wrapper import ParallelHtmlScraperWrapper
from mediaarchiver.post_processor import DuplicateRemover
from mediaarchiver.post_processor import Flattener

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Iterable

    from mediaarchiver.config import SiteConfig
    from mediaarchiver.htmlanalyzer.article_analyzer import ClueArticle
    from mediaarchiver.htmlanalyzer.article_page_url_analyzer import ArticlePageUrlAnalyzer


class MonthlyArchiveUrlAnalyzer(HtmlAnalyzer[list[str]]):
    async def execute(self, soup: BeautifulSoup) -> list[str]:
        raise NotImplementedError


class BlogHomeUrlBuilder[AccountT: Account]:
    @classmethod
    def build_blog_home_url(cls, account: AccountT) -> str:
        raise NotImplementedError


class ArticlePageUrlListUpTask[AccountT: Account]:
    def execute(self, account: AccountT, soup_diary_home_page: BeautifulSoup) -> list[str]:
        raise NotImplementedError


@dataclass
class WebSiteContext:
    config: Callable[[], SiteConfig]
    base_url: str
    limit: int = 5


@dataclass
class NonTimeLineBlogSiteContext[AccountT: Account]:
    web_site_context: WebSiteContext
    clue_article: ClueArticle
    blog_home_url_builder: BlogHomeUrlBuilder[AccountT]
    article_page_url_list_up_task: Callable[[], ArticlePageUrlListUpTask[AccountT]]


class NonTimeLineBlogSiteArticlePageUrlListUpTask[AccountT: Account](ArticlePageUrlListUpTask[AccountT]):
    """Lists up URLs of article pages via monthly archive pages."""

    def __init__(
        self,
        web_site_context: WebSiteContext,
        monthly_archive_home_page_url_extractor: MonthlyArchiveHomePageUrlExtractor[AccountT],
        monthly_archive_page_url_list_up_task: AbstractMonthlyArchivePageUrlListUpTask,
        article_page_analyzer: type[ArticlePageUrlAnalyzer[AccountT]],
    ) -> None:
        self.web_site_context = web_site_context
        self.monthly_archive_home_page_url_extractor = monthly_archive_home_page_url_extractor
        self.monthly_archive_page_url_list_up_task = monthly_archive_page_url_list_up_task
        self.article_page_analyzer = article_page_analyzer
        self.logger = getLogger(__name__)

    def execute(self, account: AccountT, soup_diary_home_page: BeautifulSoup) -> list[str]:
        """List up URLs of article pages without duplication."""
        self.logger.info("start extract_url_monthly_archive_home_page")
        list_url_monthly_archive_home_page = self.monthly_archive_home_page_url_extractor.execute(
            soup_diary_home_page,
            account,
        )
        self.logger.info("finish extract_url_monthly_archive_home_page")
        self.logger.debug(list_url_monthly_archive_home_page)
        self.logger.info("start MONTHLY_ARCHIVE_PAGE_URL_LIST_UP_TASK")
        list_url_monthly_archive_page = self.monthly_archive_page_url_list_up_task.execute(
            list_url_monthly_archive_home_page,
        )
        self.logger.info("finish MONTHLY_ARCHIVE_PAGE_URL_LIST_UP_TASK")
        self.logger.debug(list_url_monthly_archive_page)
        self.logger.info("start list_up_url_article_page_by_monthly_archive_page")
        list_url_article = ParallelHtmlScraperWrapper.execute(
            self.web_site_context.base_url,
            list_url_monthly_archive_page,
            self.article_page_analyzer(account),
            limit=self.web_site_context.limit,
            post_processor=DuplicateRemover[str](),
        )
        self.logger.info("finish list_up_url_article_page_by_monthly_archive_page")
        return list_url_article


class BlogSite[AccountT: Account](ABC):
    """This class implements archiving steps for media files at some of web site."""

    def __init__(self, web_site_context: WebSiteContext) -> None:
        self.web_site_context = web_site_context

    @abstractmethod
    def list_up_article(self, account: AccountT) -> list[Article]:
        raise NotImplementedError


class NonTimeLineBlogSite[AccountT: Account](BlogSite[AccountT]):
    """Blog site which has article pages listed up from its archive."""

    def __init__(self, non_time_line_blog_site_context: NonTimeLineBlogSiteContext[AccountT]) -> None:
        super().__init__(non_time_line_blog_site_context.web_site_context)
        self.non_time_line_blog_site_context = non_time_line_blog_site_context
        self.logger = getLogger(__name__)

    def list_up_article(self, account: AccountT) -> list[Article]:
        """List up all articles of the account."""
        self.logger.info("start request_diary_home_page")
        soup_diary_home_page = self.__request_diary_home_page(account)
        self.logger.info("finish request_diary_home_page")
        self.logger.info("start list_up_url_article_page")
        list_url_article_page = self.non_time_line_blog_site_context.article_page_url_list_up_task().execute(
            account,
            soup_diary_home_page,
        )
        self.logger.info("finish list_up_url_article_page")
        self.logger.debug(list_url_article_page)
        self.logger.info("start analyze_article")
        list_article = ParallelHtmlScraperWrapper.execute(
            self.web_site_context.base_url,
            list_url_article_page,
            ArticleAnalyzer(self.non_time_line_blog_site_context.clue_article),
            limit=self.web_site_context.limit,
            post_processor=Flattener[Article](),
        )
        self.logger.info("finish analyze_article")
        return list_article

    def __request_diary_home_page(self, account: AccountT) -> BeautifulSoup:
        diary_home_url = (
            f"{self.web_site_context.base_url}"
            f"{self.non_time_line_blog_site_context.blog_home_url_builder.build_blog_home_url(account)}"
        )
        self.logger.info("request = %s", diary_home_url)
        try:
            return BeautifulSoup(create_http_opener().open(diary_home_url), "html.parser")
        except HTTPError as error:
            if error.code == HTTPStatus.NOT_FOUND:
                message = (
                    f"Account may be removed. account.name = {account.name}, account.id = {account.id}. {error.msg}"
                )
                raise HTTPError(error.url, error.code, message, error.hdrs, error.fp) from error
            raise


class MonthlyArchiveHomePageUrlExtractor[AccountT: Account]:
    def execute(self, soup: BeautifulSoup, account: AccountT) -> list[str]:
        raise NotImplementedError


class AbstractMonthlyArchivePageUrlListUpTask:
    def __init__(self, web_site_context: WebSiteContext) -> None:
        self.web_site_context = web_site_context

    def execute(self, list_url_monthly_archive_home_page: list[str]) -> Iterable[str]:
        raise NotImplementedError


class MonthlyArchivePageUrlListUpTask(AbstractMonthlyArchivePageUrlListUpTask):
    """Lists up URLs of monthly archive pages from the home pages of them."""

    def __init__(
        self,
        web_site_context: WebSiteContext,
        monthly_archive_url_analyzer: MonthlyArchiveUrlAnalyzer,
    ) -> None:
        super().__init__(web_site_context)
        self.monthly_archive_url_analyzer = monthly_archive_url_analyzer

    def execute(self, list_url_monthly_archive_home_page: list[str]) -> Iterable[str]:
        return ParallelHtmlScraperWrapper.execute(
            self.web_site_context.base_url,
            list_url_monthly_archive_home_page,
            self.monthly_archive_url_analyzer,
            limit=self.web_site_context.limit,
            post_processor=DuplicateRemover(copy.copy(list_url_monthly_archive_home_page)),
        )


class Site(Enum):
    TWITTER = WebSiteContext(
        lambda: CONFIG.twitter,
        "https://api.twitter.com/2/timeline/media",
        1,
    )
