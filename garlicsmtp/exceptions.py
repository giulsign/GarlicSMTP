# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

"""
GarlicSMTP Exceptions
"""
class GarlicSMTPError(Exception):
    """Base exception for GarlicSMTP."""

class ConfigurationError(GarlicSMTPError):
    pass


class SMTPError(GarlicSMTPError):
    pass


class SMTPProtocolError(SMTPError):
    pass


class SMTPAuthenticationError(SMTPError):
    pass


class TransportError(GarlicSMTPError):
    pass


class OnionTransportError(TransportError):
    pass


class QueueError(GarlicSMTPError):
    pass


class RetryError(GarlicSMTPError):
    pass





class DeliveryError(GarlicSMTPError):
    """Base delivery exception."""


class TemporaryDeliveryError(DeliveryError):
    """Temporary delivery failure. Message can be retried."""


class PermanentDeliveryError(DeliveryError):
    """Permanent delivery failure. Message should not be retried."""