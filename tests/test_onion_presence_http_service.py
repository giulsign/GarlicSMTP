# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import http.client
import pytest

from garlicsmtp.application.onion_presence_http_service import (
    OnionPresenceHttpService,
)


def test_onion_presence_http_service_health_and_shutdown():
    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
    )

    assert service.host == "127.0.0.1"

    service.start()

    try:
        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request(
                "GET",
                "/health",
            )

            response = connection.getresponse()

            assert response.status == 200
            assert response.read() == b"OK"
        finally:
            connection.close()

    finally:
        service.stop()

    assert service.running is False


def test_onion_presence_http_service_serves_default_page():
    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
    )

    service.start()

    try:
        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", "/")
            response = connection.getresponse()
            body = response.read()

            assert response.status == 200
            assert (
                response.getheader("Content-Type")
                == "text/html; charset=utf-8"
            )
            assert b"GarlicSMTP" in body
            assert b"Onion Service Online" in body
        finally:
            connection.close()

    finally:
        service.stop()


def test_onion_presence_http_service_releases_port_on_stop():
    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
    )

    service.start()
    assigned_port = service.port

    service.stop()

    assert service.running is False

    replacement = OnionPresenceHttpService(
        host="127.0.0.1",
        port=assigned_port,
    )

    replacement.start()

    try:
        connection = http.client.HTTPConnection(
            "127.0.0.1",
            assigned_port,
            timeout=2,
        )

        try:
            connection.request("GET", "/health")
            response = connection.getresponse()

            assert response.status == 200
            assert response.read() == b"OK"
        finally:
            connection.close()

    finally:
        replacement.stop()


def test_onion_presence_http_service_can_restart():
    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
    )

    try:
        service.start()

        assert service.running is True

        first_port = service.port

        service.stop()

        assert service.running is False

        service.start()

        assert service.running is True
        assert service.port == first_port

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", "/health")
            response = connection.getresponse()

            assert response.status == 200
            assert response.read() == b"OK"
        finally:
            connection.close()

    finally:
        service.stop()

    assert service.running is False


def test_onion_presence_http_service_requires_opt_in_for_custom_page():
    custom_html = (
        "<!DOCTYPE html>"
        "<html><head><title>Personal Page</title></head>"
        "<body><h1>My Onion Page</h1></body></html>"
    )

    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
        custom_html=custom_html,
        custom_page_enabled=False,
    )

    service.start()

    try:
        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", "/")
            response = connection.getresponse()
            body = response.read()

            assert response.status == 200
            assert b"GarlicSMTP" in body
            assert b"My Onion Page" not in body
        finally:
            connection.close()

    finally:
        service.stop()


def test_onion_presence_http_service_serves_custom_page_when_enabled():
    custom_html = (
        "<!DOCTYPE html>"
        "<html><head><title>Personal Page</title></head>"
        "<body><h1>My Onion Page</h1></body></html>"
    )

    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
        custom_html=custom_html,
        custom_page_enabled=True,
    )

    service.start()

    try:
        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", "/")
            response = connection.getresponse()
            body = response.read()

            assert response.status == 200
            assert (
                response.getheader("Content-Type")
                == "text/html; charset=utf-8"
            )
            assert body == custom_html.encode("utf-8")
        finally:
            connection.close()

    finally:
        service.stop()



def test_onion_presence_http_service_rejects_script_in_custom_page():
    with pytest.raises(ValueError):
        OnionPresenceHttpService(
            host="127.0.0.1",
            port=0,
            custom_html=(
                "<html><body>"
                "<script>alert('hello')</script>"
                "</body></html>"
            ),
            custom_page_enabled=True,
        )


def test_onion_presence_http_service_rejects_event_handlers():
    with pytest.raises(ValueError):
        OnionPresenceHttpService(
            host="127.0.0.1",
            port=0,
            custom_html=(
                "<html><body>"
                '<img src="invalid" onerror="alert(1)">'
                "</body></html>"
            ),
            custom_page_enabled=True,
        )


def test_onion_presence_http_service_rejects_javascript_urls():
    with pytest.raises(ValueError):
        OnionPresenceHttpService(
            host="127.0.0.1",
            port=0,
            custom_html=(
                "<html><body>"
                '<a href="javascript:alert(1)">Apri</a>'
                "</body></html>"
            ),
            custom_page_enabled=True,
        )


def test_onion_presence_http_service_rejects_iframe():
    with pytest.raises(ValueError):
        OnionPresenceHttpService(
            host="127.0.0.1",
            port=0,
            custom_html=(
                "<html><body>"
                '<iframe src="https://example.com"></iframe>'
                "</body></html>"
            ),
            custom_page_enabled=True,
        )


def test_onion_presence_http_service_rejects_meta_refresh():
    with pytest.raises(ValueError):
        OnionPresenceHttpService(
            host="127.0.0.1",
            port=0,
            custom_html=(
                "<html><head>"
                '<meta http-equiv="refresh" '
                'content="0;url=https://example.com">'
                "</head><body><h1>Hello</h1></body></html>"
            ),
            custom_page_enabled=True,
        )


def test_onion_presence_http_service_accepts_meta_charset():
    custom_html = (
        "<html>"
        "<head>"
        '<meta charset="utf-8">'
        "<title>La mia pagina Onion</title>"
        "</head>"
        "<body>"
        "<h1>Benvenuti</h1>"
        "<p>Questa è una pagina statica.</p>"
        "</body>"
        "</html>"
    )

    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
        custom_html=custom_html,
        custom_page_enabled=True,
    )

    try:
        service.start()

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )
        try:
            connection.request("GET", "/")
            response = connection.getresponse()
            body = response.read()
        finally:
            connection.close()

        assert response.status == 200
        assert body == custom_html.encode("utf-8")
    finally:
        service.stop()


def test_onion_presence_http_service_sets_restrictive_csp():
    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
    )

    try:
        service.start()

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )
        try:
            connection.request("GET", "/")
            response = connection.getresponse()
            response.read()

            assert response.status == 200
            assert response.getheader("Content-Security-Policy") == (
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
        finally:
            connection.close()
    finally:
        service.stop()


def test_onion_presence_http_service_sets_csp_on_custom_page():
    custom_html = "<html><body><h1>Pagina personale</h1></body></html>"

    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
        custom_html=custom_html,
        custom_page_enabled=True,
    )

    try:
        service.start()

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )
        try:
            connection.request("GET", "/")
            response = connection.getresponse()
            body = response.read()

            assert response.status == 200
            assert body == custom_html.encode("utf-8")
            assert response.getheader("Content-Security-Policy") == (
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
        finally:
            connection.close()
    finally:
        service.stop()


def test_onion_presence_http_service_rejects_html_comments():
    with pytest.raises(ValueError):
        OnionPresenceHttpService(
            host="127.0.0.1",
            port=0,
            custom_html=(
                "<html><body>"
                "<!-- <script>alert(1)</script> -->"
                "<h1>Benvenuti</h1>"
                "</body></html>"
            ),
            custom_page_enabled=True,
        )


def test_onion_presence_http_service_rejects_non_html5_doctype():
    with pytest.raises(ValueError):
        OnionPresenceHttpService(
            host="127.0.0.1",
            port=0,
            custom_html=(
                '<!DOCTYPE html SYSTEM "https://example.com/external.dtd">'
                "<html><body>"
                "<h1>Benvenuti</h1>"
                "</body></html>"
            ),
            custom_page_enabled=True,
        )


@pytest.mark.parametrize(
    "custom_html",
    [
        "<html><body><h1>Pagina incompleta",
        "<html><body><p>Test</p></body></html><script",
        "<html><body><?processing instruction?></body></html>",
    ],
    ids=[
        "unclosed-tags",
        "incomplete-script-tag",
        "processing-instruction",
    ],
)
def test_onion_presence_http_service_rejects_malformed_html(custom_html):
    with pytest.raises(ValueError):
        OnionPresenceHttpService(
            host="127.0.0.1",
            port=0,
            custom_html=custom_html,
            custom_page_enabled=True,
        )


@pytest.mark.parametrize(
    "custom_html",
    [
        "<html><body><h1>Uno</h1></body></html>"
        "<html><body><h1>Due</h1></body></html>",
        "<html><body/><h1>Fuori dal body</h1></html>",
        "<html><body><h1>Test</h1></body></html>"
        "<p>Fuori dal documento</p>",
    ],
    ids=[
        "duplicate-html-root",
        "self-closing-body",
        "content-after-html",
    ],
)
def test_onion_presence_http_service_rejects_invalid_document_structure(
    custom_html,
):
    with pytest.raises(ValueError):
        OnionPresenceHttpService(
            host="127.0.0.1",
            port=0,
            custom_html=custom_html,
            custom_page_enabled=True,
        )


@pytest.mark.parametrize(
    "custom_html",
    [
        "<html><body><h1>Pagina</h1></body></html>TESTO",
        "<html><h1>Fuori dal body</h1><body></body></html>",
        "<html><body><p>Uno</p></body>"
        "<body><p>Due</p></body></html>",
    ],
    ids=[
        "text-after-html",
        "heading-outside-body",
        "duplicate-body",
    ],
)
def test_onion_presence_http_service_rejects_invalid_body_structure(
    custom_html,
):
    with pytest.raises(ValueError):
        OnionPresenceHttpService(
            host="127.0.0.1",
            port=0,
            custom_html=custom_html,
            custom_page_enabled=True,
        )


@pytest.mark.parametrize(
    "custom_html",
    [
        "<html><body><li>Elemento isolato</li></body></html>",
        "<html><head><title><strong>Titolo</strong></title></head>"
        "<body><h1>Pagina</h1></body></html>",
        "<html><head><p>Testo nel head</p></head>"
        "<body><h1>Pagina</h1></body></html>",
    ],
    ids=[
        "li-outside-list",
        "element-inside-title",
        "paragraph-inside-head",
    ],
)
def test_onion_presence_http_service_rejects_invalid_tag_nesting(
    custom_html,
):
    with pytest.raises(ValueError):
        OnionPresenceHttpService(
            host="127.0.0.1",
            port=0,
            custom_html=custom_html,
            custom_page_enabled=True,
        )


@pytest.mark.parametrize(
    "custom_html",
    [
        (
            "<!DOCTYPE html>"
            "<html><body>"
            "<ul><li><strong>Primo</strong></li>"
            "<li><em>Secondo</em></li></ul>"
            "</body></html>"
        ),
        (
            "<html><body>"
            "<h1>Titolo</h1>"
            "<p>Testo con <strong>grassetto</strong> "
            "ed <em>enfasi</em>.</p>"
            "</body></html>"
        ),
        (
            "<html><head>"
            '<meta charset="utf-8">'
            "<title>Pagina personale</title>"
            "</head><body>"
            "<h1>Benvenuti</h1>"
            "<p>Prima riga<br>Seconda riga</p>"
            "</body></html>"
        ),
    ],
    ids=[
        "valid-list",
        "valid-inline-formatting",
        "valid-head-and-void-elements",
    ],
)
def test_onion_presence_http_service_accepts_valid_html_nesting(
    custom_html,
):
    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
        custom_html=custom_html,
        custom_page_enabled=True,
    )

    try:
        service.start()

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )
        try:
            connection.request("GET", "/")
            response = connection.getresponse()
            body = response.read()

            assert response.status == 200
            assert body == custom_html.encode("utf-8")
        finally:
            connection.close()
    finally:
        service.stop()


@pytest.mark.parametrize(
    "custom_html",
    [
        (
            "<html><body>"
            "<ul><p>Elemento senza li</p></ul>"
            "</body></html>"
        ),
        (
            "<html><body>"
            "<ul><li>Primo<li>Secondo</li></li></ul>"
            "</body></html>"
        ),
        (
            "<html><body>"
            "<p>Testo <h1>Titolo annidato</h1></p>"
            "</body></html>"
        ),
    ],
    ids=[
        "paragraph-directly-in-list",
        "li-directly-in-li",
        "heading-inside-paragraph",
    ],
)
def test_onion_presence_http_service_rejects_invalid_parent_child(
    custom_html,
):
    with pytest.raises(ValueError):
        OnionPresenceHttpService(
            host="127.0.0.1",
            port=0,
            custom_html=custom_html,
            custom_page_enabled=True,
        )


