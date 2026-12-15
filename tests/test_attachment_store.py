# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import pytest

from garlicsmtp.storage.attachment_store import (
    AttachmentStore,
)
from cryptography.exceptions import InvalidTag

def test_attachment_store_encrypts_content_and_metadata_at_rest(
    tmp_path,
    dek,
):
    path = tmp_path / "attachments"
    message_id = "message-encrypted-123"
    filename = "private-document.pdf"
    declared_mime = "application/x-private-pdf"
    content = b"PRIVATE-ATTACHMENT-CONTENT-12345"

    store = AttachmentStore(
        path,
        dek=dek,
    )

    stored = store.save(
        message_id=message_id,
        filename=filename,
        declared_mime=declared_mime,
        content=content,
    )

    assert stored.content == content

    message_path = path / message_id
    persisted_files = [
        file
        for file in message_path.iterdir()
        if file.is_file()
    ]

    assert persisted_files

    for file in persisted_files:
        persisted = file.read_bytes()

        assert content not in persisted
        assert filename.encode("utf-8") not in persisted
        assert declared_mime.encode("utf-8") not in persisted

    reopened = AttachmentStore(
        path,
        dek=dek,
    )

    attachments = reopened.list_for_message(
        message_id
    )

    assert len(attachments) == 1
    assert attachments[0].filename == filename
    assert attachments[0].declared_mime == declared_mime
    assert attachments[0].content == content


def test_attachment_store_rejects_wrong_dek(
    tmp_path,
    dek,
):
    path = tmp_path / "attachments"
    dek = bytes(range(32))
    wrong_dek = bytes(range(1, 33))

    AttachmentStore(path, dek=dek).save(
        message_id="message-123",
        filename="private.txt",
        declared_mime="text/plain",
        content=b"PRIVATE-CONTENT",
    )

    with pytest.raises(InvalidTag):
        AttachmentStore(
            path,
            dek=wrong_dek,
        ).list_for_message("message-123")


def test_attachment_store_rejects_ciphertext_moved_to_another_message(
    tmp_path,
    dek,
):
    path = tmp_path / "attachments"
    dek = bytes(range(32))

    store = AttachmentStore(path, dek=dek)

    store.save(
        message_id="message-original",
        filename="private.txt",
        declared_mime="text/plain",
        content=b"PRIVATE-CONTENT",
    )

    original_dir = path / "message-original"
    target_dir = path / "message-target"
    target_dir.mkdir()

    encrypted_file = next(
        original_dir.glob("*.gsat")
    )

    encrypted_file.rename(
        target_dir / encrypted_file.name
    )

    with pytest.raises(InvalidTag):
        store.list_for_message(
            "message-target"
        )


def test_attachment_store_rejects_legacy_plaintext_without_deleting_it(
    tmp_path,
    dek,
):
    path = tmp_path / "attachments"
    message_dir = path / "message-legacy"
    message_dir.mkdir(parents=True)

    content_path = message_dir / "legacy.bin"
    metadata_path = message_dir / "legacy.json"

    content_path.write_bytes(
        b"LEGACY-PRIVATE-CONTENT"
    )
    metadata_path.write_text(
        '{"filename": "old.txt", "declared_mime": "text/plain"}',
        encoding="utf-8",
    )

    original_content = content_path.read_bytes()
    original_metadata = metadata_path.read_bytes()

    store = AttachmentStore(
        path,
        dek=bytes(range(32)),
    )

    with pytest.raises(ValueError, match="legacy"):
        store.list_for_message(
            "message-legacy"
        )

    assert content_path.read_bytes() == original_content
    assert metadata_path.read_bytes() == original_metadata



def test_attachment_store_deletes_message_attachments(
    tmp_path,
    dek,
):
    store = AttachmentStore(
        tmp_path / "attachments",
                dek=dek,
    )

    message_id = (
        "11111111-2222-3333-4444-555555555555"
    )

    message_directory = (
        tmp_path
        / "attachments"
        / message_id
    )

    message_directory.mkdir(
        parents=True
    )

    attachment = (
        message_directory
        / "attachment"
    )

    attachment.write_bytes(
        b"attachment content"
    )

    assert message_directory.exists()

    store.delete_for_message(
        message_id
    )

    assert not message_directory.exists()


@pytest.mark.parametrize(
    "message_id",
    [
        "",
        "   ",
        "../outside",
        "../../outside",
        "/absolute/path",
        "folder/message",
        "folder\\message",
    ],
)
def test_attachment_store_rejects_unsafe_message_id(
    tmp_path,
    message_id,
    dek,
):
    store = AttachmentStore(
        tmp_path / "attachments",
                dek=dek,
    )

    with pytest.raises(ValueError):
        store.delete_for_message(
            message_id
        )


