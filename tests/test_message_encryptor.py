# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import pytest
import base64

from cryptography.hazmat.primitives.asymmetric.x25519 import (
    X25519PublicKey,
)
from cryptography.hazmat.primitives.asymmetric.x25519 import (
    X25519PrivateKey,
)

from garlicsmtp.security.encryptor import (
    MessageEncryptor,
)
from garlicsmtp.security.decryptor import (
    MessageDecryptor,
    _parse_payload,
)
from cryptography.exceptions import InvalidTag
from garlicsmtp.security.encryptor import (
    MessageEncryptor,
)
from garlicsmtp.security.encryptor import (
    ENCRYPTION_HEADER,
    MessageEncryptor,
)



def test_message_encryptor_hides_plaintext(
    message,
):
    message.body = "secret plaintext"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    encryptor = MessageEncryptor()

    encrypted = encryptor.encrypt(
        message,
        recipient_private_key.public_key(),
    )

    assert encrypted is not message

    assert (
        message.body
        not in encrypted.body
    )


def test_message_encryptor_round_trip(
    message,
):
    message.body = "secret plaintext"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    encryptor = MessageEncryptor()
    decryptor = MessageDecryptor()

    encrypted = encryptor.encrypt(
        message,
        recipient_private_key.public_key(),
    )

    decrypted = decryptor.decrypt(
        encrypted,
        recipient_private_key,
    )

    assert decrypted.body == (
        "secret plaintext"
    )


def test_message_encryptor_hides_headers_and_body(
    message,
):
    message.headers.add(
        "Subject",
        "Secret subject",
    )
    message.headers.add(
        "X-GarlicSMTP-Signature",
        "test-signature",
    )
    message.body = "secret plaintext"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    encryptor = MessageEncryptor()

    encrypted = encryptor.encrypt(
        message,
        recipient_private_key.public_key(),
    )

    assert (
        encrypted.headers.get(
            "Subject"
        )
        is None
    )

    assert (
        encrypted.headers.get(
            "X-GarlicSMTP-Signature"
        )
        is None
    )

    assert (
        "Secret subject"
        not in encrypted.body
    )

    assert (
        "test-signature"
        not in encrypted.body
    )

    assert (
        "secret plaintext"
        not in encrypted.body
    )


def test_message_decryptor_rejects_wrong_private_key(
    message,
):
    message.body = "secret plaintext"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    wrong_private_key = (
        X25519PrivateKey.generate()
    )

    encryptor = MessageEncryptor()
    decryptor = MessageDecryptor()

    encrypted = encryptor.encrypt(
        message,
        recipient_private_key.public_key(),
    )

    with pytest.raises(InvalidTag):
        decryptor.decrypt(
            encrypted,
            wrong_private_key,
        )


def test_message_decryptor_rejects_tampered_ciphertext(
    message,
):
    message.body = "secret plaintext"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    encryptor = MessageEncryptor()
    decryptor = MessageDecryptor()

    encrypted = encryptor.encrypt(
        message,
        recipient_private_key.public_key(),
    )

    import base64

    ciphertext = bytearray(
        base64.b64decode(
            encrypted.body
        )
    )

    ciphertext[0] ^= 1

    encrypted.body = base64.b64encode(
        bytes(ciphertext)
    ).decode("ascii")

    with pytest.raises(InvalidTag):
        decryptor.decrypt(
            encrypted,
            recipient_private_key,
        )


def test_message_decryptor_rejects_tampered_envelope(
    message,
):
    message.body = "secret plaintext"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    encryptor = MessageEncryptor()
    decryptor = MessageDecryptor()

    encrypted = encryptor.encrypt(
        message,
        recipient_private_key.public_key(),
    )

    encrypted.envelope.sender = (
        "mallory@test.onion"
    )

    with pytest.raises(InvalidTag):
        decryptor.decrypt(
            encrypted,
            recipient_private_key,
        )


