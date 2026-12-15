# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import stat
import pytest
from garlicsmtp.security.encryption_identity import (
    EncryptionIdentity,
)

TEST_DEK = bytes(range(32))


def test_encryption_identity_persists_private_key(
    tmp_path,
):
    path = tmp_path / "encryption.key"

    first = EncryptionIdentity(path, dek=TEST_DEK)
    first_public = (
        first.private_key
        .public_key()
        .public_bytes_raw()
    )

    second = EncryptionIdentity(path, dek=TEST_DEK)
    second_public = (
        second.private_key
        .public_key()
        .public_bytes_raw()
    )

    assert first_public == second_public


def test_encryption_identity_uses_private_permissions(
    tmp_path,
):
    path = tmp_path / "state" / "encryption.key"

    EncryptionIdentity(path, dek=TEST_DEK)

    directory_mode = stat.S_IMODE(
        path.parent.stat().st_mode
    )

    file_mode = stat.S_IMODE(
        path.stat().st_mode
    )

    assert directory_mode == 0o700
    assert file_mode == 0o600


def test_encryption_identity_rejects_symlink(
    tmp_path,
):
    target = tmp_path / "target.key"

    EncryptionIdentity(
        target,
        dek=TEST_DEK,
    )

    original = target.read_bytes()

    path = tmp_path / "encryption.key"
    path.symlink_to(target)

    with pytest.raises(
        ValueError,
        match="must not be a symlink",
    ):
        EncryptionIdentity(
            path,
            dek=TEST_DEK,
        )

    assert path.is_symlink()
    assert target.read_bytes() == original


def test_encryption_identity_rejects_symlink_created_after_init(
    tmp_path,
):
    path = tmp_path / "encryption.key"

    identity = EncryptionIdentity(path, dek=TEST_DEK)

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


def test_encryption_identity_uses_atomic_replace(
    tmp_path,
    monkeypatch,
):
    path = tmp_path / "state" / "encryption.key"

    import garlicsmtp.security.encryption_identity as encryption_identity_module

    replace_calls = []

    real_replace = encryption_identity_module.os.replace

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
        encryption_identity_module.os,
        "replace",
        tracking_replace,
    )

    EncryptionIdentity(path, dek=TEST_DEK)

    assert len(replace_calls) == 1

    source, destination = replace_calls[0]

    assert destination == path
    assert source.parent == path.parent
    assert source != path


def test_encryption_identity_rejects_invalid_existing_key(
    tmp_path,
):
    path = tmp_path / "encryption.key"

    invalid = b"not-a-valid-x25519-private-key"

    path.write_bytes(
        invalid
    )

    original = path.read_bytes()

    with pytest.raises(ValueError):
        EncryptionIdentity(path, dek=TEST_DEK)

    assert path.read_bytes() == original


def test_encryption_identity_rejects_wrong_length_key(
    tmp_path,
):
    path = tmp_path / "encryption.key"

    invalid = b"\x01" * 31

    path.write_bytes(
        invalid
    )

    original = path.read_bytes()

    with pytest.raises(ValueError):
        EncryptionIdentity(path, dek=TEST_DEK)

    assert path.read_bytes() == original


def test_encryption_identity_repairs_existing_key_permissions(
    tmp_path,
):
    path = tmp_path / "encryption.key"

    identity = EncryptionIdentity(path, dek=TEST_DEK)

    path.chmod(
        0o644
    )

    EncryptionIdentity(path, dek=TEST_DEK)

    file_mode = stat.S_IMODE(
        path.stat().st_mode
    )

    assert file_mode == 0o600


def test_encryption_identity_repairs_existing_directory_permissions(
    tmp_path,
):
    directory = tmp_path / "state"
    path = directory / "encryption.key"

    EncryptionIdentity(path, dek=TEST_DEK)

    directory.chmod(
        0o755
    )

    EncryptionIdentity(path, dek=TEST_DEK)

    directory_mode = stat.S_IMODE(
        directory.stat().st_mode
    )

    assert directory_mode == 0o700


@pytest.mark.parametrize(
    "identity_kind",
    ["encryption", "signing"],
)
@pytest.mark.parametrize(
    "key_size",
    [0, 1, 32, 33, 60, 62, 64, 4096],
)
def test_identity_rejects_invalid_private_key_size(
    tmp_path,
    identity_kind,
    key_size,
):
    from garlicsmtp.security.signing_identity import (
        SigningIdentity,
    )

    if identity_kind == "encryption":
        identity_class = EncryptionIdentity
    else:
        identity_class = SigningIdentity

    directory = tmp_path / "state"
    directory.mkdir(mode=0o700)

    path = directory / "identity.key"

    invalid_key = b"\x01" * key_size

    path.write_bytes(invalid_key)
    path.chmod(0o600)

    with pytest.raises(
        ValueError,
        match="invalid encrypted private key length",
    ):
        identity_class(path, dek=TEST_DEK)

    assert path.read_bytes() == invalid_key

    assert list(directory.iterdir()) == [path]


