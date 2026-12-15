# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from pathlib import Path

from garlicsmtp.gui.onion_page_preferences import (
    OnionPagePreferences,
)


def create_onion_page_preferences(
    settings_path: Path | str,
) -> OnionPagePreferences:
    return OnionPagePreferences(
        Path(settings_path),
    )
