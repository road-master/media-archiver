# SPDX-FileCopyrightText: Copyright (c) 2026 Master
# SPDX-License-Identifier: MIT
"""Tests of http_opener."""

from http import HTTPStatus
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.error import HTTPError
from urllib.error import URLError

import pytest

from mediaarchiver.http_opener import create_http_opener
from tests.testlibraries.local_web_site import Page

if TYPE_CHECKING:
    from tests.testlibraries.local_web_site import LocalWebSite


class TestCreateHttpOpener:
    """Tests of create_http_opener()."""

    def test_open(self, local_web_site: LocalWebSite) -> None:
        local_web_site.pages["/page"] = Page("body")
        with create_http_opener().open(f"{local_web_site.base_url}/page") as response:
            assert response.read() == b"body"

    def test_redirect(self, local_web_site: LocalWebSite) -> None:
        local_web_site.pages["/old"] = Page(status=HTTPStatus.FOUND, headers={"Location": "/new"})
        local_web_site.pages["/new"] = Page("body")
        with create_http_opener().open(f"{local_web_site.base_url}/old") as response:
            assert response.read() == b"body"

    def test_http_error(self, local_web_site: LocalWebSite) -> None:
        with pytest.raises(HTTPError) as excinfo:
            create_http_opener().open(f"{local_web_site.base_url}/missing")
        assert excinfo.value.code == HTTPStatus.NOT_FOUND

    def test_reject_file_scheme(self) -> None:
        with pytest.raises(URLError, match="unknown url type: file"):
            create_http_opener().open(Path(__file__).as_uri())