def test_message_decryptor_rejects_tampered_recipient_order(
    message,
):
    message.envelope.recipients = [
        "bob@test.onion",
        "carol@test.onion",
    ]
    message.body = "secret plaintext"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    encryptor = MessageEncryptor()
    decryptor = MessageDecryptor()

    encrypted = encryptor.encrypt(
        message,
        recipient_private_key.public_key(),
    )

    encrypted.envelope.recipients = [
        "carol@test.onion",
        "bob@test.onion",
    ]

    with pytest.raises(InvalidTag):
        decryptor.decrypt(
            encrypted,
            recipient_private_key,
        )


def test_message_decryptor_rejects_missing_encryption_header(
    message,
):
    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    decryptor = MessageDecryptor()

    with pytest.raises(ValueError):
        decryptor.decrypt(
            message,
            recipient_private_key,
        )


def test_message_decryptor_rejects_unsupported_version(
    message,
):
    message.body = "secret plaintext"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    encryptor = MessageEncryptor()
    decryptor = MessageDecryptor()

    encrypted = encryptor.encrypt(
        message,
        recipient_private_key.public_key(),
    )

    value = encrypted.headers.get(
        "X-GarlicSMTP-Encryption"
    )

    encrypted.headers.add(
        "X-GarlicSMTP-Encryption",
        value.replace(
            "v=1",
            "v=2",
            1,
        ),
    )

    with pytest.raises(ValueError):
        decryptor.decrypt(
            encrypted,
            recipient_private_key,
        )


def test_message_decryptor_rejects_unsupported_algorithm(
    message,
):
    message.body = "secret plaintext"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    encryptor = MessageEncryptor()
    decryptor = MessageDecryptor()

    encrypted = encryptor.encrypt(
        message,
        recipient_private_key.public_key(),
    )

    value = encrypted.headers.get(
        "X-GarlicSMTP-Encryption"
    )

    encrypted.headers.add(
        "X-GarlicSMTP-Encryption",
        value.replace(
            "alg=x25519-chacha20poly1305",
            "alg=unsupported",
            1,
        ),
    )

    with pytest.raises(ValueError):
        decryptor.decrypt(
            encrypted,
            recipient_private_key,
        )


def test_message_decryptor_rejects_malformed_key_base64(
    message,
):
    message.body = "secret plaintext"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    encryptor = MessageEncryptor()
    decryptor = MessageDecryptor()

    encrypted = encryptor.encrypt(
        message,
        recipient_private_key.public_key(),
    )

    value = encrypted.headers.get(
        "X-GarlicSMTP-Encryption"
    )

    parts = []

    for part in value.split(";"):
        stripped = part.strip()

        if stripped.startswith("key="):
            parts.append(
                stripped + "!!"
            )
        else:
            parts.append(stripped)

    encrypted.headers.add(
        "X-GarlicSMTP-Encryption",
        "; ".join(parts),
    )

    with pytest.raises(ValueError):
        decryptor.decrypt(
            encrypted,
            recipient_private_key,
        )


def test_message_decryptor_rejects_malformed_nonce_base64(
    message,
):
    message.body = "secret plaintext"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    encryptor = MessageEncryptor()
    decryptor = MessageDecryptor()

    encrypted = encryptor.encrypt(
        message,
        recipient_private_key.public_key(),
    )

    value = encrypted.headers.get(
        "X-GarlicSMTP-Encryption"
    )

    parts = []

    for part in value.split(";"):
        stripped = part.strip()

        if stripped.startswith("nonce="):
            parts.append(
                stripped + "!!"
            )
        else:
            parts.append(stripped)

    encrypted.headers.add(
        "X-GarlicSMTP-Encryption",
        "; ".join(parts),
    )

    with pytest.raises(ValueError):
        decryptor.decrypt(
            encrypted,
            recipient_private_key,
        )


def test_message_decryptor_rejects_malformed_ciphertext_base64(
    message,
):
    message.body = "secret plaintext"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    encryptor = MessageEncryptor()
    decryptor = MessageDecryptor()

    encrypted = encryptor.encrypt(
        message,
        recipient_private_key.public_key(),
    )

    encrypted.body += "!!"

    with pytest.raises(ValueError):
        decryptor.decrypt(
            encrypted,
            recipient_private_key,
        )