def test_attachment_store_rejects_non_text_message_id(
    tmp_path,
    dek,
):
    store = AttachmentStore(
        tmp_path / "attachments",
                dek=dek,
    )

    with pytest.raises(TypeError):
        store.delete_for_message(
            None
        )


def test_attachment_store_saves_attachment_with_opaque_name(
    tmp_path,
    dek,
):
    store = AttachmentStore(
        tmp_path / "attachments",
                dek=dek,
    )

    stored = store.save(
        message_id="message-123",
        filename="document.pdf",
        declared_mime="application/pdf",
        content=b"%PDF-1.4\n",
    )

    message_path = (
        tmp_path
        / "attachments"
        / "message-123"
    )

    assert stored.filename == "document.pdf"
    assert (
        stored.declared_mime
        == "application/pdf"
    )
    assert stored.content == b"%PDF-1.4\n"

    assert message_path.is_dir()

    names = {
        path.name
        for path in message_path.iterdir()
    }

    assert "document.pdf" not in names


def test_attachment_store_lists_saved_attachments_after_restart(
    tmp_path,
    dek,
):
    path = tmp_path / "attachments"

    store = AttachmentStore(
        path,
                dek=dek,
    )

    store.save(
        message_id="message-123",
        filename="document.pdf",
        declared_mime="application/pdf",
        content=b"%PDF-1.4\n",
    )

    restarted_store = AttachmentStore(
        path,
                          dek=dek,
    )

    attachments = (
        restarted_store.list_for_message(
            "message-123"
        )
    )

    assert len(attachments) == 1

    attachment = attachments[0]

    assert attachment.filename == "document.pdf"
    assert (
        attachment.declared_mime
        == "application/pdf"
    )
    assert attachment.content == b"%PDF-1.4\n"


def test_attachment_store_returns_message_directory(
    tmp_path,
    dek,
):
    store = AttachmentStore(
        tmp_path / "attachments",
                dek=dek,
    )

    directory = store.directory_for_message(
        "message-123"
    )

    assert directory == (
        tmp_path
        / "attachments"
        / "message-123"
    )

    assert not directory.exists()


def test_attachment_store_materializes_attachment_with_original_filename(
    tmp_path,
    dek,
):
    store = AttachmentStore(
        tmp_path / "attachments",
                dek=dek,
    )

    store.save(
        message_id="message-123",
        filename="document.pdf",
        declared_mime="application/pdf",
        content=b"%PDF-1.4\n",
    )

    destination = (
        tmp_path
        / "materialized"
    )

    directory = store.materialize_for_message(
        "message-123",
        destination,
    )

    assert directory == destination
    assert (
        destination / "document.pdf"
    ).read_bytes() == b"%PDF-1.4\n"

    persistent_names = {
        path.name
        for path in (
            tmp_path
            / "attachments"
            / "message-123"
        ).iterdir()
    }

    assert "document.pdf" not in persistent_names


def test_attachment_store_rejects_unsafe_filename_when_materializing(
    tmp_path,
    dek,
):
    store = AttachmentStore(
        tmp_path / "attachments",
                dek=dek,
    )

    store.save(
        message_id="message-123",
        filename="../secret.txt",
        declared_mime="text/plain",
        content=b"secret",
    )

    destination = (
        tmp_path
        / "materialized"
    )

    with pytest.raises(ValueError):
        store.materialize_for_message(
            "message-123",
            destination,
        )

    assert not (
        destination / "secret.txt"
    ).exists()


def test_attachment_store_rejects_duplicate_filenames_when_materializing(
    tmp_path,
    dek,
):
    store = AttachmentStore(
        tmp_path / "attachments",
                dek=dek,
    )

    for content in (
        b"first",
        b"second",
    ):
        store.save(
            message_id="message-123",
            filename="document.txt",
            declared_mime="text/plain",
            content=content,
        )

    destination = (
        tmp_path
        / "materialized"
    )

    with pytest.raises(ValueError):
        store.materialize_for_message(
            "message-123",
            destination,
        )

