# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.


import base64
import os
import hmac

from cryptography.hazmat.primitives.kdf.scrypt import (
    Scrypt,
)


class PasswordHasher:

    _N = 2**15
    _R = 8
    _P = 3
    _LENGTH = 32

    def hash_password(
        self,
        password: str,
    ) -> str:
        salt = os.urandom(16)

        derived = self._derive(
            password,
            salt,
            n=self._N,
            r=self._R,
            p=self._P,
            length=self._LENGTH,
        )

        return "$".join(
            (
                "scrypt",
                str(self._N),
                str(self._R),
                str(self._P),
                str(self._LENGTH),
                base64.b64encode(salt).decode("ascii"),
                base64.b64encode(derived).decode("ascii"),
            )
        )

    def _parse_hash(
        self,
        encoded: str,
    ) -> tuple[bytes, bytes]:
        if not isinstance(encoded, str):
            raise ValueError("Invalid password hash")

        (
            algorithm,
            n,
            r,
            p,
            length,
            salt,
            expected,
        ) = encoded.split("$")

        if algorithm != "scrypt":
            raise ValueError("Invalid password hash")

        if (
            n != str(self._N)
            or r != str(self._R)
            or p != str(self._P)
            or length != str(self._LENGTH)
        ):
            raise ValueError("Invalid password hash")

        if len(salt) != 24 or len(expected) != 44:
            raise ValueError("Invalid password hash")

        salt_bytes = base64.b64decode(
            salt,
            validate=True,
        )

        expected_bytes = base64.b64decode(
            expected,
            validate=True,
        )

        if (
            len(salt_bytes) != 16
            or len(expected_bytes) != self._LENGTH
        ):
            raise ValueError("Invalid password hash")

        return salt_bytes, expected_bytes

    def validate_hash(
        self,
        encoded: str,
    ) -> bool:
        try:
            self._parse_hash(encoded)
            return True

        except (ValueError, TypeError):
            return False

    def verify_password(
        self,
        password: str,
        encoded: str,
    ) -> bool:
        if not isinstance(password, str):
            return False
        try:
            salt_bytes, expected_bytes = (
                self._parse_hash(encoded)
            )

            derived = self._derive(
                password,
                salt_bytes,
                n=self._N,
                r=self._R,
                p=self._P,
                length=self._LENGTH,
            )

            return hmac.compare_digest(
                derived,
                expected_bytes,
            )

        except (ValueError, TypeError):
            return False

    @staticmethod
    def _derive(
        password: str,
        salt: bytes,
        *,
        n: int,
        r: int,
        p: int,
        length: int,
    ) -> bytes:
        return Scrypt(
            salt=salt,
            length=length,
            n=n,
            r=r,
            p=p,
        ).derive(
            password.encode("utf-8")
        )
