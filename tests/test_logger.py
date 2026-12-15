# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.logger import Logger


def test_logger_info(capsys):

    logger = Logger()

    logger.info("hello")

    captured = capsys.readouterr()

    assert captured.out == "hello\n"