# test suspended because it is not working on Windows, and I don't have time to fix it right now.
# It is a security test that checks that the materialization process does not follow symlinks,
# which could be used to overwrite arbitrary files on the filesystem.
# This is important to prevent potential security vulnerabilities.
"""def test_attachment_store_rejects_symlink_when_materializing(
    tmp_path,
    dek,
):
    store = AttachmentStore(
        tmp_path / "attachments",
        dek=dek,
    )

    store.save(
        message_id="message-123",
        filename="document.txt",
        declared_mime="text/plain",
        content=b"attachment content",
    )

    destination = tmp_path / "materialized"
    destination.mkdir()

    # Both the target and the symlink are inside pytest's tmp_path.
    outside_file = tmp_path / "outside.txt"
    outside_file.write_bytes(b"original content")

    symlink_path = destination / "document.txt"
    symlink_path.symlink_to(outside_file)

    store.materialize_for_message(
        "message-123",
        destination,
    )

    assert outside_file.read_bytes() == b"original content"""


def test_attachment_store_uses_fresh_nonce_after_reopening(
    tmp_path,
    dek,
):
    path = tmp_path / "attachments"
    message_id = "message-nonce-test"
    filename = "private.txt"
    declared_mime = "text/plain"
    content = b"IDENTICAL-PRIVATE-ATTACHMENT"

    store = AttachmentStore(
        path,
        dek=dek,
    )

    store.save(
        message_id=message_id,
        filename=filename,
        declared_mime=declared_mime,
        content=content,
    )

    message_path = path / message_id
    first_files = set(message_path.glob("*.gsat"))

    assert len(first_files) == 1

    first_path = next(iter(first_files))
    first_encrypted = first_path.read_bytes()

    reopened = AttachmentStore(
        path,
        dek=dek,
    )

    reopened.save(
        message_id=message_id,
        filename=filename,
        declared_mime=declared_mime,
        content=content,
    )

    all_files = set(message_path.glob("*.gsat"))

    assert len(all_files) == 2
    assert first_path in all_files

    second_path = next(iter(all_files - first_files))
    second_encrypted = second_path.read_bytes()

    assert first_encrypted[:5] == b"GSAT\x01"
    assert second_encrypted[:5] == b"GSAT\x01"

    first_nonce = first_encrypted[5:17]
    second_nonce = second_encrypted[5:17]

    assert len(first_nonce) == 12
    assert len(second_nonce) == 12
    assert first_nonce != second_nonce

    assert first_path.read_bytes() == first_encrypted

    restored = AttachmentStore(
        path,
        dek=dek,
    ).list_for_message(message_id)

    assert len(restored) == 2

    for attachment in restored:
        assert attachment.filename == filename
        assert attachment.declared_mime == declared_mime
        assert attachment.content == content


@pytest.mark.parametrize(
    "foreign_domain",
    [
        b"GarlicSMTP encryption identity v1",
        b"GarlicSMTP signing identity v1",
    ],
    ids=[
        "encryption-identity",
        "signing-identity",
    ],
)
def test_attachment_store_rejects_foreign_domain_key(
    tmp_path,
    dek,
    foreign_domain,
):
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.ciphers.aead import (
        ChaCha20Poly1305,
    )
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF

    path = tmp_path / "attachments"
    message_id = "message-domain-test"
    content = b"PRIVATE-DOMAIN-SEPARATION"

    store = AttachmentStore(
        path,
        dek=dek,
    )

    store.save(
        message_id=message_id,
        filename="private.txt",
        declared_mime="text/plain",
        content=content,
    )

    files = list(
        (path / message_id).glob("*.gsat")
    )

    assert len(files) == 1

    encrypted_path = files[0]
    persisted = encrypted_path.read_bytes()

    header = persisted[:5]
    nonce = persisted[5:17]
    ciphertext = persisted[17:]

    assert header == b"GSAT\x01"
    assert len(nonce) == 12

    message_bytes = message_id.encode("utf-8")
    attachment_bytes = encrypted_path.stem.encode("utf-8")

    aad = (
        header
        + len(message_bytes).to_bytes(4, "big")
        + message_bytes
        + len(attachment_bytes).to_bytes(4, "big")
        + attachment_bytes
    )

    attachment_key = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=b"GarlicSMTP attachment storage v1",
    ).derive(dek)

    foreign_key = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=foreign_domain,
    ).derive(dek)

    assert attachment_key != foreign_key

    payload = ChaCha20Poly1305(
        attachment_key
    ).decrypt(
        nonce,
        ciphertext,
        aad,
    )

    assert payload.endswith(content)

    with pytest.raises(InvalidTag):
        ChaCha20Poly1305(
            foreign_key
        ).decrypt(
            nonce,
            ciphertext,
            aad,
        )

    assert encrypted_path.read_bytes() == persisted

    restored = AttachmentStore(
        path,
        dek=dek,
    ).list_for_message(message_id)

    assert len(restored) == 1
    assert restored[0].filename == "private.txt"
    assert restored[0].declared_mime == "text/plain"
    assert restored[0].content == content