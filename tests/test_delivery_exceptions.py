# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.exceptions import (
    DeliveryError,
    GarlicSMTPError,
    PermanentDeliveryError,
    TemporaryDeliveryError,
)


def test_delivery_exception_hierarchy():

    assert issubclass(DeliveryError, GarlicSMTPError)
    assert issubclass(TemporaryDeliveryError, DeliveryError)
    assert issubclass(PermanentDeliveryError, DeliveryError)