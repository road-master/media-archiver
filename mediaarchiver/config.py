# SPDX-FileCopyrightText: Copyright (c) 2019 Master
# SPDX-License-Identifier: MIT
"""Configuration loaded from YAML file."""

from __future__ import annotations

from abc import abstractmethod
from dataclasses import dataclass
from dataclasses import field
from typing import TYPE_CHECKING

from dataclasses_json import DataClassJsonMixin
from yamldataclassconfig.config import YamlDataClassConfig

from mediaarchiver.models import AccountIterator

if TYPE_CHECKING:
    from pathlib import Path


@dataclass
class SiteConfig(DataClassJsonMixin):
    """This class implements configuration for account."""

    @abstractmethod
    def account_iterator(self, directory_download: Path) -> AccountIterator:
        raise NotImplementedError


@dataclass
class TwitterConfig(SiteConfig):
    """This class implements configuration for DTO."""

    accounts: list[dict[str, str]]

    def account_iterator(self, directory_download: Path) -> AccountIterator:
        return AccountIterator(self.accounts, directory_download)


@dataclass
class Config(YamlDataClassConfig):
    """This class implements configuration wrapping."""

    twitter: TwitterConfig = field(  # type: ignore[assignment]
        default=None,
        metadata={"dataclasses_json": {"mm_field": TwitterConfig}},
    )
