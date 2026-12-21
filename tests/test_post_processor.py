# SPDX-FileCopyrightText: Copyright (c) 2026 Master
# SPDX-License-Identifier: MIT
"""Tests of post_processor."""

import pytest

from mediaarchiver.post_processor import DuplicateRemover
from mediaarchiver.post_processor import Flattener


class TestFlattener:
    def test_execute(self) -> None:
        assert Flattener[str]().execute([["a", "b"], [], ["a"]]) == ["a", "b", "a"]


class TestDuplicateRemover:
    """Tests of DuplicateRemover."""

    @pytest.mark.parametrize(
        ("initial", "expected"),
        [
            (None, ["a", "b"]),
            (["b", "c"], ["a", "b", "c"]),
        ],
    )
    def test_execute(self, initial: list[str] | None, expected: list[str]) -> None:
        """Initial elements should be included, and duplication should be removed."""
        assert sorted(DuplicateRemover(initial).execute([["a", "b"], ["a"]])) == expected
