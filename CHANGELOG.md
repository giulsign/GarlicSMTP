# Changelog

This changelog records dated development milestones, documented changes, and experimental verification. Historical statements describe what was known at the time; they are not assertions about the present status of earlier tags or releases. Developer-reported checks and operator-executed experiments are not independent security certification.

## Unreleased — Alpha v0.1.5 (`0.1.5a0`)

**Preparation checkpoint: 10 December 2026.** Planned tag: `v0.1.5-alpha`. This entry records development changes and release preparation, not publication of a tag, GitHub Release or validated distribution artifacts.

### Security and reliability

- Completed the agreed internal cybersecurity audit (19 November–9 December 2026): 88/88 primary controls across SMTP, IMAP, HTTP and nine cross-component areas. Additional IMAP numeric-range review (SEC-IMAP-05) remains open.
- SMTP: bounded concurrent connections to 32, with 30-second inactivity and 300-second absolute session limits; enforced local-recipient authorization and rejected a second RCPT in a single-recipient transaction. Canonical addresses use `garlicsmtp@<onion-hostname>.onion`; explicitly authorized custom addresses are session-scoped and do not permit remote relay.
- IMAP: bounded command lines to 64 KiB, individual and cumulative APPEND literals to 2 MiB, and socket reads to 4096 bytes; limited concurrent connections to 32, inactivity to 30 seconds and sessions to 1800 seconds.
- Onion HTTP: retained loopback-only binding; added 32-connection admission control, 30-second inactivity and 120-second absolute limits, 8 KiB request and individual header limits, 32 KiB cumulative headers and a 2 MiB individual website-file limit. Retained the 256 KiB custom presence-page limit. Hardened request framing, URL/path validation, publication authorization, file confinement and connection cleanup. Website mode requires explicit authorization and is disabled on application startup.
- Credentials: strengthened restrictive file creation, regular-file and JSON validation, fixed-parameter Scrypt hash parsing and strict Base64 decoding. IMAP credential replacement is atomic in the tested path; concurrent reset serialization remains unresolved.
- Cryptography: encrypted persistent X25519 and Ed25519 private identities using authenticated encryption and separate HKDF derivation domains; strengthened private-key persistence and validation. Rejected unusable X25519 public keys in capability parsing and persistent pin store/get operations. Corrected verification of valid E2EE multipart signatures by verifying before replacing the original multipart body with extracted text. No plaintext fallback was identified in the examined failure paths.
- Updated PasswordHasher and AtRestKeyManager to Scrypt N=32768, r=8, p=3, with 16-byte salts and 32-byte output. Introduced wrapped DEK format version `0x03`, retaining its 79-byte size and distinct password/recovery purposes (SEC-KDF-01).
- Tor integration: hardened SOCKS handling and Tor Control complete-line and cumulative reply limits (SEC-SOCKS-04, SEC-TOR-05/SEC-194). No Tor configuration, authentication-cookie generation or circuit-policy changes were made in this audit phase.
- Persistence: made six multiwrite database operations transactional, with rollback tests; corrected case-insensitive local-domain matching in DeliveryStage. No database schema change was introduced by these corrections.
- Outbound SMTP: bounded replies to 256 lines and 512 KiB of normalized UTF-8 content excluding CRLF, retaining the 64 KiB per-line limit. Applied a 300-second SMTP session deadline after SOCKS connection establishment, shared by discovery and delivery. This is not a global delivery deadline.
- Delivery semantics: after successful final DATA acceptance (250), QUIT protocol or socket failures no longer turn acceptance into a failed delivery attempt. Pre-acceptance failures retain existing behavior. Integrated simulated queue tests verify ACK handling. SMTP acceptance does not establish final delivery, reading or exactly-once semantics.
- Reviewed filesystem/attachments, configuration/permissions, logging/privacy and dependencies/supply chain. No permanent corrective code changes were made in those four cross-component phases; residual findings remain documented. No runtime dependency upgrade was performed.

### Compatibility and identity continuity

Two separate, maintainer-authorized one-time compatibility exceptions apply to the raw-to-encrypted private identity transition and the subsequent Scrypt/wrapped-DEK transition. Automatic migration from the affected legacy formats is not established. A fresh installation may be necessary; preserve existing data, recovery material and identities before proceeding. Neither exception authorizes automatic deletion or regeneration of existing identities. Reusing an Onion address with newly generated signing or encryption keys can conflict with existing peer pins. Future updates must preserve identity continuity and intended authentication/recovery behavior under S8 and S9, with explicit review of any required migration.

