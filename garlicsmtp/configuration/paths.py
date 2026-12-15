# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class ApplicationPaths:

    root_dir: Path
    configuration_file: Path | None = None

    @classmethod
    def for_user(
        cls,
        home: Path | None = None,
    ) -> "ApplicationPaths":
        user_home = (
            home
            if home is not None
            else Path.home()
        )

        return cls(
            root_dir=(
                user_home
                / ".local"
                / "share"
                / "garlicsmtp"
            ),
        )

    @classmethod
    def for_development(
        cls,
        *,
        project_root: Path | None = None,
        home: Path | None = None,
    ) -> "ApplicationPaths":
        resolved_project_root = (
            project_root.resolve()
            if project_root is not None
            else cls._discover_project_root()
        )

        user_paths = cls.for_user(
            home=home
        )

        return cls(
            root_dir=user_paths.root_dir,
            configuration_file=(
                resolved_project_root
                / "config"
                / "default.toml"
            ),
        )

    @staticmethod
    def _discover_project_root(
    ) -> Path:
        return (
            Path(__file__)
            .resolve()
            .parents[2]
        )

    @property
    def config_dir(self) -> Path:
        return self.root_dir / "config"

    @property
    def data_dir(self) -> Path:
        return self.root_dir / "data"

    @property
    def state_dir(self) -> Path:
        return self.root_dir / "state"

    @property
    def cache_dir(self) -> Path:
        return self.root_dir / "cache"

    @property
    def log_dir(self) -> Path:
        return self.state_dir / "logs"

    @property
    def settings_file(self) -> Path:
        if self.configuration_file is not None:
            return self.configuration_file

        return self.config_dir / "settings.toml"

    @property
    def application_icon(self) -> Path:
        if self.configuration_file is not None:
            return (
                self.configuration_file
                .parent
                .parent
                / "install"
                / "assets"
                / "garlicsmtp.png"
            )

        return self.root_dir / "garlicsmtp.png"

    @property
    def imap_credentials_file(
        self,
    ) -> Path:
        return (
            self.state_dir
            / "imap-credentials.json"
        )

    @property
    def account_credentials_file(
        self,
    ) -> Path:
        return (
            self.state_dir
            / "account-credentials.json"
        )

    @property
    def mailbox_database(self) -> Path:
        return self.data_dir / "mailboxes.db"

    @property
    def sent_mailbox_database(self) -> Path:
        return self.data_dir / "sent.db"

    @property
    def contacts_file(self) -> Path:
        return self.data_dir / "contacts.json"

    @property
    def queue_database(self) -> Path:
        return self.state_dir / "queue.db"

    def create_directories(
        self,
    ) -> None:
        directories = (
            self.config_dir,
            self.data_dir,
            self.attachments_dir,
            self.state_dir,
            self.cache_dir,
            self.log_dir,
        )

        for directory in directories:
            directory.mkdir(
                parents=True,
                exist_ok=True,
            )

    @property
    def onion_identity_file(
        self,
    ) -> Path:
        return (
            self.state_dir
            / "onion-service.key"
        )

    @property
    def attachments_dir(self) -> Path:
        return self.data_dir / "attachments"

    @property
    def attachment_limit_file(
        self,
    ) -> Path:
        return (
            self.config_dir
            / "attachment-limit.json"
        )
