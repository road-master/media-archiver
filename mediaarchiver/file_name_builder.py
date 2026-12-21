# SPDX-FileCopyrightText: Copyright (c) 2019 Master
# SPDX-License-Identifier: MIT
"""Builders of file name to save."""

from abc import abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime


class FileNameBuilder:
    @staticmethod
    @abstractmethod
    def build(created_date_time: datetime, url: str) -> str:
        raise NotImplementedError


class DefaultFileNameBuilder(FileNameBuilder):
    """Builds file name from created date time and URL."""

    @staticmethod
    def build(created_date_time: datetime, url: str) -> str:
        file_name = url.replace("https://", created_date_time.strftime("%Y%m%d%H%M%S")).replace("/", "_")
        index_question = file_name.find("?")
        if index_question >= 0:
            file_name = file_name[:index_question]
        return file_name
