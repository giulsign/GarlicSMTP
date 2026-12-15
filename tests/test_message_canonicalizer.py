# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import pytest

from garlicsmtp.models import (
    Envelope,
    MailHeaders,
    MailMessage,
)
from garlicsmtp.security.canonicalizer import (
    MessageCanonicalizer,
)
from garlicsmtp.security.signature_header import (
    SIGNATURE_HEADER,
)


def test_canonicalizer_is_deterministic():
    first = MailMessage(
        envelope=Envelope(
            sender="alice@test.onion",
            recipients=[
                "bob@test.onion",
            ],
        ),
        headers=MailHeaders(
            fields={
                "Subject": "Hello",
                "Content-Type": "text/plain",
            }
        ),
        body="Hello Bob",
    )

    second = MailMessage(
        envelope=Envelope(
            sender="alice@test.onion",
            recipients=[
                "bob@test.onion",
            ],
        ),
        headers=MailHeaders(
            fields={
                "Content-Type": "text/plain",
                "Subject": "Hello",
            }
        ),
        body="Hello Bob",
    )

    assert (
        MessageCanonicalizer.canonicalize(first)
        == MessageCanonicalizer.canonicalize(second)
    )


def build_message():
    return MailMessage(
        envelope=Envelope(
            sender="alice@test.onion",
            recipients=[
                "bob@test.onion",
            ],
        ),
        headers=MailHeaders(
            fields={
                "Subject": "Hello",
                "Content-Type": "text/plain",
            }
        ),
        body="Hello Bob",
    )


def test_canonicalizer_changes_when_sender_changes():
    first = build_message()
    second = build_message()

    second.envelope.sender = "mallory@test.onion"

    assert (
        MessageCanonicalizer.canonicalize(first)
        != MessageCanonicalizer.canonicalize(second)
    )


def test_canonicalizer_changes_when_recipients_change():
    first = build_message()
    second = build_message()

    second.envelope.recipients = [
        "carol@test.onion",
    ]

    assert (
        MessageCanonicalizer.canonicalize(first)
        != MessageCanonicalizer.canonicalize(second)
    )


def test_canonicalizer_changes_when_header_changes():
    first = build_message()
    second = build_message()

    second.headers.fields["Subject"] = "Changed"

    assert (
        MessageCanonicalizer.canonicalize(first)
        != MessageCanonicalizer.canonicalize(second)
    )


def test_canonicalizer_changes_when_body_changes():
    first = build_message()
    second = build_message()

    second.body = "Modified body"

    assert (
        MessageCanonicalizer.canonicalize(first)
        != MessageCanonicalizer.canonicalize(second)
    )


def test_canonicalizer_returns_utf8_bytes():
    message = build_message()
    message.body = "Caffè ☕"

    canonical = MessageCanonicalizer.canonicalize(
        message
    )

    assert isinstance(canonical, bytes)
    assert "Caffè ☕" in canonical.decode("utf-8")


def test_canonicalizer_excludes_signature_header():
    first = build_message()
    second = build_message()

    first.headers.fields[
        SIGNATURE_HEADER
    ] = (
        "v=1; alg=ed25519; "
        "key=abc; sig=first"
    )

    second.headers.fields[
        SIGNATURE_HEADER
    ] = (
        "v=1; alg=ed25519; "
        "key=abc; sig=second"
    )

    assert (
        MessageCanonicalizer.canonicalize(first)
        == MessageCanonicalizer.canonicalize(second)
    )


def test_canonicalizer_normalizes_header_names_case_insensitively():
    first = MailMessage(
        envelope=Envelope(
            sender="alice@sender.onion",
            recipients=[
                "bob@receiver.onion",
            ],
        ),
        headers=MailHeaders(
            fields={
                "Subject": "Hello",
            }
        ),
        body="Hello",
    )

    second = MailMessage(
        envelope=Envelope(
            sender="alice@sender.onion",
            recipients=[
                "bob@receiver.onion",
            ],
        ),
        headers=MailHeaders(
            fields={
                "subject": "Hello",
            }
        ),
        body="Hello",
    )

    assert (
        MessageCanonicalizer.canonicalize(first)
        == MessageCanonicalizer.canonicalize(second)
    )


def test_canonicalizer_excludes_signature_header_case_insensitively():
    first = build_message()
    second = build_message()

    first.headers.fields[
        "X-GarlicSMTP-Signature"
    ] = "v=1; alg=ed25519; key=abc; sig=first"

    second.headers.fields[
        "x-garlicsmtp-signature"
    ] = "v=1; alg=ed25519; key=abc; sig=second"

    assert (
        MessageCanonicalizer.canonicalize(first)
        == MessageCanonicalizer.canonicalize(second)
    )


def test_canonicalizer_distinguishes_unicode_normalization_forms():
    first = build_message()
    second = build_message()

    first.body = "Café"
    second.body = "Cafe\u0301"

    assert first.body != second.body

    assert (
        MessageCanonicalizer.canonicalize(first)
        != MessageCanonicalizer.canonicalize(second)
    )


def test_canonicalizer_changes_when_recipient_order_changes():
    first = build_message()
    second = build_message()

    first.envelope.recipients = [
        "bob@test.onion",
        "carol@test.onion",
    ]

    second.envelope.recipients = [
        "carol@test.onion",
        "bob@test.onion",
    ]

    assert (
        MessageCanonicalizer.canonicalize(first)
        != MessageCanonicalizer.canonicalize(second)
    )


@pytest.mark.parametrize(
    "header_name",
    [
        "Subject",
        "From",
        "To",
        "X-GarlicSMTP-Signature",
    ],
)
def test_canonicalizer_rejects_duplicate_header_names(
    message,
    header_name,
):
    message.headers.fields = {
        header_name: "value",
        header_name.lower(): "value",
    }

    with pytest.raises(ValueError):
        MessageCanonicalizer.canonicalize(
            message
        )


@pytest.mark.parametrize(
    "name,value",
    [
        (None, "value"),
        (123, "value"),
        (b"Subject", "value"),
        ("Subject", None),
        ("Subject", 123),
        ("Subject", True),
        ("Subject", []),
        ("Subject", {}),
    ],
)
def test_canonicalizer_rejects_invalid_header_types(
    message,
    name,
    value,
):
    message.headers.fields = {
        name: value,
    }

    with pytest.raises(ValueError):
        MessageCanonicalizer.canonicalize(
            message
        )


@pytest.mark.parametrize(
    "body",
    [
        None,
        False,
        0,
        123,
        [],
        {},
        b"",
        b"message",
    ],
)
def test_canonicalizer_rejects_invalid_body_types(
    message,
    body,
):
    message.body = body

    with pytest.raises(ValueError):
        MessageCanonicalizer.canonicalize(
            message
        )