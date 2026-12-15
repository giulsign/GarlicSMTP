# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.security.trust_store import (
    FileTrustStore,
)
import stat
import pytest
import os
import tempfile


def test_file_trust_store_persists_trusted_sender_key(
    tmp_path,
):
    path = tmp_path / "trusted_keys.json"

    key = b"\x01" * 32

    store = FileTrustStore(path)

    store.trust(
        "alice@test.onion",
        key,
    )

    reloaded = FileTrustStore(path)

    assert (
        reloaded.is_trusted(
            "alice@test.onion",
            key,
        )
        is True
    )



def test_file_trust_store_uses_private_permissions(
    tmp_path,
):
    path = tmp_path / "state" / "trusted_keys.json"

    store = FileTrustStore(path)

    store.trust(
        "alice@test.onion",
        b"\x01" * 32,
    )

    directory_mode = stat.S_IMODE(
        path.parent.stat().st_mode
    )

    file_mode = stat.S_IMODE(
        path.stat().st_mode
    )

    assert directory_mode == 0o700
    assert file_mode == 0o600



def test_file_trust_store_rejects_symlink(
    tmp_path,
):
    target = tmp_path / "target.json"

    target.write_text(
        "{}",
        encoding="utf-8",
    )

    path = tmp_path / "trusted_keys.json"
    path.symlink_to(target)

    with pytest.raises(ValueError):
        FileTrustStore(path)


def test_file_trust_store_rejects_symlink_created_after_init(
    tmp_path,
):
    path = tmp_path / "trusted_keys.json"

    store = FileTrustStore(path)

    target = tmp_path / "target.json"
    target.write_text(
        "{}",
        encoding="utf-8",
    )

    path.symlink_to(target)

    with pytest.raises(ValueError):
        store.trust(
            "alice@test.onion",
            b"\x01" * 32,
        )


def test_file_trust_store_uses_atomic_replace(
    tmp_path,
    monkeypatch,
):
    path = tmp_path / "state" / "trusted_keys.json"

    store = FileTrustStore(path)

    replace_calls = []

    import garlicsmtp.security.trust_store as trust_store_module

    real_replace = trust_store_module.os.replace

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
        trust_store_module.os,
        "replace",
        tracking_replace,
    )

    store.trust(
        "alice@test.onion",
        b"\x01" * 32,
    )

    assert len(replace_calls) == 1

    source, destination = replace_calls[0]

    assert destination == path
    assert source.parent == path.parent
    assert source != path


@pytest.mark.parametrize(
    "store_kind",
    ["memory", "file"],
)
@pytest.mark.parametrize(
    "invalid_key",
    [
        None,
        b"",
        b"\x01" * 31,
        b"\x01" * 33,
        123,
        "a" * 32,
        bytearray(b"\x01" * 32),
        memoryview(b"\x01" * 32),
    ],
)
def test_trust_store_invalid_key_is_never_trusted(
    tmp_path,
    store_kind,
    invalid_key,
):
    from garlicsmtp.security.trust_store import (
        MemoryTrustStore,
        FileTrustStore,
    )

    hostname = "a" * 56 + ".onion"
    known_sender = "alice@" + hostname
    unknown_sender = "bob@" + hostname

    valid_key = b"\x01" * 32

    if store_kind == "memory":
        store = MemoryTrustStore()
    else:
        store = FileTrustStore(
            tmp_path / "keys.json"
        )

    store.trust(
        known_sender,
        valid_key,
    )

    assert not store.is_trusted(
        known_sender,
        invalid_key,
    )

    assert not store.is_trusted(
        unknown_sender,
        invalid_key,
    )

    assert store.is_trusted(
        known_sender,
        valid_key,
    )

    assert not store.is_trusted(
        unknown_sender,
        valid_key,
    )


@pytest.mark.parametrize(
    "operation",
    ["mkstemp", "fsync", "replace"],
)
@pytest.mark.parametrize(
    "replace_existing",
    [False, True],
)
def test_file_trust_store_failed_save_preserves_state(
    tmp_path,
    monkeypatch,
    operation,
    replace_existing,
):
    import garlicsmtp.security.trust_store as trust_module

    path = (
        tmp_path
        / "state"
        / "trusted_keys.json"
    )

    existing_sender = "alice@" + "a" * 56 + ".onion"
    new_sender = "bob@" + "b" * 56 + ".onion"

    existing_key = b"\x01" * 32
    new_key = b"\x02" * 32

    store = trust_module.FileTrustStore(path)

    store.trust(
        existing_sender,
        existing_key,
    )

    original_data = path.read_bytes()

    target_sender = (
        existing_sender
        if replace_existing
        else new_sender
    )

    def fail_operation(*args, **kwargs):
        raise OSError("simulated storage failure")

    if operation == "mkstemp":
        monkeypatch.setattr(
            trust_module.tempfile,
            "mkstemp",
            fail_operation,
        )
    else:
        monkeypatch.setattr(
            trust_module.os,
            operation,
            fail_operation,
        )

    with pytest.raises(
        OSError,
        match="simulated storage failure",
    ):
        store.trust(
            target_sender,
            new_key,
        )

    assert path.read_bytes() == original_data

    reloaded = trust_module.FileTrustStore(path)

    assert reloaded.is_trusted(
        existing_sender,
        existing_key,
    )

    assert not reloaded.is_trusted(
        target_sender,
        new_key,
    )

    assert not list(
        path.parent.glob(
            f".{path.name}.*.tmp"
        )
    )

    assert store.is_trusted(
        existing_sender,
        existing_key,
    )

    assert not store.is_trusted(
        target_sender,
        new_key,
    )