@pytest.mark.parametrize(
    "custom_html",
    [
        "<html><body><ul>Testo diretto</ul></body></html>",
        "<html><body><ol>Testo diretto</ol></body></html>",
        (
            "<html><head>Testo fuori dal titolo"
            "<title>Pagina</title></head>"
            "<body><h1>Benvenuti</h1></body></html>"
        ),
    ],
    ids=[
        "text-directly-in-ul",
        "text-directly-in-ol",
        "text-directly-in-head",
    ],
)
def test_onion_presence_http_service_rejects_text_in_containers(
    custom_html,
):
    with pytest.raises(ValueError):
        OnionPresenceHttpService(
            host="127.0.0.1",
            port=0,
            custom_html=custom_html,
            custom_page_enabled=True,
        )


@pytest.mark.parametrize(
    "custom_html",
    [
        (
            "<html><head>"
            "<title>Pagina &lt;privata&gt;</title>"
            "</head><body><h1>Benvenuti</h1></body></html>"
        ),
        (
            "<html><head>"
            "<title>Pagina &#60;privata&#62;</title>"
            "</head><body><h1>Benvenuti</h1></body></html>"
        ),
        (
            "<html><head><title>Pagina</title></head>"
            "<body><p>Tom &amp; Jerry</p></body></html>"
        ),
    ],
    ids=[
        "named-entities-in-title",
        "numeric-entities-in-title",
        "safe-entity-in-body",
    ],
)
def test_onion_presence_http_service_handles_html_entities(
    custom_html,
):
    should_reject = "privata" in custom_html

    if should_reject:
        with pytest.raises(ValueError):
            OnionPresenceHttpService(
                host="127.0.0.1",
                port=0,
                custom_html=custom_html,
                custom_page_enabled=True,
            )
    else:
        service = OnionPresenceHttpService(
            host="127.0.0.1",
            port=0,
            custom_html=custom_html,
            custom_page_enabled=True,
        )
        assert service.custom_html == custom_html


@pytest.mark.parametrize(
    ("custom_html", "enabled", "should_reject"),
    [
        (
            "<html><body><p>"
            + "A" * 262_144
            + "</p></body></html>",
            True,
            True,
        ),
        (
            "<html><body><p>"
            + "A" * 262_144
            + "</p></body></html>",
            False,
            False,
        ),
        (
            "<html><body><p>"
            + "é" * 140_000
            + "</p></body></html>",
            True,
            True,
        ),
    ],
    ids=[
        "oversized-enabled-page",
        "oversized-disabled-page",
        "utf8-byte-size",
    ],
)
def test_onion_presence_http_service_limits_custom_html_size(
    custom_html,
    enabled,
    should_reject,
):
    if should_reject:
        with pytest.raises(ValueError):
            OnionPresenceHttpService(
                host="127.0.0.1",
                port=0,
                custom_html=custom_html,
                custom_page_enabled=enabled,
            )
    else:
        service = OnionPresenceHttpService(
            host="127.0.0.1",
            port=0,
            custom_html=custom_html,
            custom_page_enabled=enabled,
        )
        assert service.custom_html == custom_html


@pytest.mark.parametrize(
    ("offset", "character", "should_reject"),
    [
        (-1, "A", False),
        (0, "A", False),
        (1, "A", True),
        (0, "é", False),
    ],
    ids=[
        "one-byte-below-limit",
        "exactly-at-limit",
        "one-byte-above-limit",
        "multibyte-at-limit",
    ],
)

def test_onion_presence_http_service_custom_html_size_boundaries(
    offset,
    character,
    should_reject,
):
    prefix = "<html><body><p>"
    suffix = "</p></body></html>"
    wrapper_bytes = len((prefix + suffix).encode("utf-8"))
    target_bytes = 262_144 + offset
    content_bytes = target_bytes - wrapper_bytes

    character_bytes = len(character.encode("utf-8"))
    count, remainder = divmod(content_bytes, character_bytes)

    content = character * count + "A" * remainder

    custom_html = prefix + content + suffix

    assert len(custom_html.encode("utf-8")) == target_bytes

    if should_reject:
        with pytest.raises(ValueError):
            OnionPresenceHttpService(
                host="127.0.0.1",
                port=0,
                custom_html=custom_html,
                custom_page_enabled=True,
            )
    else:
        OnionPresenceHttpService(
            host="127.0.0.1",
            port=0,
            custom_html=custom_html,
            custom_page_enabled=True,
        )



def test_onion_presence_http_service_website_overrides_custom_page(
    tmp_path,
):
    website_index = tmp_path / "index.html"
    website_html = (
        "<!DOCTYPE html>"
        "<html><body>"
        "<script src='app.js'></script>"
        "<h1>My Website</h1>"
        "</body></html>"
    )
    website_index.write_text(
        website_html,
        encoding="utf-8",
    )

    custom_html = (
        "<html><body>"
        "<h1>My Custom Presence</h1>"
        "</body></html>"
    )

    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
        custom_html=custom_html,
        custom_page_enabled=True,
        website_enabled=True,
        website_index_path=str(website_index),
    )

    try:
        service.start()

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", "/")
            response = connection.getresponse()
            body = response.read()
        finally:
            connection.close()

        assert response.status == 200
        assert body == website_html.encode("utf-8")
        assert b"My Custom Presence" not in body
        assert b"Onion Service Online" not in body
    finally:
        service.stop()



def test_onion_presence_http_service_serves_website_css(
    tmp_path,
):
    website_index = tmp_path / "index.html"
    website_index.write_text(
        '<html><head><link rel="stylesheet" href="css/style.css">'
        '</head><body><h1>Website</h1></body></html>',
        encoding="utf-8",
    )

    css_dir = tmp_path / "css"
    css_dir.mkdir()

    css_content = b"body { color: red; }\n"
    (css_dir / "style.css").write_bytes(css_content)

    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
        website_enabled=True,
        website_index_path=str(website_index),
    )

    try:
        service.start()

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", "/css/style.css")
            response = connection.getresponse()
            body = response.read()
        finally:
            connection.close()

        assert response.status == 200
        assert response.getheader("Content-Type") == "text/css"
        assert body == css_content
    finally:
        service.stop()



def test_onion_presence_http_service_blocks_website_path_traversal(
    tmp_path,
):
    website_root = tmp_path / "website"
    website_root.mkdir()

    website_index = website_root / "index.html"
    website_index.write_text(
        "<html><body>Website</body></html>",
        encoding="utf-8",
    )

    secret_content = b"PRIVATE_DATA_DO_NOT_EXPOSE"
    (tmp_path / "secret.txt").write_bytes(secret_content)

    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
        website_enabled=True,
        website_index_path=str(website_index),
    )

    try:
        service.start()

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request(
                "GET",
                "/%2e%2e/secret.txt",
            )
            response = connection.getresponse()
            body = response.read()
        finally:
            connection.close()

        assert response.status == 404
        assert secret_content not in body
    finally:
        service.stop()



def test_onion_presence_http_service_blocks_website_symlink_escape(
    tmp_path,
):
    website_root = tmp_path / "website"
    website_root.mkdir()

    website_index = website_root / "index.html"
    website_index.write_text(
        "<html><body>Website</body></html>",
        encoding="utf-8",
    )

    secret_content = b"PRIVATE_SYMLINK_TARGET"
    secret_file = tmp_path / "secret.txt"
    secret_file.write_bytes(secret_content)

    symlink_path = website_root / "public.txt"
    symlink_path.symlink_to(secret_file)

    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
        website_enabled=True,
        website_index_path=str(website_index),
    )

    try:
        service.start()

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", "/public.txt")
            response = connection.getresponse()
            body = response.read()
        finally:
            connection.close()

        assert response.status == 404
        assert secret_content not in body
    finally:
        service.stop()



def test_onion_presence_http_service_website_uses_local_assets_csp(
    tmp_path,
):
    website_index = tmp_path / "index.html"
    website_index.write_text(
        "<html><body><h1>Website</h1></body></html>",
        encoding="utf-8",
    )

    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
        website_enabled=True,
        website_index_path=str(website_index),
    )

    try:
        service.start()

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", "/")
            response = connection.getresponse()
            response.read()

            csp = response.getheader(
                "Content-Security-Policy"
            )
        finally:
            connection.close()

        assert response.status == 200
        assert csp == (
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
    finally:
        service.stop()



def test_onion_presence_http_service_serves_website_javascript(
    tmp_path,
):
    website_index = tmp_path / "index.html"
    website_index.write_text(
        '<html><body><script src="js/app.js"></script></body></html>',
        encoding="utf-8",
    )

    js_dir = tmp_path / "js"
    js_dir.mkdir()

    javascript_content = b"console.log('GarlicSMTP website');\n"
    (js_dir / "app.js").write_bytes(javascript_content)

    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
        website_enabled=True,
        website_index_path=str(website_index),
    )

    try:
        service.start()

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", "/js/app.js")
            response = connection.getresponse()
            body = response.read()
        finally:
            connection.close()

        assert response.status == 200
        assert response.getheader("Content-Type") in (
            "text/javascript",
            "application/javascript",
        )
        assert body == javascript_content
    finally:
        service.stop()



def test_onion_presence_http_service_rejects_missing_website_index(
    tmp_path,
):
    missing_index = tmp_path / "missing" / "index.html"

    with pytest.raises(ValueError, match="Website index"):
        OnionPresenceHttpService(
            host="127.0.0.1",
            port=0,
            website_enabled=True,
            website_index_path=str(missing_index),
        )



def test_onion_presence_http_service_rejects_website_directory_as_index(
    tmp_path,
):
    website_directory = tmp_path / "website"
    website_directory.mkdir()

    with pytest.raises(ValueError, match="Website index"):
        OnionPresenceHttpService(
            host="127.0.0.1",
            port=0,
            website_enabled=True,
            website_index_path=str(website_directory),
        )


@pytest.mark.parametrize(
    "host",
    [
        "0.0.0.0",
        "::",
        "::1",
        "localhost",
        "192.168.1.100",
        "127.0.0.2",
        "",
    ],
    ids=[
        "all-ipv4-interfaces",
        "all-ipv6-interfaces",
        "ipv6-loopback",
        "hostname",
        "lan-address",
        "alternative-loopback",
        "empty-host",
    ],
)
def test_onion_presence_http_service_rejects_noncanonical_host(
    host,
):
    with pytest.raises(
        ValueError,
        match="must bind to 127.0.0.1",
    ):
        OnionPresenceHttpService(
            host=host,
            port=0,
        )


def test_onion_presence_http_server_limits_concurrent_connections():
    from unittest.mock import Mock, patch
    from http.server import ThreadingHTTPServer

    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
    )

    service.start()

    try:
        server = service._server

        with patch.object(
            ThreadingHTTPServer,
            "process_request",
        ) as process_request:

            for index in range(32):
                server.process_request(
                    Mock(),
                    ("127.0.0.1", 10000 + index),
                )

            assert process_request.call_count == 32

            rejected_socket = Mock()

            server.process_request(
                rejected_socket,
                ("127.0.0.1", 10032),
            )

            assert process_request.call_count == 32
            rejected_socket.close.assert_called_once()

    finally:
        service.stop()


def test_onion_presence_http_server_reuses_released_slot():
    from unittest.mock import Mock, patch
    from http.server import ThreadingHTTPServer

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        server = service._server
        requests = [Mock() for _ in range(32)]
        address = ("127.0.0.1", 10000)

        with (
            patch.object(
                ThreadingHTTPServer,
                "process_request",
            ) as process_request,
            patch.object(
                ThreadingHTTPServer,
                "process_request_thread",
            ),
        ):
            for request in requests:
                server.process_request(request, address)

            assert process_request.call_count == 32

            server.process_request_thread(
                requests[0],
                address,
            )

            replacement = Mock()

            server.process_request(
                replacement,
                address,
            )

            assert process_request.call_count == 33
            replacement.close.assert_not_called()

            rejected = Mock()

            server.process_request(rejected, address)

            assert process_request.call_count == 33
            rejected.close.assert_called_once()

    finally:
        service.stop()


def test_onion_presence_http_server_releases_slot_on_start_failure():
    from unittest.mock import Mock, patch
    from http.server import ThreadingHTTPServer

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        server = service._server
        address = ("127.0.0.1", 10000)

        with patch.object(
            ThreadingHTTPServer,
            "process_request",
            side_effect=RuntimeError("Thread start failed"),
        ):
            with pytest.raises(
                RuntimeError,
                match="Thread start failed",
            ):
                server.process_request(Mock(), address)

        with patch.object(
            ThreadingHTTPServer,
            "process_request",
        ) as process_request:
            for _ in range(32):
                server.process_request(Mock(), address)

            assert process_request.call_count == 32

            rejected = Mock()

            server.process_request(rejected, address)

            assert process_request.call_count == 32
            rejected.close.assert_called_once()

    finally:
        service.stop()


