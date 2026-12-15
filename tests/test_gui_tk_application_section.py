# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import tkinter as tk

from garlicsmtp.application import (
    ApplicationViewModel,
)
from garlicsmtp.gui.tk_application_section import (
    ApplicationSection,
)
from tests.support import (
    FakeController,
    make_application_status,
)


def test_application_section_displays_status():
    root = tk.Tk()
    root.withdraw()

    try:
        controller = FakeController()
        controller.current_status = (
            make_application_status()
        )

        view_model = ApplicationViewModel(
            controller
        )

        section = ApplicationSection(
            root,
            view_model=view_model,
        )

        section.refresh_view()

        assert (
            section.runtime_value.get()
            == "Stopped"
        )
        assert (
            section.hostname_value.get()
            == "garlicsmtp.local"
        )
        assert (
            section.domain_value.get()
            == "test.onion"
        )

    finally:
        root.destroy()
