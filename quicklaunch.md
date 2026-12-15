# GarlicSMTP — QUICKLAUNCH

> **Documentation target:** Alpha v0.1.5 (Python package version `0.1.5a0`). Planned Git tag: `v0.1.5-alpha`.
> **License:** AGPL-3.0-only; alternative commercial licensing is available by separate agreement. See LICENSE, NOTICE and COMMERCIAL-LICENSE.md.
> **Release readiness:** CONDITIONAL — PRE-RELEASE VALIDATION REQUIRED.
> **Development regression:** 3164 tests passed, including four metadata tests added after the 3160-test internal cybersecurity audit baseline. The audit consolidated 88 primary controls with residual findings; this is not independent certification or native installer qualification.

**Quick guide for installing and starting GarlicSMTP without prior Python knowledge.**

Updated: 10 December 2026. This guide is prepared for the forthcoming release; publication of the tag and validation of distributable artifacts are not established by this document.

## Before you begin

The installation manifest declares profiles for **Ubuntu 24.04, Kali 2026.1, and Debian 13**. The steps below focus on Ubuntu 24.04 Desktop. Native clean-install qualification of the exact Alpha v0.1.5 release remains outstanding. Do not execute the installation steps until the release is published. This guide is for a new installation, not an upgrade of existing data. You need an Internet connection, a regular user account able to authorize installation of system prerequisites, and the official public repository `https://github.com/giulsign/GarlicSMTP.git`.

**Windows:** WSL Ubuntu is a development environment, **not** a native Windows release target. **macOS and other Linux distributions:** no validated installation is claimed here. Kali and Debian use their own declared manifest profiles; this Ubuntu walkthrough is not a guarantee of identical behavior on those systems.

## A. Installing on Ubuntu 24.04 — copy one block at a time

### 1. Open Terminal

On Ubuntu press `Ctrl` + `Alt` + `T`.

### 2. Check Git

```bash
git --version
```

If you see “command not found”, install Git:

```bash
sudo apt-get update
sudo apt-get install git
```

### 3. Clone the repository

Copy the **entire** block. Use the official project repository URL:

```bash
cd ~
git clone https://github.com/giulsign/GarlicSMTP.git GarlicSMTP
cd ~/GarlicSMTP
```

The repository is public and cloning it normally requires no credentials. **After the release has been published, select the release tag** rather than assuming that the default branch points to the same code:

```bash
git fetch --tags
git switch --detach v0.1.5-alpha
```

The detached HEAD state is expected when selecting a tag. If either command fails, stop and retain the error message; do not substitute an arbitrary branch or commit. This procedure selects the tagged source, but does **not** constitute a validated clean-install test or establish that downloadable release packages exist.

### 4. Run the installer

```bash
./install.sh
```

**Important:** do NOT run `sudo ./install.sh`. The installer handles any authorization requests needed for system packages. Do not use `sudo pip` or a global `pip install`. At the `IMAP password:` prompt, enter the IMAP service password, which is separate from the GUI password. Wait for completion and read any errors.

### 5. If required, log out of Ubuntu and log back in

The installer may arrange access to the Tor cookie through the `debian-tor` system group. If the GUI cannot start Tor after installation, **log out of the graphical session completely and log back in**; opening a new terminal alone may not suffice.

### 6. Start GarlicSMTP

Use the **GarlicSMTP** Desktop icon, if present, or run:

```bash
~/.local/share/garlicsmtp/venv/bin/garlicsmtp-gui
```

This path automatically uses the current user's home directory; you do not need to substitute your username.

### 7. First login and basic use

Follow the account setup screen, choose personal credentials and keep the password secure. There is no default password. GUI credentials are separate from the Onion address. The **offline recovery key is implemented**: during initial setup, record it and store it off the device, following the GUI confirmation step. Do not share it or store it alongside your password.

After login, start the services in the interface and check Tor and runtime status. To send, use the compose section and enter the recipient; read incoming messages in **Received** and messages accepted for sending in **Sent**. A message in Sent has not necessarily been delivered to the remote recipient.

### 8. Optional custom Onion HTML presence page

In the GUI preferences, find the Onion presence page settings. To enable a custom page, provide the path to an **existing HTML file**; a blank path or a directory is not valid when the option is enabled. Save the preferences and **restart the relevant service/application** for the change to take effect. The default page remains available when customization is disabled. Do not put passwords, private keys, recovery material or other secrets in a publicly served HTML file. The HTML template in `docs/personalized_html/` is a project example, not a required installation step.

### 9. Optional Onion website and contacts

The optional static website mode supersedes the default/custom presence page when enabled. Select an existing index file and keep its serving directory dedicated to public content; never place private files or backups there. The documented custom-page limit is 256 KiB and the website response-file limit is 2 MiB. Restart the relevant service after saving preferences. The contacts feature allows local names to be associated with canonical `garlicsmtp@<onion-hostname>.onion` addresses; a contact name is not cryptographic proof of identity. Verify peer identity and do not silently replace trust pins.

## B. If a message does not send

1. Check that services and Tor are operational. If necessary, refresh Tor services from the GarlicSMTP panel.
2. Check for queued items. **Retry pending** makes pending messages eligible for an immediate retry; it **does not send directly** or certify delivery. QueueWorker retries on its next tick.
3. If Tor is congested, wait and retry; if the issue persists, try another Internet connection. `Tor ready` means local Tor is available, not that the remote `.onion` peer is reachable.
4. Do not delete databases or Onion identities to “repair” a temporary failure.

