# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import pytest

from garlicsmtp.tor.control import (
    TorControlProtocolError,
    TorReplyParser,
    TorReplySeparator,
)


def line_reader(
    *lines: str,
):
    remaining = list(
        lines
    )

    def receive_line():
        if not remaining:
            return None

        return remaining.pop(0)

    return receive_line



def test_parser_reads_simple_reply():
    reply = TorReplyParser().parse(
        line_reader(
            "250 OK"
        )
    )

    assert reply.status == 250
    assert reply.successful is True
    assert reply.asynchronous is False
    assert reply.message == "OK"

    assert len(reply.lines) == 1
    assert reply.final_line.is_final is True

    assert (
        reply.final_line.separator
        is TorReplySeparator.FINAL
    )


def test_parser_reads_multiline_reply():
    reply = TorReplyParser().parse(
        line_reader(
            "250-PROTOCOLINFO 1",
            (
                '250-AUTH METHODS=SAFECOOKIE '
                'COOKIEFILE="/run/tor/'
                'control.authcookie"'
            ),
            '250-VERSION Tor="0.4.8.12"',
            "250 OK",
        )
    )

    assert reply.status == 250
    assert len(reply.lines) == 4

    assert reply.lines[0].text == (
        "PROTOCOLINFO 1"
    )

    assert (
        reply.lines[0].is_continuation
        is True
    )

    assert reply.final_line.text == "OK"


def test_reply_finds_keyword():
    reply = TorReplyParser().parse(
        line_reader(
            "250-PROTOCOLINFO 1",
            '250-VERSION Tor="0.4.8.12"',
            "250 OK",
        )
    )

    version = reply.find(
        "VERSION"
    )

    assert version is not None

    assert version.text == (
        'VERSION Tor="0.4.8.12"'
    )

    assert version.value == (
        'Tor="0.4.8.12"'
    )

    assert reply.find(
        "MISSING"
    ) is None


def test_parser_reads_data_block():
    reply = TorReplyParser().parse(
        line_reader(
            "250+config=",
            "SocksPort 9050",
            "ControlPort 9051",
            ".",
            "250 OK",
        )
    )

    assert len(reply.lines) == 2

    data_line = reply.lines[0]

    assert data_line.has_data is True
    assert data_line.keyword == "config"
    assert data_line.value == ""

    assert data_line.data == (
        "SocksPort 9050",
        "ControlPort 9051",
    )

    assert data_line.data_text == (
        "SocksPort 9050\n"
        "ControlPort 9051"
    )


def test_parser_unescapes_data_lines():
    reply = TorReplyParser().parse(
        line_reader(
            "250+data=",
            "..leading-period",
            "...two-periods",
            ".",
            "250 OK",
        )
    )

    assert reply.lines[0].data == (
        ".leading-period",
        "..two-periods",
    )


def test_parser_preserves_empty_data_lines():
    reply = TorReplyParser().parse(
        line_reader(
            "250+data=",
            "first",
            "",
            "third",
            ".",
            "250 OK",
        )
    )

    assert reply.lines[0].data == (
        "first",
        "",
        "third",
    )


def test_parser_reads_error_reply():
    reply = TorReplyParser().parse(
        line_reader(
            "551 Internal error"
        )
    )

    assert reply.status == 551
    assert reply.successful is False
    assert reply.message == (
        "Internal error"
    )


def test_parser_reads_asynchronous_reply():
    reply = TorReplyParser().parse(
        line_reader(
            "650 CIRC 18 BUILT"
        )
    )

    assert reply.status == 650
    assert reply.asynchronous is True
    assert reply.successful is False


@pytest.mark.parametrize(
    "line",
    [
        "",
        "2",
        "25",
        "250",
        "ABC OK",
        "25A OK",
    ],
)
def test_parser_rejects_invalid_status_line(
    line,
):
    with pytest.raises(
        TorControlProtocolError
    ):
        TorReplyParser().parse(
            line_reader(
                line
            )
        )