### Licensing and distribution preparation

- Approved migration from PolyForm Noncommercial 1.0.0 to AGPL-3.0-only for the forthcoming Alpha v0.1.5 distribution, with an alternative commercial licensing option by separate agreement. AGPL-compliant commercial use remains permitted under the public license. Earlier releases retain their applicable historical terms.
- Migrated 453 existing Python license headers and added headers to 20 previously unmarked Python files (473 total, including two untracked tests). Independent comparison against the pre-migration archive verified unchanged source bodies and ASTs; this is a separate verification procedure, not an external audit.
- Updated declared package/application version to `0.1.5a0`, license metadata to `AGPL-3.0-only` and the platform classifier to Linux. Added four packaging metadata regression tests. Packaging and installation from the final artifacts remain pending.
- Revised LICENSE, NOTICE, commercial licensing terms, CLA Version 2.0 (2026), third-party licensing notices and public contribution/security documentation. Third-party notices remain approved subject to outstanding release checks. Final integration and cross-document reconciliation are pending.
- Updated installation guidance and README, including explicit AI-assisted development transparency and the methodological research objective of human-directed, maintainable software development. Rust remains a conditional future research direction, not an ongoing rewrite or committed migration.

### Development verification

| Checkpoint | Passed |
| --- | ---: |
| Contacts baseline / audit start | 2167 |
| SMTP and preliminary hardening | 2227 |
| IMAP | 2269 |
| HTTP | 2573 |
| Authentication | 2706 |
| CRYPTO-01–05 | 2948 |
| Private identity protection | 3026 |
| Final cross-cutting cryptographic checks | 3038 |
| KDF and persistent pin validation | 3050 |
| Tor integration | 3134 |
| Database and persistence | 3142 |
| Audit closure / lifecycle | 3160 |
| License and package metadata preparation | 3164 |

The audit added 993 net collected test cases relative to the 2167 baseline; the subsequent metadata work added four, for a total increase of 997. These counts are not vulnerability counts or coverage percentages. After the header migration, one Tkinter preview visibility test failed in a full run (3159 passed, one failed), then passed in isolation and in its module; a repeat full run passed all 3160 tests without code changes. The cause was not established. The latest reported full regression is 3164 passed. These are development-checkout results, not final artifact qualification.

### Outstanding release checks

- Audit status: **COMPLETED WITH RESIDUAL FINDINGS**. Release readiness: **CONDITIONAL — PRE-RELEASE VALIDATION REQUIRED**.
- Retain the historical Audit 01 and Audit 02 reports for Alpha v0.1.4; Audit 02 contains the final internal assessment and residual-risk register. Do not treat documented, deferred or externally dependent findings as mitigated.
- Reassess external dependency advisories and distribution backports, especially SEC-DEP-01 and SEC-DEP-03; complete third-party artifact/license inventory and provenance checks.
- Complete document reconciliation, legal notice integration, controlled repository cleanup, full diff review, packaging checks and final regression before publication.
- Native Ubuntu 24.04, Debian 13 and Kali 2026.1 qualification, upgrade/identity continuity, real Tor recovery/load, crash durability and independent specialist review remain outstanding. WSL is a development environment, not a deployment target.

### Historical audit checkpoint — 2 December 2026

#### Cryptographic identity protection — 2 December 2026

- Protected persistent X25519 encryption and Ed25519 signing private keys using ChaCha20-Poly1305 authenticated encryption and separate HKDF-SHA256-derived keys from the existing 32-byte DEK.
- Introduced a versioned 61-byte encrypted identity format, replacing the previous 32-byte raw private-key format.
- Strengthened private-key file validation, filesystem permissions, atomic replacement and temporary-file resource handling.
- Verified rejection of invalid, corrupted and incorrectly encrypted identity files without silently replacing existing keys.
- Verified identity continuity across application reconstruction and account recovery, without changing the existing password or recovery-key workflows.
- Recorded permanent identity-continuity and functional-preservation requirements in `docs/installation-architecture.md` (S8 and S9).

#### Compatibility notice

The transition from legacy raw private-key files to the encrypted identity format may require a fresh installation. No automatic legacy identity migration is provided.

This is a one-time compatibility exception authorized by the project maintainer. It does not authorize automatic deletion of existing identities or user data.

