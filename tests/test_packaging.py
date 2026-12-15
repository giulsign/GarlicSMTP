# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import tomllib
from pathlib import Path


def test_pyproject_exposes_cli_and_gui_entry_points():
    pyproject_path = (
        Path(__file__).resolve().parents[1]
        / "pyproject.toml"
    )

    with pyproject_path.open(
        "rb",
    ) as file:
        metadata = tomllib.load(file)

    assert metadata["project"]["scripts"] == {
        "garlicsmtp": "garlicsmtp.cli:main",
    }

    assert metadata["project"]["gui-scripts"] == {
        "garlicsmtp-gui": (
            "garlicsmtp.gui.application:main"
        ),
    }


def test_pyproject_declares_agpl_license():
    pyproject_path = (
        Path(__file__).resolve().parents[1]
        / "pyproject.toml"
    )

    with pyproject_path.open("rb") as file:
        metadata = tomllib.load(file)

    assert metadata["project"]["license"] == "AGPL-3.0-only"


def test_application_license_matches_project_metadata():
    from garlicsmtp import __license__

    pyproject_path = (
        Path(__file__).resolve().parents[1]
        / "pyproject.toml"
    )

    with pyproject_path.open("rb") as file:
        metadata = tomllib.load(file)

    assert __license__ == metadata["project"]["license"]


def test_application_version_matches_project_metadata():
    from garlicsmtp import __version__, VERSION

    pyproject_path = (
        Path(__file__).resolve().parents[1]
        / "pyproject.toml"
    )

    with pyproject_path.open("rb") as file:
        metadata = tomllib.load(file)

    assert __version__ == metadata["project"]["version"]
    assert VERSION == __version__


def test_pyproject_declares_linux_platform():
    pyproject_path = (
        Path(__file__).resolve().parents[1]
        / "pyproject.toml"
    )

    with pyproject_path.open("rb") as file:
        metadata = tomllib.load(file)

    classifiers = metadata["project"]["classifiers"]

    assert "Operating System :: POSIX :: Linux" in classifiers
    assert "Operating System :: OS Independent" not in classifiers