@pytest.mark.parametrize(
    "identity_kind",
    ["encryption", "signing"],
)
@pytest.mark.parametrize(
    "oversized",
    [False, True],
)
def test_identity_limits_private_key_read(
    tmp_path,
    monkeypatch,
    identity_kind,
    oversized,
):
    from pathlib import Path
    from garlicsmtp.security.signing_identity import (
        SigningIdentity,
    )

    if identity_kind == "encryption":
        identity_class = EncryptionIdentity
    else:
        identity_class = SigningIdentity

    directory = tmp_path / "state"
    directory.mkdir(mode=0o700)

    path = directory / "identity.key"

    original = identity_class(path, dek=TEST_DEK)

    original_public_key = (
        original.private_key
        .public_key()
        .public_bytes_raw()
    )

    if oversized:
        with path.open("ab") as handle:
            handle.write(b"\x01" * 4096)

    original_bytes = path.read_bytes()

    real_open = Path.open
    read_sizes = []

    class TrackingReader:

        def __init__(self, handle):
            self.handle = handle

        def __enter__(self):
            self.handle.__enter__()
            return self

        def __exit__(self, *args):
            return self.handle.__exit__(*args)

        def read(self, size=-1):
            read_sizes.append(size)

            assert 0 < size <= 62, (
                "Unbounded private key read"
            )

            return self.handle.read(size)

    def tracking_open(target, *args, **kwargs):
        handle = real_open(
            target,
            *args,
            **kwargs,
        )

        if target == path:
            return TrackingReader(handle)

        return handle

    with monkeypatch.context() as patch:
        patch.setattr(
            Path,
            "open",
            tracking_open,
        )

        if oversized:
            with pytest.raises(ValueError):
                identity_class(path, dek=TEST_DEK)
        else:
            loaded = identity_class(path, dek=TEST_DEK)

            assert (
                loaded.private_key
                .public_key()
                .public_bytes_raw()
            ) == original_public_key

    assert read_sizes == [62]

    assert path.read_bytes() == original_bytes

    assert list(directory.iterdir()) == [path]


@pytest.mark.parametrize(
    "identity_kind",
    ["encryption", "signing"],
)
@pytest.mark.parametrize(
    "failure_target",
    ["directory", "file"],
)
def test_identity_fails_closed_on_permission_error(
    tmp_path,
    monkeypatch,
    identity_kind,
    failure_target,
):
    from pathlib import Path
    from garlicsmtp.security.signing_identity import (
        SigningIdentity,
    )

    if identity_kind == "encryption":
        identity_class = EncryptionIdentity
    else:
        identity_class = SigningIdentity

    directory = tmp_path / "state"
    path = directory / "identity.key"

    original = identity_class(path, dek=TEST_DEK)

    original_public_key = (
        original.private_key
        .public_key()
        .public_bytes_raw()
    )

    original_bytes = path.read_bytes()

    directory.chmod(0o755)
    path.chmod(0o644)

    target = (
        directory
        if failure_target == "directory"
        else path
    )

    real_chmod = Path.chmod

    def failing_chmod(current_path, *args, **kwargs):
        if current_path == target:
            raise PermissionError(
                "simulated permission failure"
            )

        return real_chmod(
            current_path,
            *args,
            **kwargs,
        )

    with monkeypatch.context() as patch:
        patch.setattr(
            Path,
            "chmod",
            failing_chmod,
        )

        with pytest.raises(
            PermissionError,
            match="simulated permission failure",
        ):
            identity_class(path, dek=TEST_DEK)

    assert path.read_bytes() == original_bytes

    assert list(directory.iterdir()) == [path]

    recovered = identity_class(path, dek=TEST_DEK)

    assert (
        recovered.private_key
        .public_key()
        .public_bytes_raw()
    ) == original_public_key

    assert path.read_bytes() == original_bytes

    assert stat.S_IMODE(
        directory.stat().st_mode
    ) == 0o700

    assert stat.S_IMODE(
        path.stat().st_mode
    ) == 0o600


