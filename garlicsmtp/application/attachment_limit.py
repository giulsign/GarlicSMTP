# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

ATTACHMENT_LIMIT_BYTES = 1_048_576


class AttachmentLimitExceeded(
    ValueError
):
    pass


def validate_attachment_sizes(
    sizes,
    *,
    limit_bytes=ATTACHMENT_LIMIT_BYTES,
) -> None:
    total = 0

    for size in sizes:
        if not isinstance(
            size,
            int,
        ):
            raise TypeError(
                "attachment size must be an integer"
            )

        if size < 0:
            raise ValueError(
                "attachment size cannot be negative"
            )

        total += size

    if total > limit_bytes:
        raise AttachmentLimitExceeded(
            "attachment total exceeds limit"
        )
