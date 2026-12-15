# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import base64
import pytest

from garlicsmtp.security.verifier import (
    MessageVerifier,
)
from garlicsmtp.models import (
    Envelope,
    MailHeaders,
    MailMessage,
)
from garlicsmtp.storage.entry import (
    VerificationStatus,
)
from garlicsmtp.security.verifier import (
    Ed25519MessageVerifier,
)
from garlicsmtp.security.signature_header import (
    SIGNATURE_HEADER,
)
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
)

from garlicsmtp.security.signature_header import (
    SignatureHeader,
)
from garlicsmtp.security.signer import (
    MessageSigner,
)
from garlicsmtp.security.trust_store import (
    MemoryTrustStore,
)

def test_message_verifier_is_abstract():
    with pytest.raises(TypeError):
        MessageVerifier()




def test_message_verifier_returns_unsigned_without_signature():
    verifier = Ed25519MessageVerifier()

    message = MailMessage(
        envelope=Envelope(
            sender="alice@test.onion",
            recipients=[
                "bob@test.onion",
            ],
        ),
        headers=MailHeaders(
            fields={
                "Subject": "Hello",
            }
        ),
        body="Hello Bob",
    )

    assert (
        verifier.verify(message)
        == VerificationStatus.UNSIGNED
    )


def test_message_verifier_returns_invalid_for_malformed_header():
    verifier = Ed25519MessageVerifier()

    message = MailMessage(
        envelope=Envelope(
            sender="alice@test.onion",
            recipients=[
                "bob@test.onion",
            ],
        ),
        headers=MailHeaders(
            fields={
                "Subject": "Hello",
                SIGNATURE_HEADER: (
                    "this is not a valid signature"
                ),
            }
        ),
        body="Hello Bob",
    )

    assert (
        verifier.verify(message)
        == VerificationStatus.INVALID
    )


def test_message_verifier_returns_invalid_for_invalid_base64():
    verifier = Ed25519MessageVerifier()

    message = MailMessage(
        envelope=Envelope(
            sender="alice@test.onion",
            recipients=[
                "bob@test.onion",
            ],
        ),
        headers=MailHeaders(
            fields={
                "Subject": "Hello",
                SIGNATURE_HEADER: (
                    "v=1; "
                    "alg=ed25519; "
                    "key=!!!not-base64!!!; "
                    "sig=!!!not-base64!!!"
                ),
            }
        ),
        body="Hello Bob",
    )

    assert (
        verifier.verify(message)
        == VerificationStatus.INVALID
    )



def test_message_verifier_returns_invalid_for_wrong_key_or_signature_length():
    verifier = Ed25519MessageVerifier()

    message = MailMessage(
        envelope=Envelope(
            sender="alice@test.onion",
            recipients=[
                "bob@test.onion",
            ],
        ),
        headers=MailHeaders(
            fields={
                "Subject": "Hello",
                SIGNATURE_HEADER: (
                    "v=1; "
                    "alg=ed25519; "
                    "key=YWJj; "
                    "sig=ZGVm"
                ),
            }
        ),
        body="Hello Bob",
    )

    assert (
        verifier.verify(message)
        == VerificationStatus.INVALID
    )



def test_message_verifier_returns_invalid_for_bad_signature():
    private_key = Ed25519PrivateKey.generate()

    public_key = private_key.public_key().public_bytes_raw()

    bad_signature = b"\x00" * 64

    signature_header = SignatureHeader(
        version=1,
        algorithm="ed25519",
        public_key=base64.b64encode(
            public_key
        ).decode("ascii"),
        signature=base64.b64encode(
            bad_signature
        ).decode("ascii"),
    )

    message = MailMessage(
        envelope=Envelope(
            sender="alice@test.onion",
            recipients=[
                "bob@test.onion",
            ],
        ),
        headers=MailHeaders(
            fields={
                "Subject": "Hello",
                SIGNATURE_HEADER: (
                    signature_header.serialize()
                ),
            }
        ),
        body="Hello Bob",
    )

    assert (
        Ed25519MessageVerifier().verify(
            message
        )
        == VerificationStatus.INVALID
    )



def test_message_verifier_returns_unknown_key_for_valid_signature():
    private_key = Ed25519PrivateKey.generate()

    message = MailMessage(
        envelope=Envelope(
            sender="alice@test.onion",
            recipients=[
                "bob@test.onion",
            ],
        ),
        headers=MailHeaders(
            fields={
                "Subject": "Hello",
            }
        ),
        body="Hello Bob",
    )

    MessageSigner(
        private_key
    ).sign(message)

    assert (
        Ed25519MessageVerifier().verify(
            message
        )
        == VerificationStatus.UNKNOWN_KEY
    )


