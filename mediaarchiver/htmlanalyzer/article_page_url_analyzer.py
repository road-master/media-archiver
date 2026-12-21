# SPDX-FileCopyrightText: Copyright (c) 2019 Master
# SPDX-License-Identifier: MIT
"""Base class of analyzers to extract URLs of article pages from HTML."""

from abc import ABC

from parallelhtmlscraper.html_analyzer import HtmlAnalyzer

from mediaarchiver.models import Account


# Reason: Pylint's Bug. @see https://github.com/PyCQA/pylint/issues/179 pylint: disable=abstract-method
class ArticlePageUrlAnalyzer[AccountT: Account](HtmlAnalyzer[list[str]], ABC):
    def __init__(self, account: AccountT) -> None:
        self.account = account