GarlicSMTP enforces an SMTP input line limit of **64 KiB** and a total SMTP message limit of **2 MiB (2,097,152 bytes)**. The default separate application attachment limit is **1 MiB (1,048,576 bytes)**. These limits are not a guarantee that every remote peer accepts the same message size.

### Transport verification context (5 November 2026)

The integrated audit records T0–T4 Onion-to-Onion SMTP checks between a WSL2 Ubuntu host and an Ubuntu 24.04 VirtualBox VM, with conventional DNS TCP/UDP port 53 blocked in the test scenarios. T8 additionally applied **temporary** bilateral `nftables` OUTPUT restrictions permitting loopback and traffic from the Tor service user; direct outbound attempts were blocked, SOCKS5/Tor connections succeeded, and Onion SMTP delivery succeeded in both directions. The temporary firewall rules were removed and cleanup checked. These observations apply **only to the tested environments**; they are not an anonymity guarantee, a default installer feature, or a procedure to copy onto an end-user machine. The T8 tests do not establish new attachment, upgrade or installer validation.

## C. Development startup in WSL Ubuntu (not the user installation)

For developers, from a repository **already present with `.venv` already created**:

```bash
cd /mnt/c/garlicsmtp
source .venv/bin/activate
python -m garlicsmtp.gui
```

Development CLI, when needed:

```bash
python -m garlicsmtp.cli
```

Do not substitute `garlicsmtp-gui` for `python -m garlicsmtp.gui` during development: these entry points use different path choices. Development and production may nevertheless share persistent runtime paths; verify the resolved paths before testing and never use real user data for destructive experiments.

## D. Updates, repairs and uninstallation

**Existing installations: stop before running the installer.** The transitions to encrypted private identity keys and to Scrypt N=32768, r=8, p=3 with wrapped-DEK format 0x03 had narrowly authorized compatibility exceptions. A general migration from older formats has not been validated. Preserve protected backups of existing data, credentials, recovery material, trust pins and all identities; obtain a verified upgrade procedure before proceeding. Never treat a clean installation as an upgrade. Reusing an Onion address with newly generated signing or encryption keys may conflict with peer trust pins.

- Do not delete `~/.local/share/garlicsmtp/` or regenerate identities or keys to attempt an update.
- Idempotent reinstallation through `./install.sh` was validated historically; **it is not a password reset command**.
- The source checkout `~/GarlicSMTP` must be preserved during uninstallation. Uninstallation may remove application-owned persistent state, including the Onion identity: examine the options and documentation of the actual repository command first. The historically documented command is `python3 -m install.uninstaller` from the repository root: its confirmation prompt requires `DELETE`, and the operation is destructive to application state, including keys and Onion identities. Inspect the current implementation and make backups before deliberately using it. It does not remove the source checkout.
- Before updating code through Git, verify the branch, remote and working-tree state; do not blindly run `git pull` over local changes.

## E. Quick checks (read-only)

```bash
lsb_release -a
python3 --version
git --version
ls -l ~/.local/share/garlicsmtp/venv/bin/garlicsmtp-gui
```

If any step fails, **stop there** and retain the complete error message. Do not run random commands found online or share passwords, private keys or Tor cookie contents.

**Privacy note:** E2EE in transit and encryption at rest are separate layers. In this baseline the three databases use SQLCipher with a DEK, and attachments use GSAT v1 with ChaCha20-Poly1305. Exported files remain readable; persistent signing and encryption private keys use authenticated encryption. Comprehensive protection of backups, temporary files, exported files and all metadata has not been established.

## Version, unlocking and verification

- **GUI setup:** choose a strong password; record and confirm the offline recovery key and keep it securely off the device.
- **Login:** unlocking is required before GUI construction and receiving services start. Failed unlocking must remain fail-closed.
- **Forgotten password:** use the GUI recovery procedure with the recovery key. Recovery preserves the DEK; do not reinstall or delete persistent state to reset a password.
- **Attachments:** encrypted at rest inside the application store; saved or materialized copies may be readable outside it.
- **Identity continuity:** future updates must preserve signing, encryption and Tor Onion Service identities. Do not assume compatibility with earlier credential or key formats.
- **Verification:** the internal audit concluded with 3160 passing tests; the subsequent metadata regression reported 3164 passing tests. Historical developer/VM delivery and attachment tests and T0–T4/T8 transport experiments remain limited to their recorded environments. No fresh native installation, upgrade or package build was performed for this document.

## Sources and release

Official repository: https://github.com/giulsign/GarlicSMTP.git. The inspected working-tree metadata and reported application output declare `0.1.5a0`; the intended release tag is `v0.1.5-alpha`. Verify publication and the selected source before installation. Declared runtime dependencies are `dnspython>=2.8,<3`, `cryptography>=46,<47`, and `sqlcipher3==0.6.3`. The manifest also requires Tor, Python virtual environments and Tkinter. PySide6 is not a declared runtime dependency. Dependency and artifact checks remain outstanding.

Read SECURITY.md and installation-architecture.md for the security scope, residual findings, compatibility exceptions and installation requirements. Report reproducible failures with the OS version, selected Git revision and redacted diagnostics; never disclose credentials, recovery keys, Tor cookies, private keys or mailbox content.

GarlicSMTP is experimental Alpha software. Do not rely on it as the sole means of safety-critical or high-assurance communication.
