# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import base64
import pytest

from garlicsmtp.security.auth.password_hasher import (
    PasswordHasher,
)
from unittest.mock import patch


def test_password_hasher_verifies_password():
    hasher = PasswordHasher()

    encoded = hasher.hash_password(
        "correct horse battery staple"
    )

    assert hasher.verify_password(
        "correct horse battery staple",
        encoded,
    ) is True


def test_password_hasher_rejects_wrong_password():
    hasher = PasswordHasher()

    encoded = hasher.hash_password(
        "correct horse battery staple"
    )

    assert hasher.verify_password(
        "wrong password",
        encoded,
    ) is False


def test_password_hasher_rejects_malformed_hash():
    hasher = PasswordHasher()

    assert hasher.verify_password(
        "secret",
        "not-a-valid-password-hash",
    ) is False


def test_password_hasher_encodes_algorithm_parameters_salt_and_hash():
    hasher = PasswordHasher()

    encoded = hasher.hash_password(
        "secret"
    )

    (
        algorithm,
        n,
        r,
        p,
        length,
        salt,
        derived,
    ) = encoded.split("$")

    assert algorithm == "scrypt"
    assert n == "32768"
    assert r == "8"
    assert p == "3"
    assert length == "32"
    assert salt
    assert derived


def test_password_hasher_uses_constant_time_comparison():
    hasher = PasswordHasher()

    encoded = hasher.hash_password(
        "correct horse battery staple"
    )

    with patch(
        "garlicsmtp.security.auth.password_hasher.hmac.compare_digest",
        wraps=__import__("hmac").compare_digest,
        create=True,
    ) as compare_digest:
        assert hasher.verify_password(
            "correct horse battery staple",
            encoded,
        ) is True

    compare_digest.assert_called_once()


@pytest.mark.parametrize(
    ("field", "replacement"),
    [
        (1, "1024"),
        (1, "1073741824"),
        (2, "1"),
        (2, "1024"),
        (3, "0"),
        (3, "1024"),
        (4, "1"),
        (4, "1048576"),
        (5, base64.b64encode(b"s" * 15).decode("ascii")),
        (5, base64.b64encode(b"s" * 17).decode("ascii")),
        (5, ""),
        (5, "!!!!"),
        (6, base64.b64encode(b"h" * 31).decode("ascii")),
        (6, base64.b64encode(b"h" * 33).decode("ascii")),
        (6, ""),
        (6, "!!!!"),
    ],
)
def test_password_hasher_rejects_invalid_hash_before_derivation(
    field,
    replacement,
):
    hasher = PasswordHasher()

    encoded = hasher.hash_password("test-password")
    fields = encoded.split("$")
    fields[field] = replacement
    malformed = "$".join(fields)

    with patch.object(
        hasher,
        "_derive",
        return_value=b"\x00" * 32,
    ) as derive:
        result = hasher.verify_password(
            "test-password",
            malformed,
        )

    assert result is False
    derive.assert_not_called()


@pytest.mark.parametrize(
    ("field", "replacement"),
    [
        (1, "032768"),
        (2, "+8"),
        (3, " 3"),
        (4, "32 "),
        (5, "!" + "A" * 21 + "=="),
        (6, "!" + "A" * 42 + "="),
    ],
)
def test_password_hasher_rejects_noncanonical_fields(
    field,
    replacement,
):
    hasher = PasswordHasher()

    encoded = hasher.hash_password("test-password")
    fields = encoded.split("$")
    fields[field] = replacement
    malformed = "$".join(fields)

    with patch.object(
        hasher,
        "_derive",
        return_value=b"\x00" * 32,
    ) as derive:
        assert hasher.verify_password(
            "test-password",
            malformed,
        ) is False

    derive.assert_not_called()


@pytest.mark.parametrize(
    "password",
    [
        "Password-àèìòù-123",
        "密碼安全123",
        "Password-🔐-123",
    ],
)
def test_password_hasher_supports_unicode(password):
    hasher = PasswordHasher()

    encoded = hasher.hash_password(password)

    assert hasher.verify_password(
        password,
        encoded,
    ) is True

    assert hasher.verify_password(
        password + "x",
        encoded,
    ) is False


def test_password_hasher_uses_distinct_salts():
    hasher = PasswordHasher()
    password = "same-test-password"

    first = hasher.hash_password(password)
    second = hasher.hash_password(password)

    first_fields = first.split("$")
    second_fields = second.split("$")

    first_salt = base64.b64decode(
        first_fields[5],
        validate=True,
    )
    second_salt = base64.b64decode(
        second_fields[5],
        validate=True,
    )

    assert len(first_salt) == 16
    assert len(second_salt) == 16

    assert first_salt != second_salt
    assert first_fields[6] != second_fields[6]

    assert hasher.verify_password(
        password,
        first,
    ) is True

    assert hasher.verify_password(
        password,
        second,
    ) is True


@pytest.mark.parametrize(
    "password",
    [
        None,
        True,
        123,
        b"Garlic1!",
        ["Garlic1!"],
        {"password": "Garlic1!"},
    ],
)
def test_password_hasher_rejects_nonstring_password(
    monkeypatch,
    password,
):
    hasher = PasswordHasher()

    encoded = hasher.hash_password(
        "Garlic1!"
    )

    def forbidden_derive(*args, **kwargs):
        pytest.fail(
            "Invalid password type must not reach Scrypt"
        )

    monkeypatch.setattr(
        PasswordHasher,
        "_derive",
        forbidden_derive,
    )

    assert hasher.verify_password(
        password,
        encoded,
    ) is False


@pytest.mark.parametrize(
    "encoded",
    [
        None,
        True,
        123,
        b"invalid",
        [],
        {},
    ],
)
def test_password_hasher_rejects_nonstring_hash(
    monkeypatch,
    encoded,
):
    hasher = PasswordHasher()

    def forbidden_derive(*args, **kwargs):
        pytest.fail(
            "Invalid hash type must not reach Scrypt"
        )

    monkeypatch.setattr(
        PasswordHasher,
        "_derive",
        forbidden_derive,
    )

    assert hasher.validate_hash(encoded) is False

    assert hasher.verify_password(
        "Garlic1!",
        encoded,
    ) is False


def test_password_hasher_verifies_baseline_scrypt_vector():
    hasher = PasswordHasher()

    encoded = (
        "scrypt$32768$8$3$32$"
        "AAECAwQFBgcICQoLDA0ODw==$"
        "UeeIbZGvqNdI19nUBRe6i2ndWgetSPNLxBnndnIFDvc="
    )

    assert hasher.validate_hash(encoded) is True

    assert hasher.verify_password(
        "LegacyTest1!",
        encoded,
    ) is True

    assert hasher.verify_password(
        "WrongLegacy1!",
        encoded,
    ) is False
