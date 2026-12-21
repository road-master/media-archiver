# SPDX-FileCopyrightText: Copyright (c) 2026 Master
# SPDX-License-Identifier: MIT
"""Tests of article_analyzer."""

import asyncio
from datetime import UTC
from datetime import datetime

import pytest
from bs4 import BeautifulSoup

from mediaarchiver.article import Article
from mediaarchiver.htmlanalyzer.article_analyzer import ArticleAnalyzer
from mediaarchiver.htmlanalyzer.article_analyzer import ClueArticle
from tests.testlibraries.blog_site import AttributeDatetimeExtractor


class TestArticleAnalyzer:
    """Tests of ArticleAnalyzer."""

    def test_execute(self) -> None:
        """Images should be extracted without duplication only from article area."""
        html = """
            <img src="/outside.jpg">
            <div class="entry" data-created="2020-01-02T03:04:05+00:00">
                <img src="/photo.jpg"><img src="/photo.jpg"><img src="/emoji.png" width="16">
            </div>
        """
        analyzer = ArticleAnalyzer(ClueArticle("div", "entry", AttributeDatetimeExtractor()))
        articles = asyncio.run(analyzer.execute(BeautifulSoup(html, "html.parser")))
        assert articles == [Article(datetime(2020, 1, 2, 3, 4, 5, tzinfo=UTC), ["/photo.jpg"])]

    @pytest.mark.parametrize(
        ("html", "expected"),
        [
            ('<img src="/photo.jpg">', True),
            ('<img src="/photo.jpg" width="97" height="97">', True),
            ('<img src="/photo.jpg" width="96">', False),
            ('<img src="/photo.jpg" height="96">', False),
            ('<img src="https://d-markets.net/ad.jpg">', False),
            ('<img src="cid:123">', False),
            ("<img>", False),
        ],
    )
    def test_is_target_image_tag(self, html: str, *, expected: bool) -> None:
        """Small images, advertisements, and inline attachments should be excluded."""
        image_tag = BeautifulSoup(html, "html.parser").find("img")
        assert image_tag is not None
        assert ArticleAnalyzer.is_target_image_tag(image_tag) is expected
