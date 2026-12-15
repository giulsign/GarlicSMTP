# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.security.signing_identity import (
    SigningIdentity,
)
import stat
import pytest

TEST_DEK = bytes(range(32))


def test_signing_identity_persists_private_key(
    tmp_path,
):
    path = tmp_path / "signing.key"

    first = SigningIdentity(path, dek=TEST_DEK)
    first_public = (
        first.private_key
        .public_key()
        .public_bytes_raw()
    )

    second = SigningIdentity(path, dek=TEST_DEK)
    second_public = (
        second.private_key
        .public_key()
        .public_bytes_raw()
    )

    assert first_public == second_public


def test_signing_identity_uses_private_permissions(
    tmp_path,
):
    path = tmp_path / "state" / "signing.key"

    SigningIdentity(path, dek=TEST_DEK)

    directory_mode = stat.S_IMODE(
        path.parent.stat().st_mode
    )

    file_mode = stat.S_IMODE(
        path.stat().st_mode
    )

    assert directory_mode == 0o700
    assert file_mode == 0o600


def test_signing_identity_rejects_symlink(
    tmp_path,
):
    target = tmp_path / "target.key"

    SigningIdentity(
        target,
        dek=TEST_DEK,
    )

    original = target.read_bytes()

    path = tmp_path / "signing.key"
    path.symlink_to(target)

    with pytest.raises(
        ValueError,
        match="must not be a symlink",
    ):
        SigningIdentity(
            path,
            dek=TEST_DEK,
        )

    assert path.is_symlink()
    assert target.read_bytes() == original


def test_signing_identity_rejects_symlink_created_after_init(
    tmp_path,
):
    path = tmp_path / "signing.key"

    identity = SigningIdentity(path, dek=TEST_DEK)

    path.unlink()

    target = tmp_path / "target.key"
    target.write_bytes(
        b"\x01" * 32
    )

    path.symlink_to(target)

    with pytest.raises(
        ValueError,
        match="must not be a symlink",
    ):
        identity._save(
            identity.private_key
        )

    assert path.is_symlink()
    assert target.read_bytes() == b"\x01" * 32


def test_signing_identity_uses_atomic_replace(
    tmp_path,
    monkeypatch,
):
    path = tmp_path / "state" / "signing.key"

    import garlicsmtp.security.signing_identity as signing_identity_module

    replace_calls = []

    real_replace = signing_identity_module.os.replace

    def tracking_replace(
        source,
        destination,
    ):
        replace_calls.append(
            (
                source,
                destination,
            )
        )

        return real_replace(
            source,
            destination,
        )

    monkeypatch.setattr(
        signing_identity_module.os,
        "replace",
        tracking_replace,
    )

    SigningIdentity(path, dek=TEST_DEK)

    assert len(replace_calls) == 1

    source, destination = replace_calls[0]

    assert destination == path
    assert source.parent == path.parent
    assert source != path


def test_signing_identity_rejects_invalid_existing_key(
    tmp_path,
):
    path = tmp_path / "signing.key"

    invalid = b"not-a-valid-ed25519-private-key"

    path.write_bytes(
        invalid
    )

    original = path.read_bytes()

    with pytest.raises(ValueError):
        SigningIdentity(path, dek=TEST_DEK)

    assert path.read_bytes() == original


def test_signing_identity_rejects_wrong_length_key(
    tmp_path,
):
    path = tmp_path / "signing.key"

    invalid = b"\x01" * 31

    path.write_bytes(
        invalid
    )

    original = path.read_bytes()

    with pytest.raises(ValueError):
        SigningIdentity(path, dek=TEST_DEK)

    assert path.read_bytes() == original


def test_signing_identity_repairs_existing_key_permissions(
    tmp_path,
):
    path = tmp_path / "state" / "signing.key"

    original = SigningIdentity(path, dek=TEST_DEK)

    original_public_key = (
        original.private_key
        .public_key()
        .public_bytes_raw()
    )

    original_bytes = path.read_bytes()

    path.chmod(0o644)

    loaded = SigningIdentity(path, dek=TEST_DEK)

    assert stat.S_IMODE(
        path.stat().st_mode
    ) == 0o600

    assert (
        loaded.private_key
        .public_key()
        .public_bytes_raw()
    ) == original_public_key

    assert path.read_bytes() == original_bytes


def test_signing_identity_repairs_existing_directory_permissions(
    tmp_path,
):
    directory = tmp_path / "state"
    path = directory / "signing.key"

    original = SigningIdentity(path, dek=TEST_DEK)

    original_public_key = (
        original.private_key
        .public_key()
        .public_bytes_raw()
    )

    original_bytes = path.read_bytes()

    directory.chmod(0o755)

    loaded = SigningIdentity(path, dek=TEST_DEK)

    assert stat.S_IMODE(
        directory.stat().st_mode
    ) == 0o700

    assert (
        loaded.private_key
        .public_key()
        .public_bytes_raw()
    ) == original_public_key

    assert path.read_bytes() == original_bytes