def test_onion_presence_http_server_releases_slot_on_worker_failure():
    from unittest.mock import Mock, patch
    from http.server import ThreadingHTTPServer

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        server = service._server
        address = ("127.0.0.1", 10000)
        request = Mock()

        with patch.object(
            ThreadingHTTPServer,
            "process_request",
        ) as process_request:

            server.process_request(request, address)

            with patch.object(
                ThreadingHTTPServer,
                "process_request_thread",
                side_effect=RuntimeError("Worker failed"),
            ):
                with pytest.raises(
                    RuntimeError,
                    match="Worker failed",
                ):
                    server.process_request_thread(
                        request,
                        address,
                    )

            process_request.reset_mock()

            for _ in range(32):
                server.process_request(Mock(), address)

            assert process_request.call_count == 32

            rejected = Mock()

            server.process_request(rejected, address)

            assert process_request.call_count == 32
            rejected.close.assert_called_once()

    finally:
        service.stop()


def test_onion_presence_http_server_admission_is_thread_safe():
    import threading
    from concurrent.futures import ThreadPoolExecutor
    from unittest.mock import Mock, patch
    from http.server import ThreadingHTTPServer

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        server = service._server
        address = ("127.0.0.1", 10000)

        with patch.object(
            ThreadingHTTPServer,
            "process_request",
        ) as process_request:

            for _ in range(31):
                server.process_request(Mock(), address)

            assert process_request.call_count == 31

            candidates = [Mock() for _ in range(8)]
            barrier = threading.Barrier(8)

            def submit_request(request):
                barrier.wait(timeout=5)
                server.process_request(request, address)

            with ThreadPoolExecutor(
                max_workers=8,
            ) as executor:
                list(
                    executor.map(
                        submit_request,
                        candidates,
                    )
                )

            assert process_request.call_count == 32

            accepted = [
                request
                for request in candidates
                if request.close.call_count == 0
            ]

            rejected = [
                request
                for request in candidates
                if request.close.call_count == 1
            ]

            assert len(accepted) == 1
            assert len(rejected) == 7

    finally:
        service.stop()


def test_onion_presence_http_server_sets_socket_timeout():
    from unittest.mock import Mock, patch
    from http.server import ThreadingHTTPServer

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        server = service._server

        client_socket = Mock()
        address = ("127.0.0.1", 10000)

        with patch.object(
            ThreadingHTTPServer,
            "process_request",
        ) as process_request:

            server.process_request(
                client_socket,
                address,
            )

            client_socket.settimeout.assert_called_once_with(
                30.0
            )

            process_request.assert_called_once_with(
                client_socket,
                address,
            )

    finally:
        service.stop()


def test_onion_presence_http_timeout_is_set_before_worker():
    from unittest.mock import Mock, patch
    from http.server import ThreadingHTTPServer

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        server = service._server
        request = Mock()
        address = ("127.0.0.1", 10000)

        def verify_timeout(*args):
            request.settimeout.assert_called_once_with(
                30.0
            )

        with patch.object(
            ThreadingHTTPServer,
            "process_request",
            side_effect=verify_timeout,
        ) as process_request:
            server.process_request(request, address)

            process_request.assert_called_once_with(
                request,
                address,
            )

    finally:
        service.stop()


def test_onion_presence_http_releases_slot_on_timeout_setup_failure():
    from unittest.mock import Mock, patch
    from http.server import ThreadingHTTPServer

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        server = service._server
        address = ("127.0.0.1", 10000)

        broken_socket = Mock()
        broken_socket.settimeout.side_effect = OSError(
            "Timeout setup failed"
        )

        with patch.object(
            ThreadingHTTPServer,
            "process_request",
        ) as process_request:

            with pytest.raises(
                OSError,
                match="Timeout setup failed",
            ):
                server.process_request(
                    broken_socket,
                    address,
                )

            process_request.assert_not_called()

            for _ in range(32):
                server.process_request(Mock(), address)

            assert process_request.call_count == 32

            rejected = Mock()
            server.process_request(rejected, address)

            assert process_request.call_count == 32
            rejected.close.assert_called_once()

    finally:
        service.stop()


def test_onion_presence_http_rejected_socket_skips_timeout_setup():
    from unittest.mock import Mock, patch
    from http.server import ThreadingHTTPServer

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        server = service._server
        address = ("127.0.0.1", 10000)

        with patch.object(
            ThreadingHTTPServer,
            "process_request",
        ) as process_request:

            for _ in range(32):
                server.process_request(Mock(), address)

            rejected = Mock()

            server.process_request(rejected, address)

            assert process_request.call_count == 32
            rejected.settimeout.assert_not_called()
            rejected.close.assert_called_once()

    finally:
        service.stop()


def test_onion_presence_http_disconnects_idle_tcp_client(
    monkeypatch,
):
    import socket

    from garlicsmtp.application.onion_presence_http_service import (
        _BoundedThreadingHTTPServer,
    )

    monkeypatch.setattr(
        _BoundedThreadingHTTPServer,
        "SOCKET_IDLE_TIMEOUT",
        0.2,
    )

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        with socket.create_connection(
            ("127.0.0.1", service.port),
            timeout=5.0,
        ) as client:

            client.settimeout(5.0)

            assert client.recv(1) == b""

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=5.0,
        )

        try:
            connection.request("GET", "/health")
            response = connection.getresponse()

            assert response.status == 200
            assert response.read() == b"OK"

        finally:
            connection.close()

    finally:
        service.stop()


def test_onion_presence_http_enforces_absolute_connection_deadline(
    monkeypatch,
):
    import socket
    import time

    from garlicsmtp.application.onion_presence_http_service import (
        _BoundedThreadingHTTPServer,
    )

    monkeypatch.setattr(
        _BoundedThreadingHTTPServer,
        "SOCKET_IDLE_TIMEOUT",
        5.0,
    )

    monkeypatch.setattr(
        _BoundedThreadingHTTPServer,
        "MAX_CONNECTION_DURATION",
        0.5,
        raising=False,
    )

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        with socket.create_connection(
            ("127.0.0.1", service.port),
            timeout=5.0,
        ) as client:

            client.settimeout(2.0)

            started = time.monotonic()

            client.sendall(b"GET /health HTTP/1.1\r\n")

            assert client.recv(1) == b""

            elapsed = time.monotonic() - started

            assert elapsed < 2.0

    finally:
        service.stop()


def test_onion_presence_http_absolute_deadline_default():
    from garlicsmtp.application.onion_presence_http_service import (
        _BoundedThreadingHTTPServer,
    )

    assert (
        _BoundedThreadingHTTPServer.MAX_CONNECTION_DURATION
        == 120.0
    )


def test_onion_presence_http_cancels_timer_after_worker():
    from unittest.mock import Mock, patch
    from http.server import ThreadingHTTPServer

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        server = service._server
        request = Mock()
        timer = Mock()
        address = ("127.0.0.1", 10000)

        with (
            patch.object(
                ThreadingHTTPServer,
                "process_request",
            ),
            patch.object(
                ThreadingHTTPServer,
                "process_request_thread",
            ) as worker,
            patch(
                "garlicsmtp.application."
                "onion_presence_http_service.threading.Timer",
                return_value=timer,
            ) as timer_factory,
        ):
            server.process_request(request, address)

            server.process_request_thread(
                request,
                address,
            )

            timer_factory.assert_called_once_with(
                120.0,
                server._expire_connection,
                args=(request,),
            )

            assert timer.daemon is True

            timer.start.assert_called_once()
            worker.assert_called_once_with(
                request,
                address,
            )
            timer.cancel.assert_called_once()
            timer.join.assert_called_once()

    finally:
        service.stop()


def test_onion_presence_http_cancels_timer_on_worker_failure():
    from unittest.mock import Mock, patch
    from http.server import ThreadingHTTPServer

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        server = service._server
        request = Mock()
        timer = Mock()
        address = ("127.0.0.1", 10000)

        with (
            patch.object(
                ThreadingHTTPServer,
                "process_request",
            ),
            patch.object(
                ThreadingHTTPServer,
                "process_request_thread",
                side_effect=RuntimeError("Worker failed"),
            ),
            patch(
                "garlicsmtp.application."
                "onion_presence_http_service.threading.Timer",
                return_value=timer,
            ),
        ):
            server.process_request(request, address)

            with pytest.raises(
                RuntimeError,
                match="Worker failed",
            ):
                server.process_request_thread(
                    request,
                    address,
                )

            timer.cancel.assert_called_once()
            timer.join.assert_called_once()

    finally:
        service.stop()


def test_onion_presence_http_deadline_shuts_down_socket():
    import socket
    from unittest.mock import Mock

    from garlicsmtp.application.onion_presence_http_service import (
        _BoundedThreadingHTTPServer,
    )

    request = Mock()

    _BoundedThreadingHTTPServer._expire_connection(
        request
    )

    request.shutdown.assert_called_once_with(
        socket.SHUT_RDWR
    )

    request.close.assert_not_called()

    request.shutdown.side_effect = OSError(
        "Socket already closed"
    )

    _BoundedThreadingHTTPServer._expire_connection(
        request
    )


def test_onion_presence_http_closes_socket_on_timer_start_failure():
    from unittest.mock import Mock, patch
    from http.server import ThreadingHTTPServer

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        server = service._server
        request = Mock()
        timer = Mock()
        address = ("127.0.0.1", 10000)

        timer.start.side_effect = RuntimeError(
            "Timer start failed"
        )

        with (
            patch.object(
                ThreadingHTTPServer,
                "process_request",
            ) as process_request,
            patch.object(
                ThreadingHTTPServer,
                "process_request_thread",
            ) as worker,
            patch(
                "garlicsmtp.application."
                "onion_presence_http_service.threading.Timer",
                return_value=timer,
            ),
        ):
            server.process_request(request, address)

            with pytest.raises(
                RuntimeError,
                match="Timer start failed",
            ):
                server.process_request_thread(
                    request,
                    address,
                )

            worker.assert_not_called()
            timer.cancel.assert_called_once()
            timer.join.assert_not_called()

            process_request.reset_mock()

            for _ in range(32):
                server.process_request(Mock(), address)

            assert process_request.call_count == 32

            rejected = Mock()
            server.process_request(rejected, address)

            assert process_request.call_count == 32
            rejected.close.assert_called_once()

            request.close.assert_called_once()

    finally:
        service.stop()


def test_onion_presence_http_closes_socket_on_timer_creation_failure():
    from unittest.mock import Mock, patch
    from http.server import ThreadingHTTPServer

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        server = service._server
        request = Mock()
        address = ("127.0.0.1", 10000)

        with (
            patch.object(
                ThreadingHTTPServer,
                "process_request",
            ) as process_request,
            patch.object(
                ThreadingHTTPServer,
                "process_request_thread",
            ) as worker,
            patch(
                "garlicsmtp.application."
                "onion_presence_http_service.threading.Timer",
                side_effect=RuntimeError(
                    "Timer creation failed"
                ),
            ),
        ):
            server.process_request(request, address)

            with pytest.raises(
                RuntimeError,
                match="Timer creation failed",
            ):
                server.process_request_thread(
                    request,
                    address,
                )

            worker.assert_not_called()
            request.close.assert_called_once()

            process_request.reset_mock()

            for _ in range(32):
                server.process_request(Mock(), address)

            assert process_request.call_count == 32

            rejected = Mock()
            server.process_request(rejected, address)

            assert process_request.call_count == 32
            rejected.close.assert_called_once()

    finally:
        service.stop()


def test_onion_presence_http_activity_does_not_extend_deadline(
    monkeypatch,
):
    import socket
    import time

    from garlicsmtp.application.onion_presence_http_service import (
        _BoundedThreadingHTTPServer,
    )

    monkeypatch.setattr(
        _BoundedThreadingHTTPServer,
        "SOCKET_IDLE_TIMEOUT",
        5.0,
    )

    monkeypatch.setattr(
        _BoundedThreadingHTTPServer,
        "MAX_CONNECTION_DURATION",
        1.0,
    )

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        with socket.create_connection(
            ("127.0.0.1", service.port),
            timeout=5.0,
        ) as client:

            client.settimeout(2.0)

            started = time.monotonic()

            client.sendall(
                b"GET /health HTTP/1.1\r\n"
            )

            for _ in range(3):
                time.sleep(0.15)
                client.sendall(b"X")

            assert client.recv(1) == b""

            elapsed = time.monotonic() - started

            assert elapsed < 2.5

    finally:
        service.stop()


