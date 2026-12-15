# GarlicSMTP — Installation Architecture — v0.1.2-alpha

**Document status:** consolidated release-candidate architecture; 29 October 2026. **Proposed release:** `v0.1.2-alpha` (tag and publication not yet confirmed).

## 1. Scope, source hierarchy and release state

This is the **current architecture and release-readiness specification**, not evidence that an installer was executed during this documentation update. Sources: the four supplied architecture documents (historical baseline dated 6 September; updates 8, 13, 18 and 19 October 2026), and subsequent development checkpoints, the completed internal audit, the current installation manifest, and targeted read-only repository searches for the `v0.1.2-alpha` candidate. Where historical statements conflict, the newer dated implementation evidence takes precedence **only for implementation status**, not for the original requirements.

- **Candidate:** proposed Git tag `v0.1.2-alpha` (not confirmed as created or released). `pyproject.toml` still declares `0.1.1a0`; version metadata must be aligned before building release artifacts.
- **Development validation:** **1,993 tests passed** during the internal audit. This does not establish a frozen release commit, independent audit, or reproducible release build.
- **Historical checkpoint:** commit `9bfc2f7`, 1,844 passed and developer ↔ Ubuntu VM SMTP/attachment exchange. Those checks are not a fresh installer qualification for `v0.1.2-alpha`.
- **Declared installation profiles:** Ubuntu 24.04, Kali 2026.1, and Debian 13, as specified in `install/manifest.toml`. Debian 13 installation was verified during development; this does not establish fresh clean-install or upgrade validation for the final release artifacts on all three platforms. Historical Ubuntu 22.04 GUI VM observations do not add a declared profile. WSL is a development environment, not a native Windows release target.

## 2. Installation ownership and flow

The installer is infrastructure; it must not reproduce application responsibilities or change tested runtime behavior without a documented requirement and tests. `install/manifest.toml`, `pyproject.toml`, generated installer components and `ApplicationPaths.for_user()` must be reconciled before a release.

```text
CHECK → SYSTEM PREREQUISITES → PYTHON → ISOLATED VENV
      → INSTALL DEPENDENCIES → VERIFY ENVIRONMENT
      → FIRST-RUN SETUP → VERIFY GARLICSMTP → COMPLETE
```

Run `./install.sh` from the repository root as a **normal user**. Never use `sudo ./install.sh`, `sudo pip`, global `pip install`, `pip --user`, or `--break-system-packages`. System package installation may request authorization; the runtime and its persistent state must remain owned by the ordinary user. Detect before modifying; preserve an existing compatible installation. No `curl | sh` or implicit remote execution.

Production entry point: `~/.local/share/garlicsmtp/venv/bin/garlicsmtp-gui` (or installed desktop launcher). Development entry point from the existing checkout and active `.venv`: `python -m garlicsmtp.gui`. These use different path/configuration contexts and must not be conflated. Current GUI is **Tkinter**, not PySide6/Qt. A complete graphical logout/login may be necessary after adding the user to `debian-tor`.

## 3. Versioned runtime and dependency boundary

Python **>=3.12** and a dedicated virtual environment. The reported `pyproject.toml` runtime requirements are `dnspython>=2.8,<3`, `cryptography>=46,<47`, and `sqlcipher3==0.6.3`; setuptools >=77 is a build dependency. PySide6 in a developer virtual environment is **not** a GarlicSMTP runtime dependency. Confirm actual install/build behavior on the target VM rather than treating dependency metadata alone as packaging evidence.

Tor is a system prerequisite. Tor Control is local (`127.0.0.1:9051` in the documented configuration), with **SAFECOOKIE** using the cookie advertised by the active Tor instance. GarlicSMTP manages its Onion Service lifecycle; it must preserve the real Onion identity and derive the canonical mail identity from that hostname. `test.onion` is not a deployed identity. GUI, IMAP authentication and Onion identities are separate concepts.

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

The encryption boundary does not establish universal protection for backups, temporary files, SQLite WAL/SHM/journals, exported attachments, private keys or pre-existing plaintext archives. Do not claim full S1–S7 compliance without dedicated evidence.

## 6. Optional Onion HTML page

The existing Alpha implementation includes a configurable Onion HTTP presence page, with GUI preferences validation. The HTTP page is a distinct service from Onion SMTP/IMAP; changing its configuration must not regenerate or replace mail/Onion identities. Validate configuration through the GUI and apply changes by restarting the relevant services as required by the implementation. Treat custom HTML as untrusted content and avoid publishing private information. Verify the current service module, preferences code, and tests before modifying implementation or declaring specific binding/path details.

## 7. Verification, release gates and safe operations

| Gate | Current evidence | Remaining work |
|---|---|---|
| Development tests | 1,993 passed during the internal audit | Repeat on the exact release candidate after changes |
| Transport and attachments | Historical developer ↔ VM tests | Repeat if the candidate changes relevant behavior |
| SQLCipher / GSAT | Historical read-only headers and attachment checks | Full target-platform, recovery and crash/backup coverage |
| Installer and dependencies | Manifest declares Ubuntu 24.04, Kali 2026.1 and Debian 13; Debian 13 installation verified during development | **Fresh clean install and upgrade from final `v0.1.2-alpha` artifacts not established across all declared profiles** |
| Migration | No validated plaintext-to-encrypted migration | Explicit safe migration plan, backups and rollback testing |
| Release | `pyproject.toml` still declares `0.1.1a0`; existing `dist/` files are historical `0.1.0a0` artifacts | Align version metadata, inspect new artifacts, verify tag and publish only by explicit decision |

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

## 9. Document control

Historical source documents are retained unchanged. This revision incorporates the supplied `pyproject.toml`, `requirements.txt`, and `install/manifest.toml`, the reported 1,993-test internal audit, and targeted read-only searches of `garlicsmtp/` and `install/` for persistent paths, desktop launcher, Tor group, and uninstaller confirmation. These searches are not a complete code review or execution of the installer/uninstaller. Before promotion, verify the resolved paths, exact uninstall targets, current CLI bootstrap behavior, version metadata, native dependency notices, and final release artifacts. No new VM installation or migration test was performed for this document.