All subsequent Alpha updates must preserve existing cryptographic identities and provide compatible migration procedures whenever persistent formats change.

#### Development validation

- Full development regression: 3,026 tests passed.
- CRYPTO-06: 78 additional tests passed.
- No new runtime dependencies.

These results apply to the development checkout and do not establish validation of a published release, cross-version upgrade procedure or independent security certification.

## Alpha v0.1.4 — Contacts development milestone, 19 November 2026

- Completed contacts management and Compose integration, including contact selection and case-insensitive search by name or Onion address.
- Displayed known contact names in Compose, Received and Sent views while preserving the original addresses and message metadata.
- Recorded contacts integration commits `b59eaf1` and `2a9efe5`; the latter is the documented milestone baseline. Manual GUI checks were reported successful and the full development regression reported 2167 passed (141 focused Contacts/Compose cases).
- This is a development milestone, not confirmation of a separately published v0.1.4 tag or packaged release. Subsequent security hardening is recorded above under the forthcoming v0.1.5 entry.

## v0.1.3 — Historical tagged baseline, 7 November 2026

- Added Onion static website hosting and GUI configuration alongside the existing presence-page functionality.
- The historical Git verification recorded tag `v0.1.3` resolving to commit `df0e29eff1f5c162387954756181a330e075f418`. This does not independently establish a packaged GitHub Release or final native-platform qualification.

## v0.1.2-alpha (`0.1.2a0`) — Tagged Alpha baseline, 5 November 2026

**Version and source status:** `pyproject.toml` and `garlicsmtp/__init__.py` declare `0.1.2a0`. The project maintainer confirms that source consolidation is complete and the `v0.1.2-alpha` Git tag exists on GitHub. These are maintainer confirmations, not an independent inspection of the tagged tree. A Git tag does **not** by itself establish that a GitHub Release, validated wheel, or source-distribution artifact has been published.

### Security and reliability changes recorded during release preparation

- Enforced an SMTP input-line limit of **64 KiB** and total SMTP message DATA limit of **2 MiB (2,097,152 bytes)**; the separate attachment limit remains **1 MiB (1,048,576 bytes)**.
- Restricted configurable SMTP and IMAP listeners to loopback addresses, including the `127.0.0.x` range.
- Improved socket, connection, and thread lifecycle cleanup in TCP, SOCKS5, text transport, SMTP transport, and SMTP/IMAP startup/shutdown paths. These changes do not establish that every historical lifecycle concern has been closed.
- Improved queue handling of unexpected delivery exceptions with retry/backoff behavior.
- Moved installer IMAP-password validation ahead of avoidable installation side effects.
- Strengthened test assertions and addressed duplicate/shadowed pytest definitions identified in the October static review.

### Development checks and documentation

- **1,993 tests passed** in the reported full `python -m pytest -q` development regression following the recorded changes. This is a development result, not a verified run against a packaged or tagged distribution.
- Reviewed logging privacy, SQLCipher queue transaction recovery, IMAP authentication/session state, and incomplete SMTP DATA handling on EOF. The review recorded no additional change required for those specific inspected paths; it was not an exhaustive security assessment.
- Reviewed installed third-party Python dependency metadata and license material. The development environment reported `dnspython 2.8.0`, `cryptography 46.0.7`, `sqlcipher3 0.6.3`, `cffi 2.1.1`, and `pycparser 3.0`. These observations are not a verified inventory of the eventual distribution or every native component.
- The installation manifest was documented as declaring **Ubuntu 24.04**, **Kali 2026.1**, and **Debian 13** profiles. This is not evidence of a fresh clean installation from the exact tagged artifacts on all three platforms.
- Updated the documentation and audit record for the `v0.1.2-alpha` baseline, while retaining the revision boundaries of earlier findings.

### Experimental Tor/SMTP verification — 5 November 2026

The [integrated audit and operational report](docs/GarlicSMTP_Integrated_Audit_2026-11-05_T8.md) records operator-executed experiments on WSL2 Ubuntu and an Ubuntu 24.04 VirtualBox VM:

- **T0–T4:** bidirectional Onion-to-Onion SMTP messaging succeeded in the tested scenarios, including conventional DNS TCP/UDP port 53 filtering and isolated Tor bootstrap checks.
- **T8:** bidirectional Onion-to-Onion SMTP messaging succeeded while temporary `nftables` OUTPUT filtering was active on both hosts. Direct outbound connection failures were observed, as were successful local Tor SOCKS5 handshakes and SOCKS CONNECT operations. The temporary filtering table was removed on both hosts after testing.