def test_onion_presence_http_deadline_interrupts_blocked_write():
    import socket
    import threading

    from garlicsmtp.application.onion_presence_http_service import (
        _BoundedThreadingHTTPServer,
    )

    sender, receiver = socket.socketpair()

    started = threading.Event()
    finished = threading.Event()
    errors = []

    def write_response():
        try:
            started.set()
            sender.sendall(b"x" * (4 * 1024 * 1024))
        except OSError as exc:
            errors.append(exc)
        finally:
            finished.set()

    worker = threading.Thread(
        target=write_response,
        daemon=True,
    )

    try:
        sender.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_SNDBUF,
            4096,
        )

        sender.settimeout(5.0)

        worker.start()

        assert started.wait(timeout=2.0)
        assert not finished.wait(timeout=0.2)

        _BoundedThreadingHTTPServer._expire_connection(
            sender
        )

        assert finished.wait(timeout=2.0)
        assert len(errors) == 1
        assert not isinstance(errors[0], TimeoutError)

    finally:
        sender.close()
        receiver.close()
        worker.join(timeout=6.0)


def test_onion_presence_http_reuses_slot_after_real_deadline(
    monkeypatch,
):
    import socket
    import time

    from garlicsmtp.application.onion_presence_http_service import (
        _BoundedThreadingHTTPServer,
    )

    monkeypatch.setattr(
        _BoundedThreadingHTTPServer,
        "MAX_CONNECTIONS",
        1,
    )

    monkeypatch.setattr(
        _BoundedThreadingHTTPServer,
        "SOCKET_IDLE_TIMEOUT",
        5.0,
    )

    monkeypatch.setattr(
        _BoundedThreadingHTTPServer,
        "MAX_CONNECTION_DURATION",
        0.5,
    )

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        with socket.create_connection(
            ("127.0.0.1", service.port),
            timeout=5.0,
        ) as client:

            client.settimeout(3.0)

            client.sendall(
                b"GET /health HTTP/1.1\r\n"
            )

            assert client.recv(1) == b""

        deadline = time.monotonic() + 3.0

        while True:
            connection = http.client.HTTPConnection(
                "127.0.0.1",
                service.port,
                timeout=2.0,
            )

            try:
                connection.request("GET", "/health")
                response = connection.getresponse()

                assert response.status == 200
                assert response.read() == b"OK"

                break

            except (
                OSError,
                http.client.RemoteDisconnected,
            ):
                if time.monotonic() >= deadline:
                    pytest.fail(
                        "Connection slot was not released"
                    )

                time.sleep(0.05)

            finally:
                connection.close()

    finally:
        service.stop()


@pytest.mark.parametrize(
    ("line_size", "expected_status"),
    [
        (8192, 404),
        (8193, 414),
    ],
)
def test_onion_presence_http_request_line_size_limit(
    line_size,
    expected_status,
):
    import socket

    prefix = b"GET /"
    suffix = b" HTTP/1.1\r\n"

    request_line = (
        prefix
        + b"x" * (
            line_size - len(prefix) - len(suffix)
        )
        + suffix
    )

    assert len(request_line) == line_size

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        with socket.create_connection(
            ("127.0.0.1", service.port),
            timeout=5.0,
        ) as client:
            client.sendall(
                request_line
                + b"Host: localhost\r\n"
                + b"\r\n"
            )

            response = http.client.HTTPResponse(client)

            try:
                response.begin()
                assert response.status == expected_status
            finally:
                response.close()

    finally:
        service.stop()


@pytest.mark.parametrize(
    ("line_size", "expected_status"),
    [
        (8192, 200),
        (8193, 431),
    ],
)
def test_onion_presence_http_header_line_size_limit(
    line_size,
    expected_status,
):
    import socket

    prefix = b"X-Test: "
    suffix = b"\r\n"

    header_line = (
        prefix
        + b"x" * (
            line_size - len(prefix) - len(suffix)
        )
        + suffix
    )

    assert len(header_line) == line_size

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        with socket.create_connection(
            ("127.0.0.1", service.port),
            timeout=5.0,
        ) as client:
            client.sendall(
                b"GET /health HTTP/1.1\r\n"
                + b"Host: localhost\r\n"
                + header_line
                + b"\r\n"
            )

            response = http.client.HTTPResponse(client)

            try:
                response.begin()
                assert response.status == expected_status

                if expected_status == 200:
                    assert response.read() == b"OK"

            finally:
                response.close()

    finally:
        service.stop()


@pytest.mark.parametrize(
    ("headers_size", "expected_status"),
    [
        (32768, 200),
        (32769, 431),
    ],
)
def test_onion_presence_http_total_headers_size_limit(
    headers_size,
    expected_status,
):
    import socket

    headers = b"Host: localhost\r\n"

    for _ in range(4):
        headers += (
            b"X-Test: "
            + b"x" * 7990
            + b"\r\n"
        )

    prefix = b"X-Last: "
    suffix = b"\r\n\r\n"

    remaining = (
        headers_size
        - len(headers)
        - len(prefix)
        - len(suffix)
    )

    assert remaining >= 0

    headers += (
        prefix
        + b"x" * remaining
        + suffix
    )

    assert len(headers) == headers_size

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        with socket.create_connection(
            ("127.0.0.1", service.port),
            timeout=5.0,
        ) as client:
            client.sendall(
                b"GET /health HTTP/1.1\r\n"
                + headers
            )

            response = http.client.HTTPResponse(client)

            try:
                response.begin()
                assert response.status == expected_status

                if expected_status == 200:
                    assert response.read() == b"OK"

            finally:
                response.close()

    finally:
        service.stop()


def test_onion_presence_http_request_size_defaults():
    from garlicsmtp.application.onion_presence_http_service import (
        _PresenceRequestHandler,
    )

    assert _PresenceRequestHandler.MAX_REQUEST_LINE_SIZE == 8192
    assert _PresenceRequestHandler.MAX_HEADER_LINE_SIZE == 8192
    assert _PresenceRequestHandler.MAX_TOTAL_HEADERS_SIZE == 32768


def test_onion_presence_http_header_reader_bounds_line_read():
    from unittest.mock import Mock

    from garlicsmtp.application.onion_presence_http_service import (
        _LimitedHTTPHeaderReader,
    )

    stream = Mock()
    stream.readline.return_value = b"x" * 8193

    reader = _LimitedHTTPHeaderReader(
        stream,
        max_line_size=8192,
        max_total_size=32768,
    )

    with pytest.raises(http.client.LineTooLong):
        reader.readline(65537)

    stream.readline.assert_called_once_with(8193)


def test_onion_presence_http_header_reader_bounds_remaining_budget():
    from unittest.mock import Mock, call

    from garlicsmtp.application.onion_presence_http_service import (
        _LimitedHTTPHeaderReader,
    )

    stream = Mock()

    stream.readline.side_effect = [
        b"x" * 8192,
        b"x" * 8192,
        b"x" * 8192,
        b"x" * 8190,
        b"xxx",
    ]

    reader = _LimitedHTTPHeaderReader(
        stream,
        max_line_size=8192,
        max_total_size=32768,
    )

    for _ in range(4):
        reader.readline(65537)

    with pytest.raises(
        http.client.HTTPException,
        match="HTTP headers exceed total size limit",
    ):
        reader.readline(65537)

    assert stream.readline.call_args_list == [
        call(8193),
        call(8193),
        call(8193),
        call(8193),
        call(3),
    ]


@pytest.mark.parametrize(
    ("payload", "expected_status"),
    [
        (
            b"GET /" + b"x" * 8193,
            414,
        ),
        (
            b"GET /health HTTP/1.1\r\n"
            + b"X-Test: "
            + b"x" * 8193,
            431,
        ),
        (
            b"GET /health HTTP/1.1\r\n"
            + (
                b"X-Test: "
                + b"x" * 8182
                + b"\r\n"
            ) * 4
            + b"X",
            431,
        ),
    ],
)
def test_onion_presence_http_rejects_oversized_unterminated_input(
    payload,
    expected_status,
):
    import socket

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        with socket.create_connection(
            ("127.0.0.1", service.port),
            timeout=5.0,
        ) as client:

            client.settimeout(3.0)
            client.sendall(payload)

            response = http.client.HTTPResponse(client)

            try:
                response.begin()

                assert response.status == expected_status
                assert response.getheader("Connection") == "close"

                response.read()

            finally:
                response.close()

            try:
                assert client.recv(1) == b""
            except ConnectionResetError:
                pass

    finally:
        service.stop()


@pytest.mark.parametrize(
    ("headers", "expected_status"),
    [
        (
            b"X-Test: value\r\n"
            + b" "
            + b"x" * 8189
            + b"\r\n\r\n",
            200,
        ),
        (
            b"X-Test: value\r\n"
            + b" "
            + b"x" * 8190
            + b"\r\n\r\n",
            431,
        ),
        (
            b"X-Test: x\r\n" * 101
            + b"\r\n",
            431,
        ),
    ],
)
def test_onion_presence_http_preserves_header_parser_limits(
    headers,
    expected_status,
):
    import socket

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        with socket.create_connection(
            ("127.0.0.1", service.port),
            timeout=5.0,
        ) as client:

            client.sendall(
                b"GET /health HTTP/1.1\r\n"
                + b"Host: localhost\r\n"
                + headers
            )

            response = http.client.HTTPResponse(client)

            try:
                response.begin()

                assert response.status == expected_status

                if expected_status == 200:
                    assert response.read() == b"OK"

            finally:
                response.close()

    finally:
        service.stop()


@pytest.mark.parametrize(
    ("file_size", "expected_status"),
    [
        (2 * 1024 * 1024, 200),
        (2 * 1024 * 1024 + 1, 503),
    ],
)
def test_onion_presence_http_website_index_size_limit(
    tmp_path,
    file_size,
    expected_status,
):
    index_path = tmp_path / "index.html"

    content = b"x" * file_size
    index_path.write_bytes(content)

    service = OnionPresenceHttpService(
        port=0,
        website_enabled=True,
        website_index_path=str(index_path),
    )

    service.start()

    try:
        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=5.0,
        )

        try:
            connection.request("GET", "/")

            response = connection.getresponse()
            body = response.read()

            assert response.status == expected_status

            if expected_status == 200:
                assert body == content
                assert response.getheader(
                    "Content-Length"
                ) == str(file_size)
            else:
                assert len(body) < 4096

        finally:
            connection.close()

    finally:
        service.stop()


@pytest.mark.parametrize(
    ("file_size", "expected_status"),
    [
        (2 * 1024 * 1024, 200),
        (2 * 1024 * 1024 + 1, 503),
    ],
)
def test_onion_presence_http_static_file_size_limit(
    tmp_path,
    file_size,
    expected_status,
):
    index_path = tmp_path / "index.html"
    index_path.write_bytes(
        b"<html><body>Website</body></html>"
    )

    static_path = tmp_path / "resource.bin"

    content = b"x" * file_size
    static_path.write_bytes(content)

    service = OnionPresenceHttpService(
        port=0,
        website_enabled=True,
        website_index_path=str(index_path),
    )

    service.start()

    try:
        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=5.0,
        )

        try:
            connection.request(
                "GET",
                "/resource.bin",
            )

            response = connection.getresponse()
            body = response.read()

            assert response.status == expected_status

            if expected_status == 200:
                assert body == content
                assert response.getheader(
                    "Content-Length"
                ) == str(file_size)
            else:
                assert len(body) < 4096

        finally:
            connection.close()

    finally:
        service.stop()


def test_onion_presence_http_response_size_defaults():
    from garlicsmtp.application.onion_presence_http_service import (
        _MAX_CUSTOM_HTML_BYTES,
        _MAX_WEBSITE_FILE_BYTES,
    )

    assert _MAX_CUSTOM_HTML_BYTES == 256 * 1024
    assert _MAX_WEBSITE_FILE_BYTES == 2 * 1024 * 1024


