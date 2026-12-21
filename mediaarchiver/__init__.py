# SPDX-FileCopyrightText: Copyright (c) 2019 Master
# SPDX-License-Identifier: MIT
"""Archives media files on web sites."""

from enum import Enum
from pathlib import Path

from mediaarchiver.config import Config

CONFIG: Config = Config()


class Directory(Enum):
    """This class implements constant of path_directory_download to directory of CSV."""

    DOWNLOAD = Path(__file__).parent.parent / "download"