**Evidence boundary:** these tests support operational feasibility in the two tested environments. They do not demonstrate universal absence of DNS or network leaks, complete isolation of all network paths, guaranteed anonymity, resilience to every Tor outage, or a professional security certification. The exact tested source commit and reproducible artifact hashes were not recorded as part of the experiment.

### Validation and publication boundaries

The following activities are **not established by the available documentary record** and must not be described as completed merely because the Git tag exists:

- Publication and validation of a GitHub Release with fresh `0.1.2a0` wheel/source-distribution artifacts, bundled notices, and native-component inventory.
- Clean-install qualification and any supported upgrade/migration procedure against the exact tagged artifacts on every declared Linux profile.
- A comprehensive backup/restore or legacy plaintext-data migration procedure.
- An independent professional security or cryptographic audit.
- Issue-specific closure of all historical static-audit findings. In particular, the October audit's **A-14** SQLite IMAP UID monotonicity finding and **D-09** Ubuntu manifest finding concern earlier reviewed revisions; the later documentation does not establish release-specific closure of both. Their historical status must not be mistaken for proof that the same defects exist in the current tag.

## v0.1.1-alpha (`0.1.1a0`) — Development checkpoint, 25 October 2026

**Historical status:** At this checkpoint, release publication and distribution artifacts had not been independently confirmed. The subsequent 27 October static review observed a **local** `v0.1.1-alpha` tag at commit `f8ad5eeb72c626302ec373f8943ed0d21f06b441`; that observation did not independently verify GitHub publication. Development commit `8faf1c6` was another reviewed reference point, not itself a release tag.

### Changed and fixed

- Added configurable optional custom HTML for an Onion HTTP presence page, with GUI preferences and configuration support.
- Validated the custom HTML path when the page is enabled: it must be nonempty and refer to a file, not a directory. Relevant settings take effect after restart.
- Updated English-language GUI preferences for the optional Onion page.
- Updated package/application version declarations to `0.1.1a0` **at that historical checkpoint**; these were subsequently superseded by `0.1.2a0`.

### Historical validation

- **1,974 tests passed** in the WSL development environment (`python -m pytest -q`, reported duration 135.21 seconds); `git diff --check` passed.
- The Ubuntu 22.04 VM GUI was checked during development. Ubuntu 22.04 was not thereby added to the declared Ubuntu 24.04 installation profile.
- The installed `sqlcipher3==0.6.3` module reported SQLCipher `4.12.0 community` and SQLite `3.51.1`; this was an environment observation, not a full binary/security audit.

At the time of this checkpoint, fresh release packaging, clean-install/upgrade validation, complete third-party component inventory, and the historical CLI `start`/DEK behavior still required release-specific verification. These are historical observations, not a current GitHub status report.

## v0.1.0-alpha.1 — First Alpha baseline (19 October 2026)

**Historical baseline source commit:** `9bfc2f7`. At the time this entry was recorded, creation/publication of the corresponding tag and GitHub Release had not been confirmed. No current publication claim is inferred from that historical note.

### Added and consolidated

- Tkinter desktop GUI with account setup, authentication, composition, and separate Received and Sent views.
- Bidirectional Tor Onion SMTP messaging, Ed25519 signature verification, X25519-based peer-key trust/pinning, and encrypted messaging paths.
- SQLCipher protection for Received, Sent, and Queue databases using a password-unlocked data-encryption key (DEK).
- GSAT v1 authenticated encrypted attachment storage, including metadata.
- Offline application password recovery and DEK rewrapping/key-rotation flows.
- GUI background sending and improved pipeline diagnostics.

### Historical validation and limitations

- **1,844 development tests passed** in the then-reported complete suite.
- Developer and Ubuntu VM self-send and bidirectional messaging were reported successful, including attachments.
- Selected read-only checks found no plaintext SQLite header in the three application databases and observed GSAT v1 attachment format.
- The CLI `start` path without a DEK failed closed at that baseline; this was a functional limitation, not evidence of plaintext access. Its later status is not established here.
- No independent professional security audit, verified legacy-data migration, or fresh release-artifact installation qualification was claimed.

## v0.0.1-alpha — Historical development baseline

- Initial project structure and Python package definition.
- Early development milestone, distinct from `v0.1.0-alpha.1`.