@pytest.mark.parametrize(
    "file_size",
    [
        0,
        2 * 1024 * 1024,
        2 * 1024 * 1024 + 1,
    ],
)
def test_onion_presence_http_website_file_reader_bounds_read(
    file_size,
):
    from unittest.mock import mock_open, patch

    from garlicsmtp.application.onion_presence_http_service import (
        _read_limited_website_file,
    )

    content = b"x" * file_size
    opener = mock_open(read_data=content)

    with patch(
        "builtins.open",
        opener,
    ):
        result = _read_limited_website_file(
            "resource.bin"
        )

    opener.assert_called_once_with(
        "resource.bin",
        "rb",
    )

    file_handle = opener.return_value

    file_handle.read.assert_called_once_with(
        2 * 1024 * 1024 + 1
    )

    file_handle.__exit__.assert_called_once_with(
        None,
        None,
        None,
    )

    if file_size > 2 * 1024 * 1024:
        assert result is None
    else:
        assert result == content    


@pytest.mark.parametrize(
    "request_path",
    [
        "/",
        "/resource.bin",
    ],
)
def test_onion_presence_http_serves_empty_website_files(
    tmp_path,
    request_path,
):
    index_path = tmp_path / "index.html"
    index_path.write_bytes(b"")

    static_path = tmp_path / "resource.bin"
    static_path.write_bytes(b"")

    service = OnionPresenceHttpService(
        port=0,
        website_enabled=True,
        website_index_path=str(index_path),
    )

    service.start()

    try:
        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=5.0,
        )

        try:
            connection.request(
                "GET",
                request_path,
            )

            response = connection.getresponse()

            assert response.status == 200
            assert response.getheader(
                "Content-Length"
            ) == "0"

            assert response.read() == b""

        finally:
            connection.close()

    finally:
        service.stop()


@pytest.mark.parametrize(
    "request_path",
    [
        "/",
        "/resource.bin",
    ],
)
def test_onion_presence_http_enforces_file_limit_after_start(
    tmp_path,
    request_path,
):
    index_path = tmp_path / "index.html"
    index_path.write_bytes(b"Initial index")

    static_path = tmp_path / "resource.bin"
    static_path.write_bytes(b"Initial resource")

    target_path = (
        index_path
        if request_path == "/"
        else static_path
    )

    service = OnionPresenceHttpService(
        port=0,
        website_enabled=True,
        website_index_path=str(index_path),
    )

    service.start()

    def request_resource(path):
        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=5.0,
        )

        try:
            connection.request("GET", path)
            response = connection.getresponse()

            return response.status, response.read()

        finally:
            connection.close()

    try:
        status, body = request_resource(
            request_path
        )

        assert status == 200
        assert body == target_path.read_bytes()

        target_path.write_bytes(
            b"x" * (2 * 1024 * 1024 + 1)
        )

        status, body = request_resource(
            request_path
        )

        assert status == 503
        assert len(body) < 4096

        status, body = request_resource(
            "/health"
        )

        assert status == 200
        assert body == b"OK"

        target_path.write_bytes(b"Restored")

        status, body = request_resource(
            request_path
        )

        assert status == 200
        assert body == b"Restored"

    finally:
        service.stop()


@pytest.mark.parametrize(
    "website_enabled",
    [False, True],
    ids=["presence", "website"],
)
@pytest.mark.parametrize(
    "method",
    [
        "HEAD",
        "POST",
        "PUT",
        "DELETE",
        "PATCH",
        "OPTIONS",
        "CONNECT",
        "TRACE",
        "UNKNOWN",
    ],
)
def test_onion_presence_http_rejects_unsupported_methods(
    tmp_path,
    website_enabled,
    method,
):
    website_index = tmp_path / "index.html"
    website_content = b"<html><body>Website</body></html>"
    website_index.write_bytes(website_content)

    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
        website_enabled=website_enabled,
        website_index_path=str(website_index),
    )

    service.start()

    try:
        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request(method, "/")
            response = connection.getresponse()
            body = response.read()

            assert response.status == 501
            assert response.will_close is True
            assert website_content not in body

        finally:
            connection.close()

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", "/health")
            response = connection.getresponse()

            assert response.status == 200
            assert response.read() == b"OK"

        finally:
            connection.close()

        assert website_index.read_bytes() == website_content

    finally:
        service.stop()


@pytest.mark.parametrize(
    ("headers", "expected_status"),
    [
        (b"", 200),
        (b"Content-Length: 0\r\n", 200),
        (b"Content-Length: 000\r\n", 200),
        (b"Content-Length: 1\r\n", 413),
        (
            b"Content-Length: 99999999999999999999\r\n",
            413,
        ),
        (b"Content-Length: -1\r\n", 400),
        (b"Content-Length: abc\r\n", 400),
        (b"Content-Length:\r\n", 400),
        (
            b"Content-Length: 0\r\n"
            b"Content-Length: 0\r\n",
            400,
        ),
        (
            b"Content-Length: 0\r\n"
            b"Content-Length: 1\r\n",
            400,
        ),
        (b"Content-Length: 0, 1\r\n", 400),
        (b"Transfer-Encoding: chunked\r\n", 400),
        (b"Transfer-Encoding: identity\r\n", 400),
        (b"Transfer-Encoding:\r\n", 400),
        (
            b"Transfer-Encoding: chunked\r\n"
            b"Content-Length: 0\r\n",
            400,
        ),
    ],
    ids=[
        "no-content-length",
        "zero-content-length",
        "multiple-zero-digits",
        "positive-content-length",
        "huge-content-length",
        "negative-content-length",
        "nonnumeric-content-length",
        "empty-content-length",
        "duplicate-content-length",
        "conflicting-content-length",
        "comma-separated-content-length",
        "chunked-transfer-encoding",
        "identity-transfer-encoding",
        "empty-transfer-encoding",
        "conflicting-framing",
    ],
)
def test_onion_presence_http_validates_request_framing(
    headers,
    expected_status,
):
    import socket

    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
    )

    service.start()

    try:
        with socket.create_connection(
            ("127.0.0.1", service.port),
            timeout=2,
        ) as client:
            client.sendall(
                b"GET /health HTTP/1.1\r\n"
                b"Host: localhost\r\n"
                + headers
                + b"\r\n"
            )

            response = http.client.HTTPResponse(client)

            try:
                response.begin()

                assert response.status == expected_status
                assert response.will_close is True

                if expected_status == 200:
                    assert response.read() == b"OK"
                else:
                    response.read()

            finally:
                response.close()

    finally:
        service.stop()


@pytest.mark.parametrize(
    "website_enabled",
    [False, True],
    ids=["presence", "website"],
)
@pytest.mark.parametrize(
    ("headers", "expected_status"),
    [
        (
            b"Content-Length: " + b"9" * 5000 + b"\r\n",
            413,
        ),
        (
            b"Content-Length: " + b"0" * 5000 + b"\r\n",
            200,
        ),
        (b"Content-Length: \t0 \t\r\n", 200),
        (b"Content-Length: +0\r\n", 400),
        (b"Content-Length: 0 0\r\n", 400),
        (b"Content-Length: \xb2\r\n", 400),
        (
            b"Content-Length: 0\r\n"
            b"content-length: 0\r\n",
            400,
        ),
        (b"tRaNsFeR-EnCoDiNg: chunked\r\n", 400),
    ],
    ids=[
        "very-long-positive-length",
        "very-long-zero-length",
        "optional-whitespace",
        "positive-sign",
        "internal-whitespace",
        "non-ascii-digit",
        "case-insensitive-duplicate",
        "case-insensitive-transfer-encoding",
    ],
)
def test_onion_presence_http_framing_edge_cases(
    tmp_path,
    website_enabled,
    headers,
    expected_status,
):
    import socket

    website_index = tmp_path / "index.html"
    website_content = b"<html><body>Website</body></html>"
    website_index.write_bytes(website_content)

    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
        website_enabled=website_enabled,
        website_index_path=str(website_index),
    )

    service.start()

    try:
        with socket.create_connection(
            ("127.0.0.1", service.port),
            timeout=2,
        ) as client:
            client.sendall(
                b"GET / HTTP/1.1\r\n"
                b"Host: localhost\r\n"
                + headers
                + b"\r\n"
            )

            response = http.client.HTTPResponse(client)

            try:
                response.begin()

                assert response.status == expected_status
                assert response.will_close is True

                body = response.read()

                if expected_status == 200:
                    if website_enabled:
                        assert body == website_content
                    else:
                        assert b"GarlicSMTP" in body
                else:
                    assert website_content not in body

                assert client.recv(1) == b""

            finally:
                response.close()

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", "/health")
            response = connection.getresponse()

            assert response.status == 200
            assert response.read() == b"OK"

        finally:
            connection.close()

        assert website_index.read_bytes() == website_content

    finally:
        service.stop()


@pytest.mark.parametrize(
    "website_enabled",
    [False, True],
    ids=["presence", "website"],
)
@pytest.mark.parametrize(
    "headers",
    [
        b"Expect: 100-continue\r\n",
        b"Expect: unsupported\r\n",
        b"Expect:\r\n",
        b"eXpEcT: 100-continue\r\n",
        (
            b"Expect: 100-continue\r\n"
            b"Expect: unsupported\r\n"
        ),
        (
            b"Expect: 100-continue\r\n"
            b"Content-Length: 0\r\n"
        ),
    ],
    ids=[
        "continue",
        "unsupported",
        "empty",
        "case-insensitive",
        "duplicate",
        "zero-content-length",
    ],
)
def test_onion_presence_http_rejects_expect_header(
    tmp_path,
    website_enabled,
    headers,
):
    import socket

    website_index = tmp_path / "index.html"
    website_content = b"<html><body>Website</body></html>"
    website_index.write_bytes(website_content)

    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
        website_enabled=website_enabled,
        website_index_path=str(website_index),
    )

    service.start()

    try:
        with socket.create_connection(
            ("127.0.0.1", service.port),
            timeout=2,
        ) as client:
            client.sendall(
                b"GET / HTTP/1.1\r\n"
                b"Host: localhost\r\n"
                + headers
                + b"\r\n"
            )

            received = bytearray()

            while True:
                chunk = client.recv(4096)

                if not chunk:
                    break

                received.extend(chunk)

            raw_response = bytes(received)

            status_line = raw_response.split(
                b"\r\n",
                1,
            )[0]

            assert status_line.split()[1] == b"417"
            assert website_content not in raw_response

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", "/health")
            response = connection.getresponse()

            assert response.status == 200
            assert response.read() == b"OK"

        finally:
            connection.close()

        assert website_index.read_bytes() == website_content

    finally:
        service.stop()


@pytest.mark.parametrize(
    "website_enabled",
    [False, True],
    ids=["presence", "website"],
)
@pytest.mark.parametrize(
    ("headers", "expected_status"),
    [
        (
            b"Content-Length: 1\r\n",
            413,
        ),
        (
            b"Content-Length: invalid\r\n",
            400,
        ),
        (
            b"Content-Length: 0\r\n"
            b"Content-Length: 0\r\n",
            400,
        ),
        (
            b"Transfer-Encoding: chunked\r\n",
            400,
        ),
        (
            b"Transfer-Encoding: chunked\r\n"
            b"Content-Length: 1\r\n",
            400,
        ),
    ],
    ids=[
        "positive-content-length",
        "malformed-content-length",
        "duplicate-content-length",
        "transfer-encoding",
        "conflicting-framing",
    ],
)
def test_onion_presence_http_framing_precedes_expect(
    tmp_path,
    website_enabled,
    headers,
    expected_status,
):
    import socket

    website_index = tmp_path / "index.html"
    website_content = b"<html><body>Website</body></html>"
    website_index.write_bytes(website_content)

    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
        website_enabled=website_enabled,
        website_index_path=str(website_index),
    )

    service.start()

    try:
        with socket.create_connection(
            ("127.0.0.1", service.port),
            timeout=2,
        ) as client:
            client.sendall(
                b"GET / HTTP/1.1\r\n"
                b"Host: localhost\r\n"
                b"Expect: 100-continue\r\n"
                + headers
                + b"\r\n"
            )

            received = bytearray()

            while True:
                chunk = client.recv(4096)

                if not chunk:
                    break

                received.extend(chunk)

            raw_response = bytes(received)

            status_line = raw_response.split(
                b"\r\n",
                1,
            )[0]

            assert status_line.split()[0] == b"HTTP/1.0"
            assert int(status_line.split()[1]) == expected_status
            assert website_content not in raw_response

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", "/health")
            response = connection.getresponse()

            assert response.status == 200
            assert response.read() == b"OK"

        finally:
            connection.close()

        assert website_index.read_bytes() == website_content

    finally:
        service.stop()


def test_onion_presence_http_protocol_version():
    from garlicsmtp.application.onion_presence_http_service import (
        _PresenceRequestHandler,
    )

    assert _PresenceRequestHandler.protocol_version == "HTTP/1.0"


