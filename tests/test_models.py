# SPDX-FileCopyrightText: Copyright (c) 2026 Master
# SPDX-License-Identifier: MIT
"""Tests of models."""

from datetime import UTC
from datetime import datetime
from typing import TYPE_CHECKING

import pytest

from mediaarchiver.models import Account
from mediaarchiver.models import AccountIterator

if TYPE_CHECKING:
    from pathlib import Path


class TestAccount:
    """Tests of Account."""

    def test_init_without_files(self, tmp_path: Path, account: Account) -> None:
        """Download directory should be created, and all articles should be newer than the latest file."""
        assert account.path_directory_download == tmp_path / "alice123"
        assert account.path_directory_download.is_dir()
        assert account.latest_file_datetime == datetime(1970, 1, 1, tzinfo=UTC)

    def test_init_with_files(self, account_having_files: Account) -> None:
        assert account_having_files.latest_file_datetime == datetime(2020, 1, 15, 3, 4, 5, tzinfo=UTC)

    @pytest.mark.parametrize(
        ("month", "expected"),
        [
            (datetime(2019, 12, 1, tzinfo=UTC), False),
            (datetime(2020, 1, 1, tzinfo=UTC), True),
        ],
    )
    def test_is_target_month(self, account_having_files: Account, month: datetime, *, expected: bool) -> None:
        """The month of the latest file should be target since it may have newer articles."""
        assert account_having_files.is_target_month(month) is expected

    @pytest.mark.parametrize(
        ("created_datetime", "expected"),
        [
            (datetime(2020, 1, 15, 3, 4, 5, tzinfo=UTC), False),
            (datetime(2020, 1, 15, 3, 4, 6, tzinfo=UTC), True),
        ],
    )
    def test_is_target_diary(
        self,
        account_having_files: Account,
        created_datetime: datetime,
        *,
        expected: bool,
    ) -> None:
        """Only articles newer than the latest file should be target."""
        assert account_having_files.is_target_diary(created_datetime) is expected


class TestAccountIterator:
    @pytest.mark.xfail(strict=True, reason="AccountIterator unpacks keys of dictionary instead of values.")
    def test_iter(self, tmp_path: Path) -> None:
        accounts = list(AccountIterator([{"id": "123", "name": "alice"}], tmp_path))
        assert [(account.id, account.name) for account in accounts] == [("123", "alice")]
