# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from abc import ABC, abstractmethod
import base64
import json
from pathlib import Path
import os
import tempfile

class TrustStore(ABC):

    @abstractmethod
    def trust(
        self,
        sender: str,
        public_key: bytes,
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    def is_trusted(
        self,
        sender: str,
        public_key: bytes,
    ) -> bool:
        raise NotImplementedError


class MemoryTrustStore(TrustStore):

    def __init__(self):
        self._trusted: dict[str, bytes] = {}

    def trust(
        self,
        sender: str,
        public_key: bytes,
    ) -> None:
        if not isinstance(sender, str):
            raise ValueError(
                "invalid sender identity"
            )
        if (
            not isinstance(public_key, bytes)
            or len(public_key) != 32
        ):
            raise ValueError(
                "invalid signing key"
            )

        self._trusted[sender] = public_key

    def is_trusted(
        self,
        sender: str,
        public_key: bytes,
    ) -> bool:
        if not isinstance(sender, str):
            return False
        if (
            not isinstance(public_key, bytes)
            or len(public_key) != 32
        ):
            return False

        return (
            self._trusted.get(sender)
            == public_key
        )

class FileTrustStore(TrustStore):

    def __init__(
        self,
        path: Path,
    ):
        self.path = Path(path)
        self._reject_symlink()
        self._trusted = self._load()

    def trust(
        self,
        sender: str,
        public_key: bytes,
    ) -> None:
        if not isinstance(sender, str):
            raise ValueError(
                "invalid sender identity"
            )
        if (
            not isinstance(public_key, bytes)
            or len(public_key) != 32
        ):
            raise ValueError(
                "invalid signing key"
            )

        updated_trusted = self._trusted.copy()
        updated_trusted[sender] = public_key

        self._save(updated_trusted)

    def is_trusted(
        self,
        sender: str,
        public_key: bytes,
    ) -> bool:
        if not isinstance(sender, str):
            return False
        if (
            not isinstance(public_key, bytes)
            or len(public_key) != 32
        ):
            return False

        return (
            self._trusted.get(sender)
            == public_key
        )

    def _load(self) -> dict[str, bytes]:
        if not self.path.exists():
            return {}

        def reject_duplicate_identities(
            pairs: list[tuple[str, object]],
        ) -> dict:
            result = {}

            for identity, value in pairs:
                if identity in result:
                    raise ValueError(
                        "duplicate signing key identity"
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
                "invalid trust store"
            )

        trusted = {}

        for sender, encoded_key in data.items():
            if not isinstance(encoded_key, str):
                raise ValueError(
                    "invalid signing key"
                )

            public_key = base64.b64decode(
                encoded_key,
                validate=True,
            )

            if len(public_key) != 32:
                raise ValueError(
                    "invalid signing key"
                )

            trusted[sender] = public_key

        return trusted

    def _save(
        self,
        updated_trusted: dict[str, bytes],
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
            sender: base64.b64encode(
                public_key
            ).decode("ascii")
            for sender, public_key in updated_trusted.items()
        }

        serialized = json.dumps(
            data,
            sort_keys=True,
            separators=(",", ":"),
        )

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
                    serialized
                )

                handle.flush()

                os.fsync(
                    handle.fileno()
                )

            os.replace(
                temporary_path,
                self.path,
            )

            self._trusted = updated_trusted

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
                "Trust store path must not be a symlink"
            )