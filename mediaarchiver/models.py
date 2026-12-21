# SPDX-FileCopyrightText: Copyright (c) 2019 Master
# SPDX-License-Identifier: MIT
"""Models of account."""

from __future__ import annotations

from dataclasses import dataclass
from dataclasses import field
from datetime import UTC
from datetime import datetime
from typing import TYPE_CHECKING

from dateutil.relativedelta import relativedelta

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


@dataclass
class Account:
    """Account to archive and the state of its download directory."""

    _directory_download_home: Path
    id: str
    name: str
    path_directory_download: Path = field(init=False)
    latest_file_datetime: datetime = field(init=False)

    def __post_init__(self) -> None:
        self.path_directory_download = self._directory_download_home / (self.name + str(self.id))
        self.path_directory_download.mkdir(parents=True, exist_ok=True)
        files = sorted(self.path_directory_download.glob("*.*"), reverse=True)
        self.latest_file_datetime = datetime(1970, 1, 1, tzinfo=UTC) if not files else self.extract_datetime(files[0])

    @staticmethod
    def extract_datetime(file: Path) -> datetime:
        """Extract created date time from the head of file name."""
        latest_file_name = file.name
        return datetime(
            int(latest_file_name[0:4]),
            int(latest_file_name[4:6]),
            int(latest_file_name[6:8]),
            int(latest_file_name[8:10]),
            int(latest_file_name[10:12]),
            int(latest_file_name[12:14]),
            # The file name has no time zone. UTC is assumed since Twitter returns created_at in UTC.
            # When supporting a site which returns local time, convert it to UTC before building the file name,
            # otherwise comparisons with latest_file_datetime will be shifted.
            tzinfo=UTC,
        )

    def is_target_month(self, month: datetime) -> bool:
        return self.latest_file_datetime < month + relativedelta(months=1)

    def is_target_diary(self, created_datetime: datetime) -> bool:
        return self.latest_file_datetime < created_datetime


@dataclass
class AccountIterator:
    """This class implements configuration for account."""

    accounts: list[dict[str, str]]
    directory_download: Path

    def __iter__(self) -> Iterator[Account]:
        for account_id, account_name in self.accounts:
            # noinspection PyArgumentList
            yield Account(self.directory_download, account_id, account_name)
