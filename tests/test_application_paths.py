# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from pathlib import Path

from garlicsmtp.configuration import (
    ApplicationPaths,
)

def test_application_paths_derive_directories():
    paths = ApplicationPaths(
        root_dir=Path("/tmp/garlicsmtp")
    )

    assert paths.config_dir == Path(
        "/tmp/garlicsmtp/config"
    )

    assert paths.data_dir == Path(
        "/tmp/garlicsmtp/data"
    )

    assert paths.state_dir == Path(
        "/tmp/garlicsmtp/state"
    )

    assert paths.cache_dir == Path(
        "/tmp/garlicsmtp/cache"
    )

    assert paths.log_dir == Path(
        "/tmp/garlicsmtp/state/logs"
    )

    assert paths.attachments_dir == Path(
        "/tmp/garlicsmtp/data/attachments"
    )


def test_application_paths_derive_files():
    paths = ApplicationPaths(
        root_dir=Path("/tmp/garlicsmtp")
    )

    assert paths.settings_file == Path(
        "/tmp/garlicsmtp/config/settings.toml"
    )

    assert paths.mailbox_database == Path(
        "/tmp/garlicsmtp/data/mailboxes.db"
    )

    assert paths.queue_database == Path(
        "/tmp/garlicsmtp/state/queue.db"
    )

    assert paths.sent_mailbox_database == Path(
        "/tmp/garlicsmtp/data/sent.db"
    )


def test_application_paths_for_user():
    paths = ApplicationPaths.for_user(
        home=Path("/home/alice")
    )

    assert paths.root_dir == Path(
        "/home/alice/.local/share/garlicsmtp"
    )


def test_application_paths_for_user_exposes_application_icon():
    paths = ApplicationPaths.for_user(
        home=Path("/home/alice")
    )

    assert paths.application_icon == Path(
        "/home/alice/.local/share/garlicsmtp/garlicsmtp.png"
    )


def test_application_paths_create_directories(
    tmp_path,
):
    paths = ApplicationPaths(
        root_dir=tmp_path / "garlicsmtp"
    )

    paths.create_directories()

    assert paths.config_dir.is_dir()
    assert paths.data_dir.is_dir()
    assert paths.state_dir.is_dir()
    assert paths.cache_dir.is_dir()
    assert paths.log_dir.is_dir()
    assert paths.attachments_dir.is_dir()


def test_create_directories_is_idempotent(
    tmp_path,
):
    paths = ApplicationPaths(
        root_dir=tmp_path / "garlicsmtp"
    )

    paths.create_directories()
    paths.create_directories()

    assert paths.root_dir.is_dir()


def test_application_paths_for_development(
    tmp_path,
):
    project_root = (
        tmp_path
        / "GarlicSMTP"
    )

    paths = (
        ApplicationPaths
        .for_development(
            project_root=project_root,
            home=tmp_path / "home",
        )
    )

    assert paths.settings_file == (
        project_root
        / "config"
        / "default.toml"
    )

    assert paths.root_dir == (
        tmp_path
        / "home"
        / ".local"
        / "share"
        / "garlicsmtp"
    )


def test_application_paths_for_development_exposes_project_icon(
    tmp_path,
):
    project_root = (
        tmp_path
        / "GarlicSMTP"
    )

    paths = ApplicationPaths.for_development(
        project_root=project_root,
        home=tmp_path / "home",
    )

    assert paths.application_icon == (
        project_root
        / "install"
        / "assets"
        / "garlicsmtp.png"
    )


def test_application_paths_for_user_uses_runtime_settings(
    tmp_path,
):
    paths = ApplicationPaths.for_user(
        home=tmp_path
    )

    assert paths.settings_file == (
        tmp_path
        / ".local"
        / "share"
        / "garlicsmtp"
        / "config"
        / "settings.toml"
    )


def test_application_paths_exposes_onion_identity_file(
    tmp_path,
):
    paths = ApplicationPaths.for_user(
        home=tmp_path
    )

    assert (
        paths.onion_identity_file
        == (
            paths.state_dir
            / "onion-service.key"
        )
    )


def test_application_paths_derive_imap_credentials_file(
    tmp_path,
):
    paths = ApplicationPaths(
        root_dir=tmp_path,
    )

    assert (
        paths.imap_credentials_file
        == paths.state_dir
        / "imap-credentials.json"
    )


def test_application_paths_derive_account_credentials_file(
    tmp_path,
):
    paths = ApplicationPaths(
        root_dir=tmp_path,
    )

    assert (
        paths.account_credentials_file
        == paths.state_dir
        / "account-credentials.json"
    )


def test_application_paths_derives_attachment_limit_file(
    tmp_path,
):
    paths = ApplicationPaths(
        root_dir=tmp_path
    )

    assert (
        paths.attachment_limit_file
        == paths.config_dir
        / "attachment-limit.json"
    )


def test_contacts_file_is_inside_data_directory(
    tmp_path,
):
    paths = ApplicationPaths(
        root_dir=tmp_path
    )

    assert paths.contacts_file == (
        tmp_path
        / "data"
        / "contacts.json"
    )


def test_contacts_file_does_not_create_directories(
    tmp_path,
):
    root_dir = tmp_path / "garlicsmtp"

    paths = ApplicationPaths(
        root_dir=root_dir
    )

    contacts_file = paths.contacts_file

    assert contacts_file == (
        root_dir
        / "data"
        / "contacts.json"
    )

    assert not root_dir.exists()
    assert not contacts_file.exists()


def test_contacts_file_uses_user_data_directory(
    tmp_path,
):
    paths = ApplicationPaths.for_user(
        home=tmp_path
    )

    assert paths.contacts_file == (
        tmp_path
        / ".local"
        / "share"
        / "garlicsmtp"
        / "data"
        / "contacts.json"
    )
