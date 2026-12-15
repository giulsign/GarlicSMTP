# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import pytest

from garlicsmtp.security.trust_store import (
    MemoryTrustStore,
)


def test_memory_trust_store_unknown_sender():
    store = MemoryTrustStore()

    assert (
        store.is_trusted(
            "alice@test.onion",
            b"\x01" * 32,
        )
        is False
    )


def test_memory_trust_store_trusts_exact_sender_key_pair():
    store = MemoryTrustStore()

    key = b"\x01" * 32

    store.trust(
        "alice@test.onion",
        key,
    )

    assert (
        store.is_trusted(
            "alice@test.onion",
            key,
        )
        is True
    )


def test_memory_trust_store_rejects_different_key():
    store = MemoryTrustStore()

    store.trust(
        "alice@test.onion",
        b"\x01" * 32,
    )

    assert (
        store.is_trusted(
            "alice@test.onion",
            b"\x02" * 32,
        )
        is False
    )


@pytest.mark.parametrize(
    "store_kind",
    ["memory", "file"],
)
@pytest.mark.parametrize(
    "invalid_sender",
    [
        None,
        123,
        True,
        [],
        {},
    ],
)
def test_trust_store_rejects_invalid_sender_type(
    tmp_path,
    store_kind,
    invalid_sender,
):
    from garlicsmtp.security.trust_store import (
        MemoryTrustStore,
        FileTrustStore,
    )

    path = tmp_path / "trusted_keys.json"

    if store_kind == "memory":
        store = MemoryTrustStore()
    else:
        store = FileTrustStore(path)

    public_key = b"\x01" * 32

    with pytest.raises(ValueError):
        store.trust(
            invalid_sender,
            public_key,
        )

    assert not store.is_trusted(
        invalid_sender,
        public_key,
    )

    assert not path.exists()


@pytest.mark.parametrize(
    "store_kind",
    ["memory", "file"],
)
@pytest.mark.parametrize(
    "invalid_sender",
    [
        None,
        123,
        True,
        [],
        {},
    ],
)
def test_trust_store_invalid_sender_is_never_trusted(
    tmp_path,
    store_kind,
    invalid_sender,
):
    from garlicsmtp.security.trust_store import (
        MemoryTrustStore,
        FileTrustStore,
    )

    path = tmp_path / "trusted_keys.json"

    if store_kind == "memory":
        store = MemoryTrustStore()
    else:
        store = FileTrustStore(path)

    sender = "alice@" + "a" * 56 + ".onion"
    public_key = b"\x01" * 32

    store.trust(
        sender,
        public_key,
    )

    assert not store.is_trusted(
        invalid_sender,
        public_key,
    )

    assert store.is_trusted(
        sender,
        public_key,
    )


@pytest.mark.parametrize(
    "store_kind",
    ["memory", "file"],
)
def test_trust_store_explicit_key_replacement(
    tmp_path,
    store_kind,
):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PrivateKey,
    )
    from garlicsmtp.security.trust_store import (
        MemoryTrustStore,
        FileTrustStore,
    )

    path = tmp_path / "trusted_keys.json"

    if store_kind == "memory":
        store = MemoryTrustStore()
    else:
        store = FileTrustStore(path)

    alice = "alice@" + "a" * 56 + ".onion"
    bob = "bob@" + "b" * 56 + ".onion"

    old_key = (
        Ed25519PrivateKey.generate()
        .public_key()
        .public_bytes_raw()
    )

    new_key = (
        Ed25519PrivateKey.generate()
        .public_key()
        .public_bytes_raw()
    )

    bob_key = (
        Ed25519PrivateKey.generate()
        .public_key()
        .public_bytes_raw()
    )

    store.trust(alice, old_key)
    store.trust(bob, bob_key)

    assert store.is_trusted(alice, old_key)
    assert not store.is_trusted(alice, new_key)
    assert store.is_trusted(bob, bob_key)

    store.trust(alice, new_key)

    assert not store.is_trusted(alice, old_key)
    assert store.is_trusted(alice, new_key)
    assert store.is_trusted(bob, bob_key)

    assert not store.is_trusted(alice, bob_key)
    assert not store.is_trusted(bob, new_key)
    assert not store.is_trusted(bob, old_key)

    if store_kind == "file":
        reloaded = FileTrustStore(path)

        assert not reloaded.is_trusted(
            alice, old_key
        )
        assert reloaded.is_trusted(
            alice, new_key
        )
        assert reloaded.is_trusted(
            bob, bob_key
        )
        assert not reloaded.is_trusted(
            alice, bob_key
        )
        assert not reloaded.is_trusted(
            bob, new_key
        )
        assert not reloaded.is_trusted(
            bob, old_key
        )