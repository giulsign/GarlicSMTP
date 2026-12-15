# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import pytest

from types import SimpleNamespace

from garlicsmtp.imap.protocol import IMAPProtocol
from garlicsmtp.imap.reply import IMAPReply
from garlicsmtp.imap.session import IMAPSessionState
from garlicsmtp.security.auth.persistent_imap_authenticator import (
    PersistentImapAuthenticator,
)
from garlicsmtp.security.auth.imap_credentials import (
    ImapCredentialStore,
)


@pytest.mark.parametrize(
    "failure",
    [
        FileNotFoundError,
        ValueError,
        PermissionError,
        OSError,
    ],
)
def test_imap_login_handles_credential_errors(
    tmp_path,
    monkeypatch,
    failure,
):
    authenticator = PersistentImapAuthenticator(
        path=tmp_path / "credentials.json",
    )

    def failing_authenticate(*args, **kwargs):
        raise failure("Sensitive internal diagnostic")

    monkeypatch.setattr(
        authenticator,
        "authenticate",
        failing_authenticate,
    )

    protocol = IMAPProtocol(
        authenticator=authenticator,
    )

    tagged_calls = []
    original_tagged = IMAPReply.tagged

    def observe_tagged(*args, **kwargs):
        tagged_calls.append(args)
        return original_tagged(*args, **kwargs)

    monkeypatch.setattr(
        IMAPReply,
        "tagged",
        staticmethod(observe_tagged),
    )

    command = SimpleNamespace(
        tag="A001",
        arguments=["garlicsmtp", "Garlic1!"],
    )

    replies = protocol.command_login(command)

    assert len(replies) == 1

    assert tagged_calls == [
        ("A001", "NO", "Authentication failed"),
    ]

    assert protocol.session.state is (
        IMAPSessionState.NOT_AUTHENTICATED
    )

    assert protocol.session.username is None
    assert protocol.session.selected_mailbox is None


@pytest.mark.parametrize(
    "condition",
    [
        "missing",
        "invalid_json",
        "invalid_utf8",
        "insecure_permissions",
    ],
)
def test_imap_login_rejects_invalid_credential_file(
    tmp_path,
    monkeypatch,
    condition,
):
    path = tmp_path / "credentials.json"

    if condition != "missing":
        store = ImapCredentialStore(path=path)

        store.create(
            username="garlicsmtp",
            password="Garlic1!",
        )

        if condition == "invalid_json":
            path.write_text(
                "{invalid json",
                encoding="utf-8",
            )

        elif condition == "invalid_utf8":
            path.write_bytes(b"\xff\xfe")

        elif condition == "insecure_permissions":
            path.chmod(0o644)

    original_content = (
        path.read_bytes()
        if path.exists()
        else None
    )

    original_mode = (
        path.stat().st_mode
        if path.exists()
        else None
    )

    authenticator = PersistentImapAuthenticator(
        path=path,
    )

    protocol = IMAPProtocol(
        authenticator=authenticator,
    )

    tagged_calls = []
    original_tagged = IMAPReply.tagged

    def observe_tagged(*args, **kwargs):
        tagged_calls.append(args)
        return original_tagged(*args, **kwargs)

    monkeypatch.setattr(
        IMAPReply,
        "tagged",
        staticmethod(observe_tagged),
    )

    command = SimpleNamespace(
        tag="A001",
        arguments=["garlicsmtp", "Garlic1!"],
    )

    replies = protocol.command_login(command)

    assert len(replies) == 1

    assert tagged_calls == [
        ("A001", "NO", "Authentication failed"),
    ]

    assert protocol.session.state is (
        IMAPSessionState.NOT_AUTHENTICATED
    )

    assert protocol.session.username is None
    assert protocol.session.selected_mailbox is None

    if original_content is None:
        assert not path.exists()
    else:
        assert path.read_bytes() == original_content
        assert path.stat().st_mode == original_mode