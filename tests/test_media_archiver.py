# SPDX-FileCopyrightText: Copyright (c) 2026 Master
# SPDX-License-Identifier: MIT
"""Tests of media_archiver."""

import pytest

from mediaarchiver import CONFIG
from mediaarchiver.media_archiver import MediaArchiver


class TestMediaArchiver:
    @pytest.mark.usefixtures("_global_config_without_accounts")
    def test_execute(self) -> None:
        """Configuration should be loaded, and nothing should be requested without accounts."""
        MediaArchiver.execute()
        assert not CONFIG.twitter.accounts
