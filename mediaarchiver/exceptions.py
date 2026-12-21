# SPDX-FileCopyrightText: Copyright (c) 2019 Master
# SPDX-License-Identifier: MIT
"""This module implements exceptions for this package."""

__all__ = ["Error", "MediaArchivingError"]


class Error(Exception):
    """Base class for exceptions in this module.

    @see https://docs.python.org/3/tutorial/errors.html#user-defined-exceptions
    """


class MediaArchivingError(Error):
    """Archiving failed in at least one account."""

    def __init__(self) -> None:
        super().__init__("Some exception raised.")
