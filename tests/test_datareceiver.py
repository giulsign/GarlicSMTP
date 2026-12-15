# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
)

from garlicsmtp.models import (
    Envelope,
    MailHeaders,
    MailMessage,
)
from garlicsmtp.security.signer import MessageSigner
from garlicsmtp.smtp.engine import SMTPEngine
from garlicsmtp.smtp.session import SMTPSession
from garlicsmtp.smtp.state import SMTPState


def test_smtp_engine_receives_text_plain_message():
    engine = SMTPEngine()

    session = SMTPSession("127.0.0.1")
    session.state = session.state.RECEIVE_DATA

    lines = [
        "Subject: Test",
        "Content-Type: text/plain",
        "",
        "Prima riga",
        "Seconda riga",
        ".",
    ]

    for line in lines:
        done = engine.receive_data(
            session,
            line,
        )

        if done:
            break

    assert done is True

    assert session.message.headers.get(
        "Subject"
    ) == "Test"

    assert session.message.headers.get(
        "Content-Type"
    ) == "text/plain"

    assert session.message.body == (
        "Prima riga\n"
        "Seconda riga"
    )


def test_smtp_engine_receives_quoted_printable_text():
    engine = SMTPEngine()

    session = SMTPSession("127.0.0.1")
    session.state = session.state.RECEIVE_DATA

    lines = [
        "Subject: Test",
        "Content-Type: text/plain",
        "Content-Transfer-Encoding: quoted-printable",
        "",
        "Ciao=20Giuliano!",
        ".",
    ]

    for line in lines:
        done = engine.receive_data(
            session,
            line,
        )

        if done:
            break

    assert done is True

    assert session.message.headers.get(
        "Content-Transfer-Encoding"
    ) == "quoted-printable"

    assert session.message.body == (
        "Ciao Giuliano!"
    )


def test_smtp_engine_prefers_plain_text_in_multipart_alternative():
    engine = SMTPEngine()

    session = SMTPSession("127.0.0.1")
    session.state = session.state.RECEIVE_DATA

    lines = [
        "Subject: Multipart Test",
        'Content-Type: multipart/alternative; boundary="abc123"',
        "",
        "--abc123",
        "Content-Type: text/plain; charset=utf-8",
        "",
        "Hello from plain text",
        "--abc123",
        "Content-Type: text/html; charset=utf-8",
        "",
        "<p>Hello from <strong>HTML</strong></p>",
        "--abc123--",
        ".",
    ]

    for line in lines:
        done = engine.receive_data(
            session,
            line,
        )

        if done:
            break

    assert done is True

    assert session.message.headers.get(
        "Content-Type"
    ) == (
        'multipart/alternative; boundary="abc123"'
    )

    assert session.message.body == (
        "Hello from plain text"
    )


def test_smtp_engine_rejects_duplicate_signature_header():
    engine = SMTPEngine()

    session = SMTPSession("127.0.0.1")
    session.state = session.state.RECEIVE_DATA

    lines = [
        "X-GarlicSMTP-Signature: first",
        "x-garlicsmtp-signature: second",
        "",
        "Hello",
        ".",
    ]

    for line in lines:
        done = engine.receive_data(
            session,
            line,
        )

        if done:
            break

    assert done is True
    assert session.data_error == "Invalid message headers"
    assert session.state == session.state.WAIT_MAIL


def test_smtp_engine_rejects_duplicate_signature_even_if_one_is_valid():
    private_key = Ed25519PrivateKey.generate()
    signer = MessageSigner(private_key)

    message = MailMessage(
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

    signer.sign(message)

    valid_signature = message.headers.get(
        "X-GarlicSMTP-Signature"
    )

    session = SMTPSession("127.0.0.1")
    session.state = session.state.RECEIVE_DATA

    session.message.envelope.sender = (
        message.envelope.sender
    )
    session.message.envelope.recipients = list(
        message.envelope.recipients
    )

    lines = [
        "Subject: Hello",
        "X-GarlicSMTP-Signature: malformed",
        f"x-garlicsmtp-signature: {valid_signature}",
        "",
        "Hello",
        ".",
    ]

    engine = SMTPEngine()

    for line in lines:
        done = engine.receive_data(
            session,
            line,
        )

        if done:
            break

    assert done is True
    assert session.data_error == "Invalid message headers"
    assert session.state == session.state.WAIT_MAIL


def test_smtp_engine_rejects_malformed_base64_body():
    session = SMTPSession(
        client_ip="127.0.0.1"
    )

    session.state = SMTPState.RECEIVE_DATA

    engine = SMTPEngine()

    lines = [
        "Content-Type: text/plain; charset=utf-8",
        "Content-Transfer-Encoding: base64",
        "",
        "%%%not-valid-base64%%%",
    ]

    for line in lines:
        assert (
            engine.receive_data(
                session,
                line,
            )
            is False
        )

    assert (
        engine.receive_data(
            session,
            ".",
        )
        is True
    )

    assert session.data_error
    assert session.state == SMTPState.WAIT_MAIL


def test_smtp_engine_rejects_malformed_multipart_alternative():
    session = SMTPSession(
        client_ip="127.0.0.1"
    )

    session.state = SMTPState.RECEIVE_DATA

    engine = SMTPEngine()

    lines = [
        (
            "Content-Type: multipart/alternative; "
            'boundary="garlic-boundary"'
        ),
        "",
        "This is not a valid multipart body",
    ]

    for line in lines:
        assert (
            engine.receive_data(
                session,
                line,
            )
            is False
        )

    assert (
        engine.receive_data(
            session,
            ".",
        )
        is True
    )

    assert session.data_error
    assert session.state == SMTPState.WAIT_MAIL