# SPDX-FileCopyrightText: Copyright (c) 2026 Master
# SPDX-License-Identifier: MIT
"""Tests of sites package."""

from datetime import UTC
from datetime import datetime
from http import HTTPStatus
from typing import TYPE_CHECKING
from urllib.error import HTTPError

import pytest

from mediaarchiver.article import Article
from mediaarchiver.htmlanalyzer.article_analyzer import ClueArticle
from mediaarchiver.sites import MonthlyArchivePageUrlListUpTask
from mediaarchiver.sites import NonTimeLineBlogSite
from mediaarchiver.sites import NonTimeLineBlogSiteArticlePageUrlListUpTask
from mediaarchiver.sites import NonTimeLineBlogSiteContext
from mediaarchiver.sites import WebSiteContext
from tests.testlibraries.blog_site import ArticleLinkAnalyzer
from tests.testlibraries.blog_site import AttributeDatetimeExtractor
from tests.testlibraries.blog_site import IdHomeUrlBuilder
from tests.testlibraries.blog_site import MonthLinkAnalyzer
from tests.testlibraries.blog_site import NamedAccountConfig
from tests.testlibraries.blog_site import YearLinkExtractor
from tests.testlibraries.local_web_site import Page

if TYPE_CHECKING:
    from mediaarchiver.models import Account
    from tests.testlibraries.local_web_site import LocalWebSite


def create_blog_site(base_url: str) -> NonTimeLineBlogSite[Account]:
    context = WebSiteContext(lambda: NamedAccountConfig([]), base_url)
    return NonTimeLineBlogSite(
        NonTimeLineBlogSiteContext(
            context,
            ClueArticle("div", "entry", AttributeDatetimeExtractor()),
            IdHomeUrlBuilder(),
            lambda: NonTimeLineBlogSiteArticlePageUrlListUpTask(
                context,
                YearLinkExtractor(),
                MonthlyArchivePageUrlListUpTask(context, MonthLinkAnalyzer()),
                ArticleLinkAnalyzer,
            ),
        ),
    )


class TestNonTimeLineBlogSite:
    """Tests of NonTimeLineBlogSite."""

    # Reason: ParallelHtmlScraper waits 1 second before each request.
    @pytest.mark.slow
    def test_list_up_article(self, local_web_site: LocalWebSite, account: Account) -> None:
        """The article linked from both yearly and monthly pages should be listed up once."""
        local_web_site.pages = {
            "/123": Page('<a class="year" href="/2020">2020</a>'),
            "/2020": Page('<a class="month" href="/2020/01">January</a><a class="article" href="/entry">Entry</a>'),
            "/2020/01": Page('<a class="article" href="/entry">Entry</a>'),
            "/entry": Page('<div class="entry" data-created="2020-01-02T03:04:05+00:00"><img src="/a.jpg"></div>'),
        }
        articles = create_blog_site(local_web_site.base_url).list_up_article(account)
        assert articles == [Article(datetime(2020, 1, 2, 3, 4, 5, tzinfo=UTC), ["/a.jpg"])]

    def test_list_up_article_of_removed_account(self, local_web_site: LocalWebSite, account: Account) -> None:
        with pytest.raises(HTTPError, match=r"account\.name = alice, account\.id = 123\. Not Found") as excinfo:
            create_blog_site(local_web_site.base_url).list_up_article(account)
        assert excinfo.value.code == HTTPStatus.NOT_FOUND

    def test_list_up_article_with_server_error(self, local_web_site: LocalWebSite, account: Account) -> None:
        local_web_site.pages["/123"] = Page(status=HTTPStatus.INTERNAL_SERVER_ERROR)
        with pytest.raises(HTTPError, match="Internal Server Error") as excinfo:
            create_blog_site(local_web_site.base_url).list_up_article(account)
        assert excinfo.value.code == HTTPStatus.INTERNAL_SERVER_ERROR
