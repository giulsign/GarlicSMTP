# GarlicSMTP — Installation Architecture — Alpha v0.1.5

**Document status:** release-candidate architecture; 10 December 2026. **Proposed tag:** `v0.1.5-alpha` (creation and publication not confirmed).

## 1. Scope, source hierarchy and release state

This specification consolidates the preceding installation architecture, Development Book 15, the internal cybersecurity audit reports 01 and 02, and the December release-preparation evidence. Historical requirements remain authoritative; newer verified implementation evidence supersedes earlier implementation status. No installer was executed for this revision.

- **Candidate:** Alpha v0.1.5; source and packaging version `0.1.5a0`; public license `AGPL-3.0-only`, with alternative commercial licensing described in `COMMERCIAL-LICENSE.md`. Legal integration and artifact verification remain release gates. Earlier releases retain their applicable licenses.
- **Development validation:** 3160 tests passed at audit closure; 3164 passed after four additional metadata checks. The agreed internal audit completed 88 primary controls with residual findings. Neither result constitutes independent certification or final artifact qualification.
- **Historical checkpoint:** commit `9bfc2f7`, 1844 passed and developer-to-Ubuntu-VM SMTP/attachment exchange; subsequent Debian 13 installation evidence is also historical.
- **Declared installation profiles:** Ubuntu 24.04, Kali 2026.1 and Debian 13, confirmed in the current manifest. Native clean-install and upgrade qualification for the final candidate remains outstanding. WSL2 Ubuntu is a development environment only; Windows is not a deployment target.

## 2. Installation ownership and flow

The installer is infrastructure; it must not reproduce application responsibilities or change tested runtime behavior without a documented requirement and tests. `install/manifest.toml`, `pyproject.toml`, generated installer components and `ApplicationPaths.for_user()` must be reconciled before a release.

```text
CHECK → SYSTEM PREREQUISITES → PYTHON → ISOLATED VENV
      → INSTALL DEPENDENCIES → VERIFY ENVIRONMENT
      → FIRST-RUN SETUP → VERIFY GARLICSMTP → COMPLETE
```

Run `./install.sh` from the repository root as a **normal user**. Never use `sudo ./install.sh`, `sudo pip`, global `pip install`, `pip --user`, or `--break-system-packages`. System package installation may request authorization; the runtime and its persistent state must remain owned by the ordinary user. Detect before modifying; preserve an existing compatible installation. No `curl | sh` or implicit remote execution.

Production entry point: `~/.local/share/garlicsmtp/venv/bin/garlicsmtp-gui` (or installed desktop launcher). Development entry point from the existing checkout and active `.venv`: `python -m garlicsmtp.gui`. These are distinct launch procedures. Do not assume that a development launch isolates persistent state: the audit identified shared runtime paths in development and production contexts. Verify resolved paths before testing. Current GUI is **Tkinter**, not PySide6/Qt. A complete graphical logout/login may be necessary after adding the user to `debian-tor`.

## 3. Versioned runtime and dependency boundary

Python **>=3.12** and a dedicated virtual environment. The reported `pyproject.toml` runtime requirements are `dnspython>=2.8,<3`, `cryptography>=46,<47`, and `sqlcipher3==0.6.3`; setuptools >=77 is a build dependency. PySide6 in a developer virtual environment is **not** a GarlicSMTP runtime dependency. Confirm actual install/build behavior on the target VM rather than treating dependency metadata alone as packaging evidence.

The manifest requires Tor, python3-venv and python3-tk for each declared profile, using apt-get, sudo for system prerequisites and /usr/bin/python3. Tor is a system prerequisite. Tor Control is local (`127.0.0.1:9051` in the documented configuration), with **SAFECOOKIE** using the cookie advertised by the active Tor instance. GarlicSMTP manages its Onion Service lifecycle; it must preserve the real Onion identity and derive the canonical mail identity from that hostname. `test.onion` is not a deployed identity. GUI, IMAP authentication and Onion identities are separate concepts.

## 4. Persistent layout and ownership