def test_message_verifier_returns_verified_for_trusted_sender_key():
    private_key = Ed25519PrivateKey.generate()

    message = MailMessage(
        envelope=Envelope(
            sender="alice@test.onion",
            recipients=[
                "bob@test.onion",
            ],
        ),
        headers=MailHeaders(
            fields={
                "Subject": "Hello",
            }
        ),
        body="Hello Bob",
    )

    MessageSigner(
        private_key
    ).sign(message)

    public_key = (
        private_key
        .public_key()
        .public_bytes_raw()
    )

    trust_store = MemoryTrustStore()

    trust_store.trust(
        "alice@test.onion",
        public_key,
    )

    verifier = Ed25519MessageVerifier(
        trust_store=trust_store
    )

    assert (
        verifier.verify(message)
        == VerificationStatus.VERIFIED
    )


def test_message_verifier_returns_unknown_key_for_changed_sender_key():
    trusted_private_key = Ed25519PrivateKey.generate()
    different_private_key = Ed25519PrivateKey.generate()

    trust_store = MemoryTrustStore()

    trust_store.trust(
        "alice@test.onion",
        trusted_private_key
        .public_key()
        .public_bytes_raw(),
    )

    message = MailMessage(
        envelope=Envelope(
            sender="alice@test.onion",
            recipients=[
                "bob@test.onion",
            ],
        ),
        headers=MailHeaders(
            fields={
                "Subject": "Hello",
            }
        ),
        body="Hello Bob",
    )

    MessageSigner(
        different_private_key
    ).sign(message)

    verifier = Ed25519MessageVerifier(
        trust_store=trust_store
    )

    assert (
        verifier.verify(message)
        == VerificationStatus.UNKNOWN_KEY
    )


def test_verifier_accepts_signature_header_case_insensitively():
    private_key = Ed25519PrivateKey.generate()

    signer = MessageSigner(
        private_key
    )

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

    signature = message.headers.fields.pop(
        "X-GarlicSMTP-Signature"
    )

    message.headers.fields[
        "x-garlicsmtp-signature"
    ] = signature

    verifier = Ed25519MessageVerifier()

    assert (
        verifier.verify(message)
        == VerificationStatus.UNKNOWN_KEY
    )


def test_message_verifier_rejects_duplicate_signature_headers(
    message,
):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PrivateKey,
    )
    from garlicsmtp.security.signer import (
        MessageSigner,
    )
    from garlicsmtp.security.signature_header import (
        SIGNATURE_HEADER,
    )
    from garlicsmtp.security.trust_store import (
        MemoryTrustStore,
    )
    from garlicsmtp.security.verifier import (
        Ed25519MessageVerifier,
    )
    from garlicsmtp.storage.entry import (
        VerificationStatus,
    )

    private_key = Ed25519PrivateKey.generate()

    trust_store = MemoryTrustStore()

    trust_store.trust(
        message.envelope.sender,
        private_key.public_key().public_bytes_raw(),
    )

    MessageSigner(private_key).sign(message)

    verifier = Ed25519MessageVerifier(
        trust_store=trust_store,
    )

    assert verifier.verify(
        message
    ) == VerificationStatus.VERIFIED

    signature_value = message.headers.get(
        SIGNATURE_HEADER
    )

    message.headers.fields[
        SIGNATURE_HEADER.lower()
    ] = signature_value

    original_headers = (
        message.headers.fields.copy()
    )

    assert verifier.verify(
        message
    ) == VerificationStatus.INVALID

    assert (
        message.headers.fields
        == original_headers
    )


@pytest.mark.parametrize(
    "modified_field",
    [
        "sender",
        "recipient",
        "additional_recipient",
        "recipient_order",
        "subject",
        "added_header",
        "removed_header",
        "body",
    ],
)
def test_message_verifier_rejects_modified_signed_fields(
    message,
    modified_field,
):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PrivateKey,
    )
    from garlicsmtp.security.signer import (
        MessageSigner,
    )
    from garlicsmtp.security.trust_store import (
        MemoryTrustStore,
    )
    from garlicsmtp.security.verifier import (
        Ed25519MessageVerifier,
    )
    from garlicsmtp.storage.entry import (
        VerificationStatus,
    )

    host = "a" * 56 + ".onion"

    message.envelope.sender = f"alice@{host}"

    message.envelope.recipients = [
        f"bob@{host}",
        f"carol@{host}",
    ]

    message.headers.fields = {
        "Subject": "Original subject",
        "From": f"alice@{host}",
        "X-Test": "Original value",
    }

    message.body = "Original confidential message"

    private_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key().public_bytes_raw()

    trust_store = MemoryTrustStore()

    trust_store.trust(
        message.envelope.sender,
        public_key,
    )

    trust_store.trust(
        f"mallory@{host}",
        public_key,
    )

    MessageSigner(private_key).sign(message)

    verifier = Ed25519MessageVerifier(
        trust_store=trust_store,
    )

    assert verifier.verify(
        message
    ) == VerificationStatus.VERIFIED

    if modified_field == "sender":
        message.envelope.sender = f"mallory@{host}"

    elif modified_field == "recipient":
        message.envelope.recipients[0] = (
            f"dave@{host}"
        )

    elif modified_field == "additional_recipient":
        message.envelope.recipients.append(
            f"dave@{host}"
        )

    elif modified_field == "recipient_order":
        message.envelope.recipients.reverse()

    elif modified_field == "subject":
        message.headers.add(
            "Subject",
            "Modified subject",
        )

    elif modified_field == "added_header":
        message.headers.add(
            "X-Additional",
            "Modified value",
        )

    elif modified_field == "removed_header":
        del message.headers.fields["X-Test"]

    elif modified_field == "body":
        message.body = "Modified confidential message"

    assert verifier.verify(
        message
    ) == VerificationStatus.INVALID


