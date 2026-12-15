# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from dataclasses import dataclass
import base64
import binascii

from cryptography.hazmat.primitives.asymmetric.x25519 import (
    X25519PrivateKey,
    X25519PublicKey,
)


@dataclass(frozen=True)
class EncryptionCapability:

    public_key: X25519PublicKey

    def serialize(
        self,
    ) -> str:
        encoded_key = base64.b64encode(
            self.public_key.public_bytes_raw()
        ).decode("ascii")

        return (
            "v=1; "
            "alg=x25519; "
            f"key={encoded_key}"
        )

    @classmethod
    def parse(
        cls,
        value: str,
    ) -> "EncryptionCapability":
        fields = {}

        for part in value.split(";"):
            stripped = part.strip()

            if "=" not in stripped:
                raise ValueError(
                    "malformed encryption field"
                )

            name, field_value = stripped.split(
                "=",
                1,
            )

            if name not in {
                "v",
                "alg",
                "key",
            }:
                raise ValueError(
                    "unknown encryption field"
                )

            if name in fields:
                raise ValueError(
                    "duplicate encryption field"
                )

            fields[name] = field_value

        required_fields = {
            "v",
            "alg",
            "key",
        }

        if set(fields) != required_fields:
            raise ValueError(
                "missing encryption field"
            )

        if fields.get("v") != "1":
            raise ValueError(
                "unsupported encryption version"
            )

        if fields.get("alg") != "x25519":
            raise ValueError(
                "unsupported encryption algorithm"
            )

        try:
            public_key_bytes = base64.b64decode(
                fields["key"],
                validate=True,
            )
        except binascii.Error as exc:
            raise ValueError(
                "invalid encryption key"
            ) from exc

        if len(public_key_bytes) != 32:
            raise ValueError(
                "invalid encryption key length"
            )

        public_key = X25519PublicKey.from_public_bytes(
            public_key_bytes
        )

        try:
            X25519PrivateKey.generate().exchange(
                public_key
            )
        except ValueError as exc:
            raise ValueError(
                "invalid encryption key"
            ) from exc

        return cls(
            public_key=public_key
        )
