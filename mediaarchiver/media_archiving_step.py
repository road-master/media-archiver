# SPDX-FileCopyrightText: Copyright (c) 2019 Master
# SPDX-License-Identifier: MIT
"""This module implements archiving steps for media files at some of web site."""

from http import HTTPStatus
from logging import getLogger
from typing import TYPE_CHECKING

from parallelmediadownloader.parallel_media_downloader import ParallelMediaDownloader

from mediaarchiver.download_order_generator import DownloadOrderGenerator
from mediaarchiver.exceptions import MediaArchivingError
from mediaarchiver.micro_image_filter import MicroImageFilter

if TYPE_CHECKING:
    from pathlib import Path

    from parallelmediadownloader.modeia_download_result import MediaDownloadResult

    from mediaarchiver.models import Account
    from mediaarchiver.sites import BlogSite


class MediaArchivingStep:
    """This class implements archiving steps for media files at some of web site."""

    def __init__(self, blog_site: BlogSite[Account]) -> None:
        self.blog_site = blog_site
        self.logger = getLogger(__name__)

    def execute(self, directory_download: Path) -> None:
        """Archive media files of all accounts.

        Raises:
            MediaArchivingError: When archiving failed in at least one account, after trying all accounts.
        """
        list_download_result: list[MediaDownloadResult] = []
        has_error = False
        for account in self.blog_site.web_site_context.config().account_iterator(directory_download):
            try:
                list_download_result.extend(self.execute_per_account(account))
            # Reason: To prevent to stop process for other account.
            except Exception:  # pylint: disable=broad-exception-caught
                self.logger.exception("Account = %s:%s", account.id, account.name)
                has_error = True
        for download_result in list_download_result:
            self.logger.info("Status = %s, URL = %s", download_result.status, download_result.url)
        if has_error:
            raise MediaArchivingError

    def execute_per_account(self, account: Account) -> list[MediaDownloadResult]:
        """Archive media files of the account and return results which are not OK."""
        self.logger.info("start list_up_article")
        list_article = self.blog_site.list_up_article(account)
        self.logger.info("finish list_up_article")
        self.logger.debug(list_article)
        self.logger.info("start download_as_parallel")
        download_order_generator = DownloadOrderGenerator(
            self.blog_site.web_site_context.base_url,
            account.path_directory_download,
            list_article,
        )
        list_download_result = ParallelMediaDownloader.execute(
            download_order_generator,
            limit=self.blog_site.web_site_context.limit,
            media_filter=MicroImageFilter(),
            allow_http_status=[HTTPStatus.NOT_FOUND],
        )
        self.logger.info("finish download_as_parallel")
        return [download_result for download_result in list_download_result if download_result.status != HTTPStatus.OK]
