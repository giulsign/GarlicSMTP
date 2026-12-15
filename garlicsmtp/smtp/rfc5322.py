# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

"""
RFC5322 parser.
"""


class RFC5322Parser:

    @staticmethod

    def split(message: str):

        lines = message.splitlines()

        headers = []

        body = []

        in_body = False

        for line in lines:

            if not in_body:

                if line == "":

                    in_body = True

                    continue

                headers.append(line)

            else:

                body.append(line)

        return headers, body
