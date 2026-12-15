# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import os
import json
from pathlib import Path
import stat
import tempfile

from garlicsmtp.security.auth.password_hasher import (
    PasswordHasher,
)


class ImapCredentialStore:

    def __init__(
        self,
        path: Path,
    ):
        self.path = path

    def create(
        self,
        *,
        username: str,
        password: str,
    ) -> None:
        if username != "garlicsmtp":
            raise ValueError(
                "IMAP username must be 'garlicsmtp'"
            )

        if self.path.exists():
            raise FileExistsError(
                self.path
            )

        self.path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        data = {
            "username": username,
            "password_hash": (
                PasswordHasher().hash_password(
                    password
                )
            ),
        }

        file_descriptor = os.open(
            self.path,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL,
            0o600,
        )

        with os.fdopen(
            file_descriptor,
            "w",
            encoding="utf-8",
        ) as credentials_file:
            os.fchmod(
                credentials_file.fileno(),
                0o600,
            )
            credentials_file.write(
                json.dumps(data)
            )

    def reset_password(
        self,
        *,
        password: str,
    ) -> None:
        if not self.path.exists():
            raise FileNotFoundError(
                self.path
            )

        self.validate()

        data = {
            "username": "garlicsmtp",
            "password_hash": (
                PasswordHasher().hash_password(
                    password
                )
            ),
        }

        temporary_path = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.path.parent,
                prefix=f".{self.path.name}.",
                suffix=".tmp",
                delete=False,
            ) as credentials_file:
                temporary_path = Path(
                    credentials_file.name
                )

                os.fchmod(
                    credentials_file.fileno(),
                    0o600,
                )

                credentials_file.write(
                    json.dumps(data)
                )

                credentials_file.flush()
                os.fsync(
                    credentials_file.fileno()
                )

            os.replace(
                temporary_path,
                self.path,
            )

        finally:
            if temporary_path is not None:
                temporary_path.unlink(
                    missing_ok=True
                )

    def validate(
        self,
    ) -> None:
        file_stat = self.path.lstat()

        if not stat.S_ISREG(
            file_stat.st_mode
        ):
            raise ValueError(
                "Invalid IMAP credentials"
            )

        mode = stat.S_IMODE(
            file_stat.st_mode
        )

        if mode != 0o600:
            raise PermissionError(
                "Insecure IMAP credentials permissions"
            )

        try:
            data = json.loads(
                self.path.read_text(
                    encoding="utf-8",
                )
            )
        except json.JSONDecodeError as exc:
            raise ValueError(
                "Invalid IMAP credentials"
            ) from exc

        if (
            not isinstance(data, dict)
            or "username" not in data
            or "password_hash" not in data
        ):
            raise ValueError(
                "Invalid IMAP credentials"
            )

        if data["username"] != "garlicsmtp":
            raise ValueError(
                "Invalid IMAP credentials"
            )

        if not PasswordHasher().validate_hash(
            data["password_hash"]
        ):
            raise ValueError(
                "Invalid IMAP credentials"
            )
