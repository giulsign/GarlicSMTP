# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from pathlib import Path
import tomllib
from install.validator import (
    load_install_manifest,
    validate_manifest,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INSTALL_MANIFEST = PROJECT_ROOT / "install" / "manifest.toml"


def load_install_manifest():
    with INSTALL_MANIFEST.open("rb") as manifest_file:
        return tomllib.load(manifest_file)


def test_install_manifest_declares_supported_schema():
    manifest = load_install_manifest()

    assert manifest["schema_version"] == 1


def test_install_manifest_targets_linux():
    manifest = load_install_manifest()

    assert manifest["platform"]["os"] == "linux"


def test_install_manifest_rejects_project_metadata_duplication():
    from install.validator import validate_manifest

    manifest = load_install_manifest()
    manifest["project"] = {
        "version": "0.1.2a0",
        "requires-python": ">=3.12",
        "dependencies": ["dnspython>=2.8,<3"],
    }

    errors = validate_manifest(manifest)

    assert errors == [
        "manifest must not declare project.version",
        "manifest must not declare project.requires-python",
        "manifest must not declare project.dependencies",
    ]


def test_current_install_manifest_is_valid():
    from install.validator import validate_manifest

    manifest = load_install_manifest()

    assert validate_manifest(manifest) == []


def test_project_metadata_is_loaded_from_pyproject():
    from install.validator import load_project_metadata

    metadata = load_project_metadata(PROJECT_ROOT / "pyproject.toml")

    assert metadata == {
        "version": "0.1.5a0",
        "requires-python": ">=3.12",
        "dependencies": [
            "dnspython>=2.8,<3",
            "cryptography>=46,<47",
            "sqlcipher3==0.6.3",
        ],
    }


def test_current_repository_installation_metadata_is_valid():
    from install.validator import validate_repository

    assert validate_repository(PROJECT_ROOT) == []


def test_repository_validation_rejects_duplicated_project_metadata(tmp_path):
    from install.validator import validate_repository

    (tmp_path / "install").mkdir()

    (tmp_path / "pyproject.toml").write_text(
        """
[project]
version = "1.2.3"
requires-python = ">=3.12"
dependencies = ["example>=1"]
""".strip(),
        encoding="utf-8",
    )

    (tmp_path / "install" / "manifest.toml").write_text(
        """
schema_version = 1

[platform]
os = "linux"

[project]
version = "1.2.3"
""".strip(),
        encoding="utf-8",
    )

    assert validate_repository(tmp_path) == [
        "manifest must not declare project.version",
    ]


def test_install_manifest_rejects_unsupported_schema():
    from install.validator import validate_manifest

    manifest = {
        "schema_version": 2,
        "platform": {
            "os": "linux",
        },
    }

    assert validate_manifest(manifest) == [
        "unsupported manifest schema_version: 2",
    ]


def test_install_manifest_rejects_missing_schema():
    from install.validator import validate_manifest

    manifest = {
        "platform": {
            "os": "linux",
        },
    }

    assert validate_manifest(manifest) == [
        "manifest schema_version is required",
    ]


def test_install_manifest_rejects_unsupported_operating_system():
    from install.validator import validate_manifest

    manifest = {
        "schema_version": 1,
        "platform": {
            "os": "windows",
        },
    }

    assert validate_manifest(manifest) == [
        "unsupported platform.os: windows",
    ]


def test_install_manifest_rejects_missing_operating_system():
    from install.validator import validate_manifest

    manifest = {
        "schema_version": 1,
        "platform": {},
    }

    assert validate_manifest(manifest) == [
        "manifest platform.os is required",
    ]


def test_install_manifest_declares_ubuntu_24_04_profile():
    manifest = load_install_manifest()

    profile = manifest["platform"]["profiles"][0]

    assert profile["id"] == "ubuntu"
    assert profile["version_id"] == "24.04"


def test_ubuntu_24_04_profile_declares_package_manager():
    manifest = load_install_manifest()

    profile = manifest["platform"]["profiles"][0]

    assert profile["package_manager"] == "apt-get"


def test_ubuntu_24_04_profile_declares_tor_system_prerequisite():
    manifest = load_install_manifest()

    profile = manifest["platform"]["profiles"][0]

    assert profile["system_prerequisites"]["tor"]["required"] is True


def test_tor_prerequisite_declares_detection_command():
    manifest = load_install_manifest()

    tor = (
        manifest["platform"]["profiles"][0]
        ["system_prerequisites"]["tor"]
    )

    assert tor["command"] == "tor"


def test_tor_prerequisite_declares_ubuntu_package():
    manifest = load_install_manifest()

    tor = (
        manifest["platform"]["profiles"][0]
        ["system_prerequisites"]["tor"]
    )

    assert tor["package"] == "tor"


def test_ubuntu_24_04_profile_declares_python_venv_prerequisite():
    manifest = load_install_manifest()

    python_venv = (
        manifest["platform"]["profiles"][0]
        ["system_prerequisites"]["python_venv"]
    )

    assert python_venv == {
        "required": True,
        "command": "python3",
        "package": "python3-venv",
    }


def test_ubuntu_24_04_profile_declares_python_tk_prerequisite():
    manifest = load_install_manifest()

    python_tk = (
        manifest["platform"]["profiles"][0]
        ["system_prerequisites"]["python_tk"]
    )

    assert python_tk == {
        "required": True,
        "module": "tkinter",
        "package": "python3-tk",
    }


def test_ubuntu_24_04_profile_declares_system_python_executable():
    manifest = load_install_manifest()

    profile = manifest["platform"]["profiles"][0]

    assert profile["python"]["executable"] == "/usr/bin/python3"


def test_ubuntu_24_04_profile_declares_privilege_elevation():
    manifest = load_install_manifest()

    profile = manifest["platform"]["profiles"][0]

    assert profile["privilege_elevation"] == "sudo"


def test_manifest_rejects_unsupported_privilege_elevation():
    manifest = load_install_manifest()

    manifest["platform"]["profiles"][0]["privilege_elevation"] = "unknown"

    errors = validate_manifest(manifest)

    assert errors == [
        "unsupported privilege_elevation: unknown"
    ]


def test_manifest_requires_privilege_elevation():
    manifest = load_install_manifest()

    del manifest["platform"]["profiles"][0]["privilege_elevation"]

    errors = validate_manifest(manifest)

    assert errors == [
        "profile privilege_elevation is required"
    ]


def test_ubuntu_24_04_profile_declares_local_tor_control_endpoint():
    manifest = load_install_manifest()

    control = (
        manifest["platform"]["profiles"][0]
        ["system_prerequisites"]["tor"]["control"]
    )

    assert control["host"] == "127.0.0.1"
    assert control["port"] == 9051


def test_manifest_rejects_non_local_tor_control_host():
    manifest = load_install_manifest()

    tor = (
        manifest["platform"]["profiles"][0]
        ["system_prerequisites"]["tor"]
    )

    tor["control"]["host"] = "0.0.0.0"

    errors = validate_manifest(manifest)

    assert errors == [
        "Tor Control host must be local loopback"
    ]


def test_ubuntu_24_04_profile_requires_tor_safecookie():
    manifest = load_install_manifest()

    tor = (
        manifest["platform"]["profiles"][0]
        ["system_prerequisites"]["tor"]
    )

    assert tor["control"]["authentication"] == "safecookie"


def test_manifest_rejects_non_safecookie_tor_control_authentication():
    manifest = load_install_manifest()

    tor = (
        manifest["platform"]["profiles"][0]
        ["system_prerequisites"]["tor"]
    )

    tor["control"]["authentication"] = "cookie"

    errors = validate_manifest(manifest)

    assert errors == [
        "Tor Control authentication must be safecookie"
    ]


def test_ubuntu_24_04_profile_uses_tor_advertised_cookie_path():
    manifest = load_install_manifest()

    control = (
        manifest["platform"]["profiles"][0]
        ["system_prerequisites"]["tor"]["control"]
    )

    assert control["cookie_path_source"] == "protocolinfo"


def test_manifest_rejects_non_protocolinfo_tor_cookie_path_source():
    manifest = load_install_manifest()

    control = (
        manifest["platform"]["profiles"][0]
        ["system_prerequisites"]["tor"]["control"]
    )

    control["cookie_path_source"] = "configured"

    errors = validate_manifest(manifest)

    assert errors == [
        "Tor Control cookie path source must be protocolinfo"
    ]


def test_ubuntu_24_04_profile_declares_tor_cookie_access_policy():
    manifest = load_install_manifest()

    control = (
        manifest["platform"]["profiles"][0]
        ["system_prerequisites"]["tor"]["control"]
    )

    assert control["cookie_access"] == {
        "runtime_user_rootless": True,
    }


def test_manifest_rejects_root_required_tor_cookie_access():
    manifest = load_install_manifest()

    cookie_access = (
        manifest["platform"]["profiles"][0]
        ["system_prerequisites"]["tor"]["control"]["cookie_access"]
    )

    cookie_access["runtime_user_rootless"] = False

    errors = validate_manifest(manifest)

    assert errors == [
        "Tor Control cookie access must be rootless at runtime"
    ]


def test_ubuntu_24_04_profile_declares_torrc_path():
    manifest = load_install_manifest()

    tor = (
        manifest["platform"]["profiles"][0]
        ["system_prerequisites"]["tor"]
    )

    assert tor["torrc_path"] == "/etc/tor/torrc"


def test_manifest_requires_torrc_path():
    manifest = load_install_manifest()

    tor = (
        manifest["platform"]["profiles"][0]
        ["system_prerequisites"]["tor"]
    )

    del tor["torrc_path"]

    errors = validate_manifest(manifest)

    assert errors == [
        "Tor torrc_path is required"
    ]
