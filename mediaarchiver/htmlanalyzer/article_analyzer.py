# SPDX-FileCopyrightText: Copyright (c) 2019 Master
# SPDX-License-Identifier: MIT
"""Analyzer to extract articles from HTML."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from parallelhtmlscraper.html_analyzer import HtmlAnalyzer

from mediaarchiver.article import Article

if TYPE_CHECKING:
    from datetime import datetime

    from bs4 import BeautifulSoup
    from bs4 import Tag


class DatetimeExtractor:
    @classmethod
    def execute(cls, soup: BeautifulSoup, tag_article_area: Tag) -> datetime:
        raise NotImplementedError


@dataclass
class ClueArticle:
    tag_article_area: str
    class_article_area: str
    datetime_extractor: DatetimeExtractor


class ArticleAnalyzer(HtmlAnalyzer[list[Article]]):
    """Extracts articles which have URLs of images excluding Emoji."""

    PIXEL_EMOJI_AMEBA_BLOG: int = 96

    def __init__(self, clue_article: ClueArticle) -> None:
        self.clue_article = clue_article

    async def execute(self, soup: BeautifulSoup) -> list[Article]:
        list_tag_article_area = soup.find_all(
            self.clue_article.tag_article_area,
            class_=self.clue_article.class_article_area,
        )
        return [self.create_article(soup, tag) for tag in list_tag_article_area]

    def create_article(self, beautiful_soup: BeautifulSoup, tag_article_area: Tag) -> Article:
        """Create article from the tag of article area."""
        list_url_image = list(
            {
                str(image_tag["src"])
                for image_tag in tag_article_area.find_all("img")
                if self.is_target_image_tag(image_tag)
            },
        )
        return Article(self.clue_article.datetime_extractor.execute(beautiful_soup, tag_article_area), list_url_image)

    @classmethod
    def is_target_image_tag(cls, image_tag: Tag) -> bool:
        """Return whether the image is neither advertisement, Emoji, nor inline attachment."""
        return (
            image_tag.has_attr("src")
            and "//d-markets.net" not in str(image_tag["src"])
            and cls.is_larger_than_emoji(image_tag, "width")
            and cls.is_larger_than_emoji(image_tag, "height")
            and not str(image_tag["src"]).startswith("cid")
        )

    @classmethod
    def is_larger_than_emoji(cls, image_tag: Tag, attribute: str) -> bool:
        return not image_tag.has_attr(attribute) or int(str(image_tag[attribute])) > cls.PIXEL_EMOJI_AMEBA_BLOG
