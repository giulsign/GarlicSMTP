# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import pytest

from garlicsmtp.queue.manager import QueueManager
from garlicsmtp.queue.stage import QueueStage
from garlicsmtp.storage.delivery_stage import (
    DeliveryStage,
)

from garlicsmtp.storage.store import (
    MessageStore,
)
from garlicsmtp.core.pipeline import PipelineContext
from garlicsmtp.storage.entry import (
    VerificationStatus,
)
from unittest.mock import Mock
from garlicsmtp.smtp.mime import (
    MimeAttachment,
)
from garlicsmtp.storage.attachment_store import (
    AttachmentStore,
)


def test_delivery_stage_stores_local_message(
    message,
):

    message.envelope.recipients = [
        "bob@example.onion"
    ]

    store = MessageStore()

    queue = QueueManager()

    stage = DeliveryStage(
        store=store,
        queue_stage=QueueStage(queue),
        local_domains={
            "example.onion",
        },
    )

    context = PipelineContext(
        message=message,
    )

    stage.process(context)

    ids = store.list_messages(
        "bob@example.onion"
    )

    assert len(ids) == 1

    stored = store.get(
        "bob@example.onion",
        ids[0],
    )

    assert stored is message

    assert queue.size() == 0


def test_delivery_stage_queues_remote_message(
    message,
):
    from cryptography.hazmat.primitives.asymmetric.x25519 import (
        X25519PrivateKey,
    )
    from garlicsmtp.security.encryption_key_store import (
        MemoryEncryptionKeyStore,
    )
    from garlicsmtp.security.encryptor import (
        ENCRYPTION_HEADER,
        MessageEncryptor,
    )
    from garlicsmtp.security.decryptor import (
        MessageDecryptor,
    )

    host = "a" * 56 + ".onion"
    recipient = f"bob@{host}"

    message.envelope.recipients = [
        recipient
    ]

    message.body = "REMOTE-MESSAGE-SENTINEL"

    private_key = X25519PrivateKey.generate()

    key_store = MemoryEncryptionKeyStore()

    key_store.remember(
        host,
        private_key.public_key().public_bytes_raw(),
    )

    store = MessageStore()

    queue = QueueManager()

    stage = DeliveryStage(
        store=store,
        queue_stage=QueueStage(queue),
        local_domains={
            "example.onion",
        },
        encryptor=MessageEncryptor(),
        encryption_key_store=key_store,
    )

    context = PipelineContext(
        message=message,
    )

    stage.process(context)

    assert context.accepted is True
    assert queue.size() == 1

    assert store.list_messages(
        recipient
    ) == []

    item = queue.dequeue()

    assert item.message is not message

    assert (
        item.message.headers.get(
            ENCRYPTION_HEADER
        )
        is not None
    )

    assert message.body not in item.message.body

    decrypted = MessageDecryptor().decrypt(
        item.message,
        private_key,
    )

    assert decrypted.body == message.body

    assert decrypted.envelope.recipients == [
        recipient
    ]


@pytest.mark.parametrize(
    "uppercase_domain",
    [False, True],
)
def test_delivery_stage_keeps_authorized_local_recipient_out_of_queue(
    message,
    uppercase_domain,
):
    from cryptography.hazmat.primitives.asymmetric.x25519 import (
        X25519PrivateKey,
    )
    from garlicsmtp.application.address_policy import (
        AddressPolicy,
    )
    from garlicsmtp.security.encryption_key_store import (
        MemoryEncryptionKeyStore,
    )
    from garlicsmtp.security.encryptor import (
        MessageEncryptor,
    )

    hostname = "a" * 56 + ".onion"

    recipient_domain = (
        hostname.upper()
        if uppercase_domain
        else hostname
    )

    recipient = f"garlicsmtp@{recipient_domain}"

    policy = AddressPolicy()
    policy.set_local_hostname(hostname)

    assert policy.allows_incoming_recipient(recipient)

    message.envelope.recipients = [recipient]

    private_key = X25519PrivateKey.generate()

    key_store = MemoryEncryptionKeyStore()

    key_store.remember(
        hostname,
        private_key.public_key().public_bytes_raw(),
    )

    store = MessageStore()
    queue = QueueManager()

    stage = DeliveryStage(
        store=store,
        queue_stage=QueueStage(queue),
        local_domains={hostname},
        encryptor=MessageEncryptor(),
        encryption_key_store=key_store,
    )

    context = PipelineContext(
        message=message,
    )

    stage.process(context)

    assert queue.size() == 0