`ApplicationPaths.for_user()` is authoritative. The documented installation root is `~/.local/share/garlicsmtp/`. Read-only source searches confirmed the `ApplicationPaths` definitions for the credentials, Received/Sent/Queue databases, and attachments; they did not independently validate the complete resolved directory layout or a fresh installation:

| Path | Purpose / boundary |
|---|---|
| `venv/` | Isolated installed Python environment |
| `config/settings.toml` | Runtime configuration; preserve existing user settings |
| `state/account-credentials.json` | GUI account credentials, recovery and wrapped-key state as implemented; restrictive permissions |
| `data/mailboxes.db` | Received message store, SQLCipher |
| `data/sent.db` | Sent message store, SQLCipher |
| `state/queue.db` | Delivery queue, SQLCipher |
| `data/attachments/` | Encrypted attachment store (GSAT v1) |

The table is **not an exhaustive file manifest**. Identity files, private keys, trust pins and Tor state are managed by their responsible components; inspect the actual paths and installer source before changing them. Existing state must never be silently overwritten or regenerated. Software installation, upgrade, repair, password recovery, migration and uninstall are separate operations.

## 5. Cryptographic unlock and at-rest storage

The implemented design uses an independent **32-byte DEK**, password-based wrapping and offline recovery-key wrapping. The GUI must unlock before constructing encrypted stores and starting receive services; failed unlock is fail-closed. Offline recovery changes the application password without regenerating the DEK. Preserve the recovery key outside the device; it is not a routine alternate login.

The documented `connect_encrypted_sqlite(path, *, dek)` validates the 32-byte DEK, checks SQLCipher availability via `PRAGMA cipher_version`, sets the key and verifies the database by querying `sqlite_master`. `SQLiteMessageStoreBackend` and `SQLiteQueueBackend` use this boundary; Received, Sent and Queue require the DEK. The DEK-less CLI `start` path is reported to fail closed. This does **not** establish complete coverage of every future entry point.

GSAT v1 attachment storage uses a `GSAT` versioned header, a 12-byte nonce, HKDF-SHA256-derived subkey and ChaCha20-Poly1305 authenticated encryption of content and JSON metadata, with contextual AAD. Legacy plaintext attachment files are rejected by the encrypted read path. Explicit exports are plaintext at their destination. SQLCipher database headers and GSAT markers observed on developer/VM machines are useful checks, **not an independent cryptographic audit**.

Persistent signing and encryption private keys now use authenticated encryption with separate HKDF derivation domains. The audit records 61-byte encrypted identity containers and a 79-byte wrapped-DEK container. PasswordHasher and AtRestKeyManager use Scrypt N=32768, r=8, p=3, 16-byte salt and 32-byte output. Wrapped-DEK format version is 0x03; password and recovery wrapping use distinct purpose identifiers. Strict format validation precedes expensive derivation. These parameters supersede the earlier N=16384, p=1 baseline.

The encryption boundary does not establish universal protection for backups, temporary files, SQLite WAL/SHM/journals, exported attachments, plaintext materialization caches or pre-existing plaintext archives. Do not claim full S1–S7 compliance without dedicated evidence.

## 6. Optional Onion HTTP service

The Alpha implementation includes a configurable Onion HTTP presence page and an optional static website mode, with GUI preferences validation. Website mode supersedes the presence/custom-page mode when enabled. The audit records a 256 KiB custom-page limit and a 2 MiB website response-file limit. Local configuration and filesystem trust boundaries remain relevant; do not expose sensitive files. The HTTP page is a distinct service from Onion SMTP/IMAP; changing its configuration must not regenerate or replace mail/Onion identities. Validate configuration through the GUI and apply changes by restarting the relevant services as required by the implementation. Treat custom HTML as untrusted content and avoid publishing private information. Verify the current service module, preferences code, and tests before modifying implementation or declaring specific binding/path details.

## 7. Verification, release gates and safe operations

