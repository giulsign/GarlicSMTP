# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import json

from garlicsmtp.models import MailMessage
from garlicsmtp.security.signature_header import (
    SIGNATURE_HEADER,
)

class MessageCanonicalizer:

    VERSION = 1

    @classmethod
    def canonicalize(
        cls,
        message: MailMessage,
    ) -> bytes:
        if not isinstance(message.body, str):
            raise ValueError(
                "Invalid message body"
            )
        headers = {}
        seen_headers = set()

        for name, value in message.headers.fields.items():
            if not isinstance(name, str):
                raise ValueError(
                    "Invalid message header name"
                )

            if not isinstance(value, str):
                raise ValueError(
                    "Invalid message header value"
                )

            normalized_name = name.lower()

            if normalized_name in seen_headers:
                raise ValueError(
                    "Duplicate message header"
                )

            seen_headers.add(
                normalized_name
            )

            if normalized_name != SIGNATURE_HEADER.lower():
                headers[normalized_name] = value

        data = {
            "version": cls.VERSION,
            "envelope": {
                "sender": message.envelope.sender,
                "recipients": list(
                    message.envelope.recipients
                ),
            },
            "headers": headers,
            "body": message.body,
        }

        text = json.dumps(
            data,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        )

        return text.encode("utf-8")