def test_message_decryptor_rejects_invalid_nonce_length(
    message,
):
    import base64

    message.body = "secret plaintext"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    encryptor = MessageEncryptor()
    decryptor = MessageDecryptor()

    encrypted = encryptor.encrypt(
        message,
        recipient_private_key.public_key(),
    )

    value = encrypted.headers.get(
        "X-GarlicSMTP-Encryption"
    )

    parts = []

    for part in value.split(";"):
        stripped = part.strip()

        if stripped.startswith("nonce="):
            parts.append(
                "nonce="
                + base64.b64encode(
                    b"x" * 11
                ).decode("ascii")
            )
        else:
            parts.append(stripped)

    encrypted.headers.add(
        "X-GarlicSMTP-Encryption",
        "; ".join(parts),
    )

    with pytest.raises(
        ValueError,
        match="invalid nonce length",
    ):
        decryptor.decrypt(
            encrypted,
            recipient_private_key,
        )


def test_message_decryptor_rejects_duplicate_encryption_fields(
    message,
):
    message.body = "secret plaintext"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    encryptor = MessageEncryptor()
    decryptor = MessageDecryptor()

    encrypted = encryptor.encrypt(
        message,
        recipient_private_key.public_key(),
    )

    value = encrypted.headers.get(
        "X-GarlicSMTP-Encryption"
    )

    encrypted.headers.add(
        "X-GarlicSMTP-Encryption",
        value + "; v=1",
    )

    with pytest.raises(
        ValueError,
        match="duplicate encryption field",
    ):
        decryptor.decrypt(
            encrypted,
            recipient_private_key,
        )


def test_message_decryptor_rejects_unknown_encryption_field(
    message,
):
    message.body = "secret plaintext"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    encryptor = MessageEncryptor()
    decryptor = MessageDecryptor()

    encrypted = encryptor.encrypt(
        message,
        recipient_private_key.public_key(),
    )

    value = encrypted.headers.get(
        "X-GarlicSMTP-Encryption"
    )

    encrypted.headers.add(
        "X-GarlicSMTP-Encryption",
        value + "; extra=value",
    )

    with pytest.raises(
        ValueError,
        match="unknown encryption field",
    ):
        decryptor.decrypt(
            encrypted,
            recipient_private_key,
        )


def test_message_decryptor_rejects_missing_encryption_field(
    message,
):
    message.body = "secret plaintext"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    encryptor = MessageEncryptor()
    decryptor = MessageDecryptor()

    encrypted = encryptor.encrypt(
        message,
        recipient_private_key.public_key(),
    )

    value = encrypted.headers.get(
        "X-GarlicSMTP-Encryption"
    )

    parts = [
        part.strip()
        for part in value.split(";")
        if not part.strip().startswith(
            "nonce="
        )
    ]

    encrypted.headers.add(
        "X-GarlicSMTP-Encryption",
        "; ".join(parts),
    )

    with pytest.raises(
        ValueError,
        match="missing encryption field",
    ):
        decryptor.decrypt(
            encrypted,
            recipient_private_key,
        )


def test_message_decryptor_rejects_malformed_encryption_field(
    message,
):
    message.body = "secret plaintext"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    encryptor = MessageEncryptor()
    decryptor = MessageDecryptor()

    encrypted = encryptor.encrypt(
        message,
        recipient_private_key.public_key(),
    )

    value = encrypted.headers.get(
        "X-GarlicSMTP-Encryption"
    )

    encrypted.headers.add(
        "X-GarlicSMTP-Encryption",
        value + "; malformed",
    )

    with pytest.raises(
        ValueError,
        match="malformed encryption field",
    ):
        decryptor.decrypt(
            encrypted,
            recipient_private_key,
        )


