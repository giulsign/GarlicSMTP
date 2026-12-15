# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.models import MailHeaders


def test_mail_headers_get_is_case_insensitive():
    headers = MailHeaders()

    headers.add(
        "Content-Type",
        "text/plain",
    )

    assert (
        headers.get("content-type")
        == "text/plain"
    )

    assert (
        headers.get("CONTENT-TYPE")
        == "text/plain"
    )


def test_mail_headers_get_case_insensitive_preserves_default():
    headers = MailHeaders()

    assert (
        headers.get(
            "missing-header",
            "fallback",
        )
        == "fallback"
    )


def test_mail_headers_add_replaces_case_insensitively():
    headers = MailHeaders()

    headers.add(
        "Subject",
        "first",
    )

    headers.add(
        "subject",
        "second",
    )

    assert len(headers.fields) == 1

    assert (
        headers.get("Subject")
        == "second"
    )
