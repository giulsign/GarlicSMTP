# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import pytest

from garlicsmtp.security.auth import (
    MemoryAuthenticator,
    RejectingAuthenticator,
)


def test_memory_authenticator_accepts_valid_credentials():

    authenticator = MemoryAuthenticator(
        {
            "alice": "secret",
        }
    )

    assert authenticator.authenticate(
        "alice",
        "secret",
    ) is True


def test_memory_authenticator_rejects_invalid_password():

    authenticator = MemoryAuthenticator(
        {
            "alice": "secret",
        }
    )

    assert authenticator.authenticate(
        "alice",
        "wrong",
    ) is False


def test_memory_authenticator_rejects_unknown_user():

    authenticator = MemoryAuthenticator(
        {
            "alice": "secret",
        }
    )

    assert authenticator.authenticate(
        "bob",
        "secret",
    ) is False


def test_memory_authenticator_can_add_user():

    authenticator = MemoryAuthenticator()

    authenticator.add_user(
        "alice",
        "secret",
    )

    assert authenticator.authenticate(
        "alice",
        "secret",
    ) is True


def test_rejecting_authenticator_rejects_everything():

    authenticator = RejectingAuthenticator()

    assert authenticator.authenticate(
        "alice",
        "secret",
    ) is False


@pytest.mark.parametrize(
    ("password", "expected"),
    [
        ("Caffè123!", True),
        ("Caffé123!", False),
        ("wrong-password", False),
    ],
)
def test_memory_authenticator_unicode_password(
    password,
    expected,
):
    authenticator = MemoryAuthenticator(
        {
            "alice": "Caffè123!",
        }
    )

    assert authenticator.authenticate(
        "alice",
        password,
    ) is expected


@pytest.mark.parametrize(
    "password",
    [
        None,
        True,
        123,
        b"secret",
        ["secret"],
        {"password": "secret"},
    ],
)
def test_memory_authenticator_rejects_nonstring_password(
    password,
):
    authenticator = MemoryAuthenticator(
        {
            "alice": "secret",
        }
    )

    assert authenticator.authenticate(
        "alice",
        password,
    ) is False


@pytest.mark.parametrize(
    "username",
    [
        None,
        True,
        123,
        b"alice",
        ["alice"],
        {"username": "alice"},
    ],
)
def test_memory_authenticator_rejects_nonstring_username(
    username,
):
    authenticator = MemoryAuthenticator(
        {
            "alice": "secret",
        }
    )

    assert authenticator.authenticate(
        username,
        "secret",
    ) is False


@pytest.mark.parametrize(
    ("stored_password", "supplied_password"),
    [
        (None, "secret"),
        (123, "secret"),
        (b"secret", "secret"),
        ("secret", "\ud800"),
        ("\ud800", "secret"),
        ("\ud800", "\ud800"),
    ],
)
def test_memory_authenticator_rejects_invalid_password_data(
    stored_password,
    supplied_password,
):
    authenticator = MemoryAuthenticator(
        {
            "alice": stored_password,
        }
    )

    assert authenticator.authenticate(
        "alice",
        supplied_password,
    ) is False