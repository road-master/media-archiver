# SPDX-FileCopyrightText: Copyright (c) 2026 Master
# SPDX-License-Identifier: MIT
"""Tests of twitter."""

import json
from datetime import UTC
from datetime import datetime
from typing import TYPE_CHECKING

import pytest

from mediaarchiver.article import Article
from mediaarchiver.sites import WebSiteContext
from mediaarchiver.sites.twitter import Position
from mediaarchiver.sites.twitter import TimelineScanner
from mediaarchiver.sites.twitter import Twitter
from tests.testlibraries.blog_site import NamedAccountConfig
from tests.testlibraries.local_web_site import Page

if TYPE_CHECKING:
    from mediaarchiver.models import Account
    from tests.testlibraries.local_web_site import LocalWebSite

xfail_by_recursion = pytest.mark.xfail(
    strict=True,
    raises=RecursionError,
    reason="Position.is_updated refers to itself instead of _is_updated.",
)


def create_context(base_url: str) -> WebSiteContext:
    return WebSiteContext(lambda: NamedAccountConfig([]), base_url)


def create_timeline(cursor: str, created_at: str, url_media: str) -> Page:
    """Create response which has a tweet and the cursor to the next page."""
    tweet = {"created_at": created_at, "entities": {"media": [{"media_url_https": url_media}]}}
    entry = {"content": {"operation": {"cursor": {"value": cursor}}}}
    timeline = {
        "globalObjects": {"tweets": {"1": tweet}},
        "timeline": {"instructions": [{"addEntries": {"entries": [entry]}}]},
    }
    return Page(json.dumps(timeline))


class TestPosition:
    """Tests of Position."""

    def test_move(self, account: Account) -> None:
        position = Position(create_context("https://example.com"), account)
        assert position.current_url.startswith("https://example.com/123.json?")
        position.move("next")
        assert position.current == "next"
        assert position.current_url == f"{position.article_home_url}&cursor=next"

    @xfail_by_recursion
    @pytest.mark.parametrize(
        ("cursors", "expected"),
        [
            ([], True),
            (["next"], True),
            (["next", "next"], False),
        ],
    )
    def test_is_updated(self, account: Account, cursors: list[str], *, expected: bool) -> None:
        """Position should be updated until the same cursor is returned."""
        position = Position(create_context("https://example.com"), account)
        for cursor in cursors:
            position.move(cursor)
        assert position.is_updated is expected


class TestTimelineScanner:
    """Tests of TimelineScanner."""

    def test_scan_timeline(self, local_web_site: LocalWebSite, account: Account) -> None:
        """Articles should be stored, and the position should move to the next page."""
        scanner = TimelineScanner(create_context(local_web_site.base_url), account)
        url = scanner.position.build_blog_home_url(account)
        local_web_site.pages[url] = create_timeline("next", "Thu Jan 02 03:04:05 +0000 2020", "https://a/1.jpg")
        scanner.scan_timeline()
        assert scanner.list_article == [Article(datetime(2020, 1, 2, 3, 4, 5, tzinfo=UTC), ["https://a/1.jpg"])]
        assert scanner.position.current == "next"


class TestTwitter:
    """Tests of Twitter."""

    @xfail_by_recursion
    def test_list_up_article(self, local_web_site: LocalWebSite, account: Account) -> None:
        """Timeline should be scanned until the same cursor is returned."""
        url = Position.build_blog_home_url(account)
        local_web_site.pages = {
            url: create_timeline("last", "Thu Jan 02 03:04:05 +0000 2020", "https://a/2.jpg"),
            f"{url}&cursor=last": create_timeline("last", "Wed Jan 01 03:04:05 +0000 2020", "https://a/1.jpg"),
        }
        articles = Twitter(create_context(local_web_site.base_url)).list_up_article(account)
        assert articles == [
            Article(datetime(2020, 1, 2, 3, 4, 5, tzinfo=UTC), ["https://a/2.jpg"]),
            Article(datetime(2020, 1, 1, 3, 4, 5, tzinfo=UTC), ["https://a/1.jpg"]),
        ]
