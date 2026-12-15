# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import threading
from http.server import (
    BaseHTTPRequestHandler,
    ThreadingHTTPServer,
)
from html.parser import HTMLParser
import mimetypes
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit
import socket
import http.client

from garlicsmtp.core.service import Service

_ALLOWED_HTML_TAGS = frozenset({
    "html",
    "head",
    "body",
    "title",
    "meta",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "p",
    "br",
    "strong",
    "em",
    "ul",
    "ol",
    "li",
})

_VOID_HTML_TAGS = frozenset({
    "br",
    "meta",
})

_INLINE_TAGS = frozenset({"strong", "em", "br"})

_ALLOWED_CHILDREN = {
    "html": frozenset({"head", "body"}),
    "head": frozenset({"title", "meta"}),
    "body": frozenset({
        "h1", "h2", "h3", "h4", "h5", "h6",
        "p", "ul", "ol", "strong", "em", "br",
    }),
    "ul": frozenset({"li"}),
    "ol": frozenset({"li"}),
    "li": frozenset({
        "p", "ul", "ol", "strong", "em", "br",
    }),
    "p": _INLINE_TAGS,
    "h1": _INLINE_TAGS,
    "h2": _INLINE_TAGS,
    "h3": _INLINE_TAGS,
    "h4": _INLINE_TAGS,
    "h5": _INLINE_TAGS,
    "h6": _INLINE_TAGS,
    "strong": _INLINE_TAGS,
    "em": _INLINE_TAGS,
    "title": frozenset(),
    "meta": frozenset(),
    "br": frozenset(),
}

_TEXT_ALLOWED_TAGS = frozenset({
    "body",
    "title",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "p",
    "li",
    "strong",
    "em",
})

_MAX_CUSTOM_HTML_BYTES = 256 * 1024
_MAX_WEBSITE_FILE_BYTES = 2 * 1024 * 1024

def _resolve_website_file(
    website_root: Path,
    path: str | Path,
) -> Path | None:
    try:
        resolved_path = Path(path).resolve(
            strict=True
        )

        if not resolved_path.is_relative_to(
            website_root
        ):
            return None

        if not resolved_path.is_file():
            return None

        return resolved_path

    except (OSError, RuntimeError, ValueError):
        return None

def _read_limited_website_file(
    path: str | Path,
) -> bytes | None:
    try:
        with open(path, "rb") as website_file:
            body = website_file.read(
                _MAX_WEBSITE_FILE_BYTES + 1
            )

    except OSError:
        return None

    if len(body) > _MAX_WEBSITE_FILE_BYTES:
        return None

    return body

class _SafeHtmlValidator(HTMLParser):

    def __init__(self) -> None:
        super().__init__()
        self.has_invalid_markup = False
        self._open_tags: list[str] = []
        self._root_seen = False
        self._root_closed = False
        self._head_seen = False
        self._body_seen = False

    def handle_starttag(self, tag: str, attrs) -> None:
        tag = tag.lower()

        parent = self._open_tags[-1] if self._open_tags else None

        if tag not in _ALLOWED_HTML_TAGS:
            self.has_invalid_markup = True
            return

        if tag != "html":
            if parent is None or tag not in _ALLOWED_CHILDREN.get(parent, frozenset()):
                self.has_invalid_markup = True

        for name, value in attrs:
            attribute = name.lower()

            if attribute.startswith("on"):
                self.has_invalid_markup = True
                continue

            if (
                attribute in {"href", "src", "action", "formaction"}
                and value is not None
                and value.strip().lower().startswith("javascript:")
            ):
                self.has_invalid_markup = True
                continue

            if tag == "meta":
                if (
                    attribute != "charset"
                    or value is None
                    or value.lower() != "utf-8"
                ):
                    self.has_invalid_markup = True
            else:
                self.has_invalid_markup = True

        parent = self._open_tags[-1] if self._open_tags else None

        if tag == "head":
            if parent != "html" or self._head_seen or self._body_seen:
                self.has_invalid_markup = True
            self._head_seen = True

        elif tag == "body":
            if parent != "html" or self._body_seen:
                self.has_invalid_markup = True
            self._body_seen = True

        if tag == "html":
            if self._root_seen or self._open_tags:
                self.has_invalid_markup = True
            self._root_seen = True

        elif not self._open_tags or self._root_closed:
            self.has_invalid_markup = True

        # Importante: FUORI dal ciclo degli attributi.
        if tag not in _VOID_HTML_TAGS:
            self._open_tags.append(tag)

    def handle_startendtag(self, tag: str, attrs) -> None:
        tag = tag.lower()

        if tag not in _VOID_HTML_TAGS:
            self.has_invalid_markup = True
            return

        self.handle_starttag(tag, attrs)

    def handle_comment(self, data: str) -> None:
        self.has_invalid_markup = True

    def handle_decl(self, decl: str) -> None:
        if decl.strip().lower() != "doctype html":
            self.has_invalid_markup = True

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()

        if not self._open_tags or self._open_tags[-1] != tag:
            self.has_invalid_markup = True
            return

        self._open_tags.pop()

        if tag == "html":
            self._root_closed = True


    def handle_pi(self, data: str) -> None:
        self.has_invalid_markup = True


    def validate_complete(self) -> None:
        # Conserva gli eventuali frammenti non analizzati.
        pending_data = self.rawdata

        self.close()

        if not self._root_seen or not self._root_closed:
            self.has_invalid_markup = True

        if self._open_tags:
            self.has_invalid_markup = True

        if pending_data or self.rawdata:
            self.has_invalid_markup = True

    def handle_data(self, data: str) -> None:
        if not data.strip():
            return

        if not self._open_tags:
            self.has_invalid_markup = True
            return

        parent = self._open_tags[-1]

        if parent not in _TEXT_ALLOWED_TAGS:
            self.has_invalid_markup = True
            return

        if parent == "title" and ("<" in data or ">" in data):
            self.has_invalid_markup = True

