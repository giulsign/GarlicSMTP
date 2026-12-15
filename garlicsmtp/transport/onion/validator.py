# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.models import OnionAddress


class OnionValidator:

    def resolve(
        self,
        recipient: str,
    ) -> OnionAddress:
        address = OnionAddress.parse(
            recipient
        )

        if not address.is_valid:
            raise ValueError(
                f"Invalid onion address: {recipient}"
            )

        return address

    