@pytest.mark.parametrize(
    "scenario,expected_status",
    [
        ("duplicate_subject", "INVALID"),
        ("invalid_header_name", "INVALID"),
        ("invalid_header_value", "INVALID"),
        ("null_signature", "INVALID"),
        ("numeric_signature", "INVALID"),
        ("invalid_body", "INVALID"),
        ("unicode_surrogate", "INVALID"),
        ("header_name_case", "VERIFIED"),
        ("empty_body", "VERIFIED"),
        ("unchanged_message", "VERIFIED"),
    ],
)
def test_message_verifier_validation_boundary(
    message,
    scenario,
    expected_status,
):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PrivateKey,
    )
    from garlicsmtp.security.signature_header import (
        SIGNATURE_HEADER,
    )
    from garlicsmtp.security.signer import (
        MessageSigner,
    )
    from garlicsmtp.security.trust_store import (
        MemoryTrustStore,
    )
    from garlicsmtp.security.verifier import (
        Ed25519MessageVerifier,
    )
    from garlicsmtp.storage.entry import (
        VerificationStatus,
    )

    message.headers.fields = {
        "Subject": "Original subject",
    }

    if scenario == "empty_body":
        message.body = ""
    else:
        message.body = "Original message"

    private_key = Ed25519PrivateKey.generate()

    trust_store = MemoryTrustStore()

    trust_store.trust(
        message.envelope.sender,
        private_key.public_key().public_bytes_raw(),
    )

    MessageSigner(private_key).sign(message)

    verifier = Ed25519MessageVerifier(
        trust_store=trust_store,
    )

    assert verifier.verify(
        message
    ) == VerificationStatus.VERIFIED

    if scenario == "duplicate_subject":
        message.headers.fields["subject"] = (
            "Original subject"
        )

    elif scenario == "invalid_header_name":
        message.headers.fields = {
            None: "Invalid header",
            **message.headers.fields,
        }

    elif scenario == "invalid_header_value":
        message.headers.fields["Subject"] = 123

    elif scenario == "null_signature":
        message.headers.fields[SIGNATURE_HEADER] = None

    elif scenario == "numeric_signature":
        message.headers.fields[SIGNATURE_HEADER] = 123

    elif scenario == "invalid_body":
        message.body = None

    elif scenario == "unicode_surrogate":
        message.body = "\ud800"

    elif scenario == "header_name_case":
        message.headers.fields["subject"] = (
            message.headers.fields.pop("Subject")
        )

    original_headers = message.headers.fields.copy()
    original_sender = message.envelope.sender
    original_recipients = list(
        message.envelope.recipients
    )
    original_body = message.body

    assert verifier.verify(
        message
    ) == getattr(
        VerificationStatus,
        expected_status,
    )

    assert message.headers.fields == original_headers
    assert message.envelope.sender == original_sender
    assert message.envelope.recipients == original_recipients
    assert message.body == original_body