@pytest.mark.parametrize(
    "identity_kind",
    ["encryption", "signing"],
)
def test_identity_closes_descriptor_on_temp_permission_failure(
    tmp_path,
    monkeypatch,
    identity_kind,
):
    import errno
    import os
    import tempfile

    from pathlib import Path
    from garlicsmtp.security.signing_identity import (
        SigningIdentity,
    )

    if identity_kind == "encryption":
        identity_class = EncryptionIdentity
    else:
        identity_class = SigningIdentity

    directory = tmp_path / "state"
    path = directory / "identity.key"

    descriptors = []
    temporary_paths = []

    real_mkstemp = tempfile.mkstemp
    real_chmod = os.chmod

    def tracking_mkstemp(*args, **kwargs):
        fd, name = real_mkstemp(
            *args,
            **kwargs,
        )

        descriptors.append(fd)
        temporary_paths.append(Path(name))

        return fd, name

    def failing_chmod(current_path, *args, **kwargs):
        if Path(current_path) in temporary_paths:
            raise PermissionError(
                "simulated temporary file permission failure"
            )

        return real_chmod(
            current_path,
            *args,
            **kwargs,
        )

    try:
        with monkeypatch.context() as patch:
            patch.setattr(
                tempfile,
                "mkstemp",
                tracking_mkstemp,
            )

            patch.setattr(
                os,
                "chmod",
                failing_chmod,
            )

            with pytest.raises(
                PermissionError,
                match="simulated temporary file permission failure",
            ):
                identity_class(path, dek=TEST_DEK)

        assert len(descriptors) == 1

        assert not path.exists()

        assert list(directory.iterdir()) == []

        with pytest.raises(OSError) as exc_info:
            os.fstat(descriptors[0])

        assert exc_info.value.errno == errno.EBADF

    finally:
        for fd in descriptors:
            try:
                os.close(fd)
            except OSError as exc:
                if exc.errno != errno.EBADF:
                    raise


@pytest.mark.parametrize(
    "identity_kind",
    ["encryption", "signing"],
)
@pytest.mark.parametrize(
    "operation",
    ["mkstemp", "fsync", "replace"],
)
def test_identity_failed_persistence_leaves_no_partial_key(
    tmp_path,
    monkeypatch,
    identity_kind,
    operation,
):
    import os
    import tempfile

    from garlicsmtp.security.signing_identity import (
        SigningIdentity,
    )

    if identity_kind == "encryption":
        identity_class = EncryptionIdentity
    else:
        identity_class = SigningIdentity

    directory = tmp_path / "state"
    path = directory / "identity.key"

    def failing_operation(*args, **kwargs):
        raise OSError(
            "simulated persistence failure"
        )

    with monkeypatch.context() as patch:
        if operation == "mkstemp":
            patch.setattr(
                tempfile,
                "mkstemp",
                failing_operation,
            )
        else:
            patch.setattr(
                os,
                operation,
                failing_operation,
            )

        with pytest.raises(
            OSError,
            match="simulated persistence failure",
        ):
            identity_class(path, dek=TEST_DEK)

    assert not path.exists()

    assert list(directory.iterdir()) == []

    recovered = identity_class(path, dek=TEST_DEK)

    assert path.exists()

    assert len(path.read_bytes()) == 61

    assert list(directory.iterdir()) == [path]

    assert stat.S_IMODE(
        path.stat().st_mode
    ) == 0o600

    assert stat.S_IMODE(
        directory.stat().st_mode
    ) == 0o700

    reloaded = identity_class(path, dek=TEST_DEK)

    assert (
        recovered.private_key
        .public_key()
        .public_bytes_raw()
    ) == (
        reloaded.private_key
        .public_key()
        .public_bytes_raw()
    )


