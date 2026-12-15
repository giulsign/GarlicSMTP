# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import os
import pytest
import json
import stat
import tempfile

from garlicsmtp.security.auth.password_hasher import (
    PasswordHasher,
)
from garlicsmtp.security.auth.imap_credentials import (
    ImapCredentialStore,
)
from garlicsmtp.security.auth.persistent_imap_authenticator import (
    PersistentImapAuthenticator,
)


def test_imap_credential_store_creates_credentials(
    tmp_path,
):
    path = tmp_path / "imap-credentials.json"

    store = ImapCredentialStore(
        path=path,
    )

    store.create(
        username="garlicsmtp",
        password="secret-password",
    )

    assert path.exists()


def test_imap_credential_store_persists_hashed_password(
    tmp_path,
):
    path = tmp_path / "imap-credentials.json"

    store = ImapCredentialStore(
        path=path,
    )

    store.create(
        username="garlicsmtp",
        password="secret-password",
    )

    data = json.loads(
        path.read_text(encoding="utf-8")
    )

    assert data["username"] == "garlicsmtp"
    assert "password_hash" in data
    assert data["password_hash"] != "secret-password"

    assert PasswordHasher().verify_password(
        "secret-password",
        data["password_hash"],
    ) is True


def test_imap_credential_store_does_not_overwrite_existing_credentials(
    tmp_path,
):
    path = tmp_path / "imap-credentials.json"

    store = ImapCredentialStore(
        path=path,
    )

    store.create(
        username="garlicsmtp",
        password="first-password",
    )

    original = path.read_bytes()

    with pytest.raises(
        FileExistsError,
    ):
        store.create(
            username="garlicsmtp",
            password="second-password",
        )

    assert path.read_bytes() == original


def test_imap_credential_store_creates_file_with_restrictive_permissions(
    tmp_path,
):
    path = tmp_path / "imap-credentials.json"

    store = ImapCredentialStore(
        path=path,
    )

    store.create(
        username="garlicsmtp",
        password="secret-password",
    )

    mode = stat.S_IMODE(
        path.stat().st_mode
    )

    assert mode == 0o600


def test_imap_credential_store_rejects_noncanonical_username(
    tmp_path,
):
    path = tmp_path / "imap-credentials.json"

    store = ImapCredentialStore(
        path=path,
    )

    with pytest.raises(
        ValueError,
    ):
        store.create(
            username="alice",
            password="secret-password",
        )

    assert not path.exists()


def test_imap_credential_store_creation_is_exclusive(
    tmp_path,
    monkeypatch,
):
    path = tmp_path / "imap-credentials.json"

    path.write_text(
        "existing-credentials",
        encoding="utf-8",
    )
    original = path.read_bytes()

    original_exists = type(path).exists

    def pretend_absent(self):
        if self == path:
            return False

        return original_exists(self)

    monkeypatch.setattr(
        type(path),
        "exists",
        pretend_absent,
    )

    store = ImapCredentialStore(
        path=path,
    )

    with pytest.raises(
        FileExistsError,
    ):
        store.create(
            username="garlicsmtp",
            password="new-password",
        )

    assert path.read_bytes() == original


def test_imap_credential_store_resets_password(
    tmp_path,
):
    path = tmp_path / "imap-credentials.json"

    store = ImapCredentialStore(
        path=path,
    )

    store.create(
        username="garlicsmtp",
        password="old-password",
    )

    store.reset_password(
        password="new-password",
    )

    authenticator = PersistentImapAuthenticator(
        path=path,
    )

    assert authenticator.authenticate(
        "garlicsmtp",
        "old-password",
    ) is False

    assert authenticator.authenticate(
        "garlicsmtp",
        "new-password",
    ) is True   


def test_imap_credential_store_reset_rejects_corrupt_credentials(
    tmp_path,
):
    path = tmp_path / "imap-credentials.json"

    path.write_text(
        "{not-valid-json",
        encoding="utf-8",
    )
    path.chmod(0o600)

    original = path.read_bytes()

    store = ImapCredentialStore(
        path=path,
    )

    with pytest.raises(
        ValueError,
        match="Invalid IMAP credentials",
    ):
        store.reset_password(
            password="new-password",
        )

    assert path.read_bytes() == original


