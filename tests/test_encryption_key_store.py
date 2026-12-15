# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import pytest
import stat
import os

from garlicsmtp.security.encryption_key_store import (
    MemoryEncryptionKeyStore,
)
from garlicsmtp.security.encryption_key_store import (
    FileEncryptionKeyStore,
)


def test_encryption_key_store_rejects_changed_key():
    store = MemoryEncryptionKeyStore()

    host = "a" * 56 + ".onion"

    first_key = b"\x01" * 32
    changed_key = b"\x02" * 32

    store.remember(
        host,
        first_key,
    )

    with pytest.raises(
        ValueError,
        match="encryption key changed",
    ):
        store.remember(
            host,
            changed_key,
        )

    assert store.get(host) == first_key


def test_encryption_key_store_accepts_same_key_again():
    store = MemoryEncryptionKeyStore()

    host = "a" * 56 + ".onion"
    key = b"\x01" * 32

    store.remember(
        host,
        key,
    )

    store.remember(
        host,
        key,
    )

    assert store.get(host) == key


def test_encryption_key_store_returns_none_for_unknown_host():
    store = MemoryEncryptionKeyStore()

    host = "a" * 56 + ".onion"

    assert store.get(host) is None



def test_file_encryption_key_store_persists_host_key(
    tmp_path,
):
    path = (
        tmp_path
        / "encryption_keys.json"
    )

    host = "a" * 56 + ".onion"
    key = b"\x01" * 32

    store = FileEncryptionKeyStore(
        path
    )

    store.remember(
        host,
        key,
    )

    reloaded = FileEncryptionKeyStore(
        path
    )

    assert (
        reloaded.get(host)
        == key
    )


def test_file_encryption_key_store_uses_private_permissions(
    tmp_path,
):
    path = (
        tmp_path
        / "state"
        / "encryption_keys.json"
    )

    store = FileEncryptionKeyStore(
        path
    )

    store.remember(
        "a" * 56 + ".onion",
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


def test_file_encryption_key_store_rejects_symlink(
    tmp_path,
):
    target = tmp_path / "target.json"

    target.write_text(
        "{}",
        encoding="utf-8",
    )

    path = (
        tmp_path
        / "encryption_keys.json"
    )

    path.symlink_to(target)

    with pytest.raises(ValueError):
        FileEncryptionKeyStore(path)


def test_file_encryption_key_store_rejects_symlink_created_after_init(
    tmp_path,
):
    path = (
        tmp_path
        / "encryption_keys.json"
    )

    store = FileEncryptionKeyStore(
        path
    )

    target = tmp_path / "target.json"

    target.write_text(
        "{}",
        encoding="utf-8",
    )

    path.symlink_to(target)

    with pytest.raises(ValueError):
        store.remember(
            "a" * 56 + ".onion",
            b"\x01" * 32,
        )


def test_file_encryption_key_store_uses_atomic_replace(
    tmp_path,
    monkeypatch,
):
    path = (
        tmp_path
        / "state"
        / "encryption_keys.json"
    )

    store = FileEncryptionKeyStore(
        path
    )

    replace_calls = []

    import garlicsmtp.security.encryption_key_store as key_store_module

    real_replace = key_store_module.os.replace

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
        key_store_module.os,
        "replace",
        tracking_replace,
    )

    store.remember(
        "a" * 56 + ".onion",
        b"\x01" * 32,
    )

    assert len(replace_calls) == 1

    source, destination = replace_calls[0]

    assert destination == path
    assert source.parent == path.parent
    assert source != path


def test_file_encryption_key_store_rejects_changed_key_after_reload(
    tmp_path,
):
    path = (
        tmp_path
        / "encryption_keys.json"
    )

    host = "a" * 56 + ".onion"

    first_key = b"\x01" * 32
    changed_key = b"\x02" * 32

    store = FileEncryptionKeyStore(
        path
    )

    store.remember(
        host,
        first_key,
    )

    reloaded = FileEncryptionKeyStore(
        path
    )

    with pytest.raises(
        ValueError,
        match="encryption key changed",
    ):
        reloaded.remember(
            host,
            changed_key,
        )

    assert (
        reloaded.get(host)
        == first_key
    )


