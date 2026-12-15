# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.configuration import (
    ApplicationSettings,
)
from garlicsmtp.configuration.settings import TorSettings


def test_default_settings():

    settings = ApplicationSettings()

    assert settings.hostname == "garlicsmtp.local"

    assert settings.smtp.host == "127.0.0.1"
    assert settings.smtp.port == 2525

    assert settings.imap.port == 1143

    assert settings.tor.enabled is True


def test_settings_instances_are_independent():

    first = ApplicationSettings()
    second = ApplicationSettings()

    first.smtp.port = 9999

    assert second.smtp.port == 2525


def test_tor_settings_default_onion_http_ports():
    settings = TorSettings()

    assert settings.onion_http_port == 80
    assert settings.onion_http_target_port == 8080


def test_tor_settings_custom_onion_page_disabled_by_default():
    settings = TorSettings()

    assert settings.onion_custom_page_enabled is False
    assert settings.onion_custom_page_path is None



def test_tor_settings_website_disabled_by_default():
    settings = TorSettings()

    assert settings.onion_website_enabled is False
    assert settings.onion_website_index_path is None