def test_imap_credential_store_reset_rejects_structurally_invalid_credentials(
    tmp_path,
):
    path = tmp_path / "imap-credentials.json"

    path.write_text(
        json.dumps(
            {
                "username": "garlicsmtp",
            }
        ),
        encoding="utf-8",
    )
    path.chmod(0o600)

    original = path.read_bytes()

    store = ImapCredentialStore(
        path=path,
    )

    with pytest.raises(
        ValueError,
        match="Invalid IMAP credentials",
    ):
        store.reset_password(
            password="new-password",
        )

    assert path.read_bytes() == original


def test_imap_credential_store_reset_rejects_noncanonical_username(
    tmp_path,
):
    path = tmp_path / "imap-credentials.json"

    path.write_text(
        json.dumps(
            {
                "username": "alice",
                "password_hash": (
                    PasswordHasher().hash_password(
                        "old-password"
                    )
                ),
            }
        ),
        encoding="utf-8",
    )
    path.chmod(0o600)

    original = path.read_bytes()

    store = ImapCredentialStore(
        path=path,
    )

    with pytest.raises(
        ValueError,
        match="Invalid IMAP credentials",
    ):
        store.reset_password(
            password="new-password",
        )

    assert path.read_bytes() == original


def test_imap_credential_store_reset_rejects_malformed_password_hash(
    tmp_path,
):
    path = tmp_path / "imap-credentials.json"

    path.write_text(
        json.dumps(
            {
                "username": "garlicsmtp",
                "password_hash": "not-a-valid-password-hash",
            }
        ),
        encoding="utf-8",
    )
    path.chmod(0o600)

    original = path.read_bytes()

    store = ImapCredentialStore(
        path=path,
    )

    with pytest.raises(
        ValueError,
        match="Invalid IMAP credentials",
    ):
        store.reset_password(
            password="new-password",
        )

    assert path.read_bytes() == original


def test_imap_credential_store_reset_rejects_insecure_permissions(
    tmp_path,
):
    path = tmp_path / "imap-credentials.json"

    store = ImapCredentialStore(
        path=path,
    )

    store.create(
        username="garlicsmtp",
        password="old-password",
    )

    path.chmod(0o644)
    original = path.read_bytes()

    with pytest.raises(
        PermissionError,
    ):
        store.reset_password(
            password="new-password",
        )

    assert path.read_bytes() == original


def test_imap_credential_store_validate_rejects_symlink(
    tmp_path,
):
    target = tmp_path / "credentials-target.json"

    target.write_text(
        json.dumps(
            {
                "username": "garlicsmtp",
                "password_hash": (
                    PasswordHasher().hash_password(
                        "secret-password"
                    )
                ),
            }
        ),
        encoding="utf-8",
    )
    target.chmod(0o600)

    path = tmp_path / "imap-credentials.json"
    path.symlink_to(target)

    store = ImapCredentialStore(
        path=path,
    )

    with pytest.raises(
        ValueError,
        match="Invalid IMAP credentials",
    ):
        store.validate()


def test_imap_credential_store_validate_rejects_insecure_permissions(
    tmp_path,
):
    path = tmp_path / "imap-credentials.json"

    path.write_text(
        json.dumps(
            {
                "username": "garlicsmtp",
                "password_hash": (
                    PasswordHasher().hash_password(
                        "secret-password"
                    )
                ),
            }
        ),
        encoding="utf-8",
    )
    path.chmod(0o644)

    store = ImapCredentialStore(
        path=path,
    )

    with pytest.raises(
        PermissionError,
        match="Insecure IMAP credentials permissions",
    ):
        store.validate()


def test_imap_credential_store_validate_rejects_corrupt_credentials(
    tmp_path,
):
    path = tmp_path / "imap-credentials.json"

    path.write_text(
        "{not-valid-json",
        encoding="utf-8",
    )
    path.chmod(0o600)

    store = ImapCredentialStore(
        path=path,
    )

    with pytest.raises(
        ValueError,
        match="Invalid IMAP credentials",
    ):
        store.validate()


def test_imap_credential_store_validate_rejects_structurally_invalid_credentials(
    tmp_path,
):
    path = tmp_path / "imap-credentials.json"

    path.write_text(
        json.dumps(
            {
                "username": "garlicsmtp",
            }
        ),
        encoding="utf-8",
    )
    path.chmod(0o600)

    store = ImapCredentialStore(
        path=path,
    )

    with pytest.raises(
        ValueError,
        match="Invalid IMAP credentials",
    ):
        store.validate()


