# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from datetime import UTC, datetime

from garlicsmtp.application import (
    MessagePreviewViewModel,
)
from garlicsmtp.models import (
    Envelope,
    MailHeaders,
    MailMessage,
)
from garlicsmtp.storage.entry import (
    MessageEntry,
)
from garlicsmtp.application import (
    MessageExplorerService,
)


def make_entry(
    *,
    message_id="message-1",
    uid=7,
    sender="alice@test.onion",
    header_sender=None,
    recipients=(
        "bob@test.onion",
    ),
    subject="GarlicSMTP",
    body="Hello from GarlicSMTP",
    flags=(),
):
    headers = MailHeaders()

    if header_sender is not None:
        headers.add(
            "From",
            header_sender,
        )

    if subject is not None:
        headers.add(
            "Subject",
            subject,
        )

    return MessageEntry(
        id=message_id,
        mailbox="bob@test.onion",
        uid=uid,
        message=MailMessage(
            envelope=Envelope(
                sender=sender,
                recipients=list(
                    recipients
                ),
            ),
            headers=headers,
            body=body,
        ),
        internal_date=datetime(
            2026,
            8,
            7,
            9,
            30,
            tzinfo=UTC,
        ),
        flags=set(
            flags
        ),
    )


class FakeExplorer:

    def __init__(
        self,
    ):
        self.entries = {
            (
                "bob@test.onion",
                "message-1",
            ): make_entry(),
        }

        self.calls = []
        self.attachments = {}

    def get_message(
        self,
        mailbox,
        message_id,
    ):
        self.calls.append(
            (
                mailbox,
                message_id,
            )
        )

        return self.entries.get(
            (
                mailbox,
                message_id,
            )
        )

    def list_attachments(
        self,
        message_id,
    ):
        return self.attachments.get(
            message_id,
            []
        )

    def attachment_directory(
        self,
        message_id,
    ):
        return f"/attachments/{message_id}"

    def materialize_attachments(
        self,
        message_id,
        destination,
    ):
        return (
            destination,
            message_id,
        )


def test_message_preview_starts_empty():
    view_model = MessagePreviewViewModel(
        FakeExplorer()
    )

    assert view_model.has_message is False
    assert view_model.mailbox is None
    assert view_model.message_id is None
    assert view_model.sender == ""
    assert view_model.subject == ""
    assert view_model.body == ""
    assert view_model.placeholder_text == (
        "Select a mailbox"
    )
    assert view_model.attachments == ()


def test_message_preview_loads_message():
    explorer = FakeExplorer()

    view_model = MessagePreviewViewModel(
        explorer
    )

    view_model.select_message(
        mailbox="bob@test.onion",
        message_id="message-1",
    )

    assert view_model.has_message is True

    assert view_model.sender == (
        "alice@test.onion"
    )

    assert view_model.recipients == (
        "bob@test.onion",
    )

    assert view_model.recipients_text == (
        "bob@test.onion"
    )

    assert view_model.subject == (
        "GarlicSMTP"
    )

    assert view_model.uid == 7
    assert view_model.uid_text == "7"

    assert view_model.body == (
        "Hello from GarlicSMTP"
    )

    assert view_model.placeholder_text == ""

    assert explorer.calls == [
        (
            "bob@test.onion",
            "message-1",
        ),
    ]


def test_message_preview_prefers_from_header():
    explorer = FakeExplorer()

    explorer.entries[
        (
            "bob@test.onion",
            "message-1",
        )
    ] = make_entry(
        header_sender=(
            "Alice <alice@test.onion>"
        )
    )

    view_model = MessagePreviewViewModel(
        explorer
    )

    view_model.select_message(
        mailbox="bob@test.onion",
        message_id="message-1",
    )

    assert view_model.sender == (
        "Alice <alice@test.onion>"
    )


def test_message_preview_formats_missing_subject():
    explorer = FakeExplorer()

    explorer.entries[
        (
            "bob@test.onion",
            "message-1",
        )
    ] = make_entry(
        subject=None
    )

    view_model = MessagePreviewViewModel(
        explorer
    )

    view_model.select_message(
        mailbox="bob@test.onion",
        message_id="message-1",
    )

    assert view_model.subject == (
        "(No subject)"
    )


def test_message_preview_formats_flags():
    explorer = FakeExplorer()

    explorer.entries[
        (
            "bob@test.onion",
            "message-1",
        )
    ] = make_entry(
        flags=(
            "\\Seen",
            "\\Flagged",
        )
    )

    view_model = MessagePreviewViewModel(
        explorer
    )

    view_model.select_message(
        mailbox="bob@test.onion",
        message_id="message-1",
    )

    assert view_model.flags == (
        "\\Flagged",
        "\\Seen",
    )

    assert "\\Seen" in (
        view_model.flags_text
    )

    assert "\\Flagged" in (
        view_model.flags_text
    )


def test_message_preview_handles_missing_message():
    view_model = MessagePreviewViewModel(
        FakeExplorer()
    )

    view_model.select_message(
        mailbox="bob@test.onion",
        message_id="missing",
    )

    assert view_model.has_message is False

    assert view_model.placeholder_text == (
        "Message unavailable"
    )


def test_message_preview_waits_for_message_selection():
    view_model = MessagePreviewViewModel(
        FakeExplorer()
    )

    view_model.select_message(
        mailbox="bob@test.onion",
        message_id=None,
    )

    assert view_model.has_message is False

    assert view_model.placeholder_text == (
        "Select a message"
    )