def test_decrypted_payload_rejects_missing_headers():
    payload = b'{"body":"secret plaintext"}'

    with pytest.raises(
        ValueError,
        match="invalid encrypted payload",
    ):
        _parse_payload(
            payload
        )


def test_decrypted_payload_rejects_non_object_headers():
    payload = (
        b'{"headers":[],"body":"secret plaintext"}'
    )

    with pytest.raises(
        ValueError,
        match="invalid encrypted payload",
    ):
        _parse_payload(
            payload
        )


def test_decrypted_payload_rejects_non_string_body():
    payload = (
        b'{"headers":{},"body":123}'
    )

    with pytest.raises(
        ValueError,
        match="invalid encrypted payload",
    ):
        _parse_payload(
            payload
        )


def test_decrypted_payload_rejects_unknown_field():
    payload = (
        b'{"headers":{},"body":"secret","extra":1}'
    )

    with pytest.raises(
        ValueError,
        match="invalid encrypted payload",
    ):
        _parse_payload(
            payload
        )


def test_decrypted_payload_rejects_malformed_json():
    payload = b'{"headers":{},"body":"secret"'

    with pytest.raises(
        ValueError,
        match="invalid encrypted payload",
    ):
        _parse_payload(
            payload
        )


def test_decrypted_payload_rejects_invalid_utf8():
    payload = b"\xff\xfe"

    with pytest.raises(
        ValueError,
        match="invalid encrypted payload",
    ):
        _parse_payload(
            payload
        )


def test_message_decryptor_rejects_invalid_ephemeral_key_length(
    message,
):
    recipient_private_key = X25519PrivateKey.generate()
    recipient_public_key = recipient_private_key.public_key()

    encrypted = MessageEncryptor().encrypt(
        message,
        recipient_public_key,
    )

    encryption_value = encrypted.headers.get(
        ENCRYPTION_HEADER
    )

    parts = encryption_value.split(";")

    malformed_parts = []

    for part in parts:
        stripped = part.strip()

        if stripped.startswith("key="):
            malformed_parts.append(
                "key="
                + base64.b64encode(
                    b"\x00" * 31
                ).decode("ascii")
            )
        else:
            malformed_parts.append(
                stripped
            )

    encrypted.headers.add(
        ENCRYPTION_HEADER,
        "; ".join(
            malformed_parts
        ),
    )

    with pytest.raises(
        ValueError,
        match="invalid ephemeral key length",
    ):
        MessageDecryptor().decrypt(
            encrypted,
            recipient_private_key,
        )


@pytest.mark.parametrize("size", [0, 1, 15])
def test_message_decryptor_rejects_short_ciphertext_before_exchange(
    message,
    size,
):
    recipient_private_key = X25519PrivateKey.generate()

    encrypted = MessageEncryptor().encrypt(
        message,
        recipient_private_key.public_key(),
    )

    encrypted.body = base64.b64encode(
        b"\x00" * size
    ).decode("ascii")

    class ForbiddenExchange:
        def exchange(self, public_key):
            pytest.fail(
                "Invalid ciphertext must be rejected "
                "before key exchange"
            )

    with pytest.raises(
        ValueError,
        match="invalid ciphertext length",
    ):
        MessageDecryptor().decrypt(
            encrypted,
            ForbiddenExchange(),
        )


def test_message_encryptor_uses_fresh_ephemeral_key_and_nonce(
    message,
):
    recipient = X25519PrivateKey.generate()
    encryptor = MessageEncryptor()

    first = encryptor.encrypt(
        message,
        recipient.public_key(),
    )

    second = encryptor.encrypt(
        message,
        recipient.public_key(),
    )

    first_fields = dict(
        part.strip().split("=", 1)
        for part in first.headers.get(
            ENCRYPTION_HEADER
        ).split(";")
    )

    second_fields = dict(
        part.strip().split("=", 1)
        for part in second.headers.get(
            ENCRYPTION_HEADER
        ).split(";")
    )

    first_key = base64.b64decode(
        first_fields["key"], validate=True
    )
    second_key = base64.b64decode(
        second_fields["key"], validate=True
    )

    first_nonce = base64.b64decode(
        first_fields["nonce"], validate=True
    )
    second_nonce = base64.b64decode(
        second_fields["nonce"], validate=True
    )

    assert len(first_key) == len(second_key) == 32
    assert len(first_nonce) == len(second_nonce) == 12

    assert first_key != second_key
    assert first_nonce != second_nonce
    assert first.body != second.body

    for encrypted in (first, second):
        decrypted = MessageDecryptor().decrypt(
            encrypted,
            recipient,
        )

        assert decrypted.body == message.body
        assert decrypted.headers.fields == message.headers.fields