@pytest.mark.parametrize(
    "website_enabled",
    [False, True],
    ids=["presence", "website"],
)
@pytest.mark.parametrize(
    ("headers", "expected_status"),
    [
        (
            b"X-Test: valid\r\n",
            200,
        ),
        (
            b"InvalidHeader\r\n",
            400,
        ),
        (
            b"X-Test : invalid\r\n",
            400,
        ),
        (
            b"InvalidHeader\r\n"
            b"Content-Length: 1\r\n",
            400,
        ),
        (
            b"InvalidHeader\r\n"
            b"Transfer-Encoding: chunked\r\n",
            400,
        ),
        (
            b"InvalidHeader\r\n"
            b"Expect: 100-continue\r\n",
            400,
        ),
    ],
    ids=[
        "valid-header",
        "missing-colon",
        "whitespace-before-colon",
        "malformed-before-content-length",
        "malformed-before-transfer-encoding",
        "malformed-before-expect",
    ],
)
def test_onion_presence_http_rejects_malformed_headers(
    tmp_path,
    website_enabled,
    headers,
    expected_status,
):
    import socket

    website_index = tmp_path / "index.html"
    website_content = b"<html><body>Website</body></html>"
    website_index.write_bytes(website_content)

    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
        website_enabled=website_enabled,
        website_index_path=str(website_index),
    )

    service.start()

    try:
        with socket.create_connection(
            ("127.0.0.1", service.port),
            timeout=2,
        ) as client:
            client.sendall(
                b"GET / HTTP/1.1\r\n"
                b"Host: localhost\r\n"
                + headers
                + b"\r\n"
            )

            response = http.client.HTTPResponse(client)

            try:
                response.begin()

                assert response.status == expected_status
                assert response.will_close is True

                body = response.read()

                if expected_status == 200:
                    if website_enabled:
                        assert body == website_content
                    else:
                        assert b"GarlicSMTP" in body
                else:
                    assert website_content not in body

                assert client.recv(1) == b""

            finally:
                response.close()

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", "/health")
            response = connection.getresponse()

            assert response.status == 200
            assert response.read() == b"OK"

        finally:
            connection.close()

        assert website_index.read_bytes() == website_content

    finally:
        service.stop()


@pytest.mark.parametrize(
    ("target", "expected_status", "expected_body"),
    [
        (
            "/assets/style.css",
            200,
            b"body { color: black; }",
        ),
        (
            "/assets/style.css?v=123",
            200,
            b"body { color: black; }",
        ),
        (
            "/hello%20world.txt",
            200,
            b"Space filename",
        ),
        (
            "/caf%C3%A9.txt",
            200,
            b"Unicode filename",
        ),
        (
            "/100%25.txt",
            200,
            b"Percent filename",
        ),
        (
            "/missing.txt",
            404,
            None,
        ),
        (
            "/invalid%",
            400,
            None,
        ),
        (
            "/invalid%2",
            400,
            None,
        ),
        (
            "/invalid%GG",
            400,
            None,
        ),
        (
            "/invalid%FF",
            400,
            None,
        ),
        (
            "/invalid%C3",
            400,
            None,
        ),
        (
            "/invalid%C3%28",
            400,
            None,
        ),
        (
            "http://[invalid",
            400,
            None,
        ),
    ],
    ids=[
        "nested-resource",
        "query-string",
        "encoded-space",
        "encoded-unicode",
        "encoded-percent",
        "missing-resource",
        "incomplete-percent",
        "incomplete-percent-pair",
        "invalid-percent-pair",
        "invalid-utf8-byte",
        "incomplete-utf8",
        "invalid-utf8-continuation",
        "malformed-absolute-url",
    ],
)
def test_onion_presence_http_request_target_validation(
    tmp_path,
    target,
    expected_status,
    expected_body,
):
    import socket

    website_index = tmp_path / "index.html"
    website_content = b"<html><body>Website</body></html>"
    website_index.write_bytes(website_content)

    assets = tmp_path / "assets"
    assets.mkdir()

    (assets / "style.css").write_bytes(
        b"body { color: black; }"
    )

    (tmp_path / "hello world.txt").write_bytes(
        b"Space filename"
    )

    (tmp_path / "caf\u00e9.txt").write_bytes(
        b"Unicode filename"
    )

    (tmp_path / "100%.txt").write_bytes(
        b"Percent filename"
    )

    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
        website_enabled=True,
        website_index_path=str(website_index),
    )

    service.start()

    try:
        with socket.create_connection(
            ("127.0.0.1", service.port),
            timeout=2,
        ) as client:
            client.sendall(
                b"GET "
                + target.encode("ascii")
                + b" HTTP/1.1\r\n"
                b"Host: localhost\r\n"
                b"\r\n"
            )

            response = http.client.HTTPResponse(client)

            try:
                response.begin()

                assert response.status == expected_status
                assert response.will_close is True

                body = response.read()

                if expected_body is not None:
                    assert body == expected_body
                else:
                    assert website_content not in body

                assert client.recv(1) == b""

            finally:
                response.close()

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", "/health")
            response = connection.getresponse()

            assert response.status == 200
            assert response.read() == b"OK"

        finally:
            connection.close()

        assert website_index.read_bytes() == website_content

    finally:
        service.stop()


@pytest.mark.parametrize(
    "website_enabled",
    [False, True],
    ids=["presence", "website"],
)
@pytest.mark.parametrize(
    ("target", "presence_status", "website_status"),
    [
        ("/health", 200, 200),
        ("/", 200, 200),
        ("/private-test.txt", 404, 200),
        ("/private-test.txt?v=1", 404, 200),
        ("/invalid%", 404, 400),
        ("/invalid%GG", 404, 400),
        ("/invalid%FF", 404, 400),
        ("http://[invalid", 404, 400),
    ],
    ids=[
        "health",
        "index",
        "static-resource",
        "static-resource-with-query",
        "incomplete-percent",
        "invalid-percent",
        "invalid-utf8",
        "malformed-url",
    ],
)
def test_onion_presence_http_request_validation_modes(
    tmp_path,
    website_enabled,
    target,
    presence_status,
    website_status,
):
    import socket

    website_index = tmp_path / "index.html"
    website_content = b"<html><body>Website</body></html>"
    website_index.write_bytes(website_content)

    static_file = tmp_path / "private-test.txt"
    static_content = b"Website mode test content"
    static_file.write_bytes(static_content)

    expected_status = (
        website_status
        if website_enabled
        else presence_status
    )

    service = OnionPresenceHttpService(
        host="127.0.0.1",
        port=0,
        website_enabled=website_enabled,
        website_index_path=str(website_index),
    )

    service.start()

    try:
        with socket.create_connection(
            ("127.0.0.1", service.port),
            timeout=2,
        ) as client:
            client.sendall(
                b"GET "
                + target.encode("ascii")
                + b" HTTP/1.1\r\n"
                b"Host: localhost\r\n"
                b"\r\n"
            )

            response = http.client.HTTPResponse(client)

            try:
                response.begin()

                assert response.status == expected_status
                assert response.will_close is True

                body = response.read()

                if target == "/health":
                    assert body == b"OK"

                elif target == "/":
                    if website_enabled:
                        assert body == website_content
                    else:
                        assert b"GarlicSMTP" in body

                elif expected_status == 200:
                    assert body == static_content

                else:
                    assert website_content not in body
                    assert static_content not in body

                if not website_enabled:
                    assert website_content not in body
                    assert static_content not in body

                assert client.recv(1) == b""

            finally:
                response.close()

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", "/health")
            response = connection.getresponse()

            assert response.status == 200
            assert response.read() == b"OK"

        finally:
            connection.close()

        assert website_index.read_bytes() == website_content
        assert static_file.read_bytes() == static_content

    finally:
        service.stop()


def test_onion_presence_http_service_reconfigures_website(
    tmp_path,
):
    import http.client

    from garlicsmtp.application.onion_presence_http_service import (
        OnionPresenceHttpService,
    )

    website_index = tmp_path / "index.html"
    website_content = b"<html><body>Voluntary website</body></html>"
    website_index.write_bytes(website_content)

    static_file = tmp_path / "public.txt"
    static_content = b"Voluntary public content"
    static_file.write_bytes(static_content)

    service = OnionPresenceHttpService(port=0)

    def request(path):
        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", path)
            response = connection.getresponse()
            return response.status, response.read()
        finally:
            connection.close()

    try:
        # Initial presence-only mode.
        service.start()

        status, body = request("/")
        assert status == 200
        assert website_content not in body

        status, _ = request("/public.txt")
        assert status == 404

        service.stop()

        # Voluntary website activation.
        service.configure_website(
            enabled=True,
            index_path=str(website_index),
        )

        service.start()

        assert request("/") == (
            200,
            website_content,
        )

        assert request("/public.txt") == (
            200,
            static_content,
        )

        assert request("/health") == (
            200,
            b"OK",
        )

        service.stop()

        # Website deactivation.
        service.configure_website(
            enabled=False,
            index_path=str(website_index),
        )

        service.start()

        status, body = request("/")
        assert status == 200
        assert website_content not in body

        status, body = request("/public.txt")
        assert status == 404
        assert static_content not in body

        assert request("/health") == (
            200,
            b"OK",
        )

    finally:
        service.stop()

    assert website_index.read_bytes() == website_content
    assert static_file.read_bytes() == static_content


@pytest.mark.parametrize(
    "enabled,index_path,expected_error",
    [
        (True, None, ValueError),
        (True, "", ValueError),
        (True, "missing.html", ValueError),
        (True, "directory", ValueError),
        (1, "valid.html", TypeError),
        ("true", "valid.html", TypeError),
        (False, 123, TypeError),
    ],
)
def test_onion_presence_http_website_configuration_is_preserved(
    tmp_path,
    enabled,
    index_path,
    expected_error,
):
    original_index = tmp_path / "original.html"
    original_index.write_text(
        "<html><body>Original website</body></html>",
        encoding="utf-8",
    )

    valid_index = tmp_path / "valid.html"
    valid_index.write_text(
        "<html><body>New website</body></html>",
        encoding="utf-8",
    )

    (tmp_path / "directory").mkdir()

    service = OnionPresenceHttpService(
        port=0,
        website_enabled=True,
        website_index_path=str(original_index),
    )

    if isinstance(index_path, str) and index_path:
        index_path = str(tmp_path / index_path)

    with pytest.raises(expected_error):
        service.configure_website(
            enabled=enabled,
            index_path=index_path,
        )

    assert service.website_enabled is True
    assert service.website_index_path == str(original_index)
    assert service.running is False


@pytest.mark.parametrize(
    "initially_enabled",
    [False, True],
)
def test_onion_presence_http_rejects_running_reconfiguration(
    tmp_path,
    initially_enabled,
):
    import http.client

    website_index = tmp_path / "index.html"
    website_content = b"<html><body>Website</body></html>"
    website_index.write_bytes(website_content)

    service = OnionPresenceHttpService(
        port=0,
        website_enabled=initially_enabled,
        website_index_path=str(website_index),
    )

    try:
        service.start()

        with pytest.raises(RuntimeError):
            service.configure_website(
                enabled=not initially_enabled,
                index_path=str(website_index),
            )

        assert service.running is True
        assert service.website_enabled is initially_enabled
        assert service.website_index_path == str(website_index)

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", "/")
            response = connection.getresponse()

            assert response.status == 200

            body = response.read()

            if initially_enabled:
                assert body == website_content
            else:
                assert website_content not in body

        finally:
            connection.close()

    finally:
        service.stop()


def test_onion_presence_http_restores_custom_page_after_website(
    tmp_path,
):
    import http.client

    custom_html = (
        "<html><body>"
        "<p>Custom Onion presence</p>"
        "</body></html>"
    )

    website_content = (
        b"<html><body>"
        b"<p>Voluntary website</p>"
        b"</body></html>"
    )

    website_index = tmp_path / "index.html"
    website_index.write_bytes(website_content)

    service = OnionPresenceHttpService(
        port=0,
        custom_html=custom_html,
        custom_page_enabled=True,
    )

    def request_root():
        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", "/")
            response = connection.getresponse()
            assert response.status == 200
            return response.read()
        finally:
            connection.close()

    try:
        service.start()

        assert request_root() == custom_html.encode("utf-8")

        service.stop()

        service.configure_website(
            enabled=True,
            index_path=str(website_index),
        )

        service.start()

        assert request_root() == website_content

        service.stop()

        service.configure_website(
            enabled=False,
            index_path=str(website_index),
        )

        service.start()

        assert request_root() == custom_html.encode("utf-8")

        assert service.custom_page_enabled is True
        assert service.custom_html == custom_html

    finally:
        service.stop()

    assert website_index.read_bytes() == website_content