| Gate | Current evidence | Remaining work |
|---|---|---|
| Development tests | 3160 at audit closure; 3164 after metadata reconciliation | Repeat on exact final candidate |
| Transport and attachments | Historical developer/VM exchanges and simulated protocol tests | Native and real Tor end-to-end checks; load and interruption coverage |
| SQLCipher / GSAT | Historical header checks and regression evidence | Crash, sidecar, backup and recovery qualification |
| Installer and dependencies | Three declared Linux profiles; historical Debian 13 installation | Fresh native installation and upgrade validation; dependency advisories and provenance |
| Migration | Two limited compatibility exceptions described below | Preserve identities and data; validate future migrations and rollback |
| Release | Source metadata aligned to 0.1.5a0 and AGPL-3.0-only | Integrate legal documents; inspect wheel/sdist and installed metadata; verify tag before publication |

The audit records outstanding external dependency assessments, including Tor and pip, and monitoring of other dependency findings. Declared version ranges are not a reproducible lockfile. Local RECORD integrity checks are not proof of upstream authenticity. See the audit report 02 and THIRD_PARTY_LICENSES.md for the release checks.

Never test migration or destructive repair on real user databases or Onion identities. Never run `git add .`, reset/clean a working tree or create tags/commits implicitly. Inspect real source and tests before any implementation change; use focused regression, full suite and VM tests as applicable. The uninstaller source contains a literal `DELETE` confirmation check and a recursive-removal operation. Treat uninstall as **potentially irreversible destruction of application data and Onion identities**; review its exact removal targets in source before execution. It is not a password reset. The historical documentation describes invoking it with `python3 -m install.uninstaller` from the checkout root, but that invocation was not executed during this review.

## 8. Architectural requirements and continuity

**P1–P46** are the original September installation principles; **S1–S7** were added later and do not renumber or override the P principles. The index below preserves all original identifiers and names. For the full original normative paragraphs and historical checkpoints, retain the supplied September–October architecture source documents as the immutable historical record; this edition is the consolidated current specification, **not a verbatim replacement for that archive**.

### P1–P46 — original principle identifiers and names

- **P1 — Mandatory isolated virtual environment**
- **P2 — GarlicSMTP never runs as root**
- **P3 — Detect before modifying**
- **P4 — Bootstrap is idempotent**
- **P5 — Installation is phased and verifiable**
- **P6 — Deterministic versions and dependencies**
- **P7 — No implicit remote script execution**
- **P8 — Installation manifest as a source of release truth**
- **P9 — Detect project/installer divergence**
- **P10 — Installer is generated**
- **P11 — Contemporaneous versioned documentation**
- **P12 — Upgrade is not reinstall**
- **P13 — Software and persistent state are separated**
- **P14 — Persistent state belongs to the runtime user**
- **P15 — Restrictive secret permissions**
- **P16 — ApplicationPaths.for_user() is authoritative for V1**
- **P17 — No persistent writes outside declared layout**
- **P18 — Persistent layout changes are migrations**
- **P19 — First-run is determined from real state**
- **P20 — No default or shared secrets**
- **P21 — Cryptographic secrets are generated by their responsible components**
- **P22 — Creation is not regeneration**
- **P23 — Generated configuration is minimal**
- **P24 — Existing configuration is not silently overwritten**
- **P25 — First-run is resumable**
- **P26 — Persistent local IMAP credentials**
- **P27 — Passwords use a dedicated password-hashing scheme**
- **P28 — Credential state is separate from settings.toml**
- **P29 — Credentials are created once**
- **P30 — Password reset is not reinstall**
- **P31 — Authentication remains separate from IMAP protocol logic**
- **P32 — Onion Service is the network-identity authority**
- **P33 — Canonical V1 mail address derives from the real Onion hostname**
- **P34 — test.onion is not an installed identity**
- **P35 — Onion identity is persistent**
- **P36 — GUI sender remains backend-derived**
- **P37 — IMAP authentication identity and Onion identity are distinct**
- **P38 — First-run verifies the real Onion identity**
- **P39 — Tor is a system prerequisite**
- **P40 — GarlicSMTP owns the Onion Service lifecycle**
- **P41 — Tor Control remains local**
- **P42 — SAFECOOKIE is mandatory**
- **P43 — Tor's advertised cookie is authoritative**
- **P44 — SAFECOOKIE access without root runtime**
- **P45 — Detect Tor state before modifying it**
- **P46 — First-run performs end-to-end Tor verification**

