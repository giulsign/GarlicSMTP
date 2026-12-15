# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import gc
import threading
import pytest

from garlicsmtp.models.envelope import Envelope
from garlicsmtp.models.header import MailHeaders
from garlicsmtp.models.message import MailMessage


@pytest.fixture
def message():

    return MailMessage(
        envelope=Envelope(
            sender="alice@test.onion",
            recipients=[
                "bob@test.onion"
            ],
        ),
        headers=MailHeaders(),
    )

@pytest.fixture
def dek():
    return bytes(range(32))

@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_teardown(item, nextitem):
    try:
        return (yield)
    finally:
        if item.path.name.startswith(
            ("test_gui_", "test_tk_")
        ):
            assert (
                threading.current_thread()
                is threading.main_thread()
            )
            gc.collect()