@pytest.mark.parametrize(
    "operation",
    ["mkstemp", "fsync", "replace"],
)
def test_file_encryption_key_store_failed_save_preserves_state(
    tmp_path,
    monkeypatch,
    operation,
):
    import garlicsmtp.security.encryption_key_store as key_store_module

    path = (
        tmp_path
        / "state"
        / "encryption_keys.json"
    )

    existing_host = "a" * 56 + ".onion"
    new_host = "b" * 56 + ".onion"

    existing_key = b"\x01" * 32
    new_key = b"\x02" * 32

    store = FileEncryptionKeyStore(path)

    store.remember(
        existing_host,
        existing_key,
    )

    original_data = path.read_bytes()

    def fail_operation(*args, **kwargs):
        raise OSError("simulated storage failure")

    if operation == "mkstemp":
        monkeypatch.setattr(
            key_store_module.tempfile,
            "mkstemp",
            fail_operation,
        )
    else:
        monkeypatch.setattr(
            key_store_module.os,
            operation,
            fail_operation,
        )

    with pytest.raises(
        OSError,
        match="simulated storage failure",
    ):
        store.remember(
            new_host,
            new_key,
        )

    assert path.read_bytes() == original_data

    reloaded = FileEncryptionKeyStore(path)

    assert reloaded.get(existing_host) == existing_key
    assert reloaded.get(new_host) is None

    assert not list(
        path.parent.glob(
            f".{path.name}.*.tmp"
        )
    )

    assert store.get(existing_host) == existing_key
    assert store.get(new_host) is None


@pytest.mark.parametrize(
    "store_kind",
    ["encryption", "trust"],
)
@pytest.mark.parametrize(
    "key_size",
    [0, 1, 31, 33, 64],
)
def test_persistent_key_store_rejects_invalid_key_size(
    tmp_path,
    store_kind,
    key_size,
):
    from garlicsmtp.security.trust_store import (
        FileTrustStore,
    )

    path = (
        tmp_path
        / "state"
        / "keys.json"
    )

    hostname = "a" * 56 + ".onion"
    sender = "alice@" + hostname

    invalid_key = b"\x01" * key_size

    if store_kind == "encryption":
        store = FileEncryptionKeyStore(path)

        with pytest.raises(ValueError):
            store.remember(
                hostname,
                invalid_key,
            )

        assert store.get(hostname) is None

    else:
        store = FileTrustStore(path)

        with pytest.raises(ValueError):
            store.trust(
                sender,
                invalid_key,
            )

        assert not store.is_trusted(
            sender,
            invalid_key,
        )

    assert not path.exists()


@pytest.mark.parametrize(
    "store_kind",
    ["encryption", "trust"],
)
@pytest.mark.parametrize(
    "key_size",
    [0, 1, 31, 33, 64],
)
def test_persistent_key_store_rejects_invalid_key_size_on_load(
    tmp_path,
    store_kind,
    key_size,
):
    import base64
    import json

    from garlicsmtp.security.trust_store import (
        FileTrustStore,
    )

    path = tmp_path / "keys.json"

    hostname = "a" * 56 + ".onion"
    sender = "alice@" + hostname

    invalid_key = b"\x01" * key_size

    encoded_key = base64.b64encode(
        invalid_key
    ).decode("ascii")

    if store_kind == "encryption":
        identity = hostname
        store_class = FileEncryptionKeyStore
    else:
        identity = sender
        store_class = FileTrustStore

    path.write_text(
        json.dumps(
            {identity: encoded_key}
        ),
        encoding="utf-8",
    )

    path.chmod(0o600)

    original_data = path.read_bytes()

    with pytest.raises(ValueError):
        store_class(path)

    assert path.read_bytes() == original_data


