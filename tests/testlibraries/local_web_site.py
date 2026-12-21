# SPDX-FileCopyrightText: Copyright (c) 2026 Master
# SPDX-License-Identifier: MIT
"""Web site running on the local machine, to test requests without mocking HTTP clients."""

from dataclasses import dataclass
from dataclasses import field
from http import HTTPStatus
from threading import Thread
from typing import TYPE_CHECKING
from typing import Self
from wsgiref.simple_server import make_server

if TYPE_CHECKING:
    from wsgiref.types import StartResponse
    from wsgiref.types import WSGIEnvironment


@dataclass
class Page:
    body: str = ""
    status: HTTPStatus = HTTPStatus.OK
    headers: dict[str, str] = field(default_factory=dict)


class LocalWebSite:
    """Serves registered pages, and responds 404 for the others."""

    def __init__(self) -> None:
        self.pages: dict[str, Page] = {}
        self.server = make_server("127.0.0.1", 0, self.respond)
        self.base_url = f"http://127.0.0.1:{self.server.server_port}"
        self.thread = Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.01})

    def __enter__(self) -> Self:
        self.thread.start()
        return self

    def __exit__(self, *_args: object) -> None:
        self.server.shutdown()
        self.thread.join()
        self.server.server_close()

    def respond(self, environ: WSGIEnvironment, start_response: StartResponse) -> list[bytes]:
        """Respond to the request as WSGI application."""
        query = environ["QUERY_STRING"]
        url = f"{environ['PATH_INFO']}?{query}" if query else environ["PATH_INFO"]
        page = self.pages.get(url, Page(status=HTTPStatus.NOT_FOUND))
        headers = {"Content-Type": "text/html; charset=utf-8", **page.headers}
        start_response(f"{page.status.value} {page.status.phrase}", list(headers.items()))
        return [page.body.encode()]
