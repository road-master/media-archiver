# SPDX-FileCopyrightText: Copyright (c) 2026 Master
# SPDX-License-Identifier: MIT
"""Tests of micro_image_filter."""

from datetime import UTC
from datetime import datetime
from typing import TYPE_CHECKING

import pytest
from parallelmediadownloader.media_file import MediaFile
from parallelmediadownloader.media_file import SaveOrder

from mediaarchiver.micro_image_filter import MicroImageFilter
from tests.testlibraries import instance_resource

if TYPE_CHECKING:
    from pathlib import Path


class TestMicroImageFilter:
    """Tests of MicroImageFilter."""

    @pytest.mark.parametrize(
        ("path_media", "file_name", "expected"),
        [
            (instance_resource.PATH_FILE_IMAGE_97_97_BLUE, "larger_than_threshold.png", False),
            (instance_resource.PATH_FILE_EMOJI_AMEBA_BLOG, "emoji.png", True),
            (instance_resource.PATH_FILE_IMAGE_97_97_BLUE, "not_image.txt", True),
        ],
    )
    def test_filter(self, tmp_path: Path, path_media: Path, file_name: str, *, expected: bool) -> None:
        """Small images and files other than image should be filtered."""
        save_order = SaveOrder(tmp_path, file_name, datetime(2020, 1, 1, tzinfo=UTC))
        media_file = MediaFile(path_media.read_bytes(), save_order)
        assert MicroImageFilter().filter(media_file) is expected
