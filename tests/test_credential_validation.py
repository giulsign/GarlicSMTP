# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import json
import os
import base64
import pytest

from garlicsmtp.security.auth.account_credentials import (
    AccountCredentialStore,
)
from garlicsmtp.security.auth.imap_credentials import (
    ImapCredentialStore,
)
from garlicsmtp.security.auth.password_hasher import (
    PasswordHasher,
)


@pytest.mark.parametrize(
    ("store_class", "message"),
    [
        (
            AccountCredentialStore,
            "Invalid account credentials",
        ),
        (
            ImapCredentialStore,
            "Invalid IMAP credentials",
        ),
    ],
)
@pytest.mark.parametrize(
    "file_type",
    ["directory", "fifo"],
)
def test_credential_store_rejects_nonregular_file(
    tmp_path,
    monkeypatch,
    store_class,
    message,
    file_type,
):
    path = tmp_path / "credentials.json"

    if file_type == "directory":
        path.mkdir()
    else:
        os.mkfifo(path)

    path.chmod(0o600)

    store = store_class(path=path)

    def forbidden_read(*args, **kwargs):
        pytest.fail(
            "Nonregular credential file must not be read"
        )

    monkeypatch.setattr(
        type(path),
        "read_text",
        forbidden_read,
    )

    with pytest.raises(
        ValueError,
        match=message,
    ):
        store.validate()


@pytest.mark.parametrize(
    ("store_class", "message"),
    [
        (
            AccountCredentialStore,
            "Invalid account credentials",
        ),
        (
            ImapCredentialStore,
            "Invalid IMAP credentials",
        ),
    ],
)
@pytest.mark.parametrize(
    "data",
    [
        None,
        True,
        123,
        [],
        ["username", "password_hash"],
        "username password_hash",
    ],
)
def test_credential_store_rejects_nonobject_json(
    tmp_path,
    store_class,
    message,
    data,
):
    path = tmp_path / "credentials.json"

    path.write_text(
        json.dumps(data),
        encoding="utf-8",
    )

    path.chmod(0o600)

    store = store_class(path=path)

    with pytest.raises(
        ValueError,
        match=message,
    ):
        store.validate()


@pytest.mark.parametrize(
    "username",
    [
        None,
        True,
        123,
        [],
        {},
        "",
        "   ",
    ],
)
def test_account_credential_store_rejects_invalid_username(
    tmp_path,
    username,
):
    path = tmp_path / "account-credentials.json"

    data = {
        "username": username,
        "password_hash": PasswordHasher().hash_password(
            "Garlic1!"
        ),
    }

    path.write_text(
        json.dumps(data),
        encoding="utf-8",
    )

    path.chmod(0o600)

    store = AccountCredentialStore(path=path)

    with pytest.raises(
        ValueError,
        match="Invalid account credentials",
    ):
        store.validate()


@pytest.mark.parametrize(
    ("store_class", "message"),
    [
        (
            AccountCredentialStore,
            "Invalid account credentials",
        ),
        (
            ImapCredentialStore,
            "Invalid IMAP credentials",
        ),
    ],
)
@pytest.mark.parametrize(
    ("field", "replacement"),
    [
        (1, "1024"),
        (1, "1073741824"),
        (2, "1024"),
        (3, "0"),
        (4, "1048576"),
        (5, ""),
        (5, "!!!!"),
        (5, base64.b64encode(b"x" * 15).decode("ascii")),
        (6, ""),
        (6, "!!!!"),
        (6, base64.b64encode(b"x" * 31).decode("ascii")),
    ],
)
def test_credential_store_rejects_invalid_scrypt_fields(
    tmp_path,
    monkeypatch,
    store_class,
    message,
    field,
    replacement,
):
    path = tmp_path / "credentials.json"

    encoded = PasswordHasher().hash_password(
        "Garlic1!"
    )

    fields = encoded.split("$")
    fields[field] = replacement

    data = {
        "username": "garlicsmtp",
        "password_hash": "$".join(fields),
    }

    path.write_text(
        json.dumps(data),
        encoding="utf-8",
    )

    path.chmod(0o600)

    def forbidden_derive(*args, **kwargs):
        pytest.fail(
            "Credential validation must not derive a password"
        )

    monkeypatch.setattr(
        PasswordHasher,
        "_derive",
        forbidden_derive,
    )

    store = store_class(path=path)

    with pytest.raises(
        ValueError,
        match=message,
    ):
        store.validate()


@pytest.mark.parametrize(
    "store_class",
    [
        AccountCredentialStore,
        ImapCredentialStore,
    ],
)
def test_credential_store_validates_hash_without_derivation(
    tmp_path,
    monkeypatch,
    store_class,
):
    path = tmp_path / "credentials.json"

    store = store_class(path=path)

    store.create(
        username="garlicsmtp",
        password="Garlic1!",
    )

    original = path.read_bytes()

    def forbidden_derive(*args, **kwargs):
        pytest.fail(
            "Credential validation must not derive a password"
        )

    monkeypatch.setattr(
        PasswordHasher,
        "_derive",
        forbidden_derive,
    )

    store.validate()

    assert path.read_bytes() == original