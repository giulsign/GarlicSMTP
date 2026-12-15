# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

class TorControlError(Exception):
    """Base error for Tor Control operations."""


class TorControlSecurityError(
    TorControlError
):
    """Raised when an unsafe endpoint is requested."""


class TorControlConnectionError(
    TorControlError
):
    """Raised when the control connection fails."""


class TorControlProtocolError(
    TorControlError
):
    """Raised when malformed control data is received."""