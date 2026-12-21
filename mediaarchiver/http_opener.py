# SPDX-FileCopyrightText: Copyright (c) 2026 Master
# SPDX-License-Identifier: MIT
"""URL opener restricted to HTTP and HTTPS."""

from urllib.request import HTTPDefaultErrorHandler
from urllib.request import HTTPErrorProcessor
from urllib.request import HTTPHandler
from urllib.request import HTTPRedirectHandler
from urllib.request import HTTPSHandler
from urllib.request import OpenerDirector
from urllib.request import ProxyHandler
from urllib.request import UnknownHandler


def create_http_opener() -> OpenerDirector:
    """Create an opener which rejects the schemes that urlopen() accepts other than HTTP(S), such as file:."""
    opener = OpenerDirector()
    for handler in (
        ProxyHandler(),
        UnknownHandler(),
        HTTPHandler(),
        HTTPDefaultErrorHandler(),
        HTTPRedirectHandler(),
        HTTPErrorProcessor(),
        HTTPSHandler(),
    ):
        opener.add_handler(handler)
    return opener