class _BoundedThreadingHTTPServer(ThreadingHTTPServer):

    MAX_CONNECTIONS = 32
    SOCKET_IDLE_TIMEOUT = 30.0
    MAX_CONNECTION_DURATION = 120.0
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)

        self._connection_slots = threading.BoundedSemaphore(
            self.MAX_CONNECTIONS
        )
        self._active_connections = set()
        self._active_connections_lock = threading.Lock()

    def process_request(
        self,
        request,
        client_address,
    ) -> None:
        if not self._connection_slots.acquire(blocking=False):
            self.shutdown_request(request)
            return

        try:
            request.settimeout(self.SOCKET_IDLE_TIMEOUT)

            with self._active_connections_lock:
                self._active_connections.add(request)

            super().process_request(
                request,
                client_address,
            )

        except BaseException:
            with self._active_connections_lock:
                self._active_connections.discard(request)

            self._connection_slots.release()
            raise

    @staticmethod
    def _expire_connection(request) -> None:
        try:
            request.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

    def process_request_thread(
        self,
        request,
        client_address,
    ) -> None:
        timer = None
        timer_started = False

        try:
            try:
                timer = threading.Timer(
                    self.MAX_CONNECTION_DURATION,
                    self._expire_connection,
                    args=(request,),
                )

                timer.daemon = True
                timer.start()
                timer_started = True

            except BaseException:
                self.shutdown_request(request)
                raise

            super().process_request_thread(
                request,
                client_address,
            )

        finally:
            try:
                if timer is not None:
                    timer.cancel()

                    if timer_started:
                        timer.join()
            finally:
                with self._active_connections_lock:
                    self._active_connections.discard(request)

                self._connection_slots.release()
    def close_active_connections(self) -> None:
        with self._active_connections_lock:
            connections = tuple(
                self._active_connections
            )

        for request in connections:
            self._expire_connection(request)

class _LimitedHTTPHeaderReader:

    def __init__(
        self,
        stream,
        max_line_size: int,
        max_total_size: int,
    ) -> None:
        self._stream = stream
        self._max_line_size = max_line_size
        self._max_total_size = max_total_size
        self._total_size = 0

    def readline(self, size: int = -1) -> bytes:
        remaining = (
            self._max_total_size - self._total_size
        )

        read_limit = min(
            self._max_line_size + 1,
            remaining + 1,
        )

        if size >= 0:
            read_limit = min(read_limit, size)

        line = self._stream.readline(read_limit)

        if len(line) > self._max_line_size:
            raise http.client.LineTooLong(
                "HTTP header line"
            )

        self._total_size += len(line)

        if self._total_size > self._max_total_size:
            raise http.client.HTTPException(
                "HTTP headers exceed total size limit"
            )

        return line

