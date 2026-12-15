# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import pytest

from cryptography.exceptions import InvalidTag
from garlicsmtp.security.at_rest_key_manager import AtRestKeyManager
from garlicsmtp.security.at_rest_cipher import AtRestCipher


def test_password_wrap_roundtrip_preserves_dek():
    manager = AtRestKeyManager()
    dek = manager.generate_dek()

    wrapped = manager.wrap_dek(
        dek=dek,
        secret="Garlic1!",
        purpose="password",
    )

    assert len(dek) == 32
    assert wrapped != dek
    assert dek not in wrapped

    assert manager.unwrap_dek(
        wrapped=wrapped,
        secret="Garlic1!",
        purpose="password",
    ) == dek


def test_password_wrap_rejects_wrong_password():
    manager = AtRestKeyManager()
    dek = manager.generate_dek()

    wrapped = manager.wrap_dek(
        dek=dek,
        secret="Garlic1!",
        purpose="password",
    )

    with pytest.raises(InvalidTag):
        manager.unwrap_dek(
            wrapped=wrapped,
            secret="Wrong2!",
        )


def test_recovery_key_is_random_and_distinct():
    manager = AtRestKeyManager()

    first = manager.generate_recovery_key()
    second = manager.generate_recovery_key()

    assert isinstance(first, str)
    assert first != second
    assert len(first) >= 32


def test_same_dek_can_be_unwrapped_with_password_or_recovery():
    manager = AtRestKeyManager()
    dek = manager.generate_dek()
    recovery_key = manager.generate_recovery_key()

    password_wrapped = manager.wrap_dek(
        dek=dek,
        secret="Garlic1!",
        purpose="password",
    )
    recovery_wrapped = manager.wrap_dek(
        dek=dek,
        secret=recovery_key,
        purpose="recovery",
    )

    assert password_wrapped != recovery_wrapped

    assert manager.unwrap_dek(
        wrapped=password_wrapped,
        secret="Garlic1!",
        purpose="password",
    ) == dek

    assert manager.unwrap_dek(
        wrapped=recovery_wrapped,
        secret=recovery_key,
        purpose="recovery",
    ) == dek

    with pytest.raises((ValueError, InvalidTag)):
        manager.unwrap_dek(
            wrapped=recovery_wrapped,
            secret=recovery_key,
            purpose="password",
        )


def test_password_reset_preserves_decryption_of_existing_data():
    manager = AtRestKeyManager()
    dek = manager.generate_dek()
    recovery_key = manager.generate_recovery_key()

    plaintext = b"Message encrypted before password reset"
    encrypted_message = AtRestCipher(dek).encrypt(plaintext)

    recovery_wrapped = manager.wrap_dek(
        dek=dek,
        secret=recovery_key,
        purpose="recovery",
    )

    recovered_dek = manager.unwrap_dek(
        wrapped=recovery_wrapped,
        secret=recovery_key,
        purpose="recovery",
    )

    new_password_wrapped = manager.wrap_dek(
        dek=recovered_dek,
        secret="NewGarlic2!",
        purpose="password",
    )

    unlocked_dek = manager.unwrap_dek(
        wrapped=new_password_wrapped,
        secret="NewGarlic2!",
        purpose="password",
    )

    assert unlocked_dek == dek
    assert AtRestCipher(unlocked_dek).decrypt(encrypted_message) == plaintext


def test_recovery_rotation_invalidates_old_key_for_current_wrapping():
    manager = AtRestKeyManager()
    dek = manager.generate_dek()

    old_recovery_key = manager.generate_recovery_key()
    new_recovery_key = manager.generate_recovery_key()

    current_recovery_wrapped = manager.wrap_dek(
        dek=dek,
        secret=new_recovery_key,
        purpose="recovery",
    )

    with pytest.raises(InvalidTag):
        manager.unwrap_dek(
            wrapped=current_recovery_wrapped,
            secret=old_recovery_key,
            purpose="recovery",
        )

    assert manager.unwrap_dek(
        wrapped=current_recovery_wrapped,
        secret=new_recovery_key,
        purpose="recovery",
    ) == dek


@pytest.mark.parametrize(
    "extra_size",
    [1, 16, 1024],
)
def test_unwrap_dek_rejects_oversized_payload_before_kdf(
    monkeypatch,
    extra_size,
):
    manager = AtRestKeyManager()

    wrapped = manager.wrap_dek(
        dek=bytes(range(32)),
        secret="Garlic1!",
        purpose="password",
    )

    assert len(wrapped) == 79

    oversized = wrapped + bytes(extra_size)

    def forbidden_derivation(*args, **kwargs):
        pytest.fail(
            "Invalid wrapped DEK must be rejected "
            "before key derivation"
        )

    monkeypatch.setattr(
        manager,
        "_derive_kek",
        forbidden_derivation,
    )

    with pytest.raises(
        ValueError,
        match="Invalid wrapped DEK",
    ):
        manager.unwrap_dek(
            wrapped=oversized,
            secret="Garlic1!",
            purpose="password",
        )