@pytest.mark.parametrize(
    "identity_kind",
    ["encryption", "signing"],
)
def test_identity_preserves_key_on_post_replace_failure(
    tmp_path,
    monkeypatch,
    identity_kind,
):
    from pathlib import Path
    from garlicsmtp.security.signing_identity import (
        SigningIdentity,
    )

    if identity_kind == "encryption":
        identity_class = EncryptionIdentity
    else:
        identity_class = SigningIdentity

    directory = tmp_path / "state"
    path = directory / "identity.key"

    real_chmod = Path.chmod

    persisted_keys = []

    def failing_chmod(current_path, *args, **kwargs):
        if current_path == path:
            assert path.exists()

            persisted_keys.append(
                path.read_bytes()
            )

            raise PermissionError(
                "simulated post-replace failure"
            )

        return real_chmod(
            current_path,
            *args,
            **kwargs,
        )

    with monkeypatch.context() as patch:
        patch.setattr(
            Path,
            "chmod",
            failing_chmod,
        )

        with pytest.raises(
            PermissionError,
            match="simulated post-replace failure",
        ):
            identity_class(path, dek=TEST_DEK)

    assert len(persisted_keys) == 1

    assert path.exists()

    assert len(persisted_keys[0]) == 61

    assert path.read_bytes() == persisted_keys[0]

    assert list(directory.iterdir()) == [path]

    assert stat.S_IMODE(
        path.stat().st_mode
    ) == 0o600

    recovered = identity_class(path, dek=TEST_DEK)

    assert path.read_bytes() == persisted_keys[0]

    reloaded = identity_class(path, dek=TEST_DEK)

    assert (
        recovered.private_key
        .public_key()
        .public_bytes_raw()
    ) == (
        reloaded.private_key
        .public_key()
        .public_bytes_raw()
    )

    assert path.read_bytes() == persisted_keys[0]

    assert list(directory.iterdir()) == [path]


@pytest.mark.parametrize(
    "identity_kind",
    ["encryption", "signing"],
)
def test_identity_encrypts_private_key_at_rest(
    tmp_path,
    identity_kind,
):
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF

    from garlicsmtp.security.at_rest_cipher import (
        AtRestCipher,
    )
    from garlicsmtp.security.signing_identity import (
        SigningIdentity,
    )

    if identity_kind == "encryption":
        identity_class = EncryptionIdentity
        domain = b"GarlicSMTP encryption identity v1"
    else:
        identity_class = SigningIdentity
        domain = b"GarlicSMTP signing identity v1"

    dek = bytes(range(32))

    directory = tmp_path / "state"
    path = directory / "identity.key"

    identity = identity_class(
        path,
        dek=dek,
    )

    raw_private_key = (
        identity.private_key.private_bytes_raw()
    )

    persisted = path.read_bytes()

    assert len(raw_private_key) == 32
    assert len(persisted) == 61
    assert raw_private_key not in persisted

    storage_key = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=domain,
    ).derive(dek)

    assert (
        AtRestCipher(storage_key).decrypt(persisted)
        == raw_private_key
    )

    loaded = identity_class(
        path,
        dek=dek,
    )

    assert (
        loaded.private_key.private_bytes_raw()
        == raw_private_key
    )

    assert path.read_bytes() == persisted

    assert list(directory.iterdir()) == [path]

    assert stat.S_IMODE(
        directory.stat().st_mode
    ) == 0o700

    assert stat.S_IMODE(
        path.stat().st_mode
    ) == 0o600


@pytest.mark.parametrize(
    "identity_kind",
    ["encryption", "signing"],
)
@pytest.mark.parametrize(
    "invalid_dek",
    [
        None,
        "",
        "a" * 32,
        123,
        bytearray(32),
        b"",
        b"\x01" * 31,
        b"\x01" * 33,
    ],
)
def test_identity_rejects_invalid_dek(
    tmp_path,
    identity_kind,
    invalid_dek,
):
    from garlicsmtp.security.signing_identity import (
        SigningIdentity,
    )

    identity_class = (
        EncryptionIdentity
        if identity_kind == "encryption"
        else SigningIdentity
    )

    directory = tmp_path / "state"
    path = directory / "identity.key"

    with pytest.raises(
        ValueError,
        match="invalid DEK",
    ):
        identity_class(
            path,
            dek=invalid_dek,
        )

    assert not path.exists()
    assert not directory.exists()


@pytest.mark.parametrize(
    "identity_kind",
    ["encryption", "signing"],
)
def test_identity_requires_dek(
    tmp_path,
    identity_kind,
):
    from garlicsmtp.security.signing_identity import (
        SigningIdentity,
    )

    identity_class = (
        EncryptionIdentity
        if identity_kind == "encryption"
        else SigningIdentity
    )

    directory = tmp_path / "state"
    path = directory / "identity.key"

    with pytest.raises(TypeError, match="dek"):
        identity_class(path)

    assert not path.exists()
    assert not directory.exists()