@pytest.mark.parametrize(
    "store_kind",
    ["memory", "file"],
)
@pytest.mark.parametrize(
    "scenario,expected_status",
    [
        ("exact_identity", "VERIFIED"),
        ("different_localpart", "UNKNOWN_KEY"),
        ("different_hostname", "UNKNOWN_KEY"),
        ("uppercase_hostname", "UNKNOWN_KEY"),
        ("uppercase_localpart", "UNKNOWN_KEY"),
    ],
)
def test_message_verifier_trust_identity_binding(
    message,
    tmp_path,
    store_kind,
    scenario,
    expected_status,
):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PrivateKey,
    )
    from garlicsmtp.security.signer import (
        MessageSigner,
    )
    from garlicsmtp.security.trust_store import (
        MemoryTrustStore,
        FileTrustStore,
    )
    from garlicsmtp.security.verifier import (
        Ed25519MessageVerifier,
    )
    from garlicsmtp.storage.entry import (
        VerificationStatus,
    )

    hostname = "a" * 56 + ".onion"
    other_hostname = "b" * 56 + ".onion"

    trusted_sender = "garlicsmtp@" + hostname

    private_key = Ed25519PrivateKey.generate()
    public_key = (
        private_key.public_key().public_bytes_raw()
    )

    path = tmp_path / "trusted_keys.json"

    if store_kind == "memory":
        store = MemoryTrustStore()
    else:
        store = FileTrustStore(path)

    store.trust(trusted_sender, public_key)

    if store_kind == "file":
        store = FileTrustStore(path)

    senders = {
        "exact_identity": trusted_sender,
        "different_localpart": "alice@" + hostname,
        "different_hostname": (
            "garlicsmtp@" + other_hostname
        ),
        "uppercase_hostname": (
            "garlicsmtp@" + hostname.upper()
        ),
        "uppercase_localpart": (
            "GARLICSMTP@" + hostname
        ),
    }

    message.envelope.sender = senders[scenario]
    message.headers.fields = {
        "Subject": "Identity binding test",
    }
    message.body = "IDENTITY-BINDING-SENTINEL"

    MessageSigner(private_key).sign(message)

    # La firma deve essere valida anche senza fiducia.
    assert Ed25519MessageVerifier().verify(
        message
    ) == VerificationStatus.UNKNOWN_KEY

    verifier = Ed25519MessageVerifier(
        trust_store=store,
    )

    assert verifier.verify(
        message
    ) == getattr(
        VerificationStatus,
        expected_status,
    )

    assert store.is_trusted(
        trusted_sender,
        public_key,
    )

    if scenario != "exact_identity":
        assert not store.is_trusted(
            message.envelope.sender,
            public_key,
        )


@pytest.mark.parametrize(
    "store_kind",
    ["memory", "file"],
)
@pytest.mark.parametrize(
    "already_trusted",
    [False, True],
)
def test_message_verifier_never_auto_trusts_key(
    message,
    tmp_path,
    store_kind,
    already_trusted,
):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PrivateKey,
    )
    from garlicsmtp.security.signer import (
        MessageSigner,
    )
    from garlicsmtp.security.trust_store import (
        MemoryTrustStore,
        FileTrustStore,
    )
    from garlicsmtp.security.verifier import (
        Ed25519MessageVerifier,
    )
    from garlicsmtp.storage.entry import (
        VerificationStatus,
    )

    sender = "garlicsmtp@" + "a" * 56 + ".onion"
    message.envelope.sender = sender

    path = tmp_path / "trusted_keys.json"

    if store_kind == "memory":
        store = MemoryTrustStore()
    else:
        store = FileTrustStore(path)

    trusted_private_key = Ed25519PrivateKey.generate()
    trusted_public_key = (
        trusted_private_key.public_key()
        .public_bytes_raw()
    )

    unknown_private_key = Ed25519PrivateKey.generate()
    unknown_public_key = (
        unknown_private_key.public_key()
        .public_bytes_raw()
    )

    if already_trusted:
        store.trust(
            sender,
            trusted_public_key,
        )

    original_file = (
        path.read_bytes()
        if path.exists()
        else None
    )

    verifier = Ed25519MessageVerifier(
        trust_store=store,
    )

    for index in range(3):
        message.headers.fields = {
            "Subject": f"Trust test {index}",
        }
        message.body = f"UNKNOWN-KEY-{index}"

        MessageSigner(
            unknown_private_key
        ).sign(message)

        assert verifier.verify(
            message
        ) == VerificationStatus.UNKNOWN_KEY

        assert not store.is_trusted(
            sender,
            unknown_public_key,
        )

        assert store.is_trusted(
            sender,
            trusted_public_key,
        ) == already_trusted

    if already_trusted:
        message.headers.fields = {
            "Subject": "Trusted key control",
        }
        message.body = "TRUSTED-KEY-SENTINEL"

        MessageSigner(
            trusted_private_key
        ).sign(message)

        assert verifier.verify(
            message
        ) == VerificationStatus.VERIFIED

    if store_kind == "file":
        if original_file is None:
            assert not path.exists()
        else:
            assert path.read_bytes() == original_file

        reloaded = FileTrustStore(path)

        assert not reloaded.is_trusted(
            sender,
            unknown_public_key,
        )

        assert reloaded.is_trusted(
            sender,
            trusted_public_key,
        ) == already_trusted