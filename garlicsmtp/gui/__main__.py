# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.configuration import (
    ApplicationPaths,
)
from garlicsmtp.gui.application import (
    run_gui,
)


if __name__ == "__main__":
    raise SystemExit(
        run_gui(
            paths=ApplicationPaths.for_development(),
        )
    )
