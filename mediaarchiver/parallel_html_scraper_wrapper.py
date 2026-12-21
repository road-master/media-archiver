# SPDX-FileCopyrightText: Copyright (c) 2019 Master
# SPDX-License-Identifier: MIT
"""Wrapper of ParallelHtmlScraper to process results after scraping."""

from typing import TYPE_CHECKING

from parallelhtmlscraper import ParallelHtmlScraper

if TYPE_CHECKING:
    from collections.abc import Iterable

    from parallelhtmlscraper.html_analyzer import HtmlAnalyzer

    from mediaarchiver.post_processor import PostProcessor


class ParallelHtmlScraperWrapper:
    """Scrapes HTML as parallel and processes the results."""

    @staticmethod
    def execute[T, U](
        base_url: str,
        list_url: Iterable[str],
        analyzer: HtmlAnalyzer[T],
        *,
        limit: int,
        post_processor: PostProcessor[T, U],
    ) -> U:
        """Scrape HTML as parallel and return the results processed by post processor."""
        list_analyze_result = ParallelHtmlScraper.execute(base_url, list_url, analyzer, limit=limit)
        return post_processor.execute(list_analyze_result)