def test_message_preview_notifies_listener():
    view_model = MessagePreviewViewModel(
        FakeExplorer()
    )

    notifications = []

    view_model.subscribe(
        lambda: notifications.append(
            "changed"
        )
    )

    view_model.select_message(
        mailbox="bob@test.onion",
        message_id="message-1",
    )

    assert notifications == [
        "changed",
    ]


def test_message_preview_clears_selection():
    view_model = MessagePreviewViewModel(
        FakeExplorer()
    )

    view_model.select_message(
        mailbox="bob@test.onion",
        message_id="message-1",
    )

    view_model.clear()

    assert view_model.has_message is False
    assert view_model.mailbox is None
    assert view_model.message_id is None

    assert view_model.placeholder_text == (
        "Select a mailbox"
    )


def test_message_preview_refreshes_message():
    explorer = FakeExplorer()

    view_model = MessagePreviewViewModel(
        explorer
    )

    view_model.select_message(
        mailbox="bob@test.onion",
        message_id="message-1",
    )

    explorer.entries[
        (
            "bob@test.onion",
            "message-1",
        )
    ] = make_entry(
        subject="Updated subject"
    )

    view_model.refresh()

    assert view_model.subject == (
        "Updated subject"
    )


def test_message_preview_view_model_exposes_size_text():
    explorer = FakeExplorer()

    view_model = MessagePreviewViewModel(
        explorer
    )

    view_model.select_message(
        mailbox="bob@test.onion",
        message_id="message-1",
    )

    entry = explorer.entries[
        (
            "bob@test.onion",
            "message-1",
        )
    ]

    expected_size = (
        MessageExplorerService.resolve_size(
            entry.message
        )
    )

    assert view_model.size == expected_size
    assert view_model.size_text == (
        f"{expected_size} B"
    )

def test_message_preview_view_model_formats_size_in_kilobytes():
    assert (
        MessagePreviewViewModel._format_size(
            2048
        )
        == "2.0 KB"
    )


def test_message_preview_view_model_formats_size_in_megabytes():
    assert (
        MessagePreviewViewModel._format_size(
            2 * 1024 * 1024
        )
        == "2.0 MB"
    )


def test_message_preview_view_model_recognizes_html_content():
    explorer = FakeExplorer()

    entry = make_entry()

    entry.message.headers.add(
        "Content-Type",
        "text/html; charset=utf-8",
    )

    entry.message.body = (
        "<p>Hello from <strong>GarlicSMTP</strong></p>"
    )

    explorer.entries[
        (
            "bob@test.onion",
            "message-1",
        )
    ] = entry

    view_model = MessagePreviewViewModel(
        explorer
    )

    view_model.select_message(
        mailbox="bob@test.onion",
        message_id="message-1",
    )

    assert view_model.content_type == "text/html"

    assert view_model.is_html is True

    assert view_model.body == (
        "<p>Hello from "
        "<strong>GarlicSMTP</strong></p>"
    )


def test_message_preview_view_model_exposes_safe_html_fallback():
    explorer = FakeExplorer()

    entry = make_entry()

    entry.message.headers.add(
        "Content-Type",
        "text/html; charset=utf-8",
    )

    entry.message.body = (
        "<p>Hello from "
        "<strong>GarlicSMTP</strong></p>"
    )

    explorer.entries[
        (
            "bob@test.onion",
            "message-1",
        )
    ] = entry

    view_model = MessagePreviewViewModel(
        explorer
    )

    view_model.select_message(
        mailbox="bob@test.onion",
        message_id="message-1",
    )

    assert view_model.display_body == (
        "Hello from GarlicSMTP"
    )


def test_message_preview_view_model_derives_size_from_message():
    explorer = FakeExplorer()

    entry = make_entry()

    entry.message.headers.add(
        "Subject",
        "Size test",
    )
    entry.message.body = "Hello GarlicSMTP"

    explorer.entries[
        (
            "bob@test.onion",
            "message-1",
        )
    ] = entry

    view_model = MessagePreviewViewModel(
        explorer
    )

    view_model.select_message(
        mailbox="bob@test.onion",
        message_id="message-1",
    )

    assert view_model.size > 0
    assert view_model.size_text != "0 B"


def test_message_preview_exposes_attachments():
    explorer = FakeExplorer()

    attachment = object()

    explorer.attachments[
        "message-1"
    ] = [
        attachment,
    ]

    view_model = MessagePreviewViewModel(
        explorer
    )

    view_model.select_message(
        mailbox="bob@test.onion",
        message_id="message-1",
    )

    assert view_model.attachments == (
        attachment,
    )


def test_message_preview_exposes_attachment_directory():
    explorer = FakeExplorer()

    view_model = MessagePreviewViewModel(
        explorer
    )

    view_model.select_message(
        mailbox="bob@test.onion",
        message_id="message-1",
    )

    assert (
        view_model.attachment_directory
        == "/attachments/message-1"
    )


def test_message_preview_materializes_selected_attachments(
    tmp_path,
):
    explorer = FakeExplorer()

    view_model = MessagePreviewViewModel(
        explorer
    )

    view_model.select_message(
        mailbox="bob@test.onion",
        message_id="message-1",
    )

    destination = (
        tmp_path
        / "materialized"
    )

    result = (
        view_model.materialize_attachments(
            destination
        )
    )

    assert result == (
        destination,
        "message-1",
    )