@pytest.mark.parametrize(
    "line",
    [
        "250:OK",
        "250_OK",
        "250/OK",
    ],
)
def test_parser_rejects_invalid_separator(
    line,
):
    with pytest.raises(
        TorControlProtocolError
    ):
        TorReplyParser().parse(
            line_reader(
                line
            )
        )


def test_parser_rejects_mismatched_status_codes():
    with pytest.raises(
        TorControlProtocolError
    ):
        TorReplyParser().parse(
            line_reader(
                "250-VERSION Tor=1",
                "551 OK",
            )
        )


def test_parser_rejects_missing_final_line():
    with pytest.raises(
        TorControlProtocolError
    ):
        TorReplyParser().parse(
            line_reader(
                "250-VERSION Tor=1",
            )
        )


def test_parser_rejects_unterminated_data_block():
    with pytest.raises(
        TorControlProtocolError
    ):
        TorReplyParser().parse(
            line_reader(
                "250+data=",
                "unfinished",
            )
        )


def test_parser_limits_reply_lines():
    parser = TorReplyParser(
        max_reply_lines=2
    )

    with pytest.raises(
        TorControlProtocolError
    ):
        parser.parse(
            line_reader(
                "250-one",
                "250-two",
                "250 OK",
            )
        )


def test_parser_limits_data_lines():
    parser = TorReplyParser(
        max_data_lines=2
    )

    with pytest.raises(
        TorControlProtocolError
    ):
        parser.parse(
            line_reader(
                "250+data=",
                "one",
                "two",
                "three",
                ".",
                "250 OK",
            )
        )


@pytest.mark.parametrize(
    "lines",
    [
        (
            "250-1234567890",
            "250-1234567890",
            "250 OK",
        ),
        (
            "250+data=",
            "12345678901234567890",
            ".",
            "250 OK",
        ),
        (
            "250+a=",
            "1234",
            ".",
            "250+b=",
            "1234",
            ".",
            "250 OK",
        ),
    ],
)
def test_parser_rejects_oversized_cumulative_reply(
    lines,
):
    parser = TorReplyParser(
        max_reply_bytes=32,
    )

    with pytest.raises(TorControlProtocolError):
        parser.parse(
            line_reader(*lines)
        )


@pytest.mark.parametrize(
    "lines",
    [
        ("250 OK",),
        ("250-é", "250 OK"),
        ("250+data=", "", ".", "250 OK"),
        ("250+data=", "..", ".", "250 OK"),
    ],
)
def test_parser_accepts_exact_cumulative_limit(
    lines,
):
    reply_size = sum(
        len(line.encode("utf-8")) + 2
        for line in lines
    )

    parser = TorReplyParser(
        max_reply_bytes=reply_size,
    )

    reply = parser.parse(
        line_reader(*lines)
    )

    assert reply.successful is True

    parser = TorReplyParser(
        max_reply_bytes=reply_size - 1,
    )

    with pytest.raises(TorControlProtocolError):
        parser.parse(
            line_reader(*lines)
        )


def test_parser_resets_cumulative_limit_between_replies():
    parser = TorReplyParser(
        max_reply_bytes=8,
    )

    for _ in range(3):
        reply = parser.parse(
            line_reader("250 OK")
        )

        assert reply.successful is True


@pytest.mark.parametrize(
    "value",
    [
        True,
        False,
        None,
        "8388608",
        8.5,
    ],
)
def test_parser_rejects_invalid_reply_byte_limit_type(
    value,
):
    with pytest.raises(TypeError):
        TorReplyParser(
            max_reply_bytes=value,
        )


@pytest.mark.parametrize(
    "value",
    [
        0,
        -1,
        -8388608,
    ],
)
def test_parser_rejects_nonpositive_reply_byte_limit(
    value,
):
    with pytest.raises(ValueError):
        TorReplyParser(
            max_reply_bytes=value,
        )


def test_parser_default_reply_byte_limit():
    parser = TorReplyParser()

    assert parser.max_reply_bytes == 8 * 1024 * 1024