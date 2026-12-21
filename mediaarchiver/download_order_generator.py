# SPDX-FileCopyrightText: Copyright (c) 2019 Master
# SPDX-License-Identifier: MIT
"""Generator of download orders from articles."""

from typing import TYPE_CHECKING

from parallelmediadownloader.media_download_coroutine import DownloadOrder
from parallelmediadownloader.media_file import SaveOrder

from mediaarchiver.file_name_builder import DefaultFileNameBuilder

if TYPE_CHECKING:
    from collections.abc import Generator
    from datetime import datetime
    from pathlib import Path

    from mediaarchiver.article import Article
    from mediaarchiver.file_name_builder import FileNameBuilder


class DownloadOrderGenerator:
    """Generates download orders for all media in articles."""

    SCHEMES_TO_UNIFY = frozenset({"https", "HTTPS", "http", "HTTP"})

    def __init__(
        self,
        base_url: str,
        path_directory_download: Path,
        list_article: list[Article],
        file_name_builder: FileNameBuilder | None = None,
    ) -> None:
        self.base_url = base_url
        self.path_directory_download = path_directory_download
        self.list_article = list_article
        self.file_name_builder = self.set_default(file_name_builder)

    @staticmethod
    def set_default(file_name_builder: FileNameBuilder | None) -> FileNameBuilder:
        return DefaultFileNameBuilder() if file_name_builder is None else file_name_builder

    def __iter__(self) -> Generator[DownloadOrder]:
        for article in self.list_article:
            for url_media in article.list_url_media:
                yield self.create_coroutine(self.build_url(url_media), article.created_date_time)

    def create_coroutine(self, url: str, created_date_time: datetime) -> DownloadOrder:
        return DownloadOrder(
            url,
            SaveOrder(
                self.path_directory_download,
                self.file_name_builder.build(created_date_time, url),
                created_date_time,
            ),
        )

    def build_url(self, url_media: str) -> str:
        """Build absolute HTTPS URL."""
        if url_media.startswith("//"):
            return f"https:{url_media}"
        scheme, separator, rest = url_media.partition("://")
        if separator and scheme in self.SCHEMES_TO_UNIFY:
            return f"https://{rest}"
        return self.base_url + url_media