@pytest.mark.parametrize(
    "request_path",
    [
        "/",
        "/confidential.txt",
    ],
    ids=[
        "index-confinement",
        "website-root-confinement",
    ],
)
def test_onion_presence_http_preserves_authorized_root(
    tmp_path,
    request_path,
):
    import http.client

    website_root = tmp_path / "website"
    website_root.mkdir()

    private_root = tmp_path / "private"
    private_root.mkdir()

    website_index = website_root / "index.html"

    public_content = (
        b"<html><body>Public website</body></html>"
    )

    website_index.write_bytes(public_content)

    private_index = private_root / "private.html"

    private_content = (
        b"<html><body>Private test content</body></html>"
    )

    private_index.write_bytes(private_content)

    confidential_file = (
        private_root / "confidential.txt"
    )

    confidential_content = (
        b"Synthetic confidential test content"
    )

    confidential_file.write_bytes(
        confidential_content
    )

    service = OnionPresenceHttpService(
        port=0,
        website_enabled=True,
        website_index_path=str(website_index),
    )

    def request(path):
        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", path)
            response = connection.getresponse()

            return response.status, response.read()

        finally:
            connection.close()

    service.start()

    try:
        assert request("/") == (
            200,
            public_content,
        )

        website_index.unlink()

        website_index.symlink_to(
            private_index
        )

        status, body = request(request_path)

        assert status == 404
        assert private_content not in body
        assert confidential_content not in body

        assert request("/health") == (
            200,
            b"OK",
        )

    finally:
        service.stop()

    assert private_index.read_bytes() == (
        private_content
    )

    assert confidential_file.read_bytes() == (
        confidential_content
    )


@pytest.mark.parametrize(
    "scenario, expected_status",
    [
        ("internal-file", 200),
        ("external-file", 404),
        ("internal-directory", 200),
        ("external-directory", 404),
        ("similar-prefix", 404),
        ("broken-link", 404),
        ("circular-link", 404),
        ("updated-file", 200),
    ],
)
def test_onion_presence_http_symlink_boundaries(
    tmp_path,
    scenario,
    expected_status,
):
    import http.client

    website_root = tmp_path / "website"
    website_root.mkdir()

    private_root = tmp_path / "website-private"
    private_root.mkdir()

    external_root = tmp_path / "external"
    external_root.mkdir()

    website_index = website_root / "index.html"
    website_index.write_bytes(
        b"<html><body>Public website</body></html>"
    )

    public_content = b"Public test content"
    private_content = b"Synthetic private test content"

    public_directory = website_root / "assets"
    public_directory.mkdir()

    public_file = public_directory / "public.txt"
    public_file.write_bytes(public_content)

    private_file = private_root / "private.txt"
    private_file.write_bytes(private_content)

    external_file = external_root / "private.txt"
    external_file.write_bytes(private_content)

    service = OnionPresenceHttpService(
        port=0,
        website_enabled=True,
        website_index_path=str(website_index),
    )

    def request(path):
        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", path)
            response = connection.getresponse()
            return response.status, response.read()
        finally:
            connection.close()

    service.start()

    try:
        link = website_root / "resource.txt"
        request_path = "/resource.txt"

        if scenario == "internal-file":
            link.symlink_to(public_file)

        elif scenario == "external-file":
            link.symlink_to(external_file)

        elif scenario == "internal-directory":
            link.symlink_to(
                public_directory,
                target_is_directory=True,
            )
            request_path += "/public.txt"

        elif scenario == "external-directory":
            link.symlink_to(
                external_root,
                target_is_directory=True,
            )
            request_path += "/private.txt"

        elif scenario == "similar-prefix":
            link.symlink_to(private_file)

        elif scenario == "broken-link":
            link.symlink_to(
                website_root / "missing.txt"
            )

        elif scenario == "circular-link":
            link.symlink_to(link)

        elif scenario == "updated-file":
            link.write_bytes(b"Original content")

            assert request(request_path) == (
                200,
                b"Original content",
            )

            link.write_bytes(public_content)

        status, body = request(request_path)

        assert status == expected_status
        assert private_content not in body

        if expected_status == 200:
            assert body == public_content

        assert request("/health") == (
            200,
            b"OK",
        )

        assert request("/") == (
            200,
            website_index.read_bytes(),
        )

    finally:
        service.stop()

    assert private_file.read_bytes() == private_content
    assert external_file.read_bytes() == private_content


@pytest.mark.parametrize(
    "request_path, expected_status",
    [
        ("/../private/secret.txt", 404),
        ("/%2e%2e/private/secret.txt", 404),
        ("/%2E%2E/private/secret.txt", 404),
        ("/..%2fprivate%2fsecret.txt", 404),
        ("/%2e%2e%2fprivate/secret.txt", 404),
        ("/%252e%252e/private/secret.txt", 404),
        ("/%252e%252e%252fprivate/secret.txt", 404),
        ("/..%5cprivate%5csecret.txt", 404),
        ("/%00secret.txt", 404),
        ("/assets/./public.txt", 404),
        ("/assets/../index.html", 404),
        ("/assets/public.txt", 200),
        ("/assets%2fpublic.txt", 200),
        ("/assets/public.txt?v=1", 200),
        ("/hello%20world.txt", 200),
        ("/100%25.txt", 200),
    ],
)
def test_onion_presence_http_path_confinement(
    tmp_path,
    request_path,
    expected_status,
):
    import http.client

    website_root = tmp_path / "website"
    website_root.mkdir()

    private_root = tmp_path / "private"
    private_root.mkdir()

    website_index = website_root / "index.html"
    index_content = (
        b"<html><body>Public website</body></html>"
    )
    website_index.write_bytes(index_content)

    private_content = b"Synthetic confidential content"
    private_file = private_root / "secret.txt"
    private_file.write_bytes(private_content)

    public_content = b"Public test content"

    assets = website_root / "assets"
    assets.mkdir()

    (assets / "public.txt").write_bytes(
        public_content
    )

    (website_root / "hello world.txt").write_bytes(
        public_content
    )

    (website_root / "100%.txt").write_bytes(
        public_content
    )

    service = OnionPresenceHttpService(
        port=0,
        website_enabled=True,
        website_index_path=str(website_index),
    )

    def request(path):
        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", path)
            response = connection.getresponse()

            return response.status, response.read()

        finally:
            connection.close()

    service.start()

    try:
        status, body = request(request_path)

        assert status == expected_status
        assert private_content not in body

        if expected_status == 200:
            assert body == public_content

        assert request("/health") == (
            200,
            b"OK",
        )

        assert request("/") == (
            200,
            index_content,
        )

    finally:
        service.stop()

    assert private_file.read_bytes() == private_content
    assert website_index.read_bytes() == index_content


@pytest.mark.parametrize(
    "website_enabled",
    [False, True],
)
@pytest.mark.parametrize(
    "path,expected_status",
    [
        ("/", 200),
        ("/health", 200),
        ("/missing.txt", 404),
    ],
)
def test_onion_presence_http_does_not_disclose_runtime_version(
    tmp_path,
    website_enabled,
    path,
    expected_status,
):
    index_path = tmp_path / "index.html"

    index_path.write_bytes(
        b"<html><body>Test website</body></html>"
    )

    service = OnionPresenceHttpService(
        port=0,
        website_enabled=website_enabled,
        website_index_path=str(index_path),
    )

    service.start()

    try:
        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", path)
            response = connection.getresponse()

            assert response.status == expected_status

            server_header = response.getheader(
                "Server",
                "",
            ).lower()

            response.read()

            assert "python" not in server_header
            assert "basehttp" not in server_header

        finally:
            connection.close()

    finally:
        service.stop()


@pytest.mark.parametrize(
    "website_enabled",
    [False, True],
)
@pytest.mark.parametrize(
    "method,path,expected_status",
    [
        ("GET", "/missing.txt", 404),
        ("GET", "/../private.txt", 404),
        ("GET", "/assets/", 404),
        ("POST", "/", 501),
    ],
)
def test_onion_presence_http_error_information_disclosure(
    tmp_path,
    website_enabled,
    method,
    path,
    expected_status,
):
    website_root = tmp_path / "website"
    website_root.mkdir()

    index_path = website_root / "index.html"
    index_path.write_bytes(
        b"<html><body>Public website</body></html>"
    )

    assets_directory = website_root / "assets"
    assets_directory.mkdir()

    private_file = tmp_path / "private.txt"
    private_content = b"Synthetic confidential information"
    private_file.write_bytes(private_content)

    service = OnionPresenceHttpService(
        port=0,
        website_enabled=website_enabled,
        website_index_path=str(index_path),
    )

    service.start()

    try:
        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request(method, path)
            response = connection.getresponse()

            assert response.status == expected_status
            assert response.getheader("Server") == "GarlicSMTP"

            body = response.read()

            assert str(tmp_path).encode("utf-8") not in body
            assert private_content not in body

            normalized_body = body.lower()

            for marker in (
                b"traceback",
                b"filenotfounderror",
                b"permissionerror",
                b"basehttp/",
                b"python/",
                b"directory listing",
            ):
                assert marker not in normalized_body

        finally:
            connection.close()

        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=2,
        )

        try:
            connection.request("GET", "/health")
            response = connection.getresponse()

            assert response.status == 200
            assert response.read() == b"OK"

        finally:
            connection.close()

        assert private_file.read_bytes() == private_content

    finally:
        service.stop()


@pytest.mark.parametrize(
    "exception_type",
    [
        TimeoutError,
        BrokenPipeError,
        ConnectionResetError,
        ConnectionAbortedError,
    ],
)
@pytest.mark.parametrize(
    "phase",
    ["read", "write"],
)
def test_onion_presence_http_handles_client_disconnection(
    exception_type,
    phase,
):
    from unittest.mock import Mock

    from garlicsmtp.application.onion_presence_http_service import (
        _PresenceRequestHandler,
    )

    handler = _PresenceRequestHandler.__new__(
        _PresenceRequestHandler
    )

    handler.close_connection = False
    handler.rfile = Mock()
    handler.wfile = Mock()
    handler.log_error = Mock()

    handler.rfile.readline.return_value = (
        b"GET /health HTTP/1.0\r\n"
    )

    handler.command = "GET"
    handler.parse_request = Mock(return_value=True)
    handler.do_GET = Mock()

    if phase == "read":
        handler.rfile.readline.side_effect = (
            exception_type("Simulated disconnection")
        )
    else:
        handler.do_GET.side_effect = (
            exception_type("Simulated disconnection")
        )

    handler.handle_one_request()

    assert handler.close_connection is True

    handler.wfile.flush.assert_not_called()

    if phase == "read":
        handler.do_GET.assert_not_called()


@pytest.mark.parametrize(
    "exception_type,handled",
    [
        (TimeoutError, True),
        (BrokenPipeError, True),
        (ConnectionResetError, True),
        (ConnectionAbortedError, True),
        (RuntimeError, False),
        (ValueError, False),
        (PermissionError, False),
    ],
)
def test_onion_presence_http_flush_exception_policy(
    exception_type,
    handled,
):
    from unittest.mock import Mock

    from garlicsmtp.application.onion_presence_http_service import (
        _PresenceRequestHandler,
    )

    handler = _PresenceRequestHandler.__new__(
        _PresenceRequestHandler
    )

    handler.close_connection = False
    handler.rfile = Mock()
    handler.wfile = Mock()
    handler.log_error = Mock()

    handler.rfile.readline.return_value = (
        b"GET /health HTTP/1.0\r\n"
    )

    handler.command = "GET"
    handler.parse_request = Mock(return_value=True)
    handler.do_GET = Mock()

    handler.wfile.flush.side_effect = (
        exception_type("Simulated flush failure")
    )

    if handled:
        handler.handle_one_request()

        assert handler.close_connection is True

    else:
        with pytest.raises(
            exception_type,
            match="Simulated flush failure",
        ):
            handler.handle_one_request()

    handler.do_GET.assert_called_once_with()
    handler.wfile.flush.assert_called_once_with()


