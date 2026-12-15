# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.application.compose_view_model import (
    ComposeViewModel,
)


class FakeComposer:

    def __init__(self):
        self.calls = []

    def send(
        self,
        *,
        sender,
        recipient,
        subject,
        body,
        attachments=None,
    ):
        self.calls.append(
            {
                "sender": sender,
                "recipient": recipient,
                "subject": subject,
                "body": body,
                "attachments": attachments,
            }
        )

        return True


def test_compose_view_model_sends_message():
    composer = FakeComposer()

    view_model = ComposeViewModel(
        composer
    )

    view_model.sender = (
        "alice@sender.onion"
    )

    view_model.recipient = (
        "bob@receiver.onion"
    )

    view_model.subject = "Hello"

    view_model.body = (
        "Hello from GarlicSMTP"
    )

    result = view_model.send()

    assert result is True

    assert composer.calls == [
        {
            "sender": (
                "alice@sender.onion"
            ),
            "recipient": (  
                "bob@receiver.onion"
            ),
            "subject": "Hello",
            "body": (
                "Hello from GarlicSMTP"
            ),
            "attachments": []
        }
    ]


def test_compose_view_model_clears_after_successful_send():
    composer = FakeComposer()

    view_model = ComposeViewModel(
        composer
    )

    view_model.sender = (
        "alice@sender.onion"
    )
    view_model.recipient = (
        "bob@receiver.onion"
    )
    view_model.subject = "Hello"
    view_model.body = "Body"

    assert view_model.send() is True

    assert view_model.sender == ""
    assert view_model.recipient == ""
    assert view_model.subject == ""
    assert view_model.body == ""


def test_compose_view_model_sets_default_sender():
    composer = FakeComposer()

    view_model = ComposeViewModel(
        composer
    )

    hostname = (
        ("a" * 56)
        + ".onion"
    )

    view_model.set_default_sender(
        hostname
    )

    assert view_model.sender == (
        "garlicsmtp@"
        + hostname
    )


def test_compose_view_model_does_not_replace_existing_sender():
    composer = FakeComposer()

    view_model = ComposeViewModel(
        composer
    )

    view_model.sender = (
        "alice@example.onion"
    )

    view_model.set_default_sender(
        ("a" * 56)
        + ".onion"
    )

    assert view_model.sender == (
        "alice@example.onion"
    )


def test_compose_view_model_sends_attachments():
    composer = FakeComposer()

    view_model = ComposeViewModel(
        composer
    )

    attachment = object()

    view_model.sender = (
        "alice@sender.onion"
    )
    view_model.recipient = (
        "bob@receiver.onion"
    )
    view_model.subject = "Attachment"
    view_model.body = "Hello Bob"
    view_model.attachments = [
        attachment
    ]

    result = view_model.send()

    assert result is True

    assert composer.calls[0][
        "attachments"
    ] == [
        attachment
    ]


def test_compose_view_model_clears_attachments_after_successful_send():
    composer = FakeComposer()

    view_model = ComposeViewModel(
        composer
    )

    view_model.sender = (
        "alice@sender.onion"
    )
    view_model.recipient = (
        "bob@receiver.onion"
    )
    view_model.subject = "Attachment"
    view_model.body = "Hello Bob"
    view_model.attachments = [
        object()
    ]

    assert view_model.send() is True

    assert view_model.attachments == []