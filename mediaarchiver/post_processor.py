# SPDX-FileCopyrightText: Copyright (c) 2019 Master
# SPDX-License-Identifier: MIT
"""Post processors for results of scraping."""

from abc import ABC
from abc import abstractmethod


class PostProcessor[T, U](ABC):
    @abstractmethod
    def execute(self, list_: list[T]) -> U:
        raise NotImplementedError


class Flattener[T](PostProcessor[list[T], list[T]]):
    def execute(self, list_: list[list[T]]) -> list[T]:
        return [flatten for inner in list_ for flatten in inner]


class DuplicateRemover[T](Flattener[T]):
    def __init__(self, list_: list[T] | None = None) -> None:
        self.list_: list[T] = [] if list_ is None else list_

    def execute(self, list_: list[list[T]]) -> list[T]:
        self.list_.extend(super().execute(list_))
        return list(set(self.list_))
