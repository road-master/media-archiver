# SPDX-FileCopyrightText: Copyright (c) 2026 Master
# SPDX-License-Identifier: MIT
"""Tests of media_archiving_step."""

import logging
from datetime import UTC
from datetime import datetime
from http import HTTPStatus
from typing import TYPE_CHECKING

import pytest

from mediaarchiver.article import Article
from mediaarchiver.exceptions import MediaArchivingError
from mediaarchiver.media_archiving_step import MediaArchivingStep
from tests.testlibraries import instance_resource
from tests.testlibraries.blog_site import ArticlesBlogSite

if TYPE_CHECKING:
    from pathlib import Path

    from aioresponses import aioresponses

URL_FOUND = "https://example.com/found.png"
URL_REMOVED = "https://example.com/removed.png"


class TestMediaArchivingStep:
    """Tests of MediaArchivingStep."""

    def test_execute(
        self,
        tmp_path: Path,
        mock_aioresponse: aioresponses,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        """Existing media should be saved, and removed media should be only logged."""
        content = instance_resource.PATH_FILE_IMAGE_97_97_BLUE.read_bytes()
        mock_aioresponse.get(URL_FOUND, status=HTTPStatus.OK, body=content)
        mock_aioresponse.get(URL_REMOVED, status=HTTPStatus.NOT_FOUND)
        article = Article(datetime(2020, 1, 2, 3, 4, 5, tzinfo=UTC), [URL_FOUND, URL_REMOVED])
        caplog.set_level(logging.INFO)
        MediaArchivingStep(ArticlesBlogSite(["alice"], {"alice": [article]})).execute(tmp_path)
        files = list((tmp_path / "alicealice").iterdir())
        assert [file.name for file in files] == ["20200102030405example.com_found.png"]
        assert files[0].read_bytes() == content
        assert f"Status = 404, URL = {URL_REMOVED}" in caplog.messages
        assert f"Status = 200, URL = {URL_FOUND}" not in caplog.messages

    def test_execute_with_failed_account(
        self,
        tmp_path: Path,
        mock_aioresponse: aioresponses,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        """Failure in an account should be raised after archiving the other accounts."""
        content = instance_resource.PATH_FILE_IMAGE_97_97_BLUE.read_bytes()
        mock_aioresponse.get(URL_FOUND, status=HTTPStatus.OK, body=content)
        article = Article(datetime(2020, 1, 2, 3, 4, 5, tzinfo=UTC), [URL_FOUND])
        step = MediaArchivingStep(ArticlesBlogSite(["unknown", "alice"], {"alice": [article]}))
        with pytest.raises(MediaArchivingError, match=r"Some exception raised\."):
            step.execute(tmp_path)
        assert "Account = unknown:unknown" in caplog.messages
        assert (tmp_path / "alicealice" / "20200102030405example.com_found.png").is_file()
