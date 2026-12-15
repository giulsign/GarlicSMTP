# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import pytest

from garlicsmtp.security.signature_header import (
    SignatureHeader,
)


def test_signature_header_round_trip():
    header = SignatureHeader(
        version=1,
        algorithm="ed25519",
        public_key="abc",
        signature="def",
    )

    restored = SignatureHeader.parse(
        header.serialize()
    )

    assert restored == header


def test_signature_header_rejects_missing_fields():
    with pytest.raises(ValueError):
        SignatureHeader.parse(
            "v=1; alg=ed25519"
        )


def test_signature_header_rejects_unknown_version():
    with pytest.raises(ValueError):
        SignatureHeader.parse(
            "v=99; alg=ed25519; key=abc; sig=def"
        )


def test_signature_header_rejects_unknown_algorithm():
    with pytest.raises(ValueError):
        SignatureHeader.parse(
            "v=1; alg=rsa; key=abc; sig=def"
        )


@pytest.mark.parametrize(
    "value",
    [
        "",
        "v=1; alg=ed25519; key=abc; sig=def; v=1",
        "v=1; alg=ed25519; key=abc; sig=def; alg=ed25519",
        "v=1; alg=ed25519; key=abc; sig=def; key=xyz",
        "v=1; alg=ed25519; key=abc; sig=def; sig=xyz",
        "v=1; alg=ed25519; key=abc; sig=def; extra=value",
        "v=1; alg=ed25519; key=; sig=def",
        "v=1; alg=ed25519; key=abc; sig=",
        "v=; alg=ed25519; key=abc; sig=def",
        "v=1; alg=; key=abc; sig=def",
        "v=abc; alg=ed25519; key=abc; sig=def",
        "v=1; alg=ed25519; key=abc; sig",
        "v=1; alg=ed25519; key=abc; sig=def;",
        "v=1; alg=ed25519; key=abc; sig=def; =value",
    ],
)
def test_signature_header_rejects_malformed_fields(
    value,
):
    with pytest.raises(ValueError):
        SignatureHeader.parse(value)


@pytest.mark.parametrize(
    "value",
    [
        None,
        123,
        True,
        [],
        {},
        b"v=1; alg=ed25519; key=abc; sig=def",
    ],
)
def test_signature_header_rejects_invalid_types(
    value,
):
    with pytest.raises(ValueError):
        SignatureHeader.parse(value)