@pytest.mark.parametrize(
    "store_kind",
    ["encryption", "trust"],
)
@pytest.mark.parametrize(
    "invalid_structure",
    [
        "array",
        "null",
        "number",
        "string",
        "null_key",
        "numeric_key",
        "array_key",
        "object_key",
        "duplicate_identity",
    ],
)
def test_persistent_key_store_rejects_invalid_structure(
    tmp_path,
    store_kind,
    invalid_structure,
):
    import base64
    import json

    from garlicsmtp.security.trust_store import (
        FileTrustStore,
    )

    path = tmp_path / "keys.json"

    hostname = "a" * 56 + ".onion"

    if store_kind == "encryption":
        identity = hostname
        store_class = FileEncryptionKeyStore
    else:
        identity = "alice@" + hostname
        store_class = FileTrustStore

    first_key = base64.b64encode(
        b"\x01" * 32
    ).decode("ascii")

    second_key = base64.b64encode(
        b"\x02" * 32
    ).decode("ascii")

    invalid_documents = {
        "array": "[]",
        "null": "null",
        "number": "123",
        "string": json.dumps("invalid"),
        "null_key": json.dumps(
            {identity: None}
        ),
        "numeric_key": json.dumps(
            {identity: 123}
        ),
        "array_key": json.dumps(
            {identity: []}
        ),
        "object_key": json.dumps(
            {identity: {}}
        ),
        "duplicate_identity": (
            "{"
            + json.dumps(identity)
            + ":"
            + json.dumps(first_key)
            + ","
            + json.dumps(identity)
            + ":"
            + json.dumps(second_key)
            + "}"
        ),
    }

    path.write_text(
        invalid_documents[invalid_structure],
        encoding="utf-8",
    )

    path.chmod(0o600)

    original_data = path.read_bytes()

    with pytest.raises(ValueError):
        store_class(path)

    assert path.read_bytes() == original_data


@pytest.mark.parametrize(
    "store_kind",
    ["encryption", "trust"],
)
@pytest.mark.parametrize(
    "invalid_key",
    [
        None,
        123,
        "a" * 32,
        bytearray(b"\x01" * 32),
        memoryview(b"\x01" * 32),
        [1] * 32,
    ],
)
def test_persistent_key_store_rejects_invalid_key_type(
    tmp_path,
    store_kind,
    invalid_key,
):
    from garlicsmtp.security.trust_store import (
        FileTrustStore,
    )

    path = tmp_path / "keys.json"
    hostname = "a" * 56 + ".onion"
    sender = "alice@" + hostname

    if store_kind == "encryption":
        store = FileEncryptionKeyStore(path)

        with pytest.raises(ValueError):
            store.remember(
                hostname,
                invalid_key,
            )

        assert store.get(hostname) is None

    else:
        store = FileTrustStore(path)

        with pytest.raises(ValueError):
            store.trust(
                sender,
                invalid_key,
            )

        assert not store.is_trusted(
            sender,
            invalid_key,
        )

    assert not path.exists()


@pytest.mark.parametrize(
    "store_kind",
    ["encryption", "trust"],
)
@pytest.mark.parametrize(
    "invalid_key",
    [
        b"",
        b"\x01",
        b"\x01" * 31,
        b"\x01" * 33,
        b"\x01" * 64,
        None,
        123,
        "a" * 32,
        bytearray(b"\x01" * 32),
        memoryview(b"\x01" * 32),
        [1] * 32,
    ],
)
def test_memory_key_store_rejects_invalid_key(
    store_kind,
    invalid_key,
):
    from garlicsmtp.security.trust_store import (
        MemoryTrustStore,
    )

    hostname = "a" * 56 + ".onion"
    sender = "alice@" + hostname

    if store_kind == "encryption":
        store = MemoryEncryptionKeyStore()

        with pytest.raises(ValueError):
            store.remember(
                hostname,
                invalid_key,
            )

        assert store.get(hostname) is None

    else:
        store = MemoryTrustStore()

        with pytest.raises(ValueError):
            store.trust(
                sender,
                invalid_key,
            )

        assert not store.is_trusted(
            sender,
            invalid_key,
        )


