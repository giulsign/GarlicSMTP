# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from pathlib import Path

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from garlicsmtp.security.at_rest_cipher import (
    AtRestCipher,
)
from cryptography.hazmat.primitives import (
    serialization,
)
from cryptography.hazmat.primitives.asymmetric.x25519 import (
    X25519PrivateKey,
)
import os
import tempfile


class EncryptionIdentity:

    def __init__(
        self,
        path: Path, 
        *,
        dek: bytes,
    ):
        if not isinstance(dek, bytes) or len(dek) != 32:
            raise ValueError("invalid DEK")

        storage_key = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=None,
            info=b"GarlicSMTP encryption identity v1",
        ).derive(dek)

        self._cipher = AtRestCipher(storage_key)
        self.path = Path(path)
        self._reject_symlink()
        self.private_key = self._load_or_create()

    def _load_or_create(
        self,
    ) -> X25519PrivateKey:
        if self.path.exists():
            with self.path.open("rb") as handle:
                encrypted = handle.read(62)

            if len(encrypted) != 61:
                raise ValueError("invalid encrypted private key length")

            raw = self._cipher.decrypt(encrypted)

            if len(raw) != 32:
                raise ValueError("invalid private key length")

            private_key = X25519PrivateKey.from_private_bytes(
                raw
            )

            self.path.parent.chmod(
                0o700
            )

            self.path.chmod(
                0o600
            )

            return private_key

        private_key = X25519PrivateKey.generate()

        self._save(
            private_key
        )

        return private_key

    def _save(
        self,
        private_key: X25519PrivateKey,
    ) -> None:
        self._reject_symlink()

        self.path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.path.parent.chmod(
            0o700
        )

        raw = private_key.private_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PrivateFormat.Raw,
            encryption_algorithm=serialization.NoEncryption(),
        )
        encrypted = self._cipher.encrypt(raw)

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
                "wb",
            ) as handle:
                os.chmod(
                    temporary_path,
                    0o600,
                )

                handle.write(encrypted)

                handle.flush()

                os.fsync(
                    handle.fileno()
                )

            os.replace(
                temporary_path,
                self.path,
            )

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

    def _reject_symlink(self) -> None:
        if self.path.is_symlink():
            raise ValueError(
                "Encryption identity path must not be a symlink"
            )
