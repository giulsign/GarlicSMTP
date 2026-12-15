# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import base64
import json
from pathlib import Path
import os
import tempfile
from threading import Lock

from cryptography.hazmat.primitives.asymmetric.x25519 import (
    X25519PrivateKey,
    X25519PublicKey,
)


def _validate_encryption_key(
    public_key: bytes,
) -> None:
    if (
        not isinstance(public_key, bytes)
        or len(public_key) != 32
    ):
        raise ValueError(
            "invalid encryption key"
        )

    try:
        key = X25519PublicKey.from_public_bytes(
            public_key
        )

        X25519PrivateKey.generate().exchange(key)

    except ValueError as exc:
        raise ValueError(
            "invalid encryption key"
        ) from exc


class MemoryEncryptionKeyStore:

    def __init__(self):
        self._keys: dict[str, bytes] = {}

    def remember(
        self,
        hostname: str,
        public_key: bytes,
    ) -> None:
        _validate_encryption_key(public_key)
        hostname = hostname.lower()

        existing = self._keys.get(
            hostname
        )

        if (
            existing is not None
            and existing != public_key
        ):
            raise ValueError(
                "encryption key changed"
            )

        self._keys[hostname] = public_key

    def get(
        self,
        hostname: str,
    ) -> bytes | None:
        return self._keys.get(
            hostname.lower()
        )

class FileEncryptionKeyStore:

    def __init__(
        self,
        path: Path,
    ):  
        self.path = Path(path)
        self._lock = Lock()
        self._reject_symlink()
        self._keys = self._load()
        self._reject_symlink()

    def remember(
        self,
        hostname: str,
        public_key: bytes,
    ) -> None:
        _validate_encryption_key(public_key)

        hostname = hostname.lower()

        with self._lock:
            existing = self._keys.get(
                hostname
            )

            if (
                existing is not None
                and existing != public_key
            ):
                raise ValueError(
                    "encryption key changed"
                )

            updated_keys = self._keys.copy()
            updated_keys[hostname] = public_key

            self._save(updated_keys)

    def get(
        self,
        hostname: str,
    ) -> bytes | None:
        with self._lock:
            public_key = self._keys.get(
                hostname.lower()
            )

            if public_key is not None:
                _validate_encryption_key(public_key)

            return public_key

    def _load(
        self,
    ) -> dict[str, bytes]:
        if not self.path.exists():
            return {}

        def reject_duplicate_identities(
            pairs: list[tuple[str, object]],
        ) -> dict:
            result = {}

            for identity, value in pairs:
                if identity in result:
                    raise ValueError(
                        "duplicate encryption key identity"
                    )

                result[identity] = value

            return result

        data = json.loads(
            self.path.read_text(
                encoding="utf-8",
            ),
            object_pairs_hook=reject_duplicate_identities,
        )

        if not isinstance(data, dict):
            raise ValueError(
                "invalid encryption key store"
            )

        keys = {}

        for hostname, encoded_key in data.items():
            if not isinstance(encoded_key, str):
                raise ValueError(
                    "invalid encryption key"
                )

            public_key = base64.b64decode(
                encoded_key,
                validate=True,
            )

            if len(public_key) != 32:
                raise ValueError(
                    "invalid encryption key"
                )

            hostname = hostname.lower()

            existing = keys.get(hostname)

            if (
                existing is not None
                and existing != public_key
            ):
                raise ValueError(
                    "conflicting encryption keys"
                )

            keys[hostname] = public_key

        return keys

    def _save(
        self,
        updated_keys: dict[str, bytes],
    ) -> None:

        self._reject_symlink()

        self.path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.path.parent.chmod(
            0o700
        )

        data = {
            hostname: base64.b64encode(
                public_key
            ).decode("ascii")
            for hostname, public_key
            in updated_keys.items()
        }

        fd, temporary_name = tempfile.mkstemp(
            dir=self.path.parent,
            prefix=f".{self.path.name}.",
            suffix=".tmp",
        )

        temporary_path = Path(
            temporary_name
        )

        try:
            with os.fdopen(
                fd,
                "w",
                encoding="utf-8",
            ) as handle:
                os.chmod(
                    temporary_path,
                    0o600,
                )
                handle.write(
                    json.dumps(
                        data,
                        sort_keys=True,
                        separators=(",", ":"),
                    )
                )

                handle.flush()

                os.fsync(
                    handle.fileno()
                )

            os.replace(
                temporary_path,
                self.path,
            )

            self._keys = updated_keys

            self.path.chmod(
                0o600
            )

        except Exception:
            try:
                temporary_path.unlink(
                    missing_ok=True
                )
            finally:
                raise

    def _reject_symlink(
        self,
    ) -> None:
        if self.path.is_symlink():
            raise ValueError(
                "Encryption key store path "
                "must not be a symlink"
            )