class _PresenceRequestHandler(
    BaseHTTPRequestHandler
):

    MAX_REQUEST_LINE_SIZE = 8 * 1024
    MAX_HEADER_LINE_SIZE = 8 * 1024
    MAX_TOTAL_HEADERS_SIZE = 32 * 1024

    def version_string(self) -> str:
        return "GarlicSMTP"

    def handle_one_request(self) -> None:
        try:
            self.raw_requestline = self.rfile.readline(
                self.MAX_REQUEST_LINE_SIZE + 1
            )

            if (
                len(self.raw_requestline)
                > self.MAX_REQUEST_LINE_SIZE
            ):
                self.requestline = ""
                self.request_version = ""
                self.command = ""
                self.close_connection = True

                self.send_error(414)
                return

            if not self.raw_requestline:
                self.close_connection = True
                return

            if not self.parse_request():
                return

            method_name = "do_" + self.command

            if not hasattr(self, method_name):
                self.send_error(
                    501,
                    "Unsupported method (%r)"
                    % self.command,
                )
                return

            method = getattr(self, method_name)
            method()

            self.wfile.flush()

        except TimeoutError as exc:
            self.log_error(
                "Request timed out: %r",
                exc,
            )
            self.close_connection = True
            return

        except (
            BrokenPipeError,
            ConnectionResetError,
            ConnectionAbortedError,
        ):
            self.close_connection = True
            return        

    def parse_request(self) -> bool:
        original_stream = self.rfile

        self.rfile = _LimitedHTTPHeaderReader(
            original_stream,
            self.MAX_HEADER_LINE_SIZE,
            self.MAX_TOTAL_HEADERS_SIZE,
        )

        try:
            parsed = super().parse_request()

        finally:
            self.rfile = original_stream

        if not parsed:
            return False

        if self.headers.defects:
            self.close_connection = True
            self.send_error(400)
            return False

        if self.headers.get_all("Transfer-Encoding") is not None:
            self.close_connection = True
            self.send_error(400)
            return False

        content_lengths = self.headers.get_all(
            "Content-Length",
            [],
        )

        if len(content_lengths) > 1:
            self.close_connection = True
            self.send_error(400)
            return False

        if content_lengths:
            value = content_lengths[0].strip(" \t")

            if (
                not value
                or not value.isascii()
                or not value.isdecimal()
            ):
                self.close_connection = True
                self.send_error(400)
                return False

            if value.strip("0"):
                self.close_connection = True
                self.send_error(413)
                return False

        if self.headers.get_all("Expect") is not None:
            self.close_connection = True
            self.send_error(417)
            return False

        return True

    def do_GET(self) -> None:
        if self.path == "/health":
            body = b"OK"
            content_type = "text/plain; charset=utf-8"

        elif self.path == "/":
            service = self.server

            
            if service.website_enabled:
                website_root = service.website_root
                website_index_path = (
                    service.website_index_path
                )

                if (
                    website_root is None
                    or website_index_path is None
                ):
                    self.send_error(404)
                    return

                requested_file = _resolve_website_file(
                    website_root,
                    website_index_path,
                )

                if requested_file is None:
                    self.send_error(404)
                    return

                body = _read_limited_website_file(
                    requested_file
                )

                if body is None:
                    self.send_error(503)
                    return
            elif (
                service.custom_page_enabled
                and service.custom_html is not None
            ):
                body = service.custom_html.encode("utf-8")
            else:
                body = (
                    b"<!DOCTYPE html>\n"
                    b'<html lang="en">\n'
                    b"<head>\n"
                    b'  <meta charset="utf-8">\n'
                    b"  <title>GarlicSMTP</title>\n"
                    b"</head>\n"
                    b"<body>\n"
                    b"  <h1>GarlicSMTP</h1>\n"
                    b"  <p>Onion Service Online</p>\n"
                    b"</body>\n"
                    b"</html>\n"
                )


            content_type = "text/html; charset=utf-8"

        
        elif getattr(self.server, "website_enabled", False):
            website_index_path = self.server.website_index_path

            if website_index_path is None:
                self.send_error(404)
                return

            website_root = self.server.website_root

            if website_root is None:
                self.send_error(404)
                return

            try:
                encoded_path = urlsplit(self.path).path

                if re.search(
                    r"%(?![0-9A-Fa-f]{2})",
                    encoded_path,
                ):
                    self.send_error(400)
                    return

                request_path = unquote(
                    encoded_path,
                    encoding="utf-8",
                    errors="strict",
                )

            except ValueError:
                self.send_error(400)
                return

            if (
                "\x00" in request_path
                or "\\" in request_path
                or any(
                    part in (".", "..")
                    for part in request_path.split("/")
                )
            ):
                self.send_error(404)
                return

            relative_path = request_path.lstrip("/")

            requested_file = _resolve_website_file(
                website_root,
                website_root / relative_path,
            )

            if requested_file is None:
                self.send_error(404)
                return

            body = _read_limited_website_file(
                requested_file
            )

            if body is None:
                self.send_error(503)
                return
            content_type = (
                mimetypes.guess_type(requested_file.name)[0]
                or "application/octet-stream"
            )

        else:
            self.send_error(404)
            return

        self.send_response(200)

        self.send_header(
            "Content-Type",
            content_type,
        )
        self.send_header(
            "Content-Length",
            str(len(body)),
        )
        
        if getattr(self.server, "website_enabled", False):
            content_security_policy = (
                "default-src 'none'; "
                "script-src 'self' 'unsafe-inline'; "
                "style-src 'self' 'unsafe-inline'; "
                "img-src 'self'; "
                "connect-src 'none'; "
                "font-src 'self'; "
                "object-src 'none'; "
                "frame-src 'none'; "
                "form-action 'none'; "
                "base-uri 'none'"
            )
        else:
            content_security_policy = (
                "default-src 'none'; "
                "script-src 'none'; "
                "style-src 'none'; "
                "img-src 'none'; "
                "connect-src 'none'; "
                "font-src 'none'; "
                "object-src 'none'; "
                "frame-src 'none'; "
                "form-action 'none'; "
                "base-uri 'none'"
            )

        self.send_header(
            "Content-Security-Policy",
            content_security_policy,
        )

        self.end_headers()
        self.wfile.write(body)

    def log_message(
        self,
        format: str,
        *args,
    ) -> None:
        # Evita log di richieste e indirizzi.
        pass