@pytest.mark.parametrize(
    "store_kind",
    ["encryption", "trust"],
)
def test_persistent_key_store_post_replace_failure(
    tmp_path,
    monkeypatch,
    store_kind,
):
    from pathlib import Path

    from garlicsmtp.security.trust_store import (
        FileTrustStore,
    )

    path = (
        tmp_path
        / "state"
        / "keys.json"
    )

    existing_host = "a" * 56 + ".onion"
    new_host = "b" * 56 + ".onion"

    existing_key = b"\x01" * 32
    new_key = b"\x02" * 32

    if store_kind == "encryption":
        store_class = FileEncryptionKeyStore
        existing_identity = existing_host
        new_identity = new_host
    else:
        store_class = FileTrustStore
        existing_identity = "alice@" + existing_host
        new_identity = "bob@" + new_host

    store = store_class(path)

    if store_kind == "encryption":
        store.remember(
            existing_identity,
            existing_key,
        )
    else:
        store.trust(
            existing_identity,
            existing_key,
        )

    original_data = path.read_bytes()
    original_chmod = Path.chmod

    def fail_final_chmod(
        target,
        *args,
        **kwargs,
    ):
        if target == path:
            raise OSError(
                "simulated post-replace failure"
            )

        return original_chmod(
            target,
            *args,
            **kwargs,
        )

    monkeypatch.setattr(
        Path,
        "chmod",
        fail_final_chmod,
    )

    with pytest.raises(
        OSError,
        match="simulated post-replace failure",
    ):
        if store_kind == "encryption":
            store.remember(
                new_identity,
                new_key,
            )
        else:
            store.trust(
                new_identity,
                new_key,
            )

    assert path.read_bytes() != original_data

    reloaded = store_class(path)

    for current_store in (store, reloaded):
        if store_kind == "encryption":
            assert (
                current_store.get(existing_identity)
                == existing_key
            )

            assert (
                current_store.get(new_identity)
                == new_key
            )

        else:
            assert current_store.is_trusted(
                existing_identity,
                existing_key,
            )

            assert current_store.is_trusted(
                new_identity,
                new_key,
            )

    assert not list(
        path.parent.glob(
            f".{path.name}.*.tmp"
        )
    )


@pytest.mark.parametrize(
    "store_kind",
    ["memory", "file"],
)
def test_encryption_key_store_hostname_case_insensitive_lookup(
    tmp_path,
    store_kind,
):
    hostname = "a" * 56 + ".onion"
    public_key = b"\x01" * 32

    if store_kind == "memory":
        store = MemoryEncryptionKeyStore()
    else:
        store = FileEncryptionKeyStore(
            tmp_path / "keys.json"
        )

    store.remember(
        hostname,
        public_key,
    )

    assert (
        store.get(hostname.upper())
        == public_key
    )


@pytest.mark.parametrize(
    "store_kind",
    ["memory", "file"],
)
def test_encryption_key_store_rejects_case_variant_key_change(
    tmp_path,
    store_kind,
):
    hostname = "a" * 56 + ".onion"

    original_key = b"\x01" * 32
    replacement_key = b"\x02" * 32

    path = tmp_path / "keys.json"

    if store_kind == "memory":
        store = MemoryEncryptionKeyStore()
    else:
        store = FileEncryptionKeyStore(path)

    store.remember(
        hostname,
        original_key,
    )

    with pytest.raises(
        ValueError,
        match="encryption key changed",
    ):
        store.remember(
            hostname.upper(),
            replacement_key,
        )

    assert store.get(hostname) == original_key

    assert (
        store.get(hostname.upper())
        == original_key
    )

    if store_kind == "file":
        reloaded = FileEncryptionKeyStore(path)

        assert (
            reloaded.get(hostname)
            == original_key
        )

        assert (
            reloaded.get(hostname.upper())
            == original_key
        )


def test_file_encryption_key_store_loads_uppercase_hostname(
    tmp_path,
):
    import base64
    import json

    hostname = "a" * 56 + ".onion"
    public_key = b"\x01" * 32

    path = tmp_path / "keys.json"

    path.write_text(
        json.dumps(
            {
                hostname.upper(): (
                    base64.b64encode(
                        public_key
                    ).decode("ascii")
                ),
            }
        ),
        encoding="utf-8",
    )

    path.chmod(0o600)

    original_data = path.read_bytes()

    store = FileEncryptionKeyStore(path)

    assert store.get(hostname) == public_key

    assert (
        store.get(hostname.upper())
        == public_key
    )

    assert path.read_bytes() == original_data


