# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from pathlib import Path
import tomllib

from garlicsmtp.configuration.settings import (
    ApplicationSettings,
    IMAPSettings,
    LoggingSettings,
    SMTPSettings,
    TorSettings,
)


class ConfigurationLoader:

    def load(
        self,
        path: Path,
    ) -> ApplicationSettings:
        if not path.exists():
            return ApplicationSettings()

        with path.open("rb") as file:
            data = tomllib.load(file)

        smtp_data = data.get(
            "smtp",
            {},
        )

        imap_data = data.get(
            "imap",
            {},
        )

        logging_data = data.get(
            "logging",
            {},
        )

        tor_data = data.get(
            "tor",
            {},
        )

        custom_page_enabled = tor_data.get(
            "onion_custom_page_enabled",
            False,
        )

        custom_page_path = tor_data.get(
            "onion_custom_page_path",
            None,
        )

        if custom_page_enabled and custom_page_path is not None:
            html_path = Path(custom_page_path).expanduser()

            if not html_path.is_absolute():
                html_path = path.absolute().parent / html_path

            custom_page_path = str(html_path)

        
        website_enabled = tor_data.get(
            "onion_website_enabled",
            False,
        )
        
        website_index_path = (
            tor_data.get("onion_website_index_path") or None
        )

        if website_enabled and website_index_path is not None:
            index_path = Path(website_index_path).expanduser()

            if not index_path.is_absolute():
                index_path = path.absolute().parent / index_path

            website_index_path = str(index_path)

        cookie_file_value = tor_data.get(
            "cookie_file"
        )

        cookie_file = (
            Path(cookie_file_value).expanduser()
            if cookie_file_value
            else None
        )

        return ApplicationSettings(
            hostname=data.get(
                "hostname",
                "garlicsmtp.local",
            ),
            local_domain=data.get(
                "local_domain",
                "test.onion",
            ),
            smtp=SMTPSettings(
                host=smtp_data.get(
                    "host",
                    "127.0.0.1",
                ),
                port=smtp_data.get(
                    "port",
                    2525,
                ),
            ),
            imap=IMAPSettings(
                host=imap_data.get(
                    "host",
                    "127.0.0.1",
                ),
                port=imap_data.get(
                    "port",
                    1143,
                ),
            ),
            logging=LoggingSettings(
                level=logging_data.get(
                    "level",
                    "INFO",
                ),
            ),
            tor=TorSettings(
                enabled=tor_data.get(
                    "enabled",
                    True,
                ),
                socks_host=tor_data.get(
                    "socks_host",
                    "127.0.0.1",
                ),
                socks_port=tor_data.get(
                    "socks_port",
                    9050,
                ),
                onion_smtp_port=tor_data.get(
                    "onion_smtp_port",
                    25,
                ),
                onion_http_port=tor_data.get(
                    "onion_http_port",
                    80,
                ),
                onion_http_target_port=tor_data.get(
                    "onion_http_target_port",
                    8080,
                ),
                onion_custom_page_enabled=custom_page_enabled,
                onion_custom_page_path=custom_page_path,
                
                onion_website_enabled=website_enabled,
                onion_website_index_path=website_index_path,

                control_enabled=tor_data.get(
                    "control_enabled",
                    False,
                ),
                control_host=tor_data.get(
                    "control_host",
                    "127.0.0.1",
                ),
                control_port=tor_data.get(
                    "control_port",
                    9051,
                ),
                cookie_file=cookie_file,
                require_safecookie=tor_data.get(
                    "require_safecookie",
                    True,
                ),
                allow_new_circuits=tor_data.get(
                    "allow_new_circuits",
                    False,
                ),
            ),
        )
