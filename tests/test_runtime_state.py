# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.core.engine import RuntimeState


def test_runtime_state_values():

    assert RuntimeState.STOPPED.name == "STOPPED"
    assert RuntimeState.STARTING.name == "STARTING"
    assert RuntimeState.RUNNING.name == "RUNNING"
    assert RuntimeState.STOPPING.name == "STOPPING"