@pytest.mark.parametrize(
    "conflicting_keys",
    [False, True],
)
def test_file_encryption_key_store_case_variant_archive(
    tmp_path,
    conflicting_keys,
):
    import base64
    import json

    hostname = "a" * 56 + ".onion"

    first_key = b"\x01" * 32

    second_key = (
        b"\x02" * 32
        if conflicting_keys
        else first_key
    )

    path = tmp_path / "keys.json"

    path.write_text(
        json.dumps(
            {
                hostname: base64.b64encode(
                    first_key
                ).decode("ascii"),
                hostname.upper(): base64.b64encode(
                    second_key
                ).decode("ascii"),
            }
        ),
        encoding="utf-8",
    )

    path.chmod(0o600)

    original_data = path.read_bytes()

    if conflicting_keys:
        with pytest.raises(
            ValueError,
            match="conflicting encryption keys",
        ):
            FileEncryptionKeyStore(path)

    else:
        store = FileEncryptionKeyStore(path)

        assert store.get(hostname) == first_key

        assert (
            store.get(hostname.upper())
            == first_key
        )

    assert path.read_bytes() == original_data


def test_file_encryption_key_store_persists_canonical_hostname(
    tmp_path,
):
    import json

    hostname = "a" * 56 + ".onion"
    public_key = b"\x01" * 32

    path = tmp_path / "keys.json"

    store = FileEncryptionKeyStore(path)

    store.remember(
        hostname.upper(),
        public_key,
    )

    store.remember(
        hostname,
        public_key,
    )

    data = json.loads(
        path.read_text(
            encoding="utf-8",
        )
    )

    assert set(data) == {hostname}

    reloaded = FileEncryptionKeyStore(path)

    assert reloaded.get(hostname) == public_key

    assert (
        reloaded.get(hostname.upper())
        == public_key
    )


@pytest.mark.parametrize(
    "scenario",
    [
        "conflicting_keys",
        "identical_keys",
        "different_hosts",
    ],
)
def test_file_encryption_key_store_concurrent_remember(
    tmp_path,
    monkeypatch,
    scenario,
):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event

    path = tmp_path / "keys.json"

    store = FileEncryptionKeyStore(path)

    first_hostname = "a" * 56 + ".onion"
    first_key = b"\x01" * 32

    second_hostname = (
        "b" * 56 + ".onion"
        if scenario == "different_hosts"
        else first_hostname
    )

    second_key = (
        first_key
        if scenario == "identical_keys"
        else b"\x02" * 32
    )

    first_save_entered = Event()
    release_first_save = Event()
    second_started = Event()
    second_save_entered = Event()

    original_save = store._save

    def controlled_save(updated_keys):
        if (
            updated_keys.get(first_hostname)
            == first_key
            and not first_save_entered.is_set()
        ):
            first_save_entered.set()

            if not release_first_save.wait(10):
                raise AssertionError(
                    "First save was not released"
                )
        else:
            second_save_entered.set()

        return original_save(updated_keys)

    monkeypatch.setattr(
        store,
        "_save",
        controlled_save,
    )

    def remember_second():
        second_started.set()

        store.remember(
            second_hostname,
            second_key,
        )

    with ThreadPoolExecutor(
        max_workers=2
    ) as executor:

        first = executor.submit(
            store.remember,
            first_hostname,
            first_key,
        )

        try:
            assert first_save_entered.wait(5)

            second = executor.submit(
                remember_second
            )

            assert second_started.wait(5)

            second_save_entered.wait(1)

        finally:
            release_first_save.set()

        first.result(timeout=10)

        if scenario == "conflicting_keys":
            with pytest.raises(
                ValueError,
                match="encryption key changed",
            ):
                second.result(timeout=10)

        else:
            second.result(timeout=10)

    expected_keys = {
        first_hostname: first_key,
    }

    if scenario == "different_hosts":
        expected_keys[second_hostname] = (
            second_key
        )

    reloaded = FileEncryptionKeyStore(path)

    for hostname, public_key in expected_keys.items():
        assert store.get(hostname) == public_key

        assert (
            reloaded.get(hostname)
            == public_key
        )