@pytest.mark.parametrize(
    "identity_kind",
    ["encryption", "signing"],
)
def test_identity_rejects_wrong_dek_without_replacement(
    tmp_path,
    identity_kind,
):
    from cryptography.exceptions import InvalidTag

    from garlicsmtp.security.signing_identity import (
        SigningIdentity,
    )

    identity_class = (
        EncryptionIdentity
        if identity_kind == "encryption"
        else SigningIdentity
    )

    correct_dek = bytes(range(32))
    wrong_dek = bytes(reversed(range(32)))

    directory = tmp_path / "state"
    path = directory / "identity.key"

    original = identity_class(
        path,
        dek=correct_dek,
    )

    original_public_key = (
        original.private_key
        .public_key()
        .public_bytes_raw()
    )

    persisted = path.read_bytes()

    with pytest.raises(InvalidTag):
        identity_class(
            path,
            dek=wrong_dek,
        )

    assert path.read_bytes() == persisted
    assert list(directory.iterdir()) == [path]

    assert stat.S_IMODE(
        path.stat().st_mode
    ) == 0o600

    assert stat.S_IMODE(
        directory.stat().st_mode
    ) == 0o700

    recovered = identity_class(
        path,
        dek=correct_dek,
    )

    assert (
        recovered.private_key
        .public_key()
        .public_bytes_raw()
        == original_public_key
    )

    assert path.read_bytes() == persisted


@pytest.mark.parametrize(
    "identity_kind",
    ["encryption", "signing"],
)
@pytest.mark.parametrize(
    "offset",
    [0, 1, 12, 13, 44, 45, 60],
)
def test_identity_rejects_tampered_ciphertext(
    tmp_path,
    identity_kind,
    offset,
):
    from cryptography.exceptions import InvalidTag

    from garlicsmtp.security.signing_identity import (
        SigningIdentity,
    )

    identity_class = (
        EncryptionIdentity
        if identity_kind == "encryption"
        else SigningIdentity
    )

    dek = bytes(range(32))

    directory = tmp_path / "state"
    path = directory / "identity.key"

    original = identity_class(
        path,
        dek=dek,
    )

    original_public_key = (
        original.private_key
        .public_key()
        .public_bytes_raw()
    )

    persisted = path.read_bytes()

    assert len(persisted) == 61

    tampered = bytearray(persisted)
    tampered[offset] ^= 0x01
    tampered = bytes(tampered)

    path.write_bytes(tampered)

    expected_exception = (
        ValueError
        if offset == 0
        else InvalidTag
    )

    with pytest.raises(expected_exception):
        identity_class(
            path,
            dek=dek,
        )

    assert path.read_bytes() == tampered
    assert list(directory.iterdir()) == [path]

    assert stat.S_IMODE(
        path.stat().st_mode
    ) == 0o600

    assert stat.S_IMODE(
        directory.stat().st_mode
    ) == 0o700

    path.write_bytes(persisted)

    recovered = identity_class(
        path,
        dek=dek,
    )

    assert (
        recovered.private_key
        .public_key()
        .public_bytes_raw()
        == original_public_key
    )

    assert path.read_bytes() == persisted


@pytest.mark.parametrize(
    "identity_kind",
    ["encryption", "signing"],
)
def test_identity_rejects_cross_domain_ciphertext(
    tmp_path,
    identity_kind,
):
    from cryptography.exceptions import InvalidTag

    from garlicsmtp.security.signing_identity import (
        SigningIdentity,
    )

    if identity_kind == "encryption":
        source_class = EncryptionIdentity
        target_class = SigningIdentity
    else:
        source_class = SigningIdentity
        target_class = EncryptionIdentity

    dek = bytes(range(32))

    directory = tmp_path / "state"
    source_path = directory / "source.key"
    target_path = directory / "target.key"

    source = source_class(
        source_path,
        dek=dek,
    )

    target = target_class(
        target_path,
        dek=dek,
    )

    source_public_key = (
        source.private_key
        .public_key()
        .public_bytes_raw()
    )

    target_public_key = (
        target.private_key
        .public_key()
        .public_bytes_raw()
    )

    source_persisted = source_path.read_bytes()
    target_persisted = target_path.read_bytes()

    assert len(source_persisted) == 61
    assert len(target_persisted) == 61

    target_path.write_bytes(source_persisted)

    with pytest.raises(InvalidTag):
        target_class(
            target_path,
            dek=dek,
        )

    assert target_path.read_bytes() == source_persisted
    assert source_path.read_bytes() == source_persisted

    assert set(directory.iterdir()) == {
        source_path,
        target_path,
    }

    target_path.write_bytes(target_persisted)

    recovered_source = source_class(
        source_path,
        dek=dek,
    )

    recovered_target = target_class(
        target_path,
        dek=dek,
    )

    assert (
        recovered_source.private_key
        .public_key()
        .public_bytes_raw()
        == source_public_key
    )

    assert (
        recovered_target.private_key
        .public_key()
        .public_bytes_raw()
        == target_public_key
    )

    assert source_path.read_bytes() == source_persisted
    assert target_path.read_bytes() == target_persisted