@pytest.mark.parametrize(
    "offset,expected_error",
    [
        (0, ValueError),
        (1, ValueError),
        (2, InvalidTag),
        (18, ValueError),
        (19, InvalidTag),
        (31, InvalidTag),
        (63, InvalidTag),
    ],
)
def test_wrapped_dek_rejects_tampered_components(
    offset,
    expected_error,
):
    manager = AtRestKeyManager()

    wrapped = manager.wrap_dek(
        dek=bytes(range(32)),
        secret="Garlic1!",
        purpose="password",
    )

    tampered = bytearray(wrapped)
    tampered[offset] ^= 0x01

    with pytest.raises(expected_error):
        manager.unwrap_dek(
            wrapped=bytes(tampered),
            secret="Garlic1!",
            purpose="password",
        )


def test_dek_wrapping_purposes_derive_distinct_keys():
    manager = AtRestKeyManager()

    secret = "SameSecret1!"
    salt = bytes(range(16))

    password_kek = manager._derive_kek(
        secret,
        salt,
        manager._purpose_id("password"),
    )

    recovery_kek = manager._derive_kek(
        secret,
        salt,
        manager._purpose_id("recovery"),
    )

    assert len(password_kek) == 32
    assert len(recovery_kek) == 32
    assert password_kek != recovery_kek


def test_generated_keys_have_expected_format():
    manager = AtRestKeyManager()

    first_dek = manager.generate_dek()
    second_dek = manager.generate_dek()

    assert isinstance(first_dek, bytes)
    assert len(first_dek) == 32
    assert len(second_dek) == 32
    assert first_dek != second_dek

    recovery_key = manager.generate_recovery_key()

    assert isinstance(recovery_key, str)
    assert len(recovery_key) == 64
    assert len(bytes.fromhex(recovery_key)) == 32
    assert recovery_key == recovery_key.lower()


def test_dek_wrapping_uses_distinct_salts():
    manager = AtRestKeyManager()

    dek = bytes(range(32))
    secret = "Garlic1!"

    first = manager.wrap_dek(
        dek=dek,
        secret=secret,
        purpose="password",
    )

    second = manager.wrap_dek(
        dek=dek,
        secret=secret,
        purpose="password",
    )

    assert len(first) == 79
    assert len(second) == 79
    assert first[2:18] != second[2:18]

    assert manager.unwrap_dek(
        wrapped=first,
        secret=secret,
        purpose="password",
    ) == dek

    assert manager.unwrap_dek(
        wrapped=second,
        secret=secret,
        purpose="password",
    ) == dek


def test_unwrap_baseline_v3_password_vector():
    manager = AtRestKeyManager()

    wrapped = bytes.fromhex(
        "0301000102030405060708090a0b0c0d0e0f"
        "01000102030405060708090a0b"
        "1e77853d267d5f34682fc357930c714c"
        "a19b10e6138fd1d993ee484cb591071f"
        "4456e2d81b58f30dae8325328aed6074"
    )

    expected_dek = bytes(range(32))

    assert len(wrapped) == 79

    assert manager.unwrap_dek(
        wrapped=wrapped,
        secret="LegacyTest1!",
        purpose="password",
    ) == expected_dek

    with pytest.raises(InvalidTag):
        manager.unwrap_dek(
            wrapped=wrapped,
            secret="WrongLegacy1!",
            purpose="password",
        )


def test_unwrap_baseline_v3_recovery_vector():
    manager = AtRestKeyManager()

    wrapped = bytes.fromhex(
        "0302000102030405060708090a0b0c0d0e0f"
        "010c0d0e0f1011121314151617"
        "ccc135b7c15f2c445ae88b73ecd3b300"
        "c193d5ba96bd6d8b2710951acc78c833"
        "c3b7a5faddfb78e60352faa9d22c3075"
    )

    recovery_key = bytes(range(32)).hex()
    expected_dek = bytes(range(32))

    assert len(wrapped) == 79

    assert manager.unwrap_dek(
        wrapped=wrapped,
        secret=recovery_key,
        purpose="recovery",
    ) == expected_dek

    with pytest.raises(InvalidTag):
        manager.unwrap_dek(
            wrapped=wrapped,
            secret=bytes(reversed(range(32))).hex(),
            purpose="recovery",
        )

    with pytest.raises(ValueError):
        manager.unwrap_dek(
            wrapped=wrapped,
            secret=recovery_key,
            purpose="password",
        )