def test_delivery_stage_preserves_verification_status(
    message,
):
    store = MessageStore()

    queue_stage = Mock()

    stage = DeliveryStage(
        store=store,
        queue_stage=queue_stage,
        local_domains={"test.onion"},
    )

    context = PipelineContext(
        message=message,
        verification_status=(
            VerificationStatus.VERIFIED
        ),
    )

    result = stage.process(context)

    entries = store.list_entries(
        "bob@test.onion"
    )

    assert result is context
    assert len(entries) == 1
    assert (
        entries[0].verification_status
        == VerificationStatus.VERIFIED
    )

    queue_stage.process.assert_not_called()


def test_delivery_stage_stores_local_attachments(
    tmp_path,
    message,
    dek,
):
    message.envelope.recipients = [
        "bob@example.onion"
    ]

    attachment_store = AttachmentStore(
        tmp_path / "attachments",
                           dek=dek,
    )

    store = MessageStore(
        attachment_store=attachment_store,
    )

    queue = QueueManager()

    stage = DeliveryStage(
        store=store,
        queue_stage=QueueStage(queue),
        local_domains={
            "example.onion",
        },
    )

    context = PipelineContext(
        message=message,
        attachments=[
            MimeAttachment(
                filename="document.pdf",
                declared_mime="application/pdf",
                content=b"%PDF-1.4\n",
            ),
        ],
    )

    stage.process(context)

    ids = store.list_messages(
        "bob@example.onion"
    )

    assert len(ids) == 1

    attachments = (
        attachment_store.list_for_message(
            ids[0]
        )
    )

    assert len(attachments) == 1
    assert (
        attachments[0].filename
        == "document.pdf"
    )
    assert (
        attachments[0].declared_mime
        == "application/pdf"
    )
    assert (
        attachments[0].content
        == b"%PDF-1.4\n"
    )


def test_delivery_stage_rolls_back_local_message_when_attachment_save_fails(
    tmp_path,
    message,
    dek,
):
    message.envelope.recipients = [
        "bob@example.onion"
    ]

    attachment_store = AttachmentStore(
        tmp_path / "attachments",
                           dek=dek,
    )

    attachment_store.save = Mock(
        side_effect=OSError(
            "attachment write failed"
        )
    )

    store = MessageStore(
        attachment_store=attachment_store,
    )

    stage = DeliveryStage(
        store=store,
        queue_stage=QueueStage(
            QueueManager()
        ),
        local_domains={
            "example.onion",
        },
    )

    context = PipelineContext(
        message=message,
        attachments=[
            MimeAttachment(
                filename="document.pdf",
                declared_mime="application/pdf",
                content=b"%PDF-1.4\n",
            ),
        ],
    )

    with pytest.raises(
        OSError,
        match="attachment write failed",
    ):
        stage.process(context)

    assert store.list_messages(
        "bob@example.onion"
    ) == []


def test_delivery_stage_removes_written_attachments_when_later_save_fails(
    tmp_path,
    message,
    dek,
):
    message.envelope.recipients = [
        "bob@example.onion"
    ]

    attachment_store = AttachmentStore(
        tmp_path / "attachments",
                           dek=dek,
    )

    real_save = attachment_store.save
    calls = 0

    def failing_save(**kwargs):
        nonlocal calls
        calls += 1

        if calls == 2:
            raise OSError(
                "attachment write failed"
            )

        return real_save(**kwargs)

    attachment_store.save = Mock(
        side_effect=failing_save
    )

    store = MessageStore(
        attachment_store=attachment_store,
    )

    stage = DeliveryStage(
        store=store,
        queue_stage=QueueStage(
            QueueManager()
        ),
        local_domains={
            "example.onion",
        },
    )

    context = PipelineContext(
        message=message,
        attachments=[
            MimeAttachment(
                filename="first.pdf",
                declared_mime="application/pdf",
                content=b"%PDF-1.4\nfirst",
            ),
            MimeAttachment(
                filename="second.pdf",
                declared_mime="application/pdf",
                content=b"%PDF-1.4\nsecond",
            ),
        ],
    )

    with pytest.raises(
        OSError,
        match="attachment write failed",
    ):
        stage.process(context)

    assert store.list_messages(
        "bob@example.onion"
    ) == []

    attachments_path = (
        tmp_path / "attachments"
    )

    assert (
        not attachments_path.exists()
        or list(
            attachments_path.iterdir()
        ) == []
    )


def test_delivery_stage_accepts_local_message_without_attachments(
    tmp_path,
    message,
    dek,
):
    message.envelope.recipients = [
        "bob@example.onion"
    ]

    store = MessageStore(
        attachment_store=AttachmentStore(
            tmp_path / "attachments",
                             dek=dek,
        ),
    )

    stage = DeliveryStage(
        store=store,
        queue_stage=QueueStage(
            QueueManager()
        ),
        local_domains={
            "example.onion",
        },
    )

    context = PipelineContext(
        message=message,
        attachments=None,
    )

    result = stage.process(context)

    assert result is context
    assert len(
        store.list_messages(
            "bob@example.onion"
        )
    ) == 1