### S1–S7 — subsequent requirements

- **S1 — Complete at-rest coverage:** Protect database contents, metadata, SQLite sidecars, temporary files and backups, including crash scenarios.
- **S2 — Key hierarchy:** An independent 32-byte DEK is wrapped by password and recovery-derived keys; secrets must not be stored in plaintext.
- **S3 — Offline recovery:** Recovery key is generated, confirmed and stored offline; password reset preserves the DEK, key rotation invalidates the old recovery key.
- **S4 — Continuity and migration:** Preserve mail, attachments, signing and encryption keys, trust pins and Onion identity during migrations; no developer bypass.
- **S5 — Unlock and lifecycle:** Unlock before receiving; close receiving services on GUI shutdown; CLI and bootstrap must not bypass the DEK.
- **S6 — End-to-end security verification:** Validate real receive, close, encrypted database copy, restart, offline recovery and preserved identities.
- **S7 — Packaging:** Validate SQLCipher dependency/build/installation on Ubuntu 24.04, including clean install and upgrade.

### S8–S9 — additional continuity and hardening requirements

- **S8 — Identity continuity across updates:** Starting with the Alpha baseline that introduces authenticated encryption of persistent signing and encryption private keys, every subsequent software update must preserve the existing signing identity, encryption identity and Tor Onion Service identity. Future changes to persistent cryptographic formats must provide a compatible migration path and verify identity continuity before release. An update must not silently delete, replace or regenerate existing identities.

- **S9 — Functional preservation during security hardening:** Security hardening must preserve the intended application behavior, including account authentication, password management, recovery-key management and account recovery. Any necessary change to intended functional behavior must be explicitly justified, reviewed and approved by the project maintainer before implementation.

### One-time compatibility exception — 2 December 2026

The project maintainer has authorized a fresh installation for the transition from legacy raw signing and encryption private-key files to the new authenticated encrypted format.

This exception is limited to this specific transition. It does not authorize automatic deletion of existing installations, identities or user data.

The new encrypted identity format establishes the compatibility baseline for subsequent Alpha updates. Future updates must comply with S4 and S8.

The existing password and recovery-key workflows remain unchanged. Account recovery must preserve the original DEK and the corresponding cryptographic identities.

Development regression reported on 2 December 2026: 3,026 tests passed, including identity persistence across application reconstruction and account recovery. This result does not establish a validated cross-version upgrade procedure, clean-install qualification or independent security certification.

### Separate one-time compatibility exception — December 2026 KDF transition

The maintainer separately authorized a fresh-install exception for the change in persistent Scrypt parameters and wrapped-DEK format. The audit records this decision and a backed-up local WSL reset. It is not a general upgrade procedure, and does not authorize automatic deletion or regeneration of user state. Reusing an Onion address with new signing or encryption keys can conflict with existing peer trust pins; never silently replace those pins. Both exceptions are narrowly scoped and do not waive S4, S8 or S9 for future updates.

## 9. Document control and future development

Historical source documents remain unchanged. This revision preserves the original P1–P46 and S1–S9 requirements and distinguishes them from achieved implementation status. Evidence includes the previous installation architecture, Cybersecurity Audit 02 (9 December 2026), current manifest and packaging metadata inspection, and reported regression results of 10 December 2026. The current review did not execute a native installation, uninstaller, upgrade or package build. Resolved paths, exact uninstall targets, CLI bootstrap behavior, dependency notices and final artifacts remain subject to release validation. Audit status: COMPLETED WITH RESIDUAL FINDINGS. Release readiness: CONDITIONAL — PRE-RELEASE VALIDATION REQUIRED.

GarlicSMTP remains implemented in Python. Depending on maturity, adoption, available resources and technical requirements, a future implementation of core components in Rust or another suitable systems language may be considered. Python is expected to remain a reference and rapid-prototyping environment. This is not an approved schedule, committed migration plan or ongoing rewrite. Any transition requires explicit approval, preservation of architectural requirements and independent functional and security validation.
