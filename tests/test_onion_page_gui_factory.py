# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from pathlib import Path

from garlicsmtp.gui.onion_page_gui_factory import (
    create_onion_page_preferences,
)


def test_factory_uses_explicit_settings_path(tmp_path):
    settings_path = tmp_path / "custom.toml"

    preferences = create_onion_page_preferences(
        settings_path,
    )

    assert preferences.settings_path == settings_path


def test_factory_accepts_path_like_input(tmp_path):
    settings_path = tmp_path / "settings.toml"

    preferences = create_onion_page_preferences(
        str(settings_path),
    )

    assert preferences.settings_path == settings_path