@pytest.mark.parametrize(
    "exception_type",
    [
        FileNotFoundError,
        PermissionError,
        OSError,
    ],
)
@pytest.mark.parametrize(
    "phase",
    ["open", "read"],
)
def test_onion_presence_http_website_file_io_failure(
    exception_type,
    phase,
):
    from unittest.mock import patch, mock_open

    from garlicsmtp.application.onion_presence_http_service import (
        _read_limited_website_file,
    )

    mocked_open = mock_open()

    failure = exception_type(
        "Simulated filesystem failure"
    )

    if phase == "open":
        mocked_open.side_effect = failure
    else:
        mocked_open.return_value.read.side_effect = (
            failure
        )

    with patch(
        "builtins.open",
        mocked_open,
    ):
        result = _read_limited_website_file(
            "index.html"
        )

    assert result is None

    mocked_open.assert_called_once_with(
        "index.html",
        "rb",
    )

    if phase == "read":
        mocked_open.return_value.__exit__.assert_called_once()


@pytest.mark.parametrize(
    "request_path",
    ["/", "/style.css"],
)
@pytest.mark.parametrize(
    "exception_type",
    [
        FileNotFoundError,
        PermissionError,
        OSError,
    ],
)
def test_onion_presence_http_recovers_from_website_io_failure(
    tmp_path,
    request_path,
    exception_type,
):
    import http.client
    from unittest.mock import patch

    from garlicsmtp.application.onion_presence_http_service import (
        OnionPresenceHttpService,
    )

    index_file = tmp_path / "index.html"
    css_file = tmp_path / "style.css"

    index_content = b"<html><body>Website</body></html>"
    css_content = b"body { color: black; }"

    index_file.write_bytes(index_content)
    css_file.write_bytes(css_content)

    service = OnionPresenceHttpService(
        port=0,
        website_enabled=True,
        website_index_path=str(index_file),
    )

    def request(path):
        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=5,
        )

        try:
            connection.request("GET", path)
            response = connection.getresponse()

            return (
                response.status,
                response.getheader("Server"),
                response.read(),
            )
        finally:
            connection.close()

    service.start()

    try:
        expected_content = (
            index_content
            if request_path == "/"
            else css_content
        )

        assert request(request_path) == (
            200,
            "GarlicSMTP",
            expected_content,
        )

        with patch(
            "garlicsmtp.application."
            "onion_presence_http_service.open",
            side_effect=exception_type(
                "PRIVATE_FILESYSTEM_DETAILS"
            ),
            create=True,
        ) as mocked_open:
            status, server, body = request(
                request_path
            )

            assert status == 503
            assert server == "GarlicSMTP"

            assert b"PRIVATE_FILESYSTEM_DETAILS" not in body
            assert str(tmp_path).encode() not in body
            assert b"traceback" not in body.lower()
            assert exception_type.__name__.encode() not in body

            mocked_open.assert_called_once()

            assert request("/health") == (
                200,
                "GarlicSMTP",
                b"OK",
            )

        assert request(request_path) == (
            200,
            "GarlicSMTP",
            expected_content,
        )

        assert index_file.read_bytes() == index_content
        assert css_file.read_bytes() == css_content

    finally:
        service.stop()


@pytest.mark.parametrize(
    "exception_type,expected_errors",
    [
        (BrokenPipeError, 0),
        (ConnectionResetError, 0),
        (ConnectionAbortedError, 0),
        (RuntimeError, 3),
    ],
)
def test_onion_presence_http_releases_slot_after_handler_failure(
    monkeypatch,
    exception_type,
    expected_errors,
):
    import http.client
    import threading
    from unittest.mock import Mock

    from garlicsmtp.application.onion_presence_http_service import (
        OnionPresenceHttpService,
        _BoundedThreadingHTTPServer,
        _PresenceRequestHandler,
    )

    monkeypatch.setattr(
        _BoundedThreadingHTTPServer,
        "MAX_CONNECTIONS",
        1,
    )

    original_do_get = _PresenceRequestHandler.do_GET
    original_process_thread = (
        _BoundedThreadingHTTPServer.process_request_thread
    )

    worker_finished = threading.Event()
    error_handler = Mock()

    def failing_do_get(handler):
        if handler.path == "/failure":
            raise exception_type(
                "Simulated handler failure"
            )

        return original_do_get(handler)

    def tracked_process_thread(
        server,
        request,
        client_address,
    ):
        try:
            return original_process_thread(
                server,
                request,
                client_address,
            )
        finally:
            worker_finished.set()

    monkeypatch.setattr(
        _PresenceRequestHandler,
        "do_GET",
        failing_do_get,
    )

    monkeypatch.setattr(
        _BoundedThreadingHTTPServer,
        "process_request_thread",
        tracked_process_thread,
    )

    service = OnionPresenceHttpService(port=0)
    service.start()

    try:
        server = service._server
        server.handle_error = error_handler

        for _ in range(3):
            worker_finished.clear()

            connection = http.client.HTTPConnection(
                "127.0.0.1",
                service.port,
                timeout=5,
            )

            try:
                connection.request("GET", "/failure")

                with pytest.raises(
                    http.client.RemoteDisconnected
                ):
                    connection.getresponse()
            finally:
                connection.close()

            assert worker_finished.wait(timeout=5)

            worker_finished.clear()

            connection = http.client.HTTPConnection(
                "127.0.0.1",
                service.port,
                timeout=5,
            )

            try:
                connection.request("GET", "/health")
                response = connection.getresponse()

                assert response.status == 200
                assert response.read() == b"OK"
            finally:
                connection.close()

            assert worker_finished.wait(timeout=5)

        assert error_handler.call_count == expected_errors

    finally:
        service.stop()


@pytest.mark.parametrize(
    "partial_request",
    [False, True],
)
def test_onion_presence_http_stop_closes_active_connection(
    monkeypatch,
    partial_request,
):
    import socket
    import threading

    from garlicsmtp.application.onion_presence_http_service import (
        OnionPresenceHttpService,
        _BoundedThreadingHTTPServer,
        _PresenceRequestHandler,
    )

    monkeypatch.setattr(
        _BoundedThreadingHTTPServer,
        "SOCKET_IDLE_TIMEOUT",
        30.0,
    )

    monkeypatch.setattr(
        _BoundedThreadingHTTPServer,
        "MAX_CONNECTION_DURATION",
        120.0,
    )

    handler_entered = threading.Event()

    original_handle = _PresenceRequestHandler.handle

    def tracked_handle(handler):
        handler_entered.set()
        return original_handle(handler)

    monkeypatch.setattr(
        _PresenceRequestHandler,
        "handle",
        tracked_handle,
    )

    service = OnionPresenceHttpService(port=0)
    service.start()

    client = None

    try:
        client = socket.create_connection(
            ("127.0.0.1", service.port),
            timeout=5,
        )

        if partial_request:
            client.sendall(
                b"GET /health HTTP/1.0\r\n"
                b"Host: localhost\r\n"
            )

        assert handler_entered.wait(timeout=5)

        service.stop()

        assert service.running is False
        assert service._server is None
        assert service._thread is None

        client.settimeout(2)

        try:
            received = client.recv(4096)
        except (
            ConnectionResetError,
            ConnectionAbortedError,
        ):
            received = b""

        assert received == b""

    finally:
        if client is not None:
            client.close()

        service.stop()


def test_onion_presence_http_stop_releases_all_active_connections(
    monkeypatch,
):
    import socket
    import threading

    from garlicsmtp.application.onion_presence_http_service import (
        OnionPresenceHttpService,
        _BoundedThreadingHTTPServer,
        _PresenceRequestHandler,
    )

    connection_count = 4

    monkeypatch.setattr(
        _BoundedThreadingHTTPServer,
        "MAX_CONNECTIONS",
        connection_count,
    )

    all_entered = threading.Event()
    all_finished = threading.Event()
    counter_lock = threading.Lock()

    entered_count = 0
    finished_count = 0

    original_handle = _PresenceRequestHandler.handle

    original_process_thread = (
        _BoundedThreadingHTTPServer.process_request_thread
    )

    def tracked_handle(handler):
        nonlocal entered_count

        with counter_lock:
            entered_count += 1

            if entered_count == connection_count:
                all_entered.set()

        return original_handle(handler)

    def tracked_process_thread(
        server,
        request,
        client_address,
    ):
        nonlocal finished_count

        try:
            return original_process_thread(
                server,
                request,
                client_address,
            )
        finally:
            with counter_lock:
                finished_count += 1

                if finished_count == connection_count:
                    all_finished.set()

    monkeypatch.setattr(
        _PresenceRequestHandler,
        "handle",
        tracked_handle,
    )

    monkeypatch.setattr(
        _BoundedThreadingHTTPServer,
        "process_request_thread",
        tracked_process_thread,
    )

    service = OnionPresenceHttpService(port=0)
    service.start()

    server = service._server
    clients = []

    try:
        for number in range(connection_count):
            client = socket.create_connection(
                ("127.0.0.1", service.port),
                timeout=5,
            )

            clients.append(client)

            if number % 2 == 0:
                client.sendall(
                    b"GET /health HTTP/1.0\r\n"
                    b"Host: localhost\r\n"
                )

        assert all_entered.wait(timeout=5)

        with server._active_connections_lock:
            assert len(
                server._active_connections
            ) == connection_count

        service.stop()

        for client in clients:
            client.settimeout(2)

            try:
                received = client.recv(4096)
            except (
                ConnectionResetError,
                ConnectionAbortedError,
            ):
                received = b""

            assert received == b""

        assert all_finished.wait(timeout=5)

        with server._active_connections_lock:
            assert not server._active_connections

        acquired_slots = 0

        try:
            for _ in range(connection_count):
                assert server._connection_slots.acquire(
                    blocking=False
                )

                acquired_slots += 1

            assert not server._connection_slots.acquire(
                blocking=False
            )

        finally:
            for _ in range(acquired_slots):
                server._connection_slots.release()

        service.stop()

        assert service.running is False
        assert service._server is None
        assert service._thread is None

    finally:
        for client in clients:
            client.close()

        service.stop()


def test_onion_presence_http_restart_revokes_old_website_connections(
    tmp_path,
    monkeypatch,
):
    import http.client
    import socket
    import threading

    from garlicsmtp.application.onion_presence_http_service import (
        OnionPresenceHttpService,
        _PresenceRequestHandler,
    )

    index_file = tmp_path / "index.html"
    private_file = tmp_path / "private.txt"

    index_content = b"<html>AUTHORIZED_WEBSITE</html>"
    private_content = b"PREVIOUS_WEBSITE_CONTENT"

    index_file.write_bytes(index_content)
    private_file.write_bytes(private_content)

    handler_entered = threading.Event()
    original_handle = _PresenceRequestHandler.handle

    def tracked_handle(handler):
        handler_entered.set()
        return original_handle(handler)

    monkeypatch.setattr(
        _PresenceRequestHandler,
        "handle",
        tracked_handle,
    )

    service = OnionPresenceHttpService(
        port=0,
        website_enabled=True,
        website_index_path=str(index_file),
    )

    def request(path):
        connection = http.client.HTTPConnection(
            "127.0.0.1",
            service.port,
            timeout=5,
        )

        try:
            connection.request("GET", path)
            response = connection.getresponse()

            return response.status, response.read()
        finally:
            connection.close()

    old_client = None

    service.start()

    try:
        assert request("/") == (
            200,
            index_content,
        )

        assert request("/private.txt") == (
            200,
            private_content,
        )

        old_server = service._server

        handler_entered.clear()

        old_client = socket.create_connection(
            ("127.0.0.1", service.port),
            timeout=5,
        )

        old_client.sendall(
            b"GET /private.txt HTTP/1.0\r\n"
            b"Host: localhost\r\n"
        )

        assert handler_entered.wait(timeout=5)

        service.stop()

        service.configure_website(
            enabled=False,
            index_path=None,
        )

        service.start()

        assert service.running is True
        assert service._server is not old_server

        old_client.settimeout(2)

        try:
            old_client.sendall(b"\r\n")
            received = old_client.recv(4096)

        except (
            BrokenPipeError,
            ConnectionResetError,
            ConnectionAbortedError,
        ):
            received = b""

        assert received == b""

        status, body = request("/")

        assert status == 200
        assert b"AUTHORIZED_WEBSITE" not in body
        assert private_content not in body

        status, body = request("/private.txt")

        assert status == 404
        assert private_content not in body

        assert request("/health") == (
            200,
            b"OK",
        )

        assert index_file.read_bytes() == index_content
        assert private_file.read_bytes() == private_content

    finally:
        if old_client is not None:
            old_client.close()

        service.stop()