def test_imap_credential_store_validate_rejects_noncanonical_username(
    tmp_path,
):
    path = tmp_path / "imap-credentials.json"

    path.write_text(
        json.dumps(
            {
                "username": "alice",
                "password_hash": (
                    PasswordHasher().hash_password(
                        "secret-password"
                    )
                ),
            }
        ),
        encoding="utf-8",
    )
    path.chmod(0o600)

    store = ImapCredentialStore(
        path=path,
    )

    with pytest.raises(
        ValueError,
        match="Invalid IMAP credentials",
    ):
        store.validate()


def test_imap_credential_store_validate_rejects_malformed_password_hash(
    tmp_path,
):
    path = tmp_path / "imap-credentials.json"

    path.write_text(
        json.dumps(
            {
                "username": "garlicsmtp",
                "password_hash": "not-a-valid-password-hash",
            }
        ),
        encoding="utf-8",
    )
    path.chmod(0o600)

    store = ImapCredentialStore(
        path=path,
    )

    with pytest.raises(
        ValueError,
        match="Invalid IMAP credentials",
    ):
        store.validate()


def test_imap_credential_store_reset_validates_existing_credentials(
    tmp_path,
    monkeypatch,
):
    path = tmp_path / "imap-credentials.json"

    store = ImapCredentialStore(
        path=path,
    )

    store.create(
        username="garlicsmtp",
        password="old-password",
    )

    calls = []

    def validate():
        calls.append("validate")
        raise ValueError(
            "Invalid IMAP credentials"
        )

    monkeypatch.setattr(
        store,
        "validate",
        validate,
    )

    with pytest.raises(
        ValueError,
        match="Invalid IMAP credentials",
    ):
        store.reset_password(
            password="new-password",
        )

    assert calls == [
        "validate",
    ]


def test_imap_credential_store_reset_rejects_symlink(
    tmp_path,
):
    target = tmp_path / "credentials-target.json"
    path = tmp_path / "imap-credentials.json"

    ImapCredentialStore(
        path=target,
    ).create(
        username="garlicsmtp",
        password="old-password",
    )

    path.symlink_to(
        target,
    )

    store = ImapCredentialStore(
        path=path,
    )

    with pytest.raises(
        ValueError,
        match="Invalid IMAP credentials",
    ):
        store.reset_password(
            password="new-password",
        )


def test_imap_credential_store_creates_file_with_private_permissions(
    tmp_path,
    monkeypatch,
):
    path = tmp_path / "imap-credentials.json"
    store = ImapCredentialStore(path=path)

    original_chmod = type(path).chmod
    observed_modes = []

    def observe_chmod(self, mode, *args, **kwargs):
        if self == path:
            observed_modes.append(
                stat.S_IMODE(self.stat().st_mode)
            )

        return original_chmod(
            self,
            mode,
            *args,
            **kwargs,
        )

    monkeypatch.setattr(
        type(path),
        "chmod",
        observe_chmod,
    )

    previous_umask = os.umask(0o022)

    try:
        store.create(
            username="garlicsmtp",
            password="test-password",
        )
    finally:
        os.umask(previous_umask)

    assert stat.S_IMODE(
        path.stat().st_mode
    ) == 0o600

    assert all(
        mode == 0o600
        for mode in observed_modes
    ), observed_modes


@pytest.mark.parametrize(
    "umask",
    [0o000, 0o022, 0o077, 0o777],
)
def test_imap_credential_store_permissions_at_open(
    tmp_path,
    monkeypatch,
    umask,
):
    path = tmp_path / "imap-credentials.json"
    store = ImapCredentialStore(path=path)

    original_open = os.open
    observed_modes = []

    def observe_open(file, flags, mode=0o777, **kwargs):
        fd = original_open(
            file,
            flags,
            mode,
            **kwargs,
        )

        if file == path:
            observed_modes.append(
                stat.S_IMODE(os.fstat(fd).st_mode)
            )

        return fd

    monkeypatch.setattr(
        os,
        "open",
        observe_open,
    )

    previous_umask = os.umask(umask)

    try:
        store.create(
            username="garlicsmtp",
            password="test-password",
        )
    finally:
        os.umask(previous_umask)

    assert observed_modes == [
        0o600 & ~umask
    ]

    assert stat.S_IMODE(
        path.stat().st_mode
    ) == 0o600

    store.validate()

    assert PersistentImapAuthenticator(
        path=path,
    ).authenticate(
        "garlicsmtp",
        "test-password",
    ) is True


