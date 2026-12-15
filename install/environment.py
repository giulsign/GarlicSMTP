# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.


from pathlib import Path


def build_create_venv_action(
    profile: dict,
    venv_dir: Path,
) -> dict:
    return {
        "command": [
            profile["python"]["executable"],
            "-m",
            "venv",
            str(venv_dir),
        ],
        "requires_privileges": False,
    }

def execute_environment_action(
    action: dict,
    run,
) -> None:
    run(
        action["command"],
        check=True,
    )


def build_install_project_action(
    *,
    venv_dir: Path,
    project_root: Path,
) -> dict:
    return {
        "command": [
            str(venv_dir / "bin" / "python"),
            "-m",
            "pip",
            "install",
            str(project_root),
        ],
        "requires_privileges": False,
    }


def build_verify_environment_action(
    *,
    venv_dir: Path,
) -> dict:
    return {
        "command": [
            str(venv_dir / "bin" / "python"),
            "-c",
            (
                "import garlicsmtp; "
                "import garlicsmtp.cli.__main__; "
                "import garlicsmtp.gui.application; "
                "import garlicsmtp.install_runtime_config; "
                "import garlicsmtp.install_first_run; "
                "from sqlcipher3 import dbapi2 as sqlcipher; "
                "connection = sqlcipher.connect(':memory:'); "
                "version = connection.execute('PRAGMA cipher_version').fetchone(); "
                "connection.close(); "
                "assert version and version[0], 'SQLCipher engine unavailable'"
            ),
        ],
        "requires_privileges": False,
    }


def build_environment_actions(
    *,
    profile: dict,
    venv_dir: Path,
    project_root: Path,
) -> list[dict]:
    return [
        build_create_venv_action(
            profile,
            venv_dir,
        ),
        build_install_project_action(
            venv_dir=venv_dir,
            project_root=project_root,
        ),
        build_verify_environment_action(
            venv_dir=venv_dir,
        ),
    ]


def execute_environment_actions(
    actions: list[dict],
    *,
    run,
) -> None:
    for action in actions:
        execute_environment_action(
            action,
            run=run,
        )