@pytest.mark.parametrize("field", ["key", "nonce"])
def test_message_decryptor_rejects_changed_crypto_parameters(
    message,
    field,
):
    recipient = X25519PrivateKey.generate()

    encrypted = MessageEncryptor().encrypt(
        message,
        recipient.public_key(),
    )

    fields = dict(
        part.strip().split("=", 1)
        for part in encrypted.headers.get(
            ENCRYPTION_HEADER
        ).split(";")
    )

    if field == "key":
        replacement = (
            X25519PrivateKey.generate()
            .public_key()
            .public_bytes_raw()
        )
    else:
        replacement = bytearray(
            base64.b64decode(fields["nonce"])
        )
        replacement[0] ^= 1
        replacement = bytes(replacement)

    fields[field] = base64.b64encode(
        replacement
    ).decode("ascii")

    encrypted.headers.add(
        ENCRYPTION_HEADER,
        "; ".join(
            f"{name}={value}"
            for name, value in fields.items()
        ),
    )

    with pytest.raises(InvalidTag):
        MessageDecryptor().decrypt(
            encrypted,
            recipient,
        )


def test_message_encryptor_rejects_null_shared_secret(
    message,
):
    invalid_public_key = (
        X25519PublicKey.from_public_bytes(
            bytes(32)
        )
    )

    with pytest.raises(ValueError):
        MessageEncryptor().encrypt(
            message,
            invalid_public_key,
        )


def test_message_decryptor_rejects_null_shared_secret(
    message,
):
    recipient = X25519PrivateKey.generate()

    encrypted = MessageEncryptor().encrypt(
        message,
        recipient.public_key(),
    )

    fields = dict(
        part.strip().split("=", 1)
        for part in encrypted.headers.get(
            ENCRYPTION_HEADER
        ).split(";")
    )

    fields["key"] = base64.b64encode(
        bytes(32)
    ).decode("ascii")

    encrypted.headers.add(
        ENCRYPTION_HEADER,
        "; ".join(
            f"{name}={value}"
            for name, value in fields.items()
        ),
    )

    with pytest.raises(ValueError):
        MessageDecryptor().decrypt(
            encrypted,
            recipient,
        )


@pytest.mark.parametrize(
    "payload",
    [
        b'{"headers":{"Subject":null},"body":"secret"}',
        b'{"headers":{"Subject":123},"body":"secret"}',
        b'{"headers":{"Subject":true},"body":"secret"}',
        b'{"headers":{"Subject":[]},"body":"secret"}',
        b'{"headers":{"Subject":{}},"body":"secret"}',
    ],
)
def test_decrypted_payload_rejects_non_string_header_values(
    payload,
):
    with pytest.raises(
        ValueError,
        match="invalid encrypted payload",
    ):
        _parse_payload(payload)


@pytest.mark.parametrize(
    "payload",
    [
        b'{"headers":{"Subject":"A","subject":"B"},"body":"secret"}',
        b'{"headers":{"FROM":"A","From":"B"},"body":"secret"}',
        b'{"headers":{"Subject":"A","Subject":"B"},"body":"secret"}',
        b'{"headers":{},"body":"A","body":"B"}',
    ],
)
def test_decrypted_payload_rejects_duplicate_fields(
    payload,
):
    with pytest.raises(
        ValueError,
        match="invalid encrypted payload",
    ):
        _parse_payload(payload)