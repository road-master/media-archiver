# SPDX-FileCopyrightText: Copyright (c) 2019 Master
# SPDX-License-Identifier: MIT
"""Fixtures shared by tests."""

import inspect
from functools import partialmethod
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest
from aiohttp import ClientResponse
from aioresponses import aioresponses

from mediaarchiver import CONFIG
from mediaarchiver.models import Account
from tests.testlibraries.local_web_site import LocalWebSite

if TYPE_CHECKING:
    from collections.abc import Generator
    from pathlib import Path

    from pytest_mock import MockerFixture


def supply_stream_writer_to_client_response(mocker: MockerFixture) -> None:
    """Supply the stream_writer argument that aioresponses omits when building ClientResponse.

    aiohttp 3.14 added the required keyword-only argument ``stream_writer`` to ``ClientResponse.__init__``,
    but aioresponses 0.7.9 doesn't pass it, so every mocked request raises TypeError.
    aiohttp only reads ``stream_writer.output_size`` from it.
    Remove this once aioresponses releases the fix: https://github.com/pnuckowski/aioresponses/issues/289
    """
    original_init = ClientResponse.__init__
    if "stream_writer" not in inspect.signature(original_init).parameters:
        return
    init_with_stream_writer = partialmethod(original_init, stream_writer=Mock(output_size=0))
    mocker.patch.object(ClientResponse, "__init__", init_with_stream_writer)


@pytest.fixture
def mock_aioresponse(mocker: MockerFixture) -> Generator[aioresponses]:
    supply_stream_writer_to_client_response(mocker)
    with aioresponses() as mocked:
        yield mocked


@pytest.fixture
def local_web_site(monkeypatch: pytest.MonkeyPatch) -> Generator[LocalWebSite]:
    # To access directly even if the environment requires proxy
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    with LocalWebSite() as web_site:
        yield web_site


@pytest.fixture
def account(tmp_path: Path) -> Account:
    return Account(tmp_path, "123", "alice")


@pytest.fixture
def account_having_files(tmp_path: Path) -> Account:
    """Account whose latest file was created at 2020-01-15 03:04:05."""
    directory = tmp_path / "alice123"
    directory.mkdir()
    (directory / "20190102030405old.jpg").touch()
    (directory / "20200115030405new.jpg").touch()
    return Account(tmp_path, "123", "alice")


@pytest.fixture(name="path_config_without_accounts")
def fixture_path_config_without_accounts(tmp_path: Path) -> Path:
    path = tmp_path / "sample.yml"
    path.write_text("twitter:\n  accounts: []\n", encoding="utf-8")
    return path


@pytest.fixture
def _global_config_without_accounts(path_config_without_accounts: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(CONFIG, "FILE_PATH", str(path_config_without_accounts))
