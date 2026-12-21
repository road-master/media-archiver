# SPDX-FileCopyrightText: Copyright (c) 2026 Master
# SPDX-License-Identifier: MIT
"""Tests of config."""

from typing import TYPE_CHECKING

from mediaarchiver.config import Config
from mediaarchiver.config import TwitterConfig

if TYPE_CHECKING:
    from pathlib import Path


class TestConfig:
    def test_load(self, path_config_without_accounts: Path) -> None:
        config = Config()
        config.load(path_config_without_accounts)
        assert config.twitter == TwitterConfig([])


class TestTwitterConfig:
    def test_account_iterator(self, tmp_path: Path) -> None:
        accounts = [{"id": "123", "name": "alice"}]
        account_iterator = TwitterConfig(accounts).account_iterator(tmp_path)
        assert account_iterator.accounts == accounts
        assert account_iterator.directory_download == tmp_path