@pytest.mark.parametrize(
    "store_kind",
    ["encryption", "trust"],
)
def test_key_store_closes_descriptor_on_temp_permission_failure(
    tmp_path,
    monkeypatch,
    store_kind,
):
    import errno
    import os
    import tempfile

    from pathlib import Path
    from garlicsmtp.security.encryption_key_store import (
        FileEncryptionKeyStore,
    )
    from garlicsmtp.security.trust_store import (
        FileTrustStore,
    )

    directory = tmp_path / "state"
    path = directory / "keys.json"

    hostname = "a" * 56 + ".onion"
    sender = "alice@" + hostname
    public_key = b"\x01" * 32

    if store_kind == "encryption":
        store = FileEncryptionKeyStore(path)
    else:
        store = FileTrustStore(path)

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
                if store_kind == "encryption":
                    store.remember(
                        hostname,
                        public_key,
                    )
                else:
                    store.trust(
                        sender,
                        public_key,
                    )

        assert len(descriptors) == 1

        assert not path.exists()

        assert list(directory.iterdir()) == []

        if store_kind == "encryption":
            assert store.get(hostname) is None
        else:
            assert not store.is_trusted(
                sender,
                public_key,
            )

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
    "store_kind",
    ["memory", "file"],
)
@pytest.mark.parametrize(
    "public_key",
    [
        bytes(32),
        b"\x01" + bytes(31),
    ],
    ids=["zero", "low-order-one"],
)
def test_encryption_key_store_rejects_unusable_public_key(
    tmp_path,
    store_kind,
    public_key,
):
    hostname = "a" * 56 + ".onion"
    path = tmp_path / "keys.json"

    if store_kind == "memory":
        store = MemoryEncryptionKeyStore()
    else:
        store = FileEncryptionKeyStore(path)

    with pytest.raises(
        ValueError,
        match="invalid encryption key",
    ):
        store.remember(
            hostname,
            public_key,
        )

    assert store.get(hostname) is None
    assert not path.exists()


@pytest.mark.parametrize(
    "public_key",
    [
        bytes(32),
        b"\x01" + bytes(31),
    ],
    ids=["zero", "low-order-one"],
)
def test_file_encryption_key_store_rejects_unusable_pinned_key(
    tmp_path,
    public_key,
):
    import base64
    import json

    hostname = "a" * 56 + ".onion"
    path = tmp_path / "keys.json"

    path.write_text(
        json.dumps(
            {
                hostname: base64.b64encode(
                    public_key
                ).decode("ascii"),
            }
        ),
        encoding="utf-8",
    )

    path.chmod(0o600)
    original_data = path.read_bytes()

    store = FileEncryptionKeyStore(path)

    with pytest.raises(
        ValueError,
        match="invalid encryption key",
    ):
        store.get(hostname)

    assert path.read_bytes() == original_data


def test_file_encryption_key_store_preserves_unusable_pin(
    tmp_path,
):
    import base64
    import json

    from cryptography.hazmat.primitives.asymmetric.x25519 import (
        X25519PrivateKey,
    )

    invalid_host = "a" * 56 + ".onion"
    valid_host = "b" * 56 + ".onion"
    unknown_host = "c" * 56 + ".onion"

    invalid_key = bytes(32)

    valid_key = (
        X25519PrivateKey.generate()
        .public_key()
        .public_bytes_raw()
    )

    path = tmp_path / "keys.json"

    path.write_text(
        json.dumps(
            {
                invalid_host: base64.b64encode(
                    invalid_key
                ).decode("ascii"),
                valid_host: base64.b64encode(
                    valid_key
                ).decode("ascii"),
            }
        ),
        encoding="utf-8",
    )

    path.chmod(0o600)
    original_data = path.read_bytes()

    store = FileEncryptionKeyStore(path)

    with pytest.raises(
        ValueError,
        match="invalid encryption key",
    ):
        store.get(invalid_host)

    assert store.get(valid_host) == valid_key
    assert store.get(unknown_host) is None

    with pytest.raises(
        ValueError,
        match="encryption key changed",
    ):
        store.remember(
            invalid_host,
            valid_key,
        )

    assert path.read_bytes() == original_data

    reloaded = FileEncryptionKeyStore(path)

    with pytest.raises(
        ValueError,
        match="invalid encryption key",
    ):
        reloaded.get(invalid_host)

    assert reloaded.get(valid_host) == valid_key
    assert reloaded.get(unknown_host) is None
    assert path.read_bytes() == original_data