class OnionPresenceHttpService(Service):

    def __init__(
        self,
        *,
        host: str = "127.0.0.1",
        port: int = 8080,
        custom_html: str | None = None,
        custom_page_enabled: bool = False,
        website_enabled: bool = False,
        website_index_path: str | None = None,
    ) -> None:
        if host != "127.0.0.1":
            raise ValueError(
                "Onion Presence HTTP must bind "
                "to 127.0.0.1"
            )

        self.host = host
        self.port = port
        self.running = False
        
        if website_enabled:
            if (
                not website_index_path
                or not Path(website_index_path).is_file()
            ):
                raise ValueError(
                    "Website index must be an existing file"
                )

        self.website_enabled = website_enabled
        self.website_index_path = website_index_path

        self._website_root = (
            Path(website_index_path).absolute().parent.resolve()
            if website_enabled
            else None
        )

        if custom_page_enabled and custom_html is not None:
            if len(custom_html.encode("utf-8")) > _MAX_CUSTOM_HTML_BYTES:
                raise ValueError(
                    "Custom Onion HTML exceeds the maximum size of 256 KiB"
                )

            validator = _SafeHtmlValidator()
            validator.feed(custom_html)
            validator.validate_complete()

            if validator.has_invalid_markup:
                raise ValueError(
                    "Custom Onion HTML contains disallowed or malformed markup"
                )
        self.custom_html = custom_html
        self.custom_page_enabled = custom_page_enabled

        self._server: (
            _BoundedThreadingHTTPServer | None
        ) = None

        self._thread: (
            threading.Thread | None
        ) = None

    def configure_website(
        self,
        *,
        enabled: bool,
        index_path: str | None,
    ) -> None:
        if self.running:
            raise RuntimeError(
                "Cannot configure Onion website "
                "while the HTTP service is running"
            )

        if type(enabled) is not bool:
            raise TypeError(
                "Website enabled must be a boolean"
            )

        if index_path is not None and not isinstance(
            index_path, str
        ):
            raise TypeError(
                "Website index path must be a string or None"
            )

        if enabled:
            if (
                not index_path
                or not Path(index_path).is_file()
            ):
                raise ValueError(
                    "Website index must be an existing file"
                )

        website_root = (
            Path(index_path).absolute().parent.resolve()
            if enabled
            else None
        )

        self.website_index_path = index_path
        self.website_enabled = enabled
        self._website_root = website_root

    def start(self) -> None:
        if self.running:
            return

        server = _BoundedThreadingHTTPServer(
            (self.host, self.port),
            _PresenceRequestHandler,
        )
        server.custom_html = self.custom_html
        server.custom_page_enabled = self.custom_page_enabled
        server.website_enabled = self.website_enabled
        server.website_index_path = self.website_index_path
        server.website_root = self._website_root

        server.daemon_threads = True

        thread = threading.Thread(
            target=server.serve_forever,
            daemon=True,
            name="garlicsmtp-onion-presence-http",
        )

        self.port = server.server_address[1]
        self._server = server
        self._thread = thread

        try:
            thread.start()
        except Exception:
            server.server_close()
            self._server = None
            self._thread = None
            raise

        self.running = True

    def stop(self) -> None:
        if not self.running:
            return

        server = self._server
        thread = self._thread

        if server is not None:
            server.shutdown()
            server.close_active_connections()
            server.server_close()

        if thread is not None:
            thread.join(timeout=3)

        self._server = None
        self._thread = None
        self.running = False