def test_imap_credential_store_reset_preserves_original_on_write_failure(
    tmp_path,
    monkeypatch,
):
    path = tmp_path / "imap-credentials.json"
    store = ImapCredentialStore(path=path)

    store.create(
        username="garlicsmtp",
        password="old-password",
    )

    original = path.read_bytes()
    original_entries = set(tmp_path.iterdir())

    original_factory = tempfile.NamedTemporaryFile
    write_attempts = []

    def failing_temporary_file(*args, **kwargs):
        file = original_factory(*args, **kwargs)
        original_write = file.write

        def failing_write(data):
            write_attempts.append(True)
            original_write(data[:10])
            file.flush()

            raise OSError(
                "Simulated write failure"
            )

        file.write = failing_write
        return file

    with monkeypatch.context() as patch:
        patch.setattr(
            tempfile,
            "NamedTemporaryFile",
            failing_temporary_file,
        )

        with pytest.raises(
            OSError,
            match="Simulated write failure",
        ):
            store.reset_password(
                password="new-password",
            )

    assert write_attempts == [True]

    assert path.read_bytes() == original

    assert stat.S_IMODE(
        path.stat().st_mode
    ) == 0o600

    assert set(tmp_path.iterdir()) == original_entries

    authenticator = PersistentImapAuthenticator(
        path=path,
    )

    assert authenticator.authenticate(
        "garlicsmtp",
        "old-password",
    ) is True

    assert authenticator.authenticate(
        "garlicsmtp",
        "new-password",
    ) is False


@pytest.mark.parametrize(
    "operation",
    ["fsync", "replace"],
)
def test_imap_credential_store_reset_preserves_original_on_io_failure(
    tmp_path,
    monkeypatch,
    operation,
):
    path = tmp_path / "imap-credentials.json"
    store = ImapCredentialStore(path=path)

    store.create(
        username="garlicsmtp",
        password="old-password",
    )

    original = path.read_bytes()
    original_entries = set(tmp_path.iterdir())
    calls = []

    def failing_operation(*args, **kwargs):
        calls.append(operation)

        raise OSError(
            f"Simulated {operation} failure"
        )

    with monkeypatch.context() as patch:
        patch.setattr(
            os,
            operation,
            failing_operation,
        )

        with pytest.raises(
            OSError,
            match=f"Simulated {operation} failure",
        ):
            store.reset_password(
                password="new-password",
            )

    assert calls == [operation]

    assert path.read_bytes() == original

    assert stat.S_IMODE(
        path.stat().st_mode
    ) == 0o600

    assert set(tmp_path.iterdir()) == original_entries

    store.validate()

    authenticator = PersistentImapAuthenticator(
        path=path,
    )

    assert authenticator.authenticate(
        "garlicsmtp",
        "old-password",
    ) is True

    assert authenticator.authenticate(
        "garlicsmtp",
        "new-password",
    ) is False


def test_imap_credential_store_reset_publishes_complete_private_file(
    tmp_path,
    monkeypatch,
):
    path = tmp_path / "imap-credentials.json"
    store = ImapCredentialStore(path=path)

    store.create(
        username="garlicsmtp",
        password="old-password",
    )

    original = path.read_bytes()
    original_entries = set(tmp_path.iterdir())

    original_replace = os.replace
    calls = []

    def observe_replace(source, destination):
        calls.append(True)

        assert destination == path
        assert source != path
        assert source.parent == path.parent

        assert path.read_bytes() == original

        assert stat.S_IMODE(
            source.stat().st_mode
        ) == 0o600

        data = json.loads(
            source.read_text(encoding="utf-8")
        )

        assert data["username"] == "garlicsmtp"

        assert PasswordHasher().verify_password(
            "new-password",
            data["password_hash"],
        ) is True

        return original_replace(
            source,
            destination,
        )

    with monkeypatch.context() as patch:
        patch.setattr(
            os,
            "replace",
            observe_replace,
        )

        previous_umask = os.umask(0o000)

        try:
            store.reset_password(
                password="new-password",
            )
        finally:
            os.umask(previous_umask)

    assert calls == [True]
    assert path.read_bytes() != original

    assert stat.S_IMODE(
        path.stat().st_mode
    ) == 0o600

    assert set(tmp_path.iterdir()) == original_entries

    store.validate()

    authenticator = PersistentImapAuthenticator(
        path=path,
    )

    assert authenticator.authenticate(
        "garlicsmtp",
        "old-password",
    ) is False

    assert authenticator.authenticate(
        "garlicsmtp",
        "new-password",
    ) is True