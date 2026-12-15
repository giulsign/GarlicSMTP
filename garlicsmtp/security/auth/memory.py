# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import secrets

from garlicsmtp.security.auth.authenticator import (
    Authenticator,
)


class MemoryAuthenticator(Authenticator):

    def __init__(
        self,
        credentials: dict[str, str] | None = None,
    ):
        self._credentials = dict(
            credentials or {}
        )

    def authenticate(
        self,
        username: str,
        password: str,
    ) -> bool:
        if (
            not isinstance(username, str)
            or not isinstance(password, str)
        ):
            return False

        expected_password = self._credentials.get(
            username
        )

        if not isinstance(expected_password, str):
            return False

        try:
            return secrets.compare_digest(
                expected_password.encode("utf-8"),
                password.encode("utf-8"),
            )
        except UnicodeEncodeError:
            return False

    def add_user(
        self,
        username: str,
        password: str,
    ) -> None:
        self._credentials[username] = password