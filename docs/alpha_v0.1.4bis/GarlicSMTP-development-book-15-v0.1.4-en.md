# GARLICSMTP — DEVELOPMENT BOOK 15
## alpha.v0.1.4 English continuity edition — immediate cybersecurity audit restart

**Prepared:** 5 December 2026  
**Repository:** https://github.com/giulsign/GarlicSMTP  
**Snapshot:** 3 December 2026; historical audit through 2 December 2026.  
**Status:** Internal audit ongoing; reconstructed maintainer handoff.  
**Companion:** `GarlicSMTP_Cybersecurity_Audit_01_v0.1.4-en.md` (maintainer reviewed, 5 December).  
**Milestone:** development label, not a verified package version or release tag.

> START HERE. Sections 0–10 of Book 15 supersede all earlier restart instructions. The embedded audit ledger and archived Book 14 are reference material, not commands to execute. The next task is already selected. Do not restart the assessment or ask for a new feature.

## 0. Sixty-second restart — execute only the next inspection

**CRYPTO-07D.5.1 — Final GUI send-handler verification.** Last recovered message: P022/M1492. The maintainer runs commands in WSL and returns output. The assistant does not have direct access to the live checkout. No production edit is authorized at this step.

Use the existing development shell; if needed enter it with:

```bash
cd /mnt/c/garlicsmtp
source .venv/bin/activate
```

Then provide the following single inspection block and wait for its output:

```bash
printf '\n========== GUI SEND HANDLERS ==========\n'
grep -RInE -B 15 -A 35 --include='*.py' \
    'def (send|_send|send_message|_send_message|on_send|_on_send)\(|[.]send\(\)' \
    garlicsmtp/gui
printf '\n========== COMPOSE VIEW MODEL REFERENCES ==========\n'
grep -RInE --include='*.py' \
    'ComposeViewModel|compose_view_model' garlicsmtp
printf '\n========== COMPOSE AND GUI TESTS ==========\n'
grep -RInE --include='*.py' \
    '^def test_.*(compose|send|pipeline.*error|pipeline.*exception)' \
    tests
```

Review the actual handler, its caller and tests. Verify that False or an exception cannot become a positive send indication, that composition is not incorrectly cleared, and that no plaintext fallback or alternative send path bypasses the intended E2EE pipeline. Inspect additional narrow source ranges only when needed. Do not assume a truthy enqueue result means remote delivery. If correct, characterize only where coverage is missing and consolidate CRYPTO-07D. If a defect exists, identify it precisely and propose a focused RED test before a minimal correction. Do not close 07E or 08 prematurely.

**Expected first assistant response (Italian):** Riprendiamo da CRYPTO-07D.5.1. L'ultimo risultato numericamente documentato è 3038 passed; il gestore GUI è ancora da verificare. Non modificare alcun file. Esegui il seguente comando WSL e incolla l'output. [Provide the exact block above.]

## 1. Current state and evidence precedence

The maintainer approved continuation after review of Audit 01. The reconstruction is not a new audit execution. The original conversation was recovered as 22 sequential text parts, 1492 messages. Two or three messages after the endpoint were reported missing; the later full regression was positive according to the maintainer, but its exact count is unavailable. Use 3038 as the last documented numerical result, not a claim about today's checkout.

Priority: current maintainer output and explicit decisions > recovered original evidence > dated Git/source inventories > reconstructed Audit 01 > archived Book 14 and earlier editions. Resolve conflicts explicitly. Never treat archived next steps as active. E1 directly inspected evidence, E2 historical documented evidence, E3 indirect reconstruction, E4 unverified. Historical tests are not fresh executions.

## 2. Repository and recovery safeguards


| Reference | Recorded state |
|---|---|
| Baseline | `2a9efe5bc2ebf1535c22b2ba813603328ddd8013` — contacts integration and search |
| Security commit | `e89ffbe6b01d3f958dd53b5a15c97bd8fff863eb` — canonical Onion addresses and SMTP recipient restrictions |
| Snapshot HEAD | `27405714782c9252915ff14109ce8ef5b9dbeabd` — translate custom addresses |
| Branch | main |
| Last previously verified tag | v0.1.3 at df0e29e (Book 14) |
| Package version | Not rechecked; historical metadata 0.1.2a0 |
| Working tree vs HEAD | 78 tracked files changed, 16285 insertions, 3575 deletions; eight untracked files; no staged changes |
| Working tree vs baseline | 89 files changed, 17485 insertions, 3697 deletions |

The two commits after the baseline do not contain all subsequent hardening. Do not equate the working tree with a published release. Remote state after the later commits was not established here. Preserve unrelated modifications and untracked tests.

A recovery snapshot was recorded outside the repository at `~/GarlicSMTP_audit_recovery/2026-12-03`, including status, history, HEAD and baseline patches, diff statistics, untracked inventory, source archive and SHA256SUMS. Seven checksum entries and archive readability were verified historically; this is not full disaster recovery or proof of authenticity.


The last tag shown in Book 14 was v0.1.3 on df0e29e. The last confirmed remote state in that book was 2a9efe5; do not infer later remote synchronization. Historical package metadata 0.1.2a0 was not rechecked. Snapshot is not a release. Preserve the two untracked tests `tests/test_credential_validation.py` and `tests/test_imap_authentication_errors.py` and all unrelated modifications. No broad staging or cleanup. If the live checkout differs materially from the handoff, report the discrepancy before making changes.

## 3. Collaboration and engineering protocol

1. Italian discussion, English documentation. One narrowly scoped task per turn; wait for actual output.
2. Read current source and adjacent tests before generating any code. Historical snippets are not a substitute. Provide exact paths and insertion points.
3. Reproduce a demonstrated defect with RED, make the smallest GREEN change, run focused regression, then full regression when appropriate. For existing correct behavior use characterization tests. Do not change assertions merely to conceal a failure or lose independent security coverage.
4. Protect SMTP/IMAP, queue, storage, Tor, E2EE and GUI contracts; security hardening is explicitly authorized only within the selected scope. No incidental refactor. Obtain maintainer approval for necessary functional changes.
5. Never expose passwords, recovery keys, private identities, DEK, message bodies or sensitive configuration in diagnostic requests. Do not request broad dumps of private data.
6. No destructive operations, reset, clean, broad staging, commits, push, tag, dependency upgrade, reinstall or release without explicit authorization. Review scoped diff and staged diff before any approved commit.
7. Report exact test outcomes, including failures, skipped cases and uncertainty. Distinguish test functions, parametrized cases, relocated cases and net collection counts. No invented results.
8. Close each control only on evidence; preserve residuals and update the restart point. Do not equate passing tests with independent security assurance.

## 4. Architecture and invariants


GarlicSMTP is experimental, source-available Python 3.12+ software for Onion-to-Onion SMTP messaging with an IMAP component, Tkinter GUI, persistent queue and mailbox stores. Its documented cryptographic mechanisms include X25519 key discovery/pinning, HKDF, ChaCha20-Poly1305 authenticated encryption and Ed25519 signatures; SQLCipher protects the Received, Sent and Queue stores and GSAT v1 protects local attachment content/metadata in the documented implementation. Authentication, offline recovery and DEK handling remain sensitive. This is an implementation description, **not** a security guarantee.

**Onion Website functionality (prior milestone, still relevant):** the optional Website publishes a selected HTML entrypoint and local assets via the Onion HTTP service, with page precedence **Website > Custom Presence > default page**. The Website CSP was loosened on 11 November for a real 4STL site's inline scripts/styles: `script-src 'self' 'unsafe-inline'` and `style-src 'self' 'unsafe-inline'`; the non-Website branch retains `script-src 'none'` and `style-src 'none'`. This is an explicit security/compatibility tradeoff, not blanket permission for untrusted site content. The maintainer reported a successful Tor Browser check of the site. The HTTP service and GUI preferences details are in the archived Book 13 below.

**Earlier experimental network evidence:** the 5 November integrated audit reports bidirectional Onion-to-Onion SMTP under the tested nftables restrictions (T0–T4, T8), not universal anonymity, leak freedom, or a full penetration test. Refer to `GarlicSMTP_Integrated_Audit_2026-11-05_T8` for exact limits.

**Installer/environment:** `install/manifest.toml` historically declared Ubuntu 24.04, Kali 2026.1 and Debian 13. WSL Ubuntu is the development environment, not a native Windows release target. Development GUI uses `python -m garlicsmtp.gui`; installed launcher and configuration paths are different. Never run `sudo ./install.sh` or global `sudo pip` as a convenience workaround.

**Licensing:** GarlicSMTP original code is source-available under PolyForm Noncommercial 1.0.0, not an OSI-approved open-source license; separate commercial licensing may be arranged. Contributor CLA, third-party licenses, notices, and security reporting remain governed by the repository's `LICENSE`, `CLA.md`, `CONTRIBUTING.md`, `COMMERCIAL-LICENSE.md`, `THIRD_PARTY_LICENSES.md`, `SECURITY.md`. Do not replace authoritative legal text with this summary.


The above architectural description is carried forward from Book 14; the following later changes take precedence. Canonical localpart garlicsmtp; local Onion recipient enforcement and one recipient per SMTP transaction. Custom addresses are explicitly enabled for a session and reset on restart. Website mode is explicitly authorized and disabled on startup after successful DEK acquisition and before builder construction; retain site path and other preferences. Use a dedicated publication directory. Incoming SMTP 32 connections / 30 s idle / 300 s absolute; IMAP 32 / 30 / 1800, 64 KiB lines and 2 MiB cumulative APPEND literals; HTTP 32 / 30 / 120, 8 KiB request and individual header, 32 KiB cumulative headers, 2 MiB website file. These are historical defaults, not necessarily GUI settings.

Application authentication precedes builder creation. The DEK is exactly 32 bytes, independently wrapped by password and recovery key. IMAP credentials remain separate. Persistent X25519 and Ed25519 private identities now use separate HKDF-SHA256 domains and authenticated encryption with a 61-byte versioned representation (1+12+32+16); bounded read and fail-closed loading. The builder passes the DEK to both identities. No second password. SQLCipher key separation remains open. E2EE must not silently downgrade to plaintext. Sent and queue ACK are not remote delivery receipts.

Preserve P1–P46 and S1–S7 from the repository architecture documentation. Their complete verbatim text is not reconstructed here; consult `docs/installation-architecture.md` when relevant. The exact newly formalized requirements are:

**S8:** Starting with the Alpha baseline that introduces authenticated encryption of persistent signing and encryption private keys, every subsequent software update must preserve the existing signing identity, encryption identity and Tor Onion Service identity. Future changes to persistent cryptographic formats must provide a compatible migration path and verify identity continuity before release. An update must not silently delete, replace or regenerate existing identities.

**S9:** Security hardening must preserve the intended application behavior, including account authentication, password management, recovery-key management and account recovery. Any necessary change to intended functional behavior must be explicitly justified, reviewed and approved by the project maintainer before implementation.

The 2 December one-time compatibility exception applies only to the transition from raw private keys to authenticated encrypted private keys. A fresh installation was authorized for that transition, not automatic deletion of existing installations, data or identities. Future updates require compatible migration and identity continuity. Do not execute a reinstall now.

## 5. Audit state and next sequence


| Historical checkpoint | Passed | Net increase |
|---|---:|---:|
| Initial baseline | 2167 | — |
| SMTP and preceding assessment | 2227 | 60 |
| IMAP | 2269 | 42 |
| HTTP | 2573 | 304 |
| Authentication | 2706 | 133 |
| CRYPTO-01–05 | 2948 | 242 |
| CRYPTO-06 | 3026 | 78 |
| CRYPTO-07B | 3032 | 6 |
| CRYPTO-07C | 3035 | 3 |
| CRYPTO-07D | 3038 | 3 |
| Total | 3038 | 871 |

SEC-CROSS +465; SEC-CROSS-02 +332; CRYPTO-07 +12; CRYPTO-07D +3. Historical CRYPTO-07 RED-to-GREEN 7/7; D anomalies corrected 1/1; D.5 new anomalies 0; D production files changed 1; rollback and new dependencies 0 in that recorded scope. Do not extrapolate these counts to all historical development. Earlier 2032 and 2832 checkpoints remain unreconciled; no inferred loss of tests. Test functions, parametrized cases, relocated tests and net collection counts are distinct.

| Control | Completion at last documented checkpoint |
|---|---|
| SMTP | 5/5 |
| IMAP | 4/4 |
| HTTP | 7/7 |
| SEC-CROSS-01 | 7/7 |
| SEC-CROSS-02 | 6/8 |
| CRYPTO-05 / 06 | 6/6 each |
| CRYPTO-07B / C | 9/9; 5/5 |
| CRYPTO-07 | 3/5 |
| CRYPTO-07D / D.5 | 4/5 each |
| SEC-CROSS overall | 1/9 |


Current D.5 chain: SMTPServer, SMTPConnection, QueueWorker and ComposeViewModel examined; GUI send handler pending. Historical SMTPServer `_serve_connection()` catches errors, logs type, closes socket and removes registrations; QueueWorker retries temporary/generic failures and propagates errors, removes permanently failed items without claiming delivery. ComposeViewModel clears only on truthy result. No new anomaly in the inspected D.5 paths; not every exception was dynamically simulated.

After section 0: consolidate CRYPTO-07D, then CRYPTO-07E, CRYPTO-08 and SEC-CROSS-02 only when supported. Then continue the original cross-cutting sequence: 03 Tor/isolation; 04 database/persistence; 05 filesystem/attachments; 06 configuration/permissions; 07 logging/privacy; 08 dependencies/supply chain; 09 general lifecycle. Do not skip SEC-IMAP-05 or the residual register. Do not claim independent audit completion.

## 6. Residual work and evidence boundaries


| Original reference | Outstanding condition | Proposed review destination |
|---|---|---|
| SEC-IMAP-05 | Numeric ranges | IMAP follow-up |
| SEC-KDF-01 | Scrypt strengthening and compatibility | Crypto follow-up |
| SEC-PERSIST-01 | Directory durability | CROSS-04 |
| SEC-LIFECYCLE-01 | Concurrent identity creation | CROSS-09 |
| SEC-RESOURCE-01 | fdopen failure cleanup | CROSS-04 |
| No original ID recovered | Missing-file identity continuity | CROSS-02/09 |
| SEC-PIN-01 | Existing unusable X25519 pins | Crypto follow-up |
| SEC-KEYSEP-01 | SQLCipher key separation | CROSS-02/04 |
| SEC-PATH-02 | Attachment destination symlink | CROSS-05 |
| SEC-TOR-04/05, SEC-RUNTIME-01 | Tor resource cleanup and limits | CROSS-03/09 |
| QA-GC-02 | Potential production Tkinter interference | CROSS-09 |
| SEC-AUTH-02/06 | Concurrent updates and TOCTOU | CROSS-04/05/09 |
| SEC-HTTP-R02/R04 | File-size suitability and diagnostics | Functional review / CROSS-07 |

Additional retrospective observations (not original confirmed findings): OBS-SMTP01 optional policy; OBS-SMTP06 changed remote encrypted-delivery coverage; OBS-NET10 outgoing deadline; OBS-ATT01 suspended attachment test; OBS-IMAP01A/B admission/start/stop race; OBS-IMAP02 cleanup masking errors; OBS-IMAP22 sequential joins; OBS-IMAP23 adapter cleanup; OBS-IMAP24 endpoint diagnostics; OBS-IMAP25–29 runtime thread reference, partial startup rollback, tasks after STOPPING, STOPPED despite errors, task exception while RUNNING. These require targeted verification, not arbitrary severity assignments.

Pending original cross-cutting domains: 03 Tor and isolation; 04 database and persistence; 05 filesystem and attachments; 06 configuration and permissions; 07 logging and confidentiality; 08 dependencies and supply chain; 09 general lifecycle. Preserve actual Tor/real-socket tests, load tests, clean installation, recovery and migration qualification, and independent third-party review as outstanding assurance work.


Sources: Development Book 14 and Handbook v0.1.4 (19 November), recovered main conversation files file001.txt–file022.txt (1492 messages), retrospective Git/source/test inventories and maintainer outputs. The recovery did not establish completeness of all alternative branches or independently verify every attachment. The last two or three messages after the recovered endpoint were reported missing. Historical source and test outputs are not a fresh execution. R1.3.6–11 independent diff inspection was not completed; historical recovery supplies much of the missing chronology but not equivalent independent source verification. Individual mapping of 871 net cases and all SEC-000–353 checkpoints remains incomplete. Advisory identifiers and individual severity assignments are incomplete. No external vulnerability database was rechecked.

Preserve unrelated working-tree changes: deleted Development Book 12, deleted personalized_html/prova.html, deleted attachment store backup, modified `python`, historical tree document, both changelogs, config/default.toml, untracked documentation and anomalous temporary files. Untracked credential validation and IMAP authentication error tests must not be lost. Exact intent of deletions, changelog duplication, config change and historical tree diff remains unresolved. Do not clean, restore, stage or commit without maintainer approval. Current remote state and package metadata require verification before release.


Older A-14 (UID monotonicity), A-02, A-03/C-07, A-08 and A-11 remain finding-specific historical questions; no automatic closure. The original Book 14 and earlier audit references are preserved below. Contacts integration is complete; do not reopen it as a new task. Release, clean installation, migration, independent audit and empirical Tor/load verification are separate outstanding assurance work.

## 7. Operational commands and source navigation

WSL: `cd /mnt/c/garlicsmtp`, `source .venv/bin/activate`, `python -m pytest -q`, `python -m garlicsmtp.gui`. Windows CMD: `cd c:\GarlicSMTP`. Do not launch live services merely for static inspection. If repository state needs confirmation, use `git status --short`, `git log -4 --oneline --decorate`, `git branch -vv`; no mutation. Do not require a full regression before the first read-only GUI inspection unless new evidence makes it necessary.

Relevant source locations: `garlicsmtp/gui/`, `garlicsmtp/application/compose_view_model.py`, `garlicsmtp/application/builder.py`, `garlicsmtp/storage/delivery_stage.py`, `garlicsmtp/smtp/protocol.py`, `garlicsmtp/smtp/server.py`, `garlicsmtp/queue/worker.py`, `garlicsmtp/security/`, `garlicsmtp/network/text/connection.py`, `garlicsmtp/imap/`, `garlicsmtp/application/onion_presence_http_service.py`. Verify actual paths and callers using the section 0 output. The original multipart regression is `tests/test_smtp_server_connection.py::test_smtp_protocol_verifies_trusted_e2ee_multipart_message`; it was corrected before the 3038 checkpoint. Do not repeat its RED phase without reason.

## 8. Documentation and historical continuity

Audit 01 is the finding ledger; Book 15 is the operational handoff; Handbook v.2 is the intended user-facing companion (not yet generated at this checkpoint). The audit ledger is embedded below to make this book independently usable for restart. Book 14 is preserved verbatim, including earlier archives, so no historical instructions or evidence are silently discarded. These appendices are intentionally redundant reference material; read selectively. The reconstruction did not complete independent diff inspection R1.3.6–11 or individual mapping of all 871 net cases. No source, Git or runtime state changed during preparation.

## 9. Copy-and-paste opening declaration for the new chat

We are resuming GarlicSMTP development at alpha.v0.1.4, specifically the unfinished guided internal cybersecurity audit. Read the current sections of Development Book 15 and the companion Cybersecurity Audit 01; archived instructions are historical only. The last documented full regression is 3038 passed, zero failures; a later successful run has no recoverable exact count. The last inventoried HEAD is 2740571, with substantial uncommitted hardening. Do not assume a clean tree or a published release. Resume immediately at CRYPTO-07D.5.1, final GUI send-handler verification, using the exact read-only command in section 0. Do not ask me to choose a new feature or repeat completed audit phases. Speak Italian; write project documentation in English. Work one microstep at a time, inspect actual source and nearby tests before proposing code, use RED → minimal GREEN → focused regression → full regression as appropriate, and wait for my output. Characterize correct behavior without rewriting it. Preserve all existing functional contracts, P1–P46 and S1–S9, identities, DEK, credentials and recovery material. No destructive commands, broad staging, commits, dependency changes, installation or release actions without explicit approval. State evidence, residual risks and decisions honestly. After GUI verification, close D only if supported, then 07E, CRYPTO-08 and SEC-CROSS-03–09. The audit is not complete.

## 10. Source manifest and precedence

- Development Book 14, 19 November 2026: original archived below.
- Cybersecurity Audit 01, 5 December 2026: reviewed companion embedded below.
- Recovered original conversation file022.txt, message 1492: exact restart command and closure status checked directly.
- Earlier recovered parts and retrospective inventories: provenance retained in Audit 01; not independently revalidated in full during this edition.

---

# APPENDIX A — Cybersecurity Audit 01 (reviewed companion, verbatim)

# GarlicSMTP — Cybersecurity Audit 01

**Development milestone:** alpha.v0.1.4  
**Report date:** 5 December 2026  
**Historical audit period:** 19 November–2 December 2026  
**Repository snapshot:** 3 December 2026  
**Status:** Internal interim audit — reconstructed edition for maintainer review  
**Repository:** https://github.com/giulsign/GarlicSMTP

## 1. Executive summary

This report consolidates the guided internal cybersecurity assessment and subsequent hardening of GarlicSMTP. It is an interim technical record, not an independent penetration test, certification, release approval or guarantee of anonymity. The development milestone is not a verified package version or release tag.

The assessment identified weaknesses in protocol resource management, recipient handling, credential persistence and validation, cryptographic error handling, and local file integrity. It also identified upstream dependency advisories and gaps in test coverage. SMTP, IMAP, HTTP and authentication reviews were consolidated within their planned scope. The cryptographic review remains open at CRYPTO-07D.5.1. Tor isolation, database persistence, filesystem and attachments, configuration, privacy, supply chain and general lifecycle reviews remain pending.

The last numerically documented full regression is **3038 passed, zero failures**, compared with 2167 at the initial baseline (+871, 40.19%). A later successful regression was reported by the maintainer, but its exact count is unavailable. These counts measure collected test outcomes, not vulnerabilities, security effectiveness or independent assurance. No confirmed remote exploit was documented in the preliminary assessment. This does not establish absence of remotely exploitable defects.

## 2. Scope, architecture and methodology

GarlicSMTP is a Python application with a Tkinter GUI, SMTP and IMAP services, Tor Onion transport, persistent delivery queue, SQLCipher storage, encrypted attachments, X25519/HKDF/ChaCha20-Poly1305 E2EE and Ed25519 signatures. The Onion Service identity, encryption identity and signing identity are distinct. Public-key pinning and trust management do not independently authenticate a person's real-world identity. The Sent mailbox is not a remote delivery receipt.

The primary development environment is WSL2 Ubuntu 24.04 with Python 3.12.3. Earlier Debian 13 installation evidence and the Kali 2026.1 installer profile do not qualify the new encrypted-identity baseline. The project is source-available under PolyForm Noncommercial 1.0.0, not an OSI open-source licensing claim.

The maintainer-directed method is read-only inspection of actual source and tests, one narrowly scoped step, RED reproduction where a defect exists, minimal GREEN correction, focused regression and full regression. Existing correct behavior is characterized rather than rewritten. Preserve core contracts, avoid overengineering, obtain explicit approval for functional changes and Git operations, and never silently delete or regenerate persistent identities. No new tests were executed in preparing this reconstructed report.

### Evidence conventions

- E1: directly inspected source, diff or concrete output in the earlier retrospective work; not necessarily independently rechecked in this edition.
- E2: historical evidence recorded in the recovered conversation, including maintainer-reported results.
- E3: indirect reconstruction or static inference requiring further confirmation.
- E4: missing or unverified evidence.

References `Pnnn/Mnnn` identify the recovered conversation part and sequential message. They are historical provenance, not independent attestations. Severity is retained where historically assigned; otherwise it is not assigned. Scanner severity, assessment priority and demonstrated exploitability are distinct. Procedural identifiers are not vulnerability counts. A mitigation is limited to the tested scope. The full individual mapping of test cases, attachments and procedural checkpoints remains incomplete.

## 3. Repository and baseline provenance

| Reference | Recorded state |
|---|---|
| Baseline | `2a9efe5bc2ebf1535c22b2ba813603328ddd8013` — contacts integration and search |
| Security commit | `e89ffbe6b01d3f958dd53b5a15c97bd8fff863eb` — canonical Onion addresses and SMTP recipient restrictions |
| Snapshot HEAD | `27405714782c9252915ff14109ce8ef5b9dbeabd` — translate custom addresses |
| Branch | main |
| Last previously verified tag | v0.1.3 at df0e29e (Book 14) |
| Package version | Not rechecked; historical metadata 0.1.2a0 |
| Working tree vs HEAD | 78 tracked files changed, 16285 insertions, 3575 deletions; eight untracked files; no staged changes |
| Working tree vs baseline | 89 files changed, 17485 insertions, 3697 deletions |

The two commits after the baseline do not contain all subsequent hardening. Do not equate the working tree with a published release. Remote state after the later commits was not established here. Preserve unrelated modifications and untracked tests.

A recovery snapshot was recorded outside the repository at `~/GarlicSMTP_audit_recovery/2026-12-03`, including status, history, HEAD and baseline patches, diff statistics, untracked inventory, source archive and SHA256SUMS. Seven checksum entries and archive readability were verified historically; this is not full disaster recovery or proof of authenticity.

## 4. Preliminary assessment (SEC-000–353)

### 4.1 Static analysis

Historical Bandit output contained nine findings. B411 (HIGH scanner severity) concerned an unused `xmlrpc.server` import in `onion_presence_http_service.py`; removed in the security commit. No reachable XML-RPC endpoint was demonstrated. B404 (LOW) concerned subprocess use; inspected arguments were separated and shell execution was not identified in that path. Two B105 findings were assessed as false positives (empty password representation and cryptographic purpose constants). Five B110 findings concerned exception suppression and diagnostic weaknesses; retain lifecycle and privacy review. E1/E2, P005/M410. No HIGH exploitable application vulnerability was established by this scan.

### 4.2 Dependency advisories and supply chain

| Historical installed component | Version | Distinct reported advisories |
|---|---|---:|
| dnspython | 2.8.0 | 2 |
| cryptography | 46.0.7 | 4 |
| pip | 24.0 | 6 |
| sqlcipher3 | 0.6.3 | 0 |
| cffi | 2.1.1 | 0 |

The historical pip-audit output contained 21 rows, including duplicates, corresponding to 12 distinct reported advisories. These are historical scanner results, not current vulnerability intelligence. Zero reported advisories is not proof of safety. CVE-2026-114605 (DNS compression pointer CPU consumption) and CVE-2026-128089 (WKS text parsing) were recorded for dnspython. The affected DNS paths were not identified in the main OnionTransport path. The cryptography assessment concerned X.509, PKCS7 and bundled OpenSSL; direct reachability through the application APIs examined was not demonstrated. Individual cryptography and pip advisory identifiers have not been fully reconciled.

The constraint `cryptography>=46,<47` was reported to prevent installation of indicated fixed versions. No complete lockfile, dependency hashes or package provenance verification was identified; duplicated/inconsistent installation metadata and outdated pip were noted. No dependency upgrade was performed in this phase. SEC-CROSS-08 remains open. E2, P005/M410. Historical priority: controlled compatible dependency updates, followed by local file integrity, Tor resource robustness and isolated dynamic verification.

### 4.3 Original findings and test gaps

| Original ID | Original condition / impact | Historical classification | Disposition |
|---|---|---|---|
| SEC-AUTH-01 | IMAP credential permissions applied after writing; possible temporary exposure | Confirmed code / LOW | Restrictive exclusive creation before write; mitigated in tested scope |
| SEC-AUTH-02 | Concurrent IMAP password reset | Review / LOW | Atomic replacement; serialization and durability remain open |
| SEC-AUTH-03 | Unbounded stored Scrypt parameters; resource consumption | Review | Strict fixed parameters before KDF; mitigated |
| SEC-AUTH-04 | Malformed Base64 exception handling | Review / LOW | Strict decoding and rejection; mitigated |
| SEC-AUTH-06 | Validation separated from credential read | Review / LOW | TOCTOU remains open |
| SEC-AUTH-08/09 | Special files and unexpected JSON structures | Review / LOW | Regular-file and document validation; mitigated in tested scope |
| SEC-PATH-02 | Attachment destination symlink may overwrite external file | Confirmed controlled RED / LOW | Open; test suspended, not a mitigation |
| SEC-RUNTIME-01 | Tor client not explicitly closed on Onion startup failure | Confirmed code / LOW | Open |
| SEC-TOR-04 | Socket not explicitly closed after settimeout failure | Confirmed code / LOW | Open |
| SEC-TOR-05 | Complete Tor Control line may exceed max_line_bytes | Confirmed code / LOW | Open |

Source P005/M410; authentication mitigations additionally supported by subsequent AUTH controls and retrospective source/diff inspection (E1/E2). Sensitive WSL directories were observed at 0700, reducing local exposure; remote control of stored hash documents was not demonstrated. SEC-PATH-02 was reproduced in an isolated tmp_path; retain the disabled RED test as evidence and restore appropriate verification only during authorized correction. HTTP confinement is not a fix for attachment materialization.

SEC-194 is an extension of SEC-TOR-05, not another independent vulnerability. Historical Tor parser defaults: 10,000 reply lines, 100,000 data lines per block, 65,536 bytes per line. A cumulative response byte limit was not identified. No memory exhaustion experiment was established. Tor identity persistence already used temporary replacement, restrictive permissions and symlink rejection; Tor Control accepted explicit loopback IPs and rejected CR/LF in commands. Concurrent identity creation, exception chains and resource cleanup remain to review.

| Test gap | Disposition |
|---|---|
| SEC-TEST-01 — malformed hashes, Base64 and Scrypt costs | Addressed in AUTH scope |
| SEC-TEST-02 — complete oversized Tor Control line | Open |
| SEC-TEST-03 — Tor client cleanup on startup failure | Open |
| SEC-TEST-04 — invalid Tor Control ports/types | Reconcile |
| SEC-TEST-05 — socket cleanup after settimeout failure | Open |

Other observations: directory creation does not explicitly enforce restrictive modes in the examined helper; development and production may share the same default data directory; filesystem validation/read races. No remote compromise demonstrated.

### 4.4 Procedural index

SEC-000–008 baseline/SAST; 009–029 subprocess and attachment paths; 030–052 exception handling and false positives; 053–092 dependency inventory and advisory reachability; 093–200 further dependency, credential, filesystem and Tor review; 201–225 protocol, resource, privacy and persistence assessment; 226–249 relay design and AddressPolicy; 250–269 composer/builder/context; 270–293 GUI and RCPT integration; 294–327 protocol/server/builder and custom addresses; 328–336 transaction integrity; 337–353 recipient delivery correction and regression. This is a thematic index, not an individually verified transcription of all 354 checkpoints.

## 5. SMTP and shared network layer

| ID | Original weakness / impact | Mitigation and verification | Status / evidence |
|---|---|---|---|
| SEC-SMTP-01 | Unbounded concurrent connections; thread/socket exhaustion | 32 concurrent connections, synchronized admission, reject excess and recover slots | Mitigated; E1/E2, P008/M752 |
| SEC-SMTP-02 | Missing inactivity timeout; occupied slots | 30 s socket inactivity timeout; cleanup and parameter validation | Mitigated; E1/E2, P009/M776 |
| SEC-SMTP-03 | Missing absolute deadline; prolonged connections | 300 s monotonic deadline; expiration and cleanup | Mitigated; E1/E2, P009/M822 |
| SEC-SMTP-04 | Unauthorized remote recipients | Canonical address policy and local-recipient restriction; remote recipient 550 | Mitigated; E1/E2, P008/M734 |
| SEC-SMTP-05 | Multiple accepted recipients despite single-recipient delivery | Second RCPT rejected 503; first preserved | Mitigated; E1/E2, P008/M730,734 |

Severity not assigned in this reconstructed register. Components: smtp/server.py, smtp/connection.py, smtp/protocol.py, RCPT handler and registration, AddressPolicy, composer, builder, context and GUI. AddressPolicy defaults to canonical localpart `garlicsmtp`; Onion hostname syntax uses 56 base32 characters plus `.onion`. Syntax checking is not full checksum/version validation. Custom addresses require explicit session authorization, do not enable remote relay, and reset at restart. Existing mailboxes are not renamed. Commit 2740571 changes presentation text, not policy semantics.

SEC-SMTP-05 TDD: SEC-337–341 identify mismatch, 342–343 RED, 344–345 minimal correction, 346–349 regression, 350–352 preserve independent anti-relay coverage, 353 targeted closure. Simply changing a remote-recipient test from 550 to 503 would have removed the anti-relay assertion. Separate transactions preserve both controls. Historical targeted result 260 passed including 51 SMTP tests. Full regression 2209 after SMTP-02 and 2227 after SMTP-03. Intermediate 2205 passed/4 failed and 2224 passed/1 failed are not GREEN.

Residuals: optional AddressPolicy injection (OBS-SMTP01), incomplete equivalent coverage for changed remote encrypted delivery test (OBS-SMTP06), outgoing transport absolute deadline not established (OBS-NET10), internal blocking operations, real-socket timing and load. A single recipient per SMTP transaction is intentional. The normal builder path was examined; alternate construction paths require review.

## 6. IMAP and network resource limits

| ID | Original weakness | Mitigation / verification | Status / evidence |
|---|---|---|---|
| SEC-IMAP-01 | Unbounded command line | 64 KiB including terminating LF; exact boundary and incomplete-line rejection | Mitigated; E1/E2, P009/M834–846 |
| SEC-IMAP-02 | Unbounded APPEND literals and desynchronization | 2 MiB individual and cumulative per APPEND/MULTIAPPEND command; bounded 4096-byte socket reads; reject unsafe continuation | Mitigated; E1/E2, P009/M848–870 |
| SEC-IMAP-03 | Unbounded connection threads | 32 concurrent connections, synchronized admission and cleanup | Mitigated; E1/E2, P009/M872–886 |
| SEC-IMAP-04 | Missing absolute session deadline | 1800 s monotonic deadline, adaptive socket timeout and buffered-data checks | Mitigated; E1/E2, P010/M904,906 |
| SEC-IMAP-05 | Numeric ranges and protocol parameters | Further review | Open |

Severity not assigned. Components: network/text/connection.py, imap/append.py, imap/protocol.py, imap/server.py and builder. The inactivity timeout is 30 s. Literal size validation precedes reads; decimal significant digits are compared before integer conversion. Rejected non-synchronizing literals may already be buffered; unsafe paths close the session rather than interpret rejected payload as commands. Ordinary syntax errors need not terminate the session. Individual recv limits are not cumulative limits.

Historical full regressions: 2245 intermediate, 2248 APPEND closure, 2254 concurrency, 2269 deadline closure. IMAP-04 added 15 cases (12 network, two server, one IDLE). Timing used simulated sockets/clocks. Concurrent admission included actual competing callers with simulated session threads. No comprehensive real-socket stress verification. IDLE inactivity/notification behavior, internal blocking, APPEND exception-string classification, receive-buffer handling, startup/shutdown races, sequential thread joins and event-adapter cleanup remain review items. IMAP 4/4 planned controls consolidated; SEC-IMAP-05 remains additional open work.

## 7. HTTP and Onion publication

Historical assessment priorities: HTTP-01 LOW; HTTP-02–04 HIGH; HTTP-05–07 MEDIUM. These are not CVSS scores. Principal component `application/onion_presence_http_service.py` and associated GUI/controller/startup paths.

| ID | Condition / mitigation | Verification / disposition |
|---|---|---|
| SEC-HTTP-01 | Existing exclusive 127.0.0.1 binding | Seven negative characterization cases; no production correction required |
| SEC-HTTP-02 | Unbounded threads; non-blocking semaphore, 32 connections | Admission, rejection, slot recovery; 2281 full regression |
| SEC-HTTP-03A/B | Missing inactivity and absolute limits; 30 s inactivity, 120 s absolute timer | Timer cleanup, socket interruption, slot recovery; 2296 full regression |
| SEC-HTTP-04A/B | Request and response memory consumption; bounded lines, headers and file reads | Boundary and oversized rejection; 2323 full regression after QA recovery |
| SEC-HTTP-05A–E | Methods, framing, Expect, URL/path validation and consolidation | 2436 full regression |
| SEC-HTTP-06A–G | Authorization, restart deactivation, confinement, stable root, sensitive files, disclosure, consolidation | 2538 full regression |
| SEC-HTTP-07A–F | Disconnects, filesystem exceptions, release, shutdown, restart, consolidation | 2573 full regression; 308 targeted HTTP cases |

Evidence E1/E2; P010/M910–955, P011/M972,1004, P013/M1106,1114, P014/M1120,1122,1148. All seven planned controls consolidated within scope.

### 7.1 Limits and protocol policy

| Resource | Limit |
|---|---:|
| Request line | 8 KiB |
| Individual header line | 8 KiB |
| Cumulative headers | 32 KiB |
| Custom presence HTML (preexisting) | 256 KiB |
| Individual website file | 2 MiB |

Oversized request line 414; malformed headers, Transfer-Encoding, duplicate or invalid Content-Length 400; nonzero Content-Length 413; unsupported Expect 417; malformed percent encoding or UTF-8 path 400. Content-Length validation uses ASCII decimal syntax without arbitrary integer conversion. Website file reads are bounded to maximum plus one byte; oversized or unreadable files return controlled failure (503 in examined path). The service is static publication, not general request-body hosting.

### 7.2 Publication confidentiality

Default presence and restricted custom presence remain distinct from voluntary Website mode. Custom presence uses structural HTML validation and a tag allowlist; it is not a general sanitizer. Website mode intentionally permits HTML/CSS/JavaScript within its applicable policy. It overrides presence modes when active. Explicit authorization is required; application startup disables persisted Website mode after successful authentication and before builder construction, retaining the configured path and other presence preferences. Do not equate login with publication consent.

The resolved website root is established at configuration; index and assets must remain within it and be regular files. Internal symlinks may be allowed; external targets are rejected in tested paths. A dedicated independent publication directory is required; users must include only intended public content. Path checks do not eliminate filesystem races or classify all sensitive content.

### 7.3 FILE and INFO verification registers

| ID | Historical scenario | Result |
|---|---|---|
| FILE-01 | Application root | Rejected |
| FILE-02 | Application subdirectory | Rejected |
| FILE-03 | Parent of application root | Rejected |
| FILE-04 | Symlink to application directory | Rejected |
| FILE-05 | Independent publication directory | Allowed |
| FILE-06 | Independent directory with similar name prefix | Allowed |
| FILE-07 | Symlink to independent directory | Allowed |
| INFO-01 | HTTP server identification | Verified |
| INFO-02 | Python version disclosure | Verified |
| INFO-03 | Local paths in error responses | Verified |
| INFO-04 | Internal information in error responses | Verified |
| INFO-05 | Compatibility of HTTP modes | Verified |

Source P013/M1114 and P014/M1120. Server identification is generic GarlicSMTP; ordinary request logging is suppressed. Inherited exception diagnostics may still expose local information and require SEC-CROSS-07 review.

### 7.4 Lifecycle and QA

HTTP-07A disconnects (15 cases), B filesystem exceptions (12), C release (4), D active shutdown (3), E restart isolation (1), F full regression. Shutdown stops admission, interrupts registered active sockets and closes server resources. Timers are cancelled/joined and capacity released in tested paths. A worker blocked in filesystem I/O is not necessarily interrupted by socket shutdown.

QA-GC-01: intermittent combined-suite failure (2322 passed, one failed); isolated test passed, diagnostic and subsequent ordinary regression reached 2323. Probable Tkinter finalization/GC interference, not conclusively proven root cause. Test infrastructure correction retained automatic GC, original timeouts and production protections. QA-GC-02: analogous production interference remains unverified/open. P011/M972.

SEC-HTTP-R01: voluntary HTML/CSS/JS is intended functionality. R02: 2 MiB file limit requires functional review. R03: explicit nonpersistent Website activation addressed by 06A/B. R04: header-transmission traceback reviewed under 07; general logging residual remains. Other residuals: filesystem TOCTOU, local root replacement, accidental sensitive content within authorized directory, real Tor forwarding and load verification. HTTP-specific suite grew from 55 to 308 (+253); total phase increment +304 includes other suites.

## 8. SEC-CROSS-01 — Authentication and credentials

| Group | Scope / historical controls | Outcome |
|---|---|---|
| A | PasswordHasher, AUTH-01A | Strict stored hash validation |
| B | IMAP persistence, AUTH-05A/B | Restrictive creation and atomic replacement |
| C | Credential document validation, AUTH-05F | Regular files, JSON and hash validation |
| D | AUTH-07A/B, AUTH-06A/B/C, AUTH-09A | Input and authentication error handling |
| E | AUTH-08A–E | Resource assessment, confinement and startup ordering |
| F | AUTH-09A/B/C, AUTH-10A/B/C | GUI authentication and recovery |
| G | Consolidation | 2706 passed; +133 from HTTP closure |

The duplicate AUTH-09A label is qualified by its parent group. Historical references P014–016/M1162,1172,1182,1184,1190,1200,1208,1218,1226,1230,1232. The individual mapping is reconstructed and should be checked against the original before treating it as exhaustive. SEC-CROSS-01 7/7 consolidated.

### 8.1 PasswordHasher

Strict seven-field serialized hash parsing, fixed Scrypt parameters N=16384, r=8, p=1, 16-byte salt, 32-byte derived hash; strict Base64 decoding and expected lengths before KDF. `validate_hash` performs structural validation without derivation. Non-string input and invalid representations rejected; constant-time comparison retained. No Unicode normalization introduced. These controls address SEC-AUTH-03/04 and SEC-TEST-01, not password entropy or all denial-of-service conditions.

### 8.2 Credential persistence

AccountCredentialStore validates regular file, 0600 permissions, dictionary structure, nonblank username and stored hash. Exclusive creation with restrictive mode; password policy minimum eight characters, uppercase, digit and non-alphanumeric character. IMAP credentials use canonical username garlicsmtp; no equivalent GUI password-complexity policy is established for IMAP. IMAP create applies restrictive permissions before writing; reset uses same-directory temporary file, flush/fsync, replacement and cleanup. Account replacement uses thread/process locking, expected-original comparison, file fsync and directory fsync. Directory fsync failure after replacement may propagate although new credentials are already present; historical test preserved DEK and new credentials. Do not equate atomic replacement with full crash durability or serialized IMAP updates.

Persistent authenticator validates then reads credentials separately; TOCTOU remains. MemoryAuthenticator validates string inputs and compares UTF-8 bytes; invalid Unicode fails. IMAP LOGIN catches OSError/ValueError and returns generic failure; other unexpected exceptions and lifecycle handling remain review items. Default rejecting authenticator is not a permissive fallback. No new anti-brute-force subsystem was established; resource risk was assessed in context of local confinement.

### 8.3 Application authentication and recovery

GUI authentication precedes builder construction; valid 32-byte DEK required. Cancellation or failed authentication prevents normal application startup. Account password and recovery key independently protect the same DEK; recovery and password changes must not regenerate identities. Recovery confirmation and cancellation are preserved. GUI handles OSError during recovery with generic failure and no success notification; successful recovery requires subsequent login. Clipboard and memory exposure, interrupted confirmation, local file races, unbounded credential reads, initial partial publication, lock aliases and descriptor errors remain residuals.

AUTH-08E historical startup order: SMTP, IMAP, HTTP, Onion publication, queue worker, Tor monitor. Targeted regression 96 passed; three RED-to-GREEN cases. Actual port collisions and Tor behavior were not independently exercised. Installer password prompt and first-run IMAP credential handling were inspected historically; no new installer qualification is claimed. E1/E2, with residual static inferences E3.

## 9. SEC-CROSS-02 — Cryptography and key management

High historical assessment priority. The original cross-cutting plan (P016/M1232) covered inventory/boundaries, DEK/recovery entropy, KDF, authenticated encryption and nonce/domain separation, formats and tamper rejection, key lifecycle, at-rest integration and final consolidation. The subsequent CRYPTO-01–08 sequence is the operational progress register, not a second set of independent vulnerabilities.

### 9.1 CRYPTO-01–03: structure, integrity and KDF

CRYPTO-01 validates the 79-byte wrapped-DEK container before expensive operations. CRYPTO-02 verifies integrity, wrong keys, salt/context mismatch and tampering; ten historical cases. No plaintext fallback should follow authentication failure. CRYPTO-03 evaluated Scrypt rather than changing persistent parameters. Both PasswordHasher and AtRestKeyManager used N=16384, r=8, p=1, 128-bit salt, 256-bit derived key, approximately 16 MiB principal theoretical memory.

| N | Theoretical memory | Historical median |
|---|---:|---:|
| 2^14 | 16 MiB | 30.71 ms |
| 2^15 | 32 MiB | 73.18 ms |
| 2^16 | 64 MiB | 151.24 ms |
| 2^17 | 128 MiB | 297.38 ms |

P016/M1242,1244. These are historical local measurements, not universal performance figures. Stronger account password KDF may be appropriate, but concurrent IMAP authentication cost and compatibility must be considered. A random 256-bit recovery key differs from a human password in entropy. SEC-KDF-01 remains open; no arbitrary KDF migration authorized.

### 9.2 CRYPTO-04: E2EE encryption

Validated ciphertext minimum size, ephemeral X25519 public keys, nonce structure, authenticated decryption, invalid shared secret, JSON structure, cryptographic header types and duplicate payload rejection. The reviewed E2EE path uses X25519, HKDF and ChaCha20-Poly1305. Malformed or altered containers must fail closed. Six planned verification groups were historically consolidated; individual subgroup mapping remains incomplete. P016/M1246–1262; full regression 2736 at closure. This is not formal protocol verification.

### 9.3 CRYPTO-05: authenticity, pinning and downgrade

| Group | Verification and mitigation |
|---|---|
| A | Acquisition and persistence of public keys; structural and memory/persistence consistency |
| B | Pin normalization, concurrency, unintended replacement and error propagation |
| C | Reject missing capability/incomplete cryptographic configuration rather than enqueue remote plaintext; three RED-to-GREEN cases |
| D | Canonicalization ambiguity, signed fields, signature header and malformed input |
| E | Sender-key association, registration/replacement, Onion/signing identity, automatic trust promotion |
| F | Integrated consolidation and relocation of 22 tests without changing collected count |

Principal components: encryption_key_store.py, encryption_capability.py, canonicalizer.py, signature_header.py, verifier.py, trust_store.py and storage/delivery_stage.py. A previously pinned key must not be silently replaced by incompatible material. Trust does not prove a direct cryptographic binding to Tor identity or a person's identity. Group E historically recorded 36 cases (14 RED-to-GREEN, 22 characterization). Concurrent trust persistence and retroactive evaluation of stored messages remain review items. Full regression 2948 before and after test relocation; P019/M1359–1360. CRYPTO-05 6/6 consolidated.

### 9.4 CRYPTO-06: persistent private identity protection

| Group | Outcome |
|---|---|
| A | Inventory and lifecycle |
| B | Persistent key size and bounded reads |
| C | File 0600 and directory 0700, permission failure rejection |
| D | Descriptor cleanup, persistence errors, post-replacement consistency and durability |
| E | Authenticated encryption of X25519 and Ed25519 private identities |
| F | Documentation and regression |

Before E, private identity files contained 32 raw bytes. New format requires the 32-byte application DEK, derives separate protection keys with HKDF-SHA256 domains and uses ChaCha20-Poly1305 through AtRestCipher. Versioned container: 1 version byte + 12 nonce bytes + 32 ciphertext bytes + 16 authentication tag bytes = 61 bytes. Bounded read 62 bytes detects oversize. Invalid, corrupt or wrongly encrypted existing identity files must not silently regenerate. Builder passes `dek=self.dek` to SigningIdentity and EncryptionIdentity. No second password or dependency. Existing tests adapted (46 cases); adaptation is not automatically new coverage.

File fsync and atomic replacement are not proof of directory durability. SEC-PERSIST-01, SEC-LIFECYCLE-01 and SEC-RESOURCE-01 remain open (directory fsync, concurrent creation, fdopen failure). Missing identity file continuity is not fully established. Integration tests preserved DEK and identities across rebuild and account recovery through credential/builder APIs; they do not prove full GUI recovery or cross-version migration. P019–020/M1371–1436. CRYPTO-06 6/6, 3026 passed (+78).

#### Binding project requirements (original English wording)

**S8:** Starting with the Alpha baseline that introduces authenticated encryption of persistent signing and encryption private keys, every subsequent software update must preserve the existing signing identity, encryption identity and Tor Onion Service identity. Future changes to persistent cryptographic formats must provide a compatible migration path and verify identity continuity before release. An update must not silently delete, replace or regenerate existing identities.

**S9:** Security hardening must preserve the intended application behavior, including account authentication, password management, recovery-key management and account recovery. Any necessary change to intended functional behavior must be explicitly justified, reviewed and approved by the project maintainer before implementation.

The one-time compatibility exception of 2 December 2026 permits a fresh installation for the raw-to-encrypted private identity transition only. It does not authorize automatic deletion of existing installations, data or identities, nor future mandatory reinstalls. No automatic migration or clean-install qualification established. CHANGELOG.md Unreleased and docs/installation-architecture.md record the change, retaining P1–P46 and S1–S7. Their 3026 checkpoint is historical and must not be overwritten with 3038. P020/M1435–1436.

### 9.5 CRYPTO-07: final cross-cutting checks

**CRYPTO-07-01 — unusable X25519 public keys.** Original parser accepted representations that could not produce a valid shared secret. Six RED cases exercised parser/discovery/delivery with coordinates 0 and 1, using actual file key store and simulated network. `security/encryption_capability.py` validates exchange with a generated ephemeral private key after public-key parsing; ValueError becomes invalid encryption key. Existing transport maps the error to TemporaryDeliveryError. No new persistent key or transport fallback. Fixtures adjusted; 100 targeted cases and 3032 full regression. SEC-PIN-01: preexisting unusable pins are not automatically repaired. E2, P021/M1448–1458. Mitigated within tested scope; severity not assigned.

**CRYPTO-07C — key and nonce separation.** Inventory, contexts, nonce handling, tests and consolidation 5/5. Three characterization cases, no production changes; 232 targeted and 3035 full regression. Separate HKDF domains for private identities and attachments; E2EE separate. Three SQLCipher databases use the same raw DEK in examined architecture; SEC-KEYSEP-01 remains an architectural observation, not demonstrated exploitation. Encrypted SQLite validates DEK and backend availability, sets raw key and memory temporary storage, reads schema and closes on error; no explicit plaintext fallback identified. P021/M1464–1474.

**CRYPTO-07-02 — valid E2EE multipart signatures incorrectly rejected.** SMTP protocol replaced the original multipart body with extracted text before signature verification. Controlled RED `test_smtp_protocol_verifies_trusted_e2ee_multipart_message` returned INVALID rather than VERIFIED. Minimal correction in `smtp/protocol.py` moves extracted-body assignment after verification. Valid trusted multipart VERIFIED; tampered text or attachment INVALID. SMTP acceptance semantics unchanged; this is not evidence of signature forgery or a guarantee that invalid signatures are rejected at SMTP transaction level. Targeted 29 then 31 passed; full 3038. E2, P022/M1483–1490. Mitigated within tested scope, six corrective substeps consolidated; severity not assigned.

CRYPTO-07D.1 exception inventory, D.2 fail-closed paths, D.3 fallback/bypass, D.4 corrections complete. D.5 final propagation remains open. SMTPServer catches and logs exception type and closes/removes connection; QueueWorker ACK on success, NACK/retry on temporary or generic error, permanent error removal with propagated exception. ACK for permanent failure is not delivery confirmation. No plaintext reconstruction identified. ComposeViewModel clears only on truthy result; False or exception preserves composition. Final GUI caller not inspected. P022/M1492. No new production changes in D.5 inspection.

## 10. Consolidated regression and progress

| Historical checkpoint | Passed | Net increase |
|---|---:|---:|
| Initial baseline | 2167 | — |
| SMTP and preceding assessment | 2227 | 60 |
| IMAP | 2269 | 42 |
| HTTP | 2573 | 304 |
| Authentication | 2706 | 133 |
| CRYPTO-01–05 | 2948 | 242 |
| CRYPTO-06 | 3026 | 78 |
| CRYPTO-07B | 3032 | 6 |
| CRYPTO-07C | 3035 | 3 |
| CRYPTO-07D | 3038 | 3 |
| Total | 3038 | 871 |

SEC-CROSS +465; SEC-CROSS-02 +332; CRYPTO-07 +12; CRYPTO-07D +3. Historical CRYPTO-07 RED-to-GREEN 7/7; D anomalies corrected 1/1; D.5 new anomalies 0; D production files changed 1; rollback and new dependencies 0 in that recorded scope. Do not extrapolate these counts to all historical development. Earlier 2032 and 2832 checkpoints remain unreconciled; no inferred loss of tests. Test functions, parametrized cases, relocated tests and net collection counts are distinct.

| Control | Completion at last documented checkpoint |
|---|---|
| SMTP | 5/5 |
| IMAP | 4/4 |
| HTTP | 7/7 |
| SEC-CROSS-01 | 7/7 |
| SEC-CROSS-02 | 6/8 |
| CRYPTO-05 / 06 | 6/6 each |
| CRYPTO-07B / C | 9/9; 5/5 |
| CRYPTO-07 | 3/5 |
| CRYPTO-07D / D.5 | 4/5 each |
| SEC-CROSS overall | 1/9 |

## 11. Residual risk and future review register

| Original reference | Outstanding condition | Proposed review destination |
|---|---|---|
| SEC-IMAP-05 | Numeric ranges | IMAP follow-up |
| SEC-KDF-01 | Scrypt strengthening and compatibility | Crypto follow-up |
| SEC-PERSIST-01 | Directory durability | CROSS-04 |
| SEC-LIFECYCLE-01 | Concurrent identity creation | CROSS-09 |
| SEC-RESOURCE-01 | fdopen failure cleanup | CROSS-04 |
| No original ID recovered | Missing-file identity continuity | CROSS-02/09 |
| SEC-PIN-01 | Existing unusable X25519 pins | Crypto follow-up |
| SEC-KEYSEP-01 | SQLCipher key separation | CROSS-02/04 |
| SEC-PATH-02 | Attachment destination symlink | CROSS-05 |
| SEC-TOR-04/05, SEC-RUNTIME-01 | Tor resource cleanup and limits | CROSS-03/09 |
| QA-GC-02 | Potential production Tkinter interference | CROSS-09 |
| SEC-AUTH-02/06 | Concurrent updates and TOCTOU | CROSS-04/05/09 |
| SEC-HTTP-R02/R04 | File-size suitability and diagnostics | Functional review / CROSS-07 |

Additional retrospective observations (not original confirmed findings): OBS-SMTP01 optional policy; OBS-SMTP06 changed remote encrypted-delivery coverage; OBS-NET10 outgoing deadline; OBS-ATT01 suspended attachment test; OBS-IMAP01A/B admission/start/stop race; OBS-IMAP02 cleanup masking errors; OBS-IMAP22 sequential joins; OBS-IMAP23 adapter cleanup; OBS-IMAP24 endpoint diagnostics; OBS-IMAP25–29 runtime thread reference, partial startup rollback, tasks after STOPPING, STOPPED despite errors, task exception while RUNNING. These require targeted verification, not arbitrary severity assignments.

Pending original cross-cutting domains: 03 Tor and isolation; 04 database and persistence; 05 filesystem and attachments; 06 configuration and permissions; 07 logging and confidentiality; 08 dependencies and supply chain; 09 general lifecycle. Preserve actual Tor/real-socket tests, load tests, clean installation, recovery and migration qualification, and independent third-party review as outstanding assurance work.

## 12. Exact continuation point

**CRYPTO-07D.5.1 — Final GUI send-handler verification.** The next development conversation must start with read-only inspection, not a code change. SMTPServer, SMTPConnection, QueueWorker and ComposeViewModel were examined; GUI send handler remains pending. Verify that errors do not become false success, composition is not incorrectly cleared and no fallback path is introduced. Original command (P022/M1492):

```bash
printf '\n========== GUI SEND HANDLERS ==========\n'
grep -RInE -B 15 -A 35 --include='*.py' \
    'def (send|_send|send_message|_send_message|on_send|_on_send)\(|[.]send\(\)' \
    garlicsmtp/gui
printf '\n========== COMPOSE VIEW MODEL REFERENCES ==========\n'
grep -RInE --include='*.py' \
    'ComposeViewModel|compose_view_model' garlicsmtp
printf '\n========== COMPOSE AND GUI TESTS ==========\n'
grep -RInE --include='*.py' \
    '^def test_.*(compose|send|pipeline.*error|pipeline.*exception)' \
    tests
```

Run from the actual repository in WSL with the established virtual environment. Inspect output before proposing code. If evidence supports closure, consolidate D, then 07E, then CRYPTO-08; proceed to SEC-CROSS-03–09. Do not mark them complete in advance.

## 13. Reconstruction limitations and repository discrepancies

Sources: Development Book 14 and Handbook v0.1.4 (19 November), recovered main conversation files file001.txt–file022.txt (1492 messages), retrospective Git/source/test inventories and maintainer outputs. The recovery did not establish completeness of all alternative branches or independently verify every attachment. The last two or three messages after the recovered endpoint were reported missing. Historical source and test outputs are not a fresh execution. R1.3.6–11 independent diff inspection was not completed; historical recovery supplies much of the missing chronology but not equivalent independent source verification. Individual mapping of 871 net cases and all SEC-000–353 checkpoints remains incomplete. Advisory identifiers and individual severity assignments are incomplete. No external vulnerability database was rechecked.

Preserve unrelated working-tree changes: deleted Development Book 12, deleted personalized_html/prova.html, deleted attachment store backup, modified `python`, historical tree document, both changelogs, config/default.toml, untracked documentation and anomalous temporary files. Untracked credential validation and IMAP authentication error tests must not be lost. Exact intent of deletions, changelog duplication, config change and historical tree diff remains unresolved. Do not clean, restore, stage or commit without maintainer approval. Current remote state and package metadata require verification before release.

## 14. Conclusion

The internal audit produced substantial, test-supported hardening while preserving intended functionality and introducing explicit identity continuity requirements. Its documented findings and residuals provide a practical continuation record. The audit is not closed; 3038 passing tests do not establish comprehensive security. The maintainer should review this reconstructed edition before it becomes the reference for Development Book 15 and Handbook v.2. No source, Git or runtime state was modified in producing this report.


---

# APPENDIX B — Development Book 14 (historical, verbatim; obsolete restart instructions)

# GARLICSMTP — DEVELOPMENT BOOK 14
## alpha.v0.1.4 English continuity edition — authoritative rapid-restart handoff

**Prepared:** 19 November 2026  
**Document:** `GarlicSMTP-development-book-14-v0.1.4-en.md`  
**Milestone label:** `alpha.v0.1.4` — a development milestone, **not** a verified Python package version, Git tag or GitHub Release.  
**Verified Git state (maintainer terminal):** `main` and `origin/main` at **`2a9efe5`** after successful GitHub push and fetch.  
**Last tag shown in Git history:** `v0.1.3` on `df0e29e`. This supersedes the earlier v0.1.3 handoff's historical statement that `v0.1.2-alpha` was the last confirmed tag.  
**Package metadata:** not inspected during this session; the older documentation reported `0.1.2a0`. Do not assume it now says `0.1.4` or `0.1.3`.  
**Repository:** https://github.com/giulsign/GarlicSMTP  
**Documentation language:** English. **Talk to the maintainer in Italian.**

> **START HERE IN THE NEXT CHAT.** Sections 0–10 below describe the latest verified handoff. The complete Development Book 13 (11 November) is preserved after the archive divider for historical continuity. Its earlier next-step instructions, test count, and Git-tag claims must not override this newer, date-scoped record. Do not confuse this development milestone with a packaged, audited or tagged release.

## 0. Sixty-second restart — what to do first

**Current result:** Phase **6.16 (Contacts integration in the Tkinter GUI) is complete**, its manual checks passed, and its two commits were published to GitHub `main`. The maintainer has **not selected the next feature yet**. Ask what to work on next; inspect the current files before changing anything. Do **not** reopen the finished Contacts work or begin a release-documentation overhaul unless requested.

**Last maintainer-reported complete regression:** `python -m pytest -q` → **2167 passed** (19 November 2026). Focused Contacts/Compose regression → **141 passed**. These numbers describe this checkout and this date; the prior Development Book 13 recorded **2832 passed** on 11 November for a different checkpoint. The discrepancy is **not explained** by the supplied evidence; do not infer missing tests, regressions or branch changes without investigation.

**Last reported manual GUI verification:** Contacts, Compose, Received and Sent **all OK**, on 19 November 2026. No new mail had to be sent for these checks.

**Development commands (WSL):**

```bash
cd /mnt/c/garlicsmtp
source .venv/bin/activate
python -m garlicsmtp.gui
# in another terminal when needed:
python -m pytest -q
```

**Git commands (WSL):** `cd /mnt/c/garlicsmtp`. **Git commands (Windows CMD):** `cd c:\GarlicSMTP` — `/mnt/c/...` is a WSL path and will not work in CMD. The maintainer successfully pushed from Windows CMD.

**Next-chat first response:** In Italian, acknowledge `alpha.v0.1.4` and `2a9efe5`, note that the GUI Contacts milestone is complete, and ask which *new* functionality or audit priority to tackle. For any code change, begin with a narrowly scoped read-only inspection and RED→GREEN test.

## 1. Exact Git provenance and publication

| Reference | Maintainer-confirmed state |
|---|---|
| `df0e29e` | Earlier `feat: add Onion website hosting and GUI configuration`; tagged `v0.1.3` in `git log` |
| `b59eaf1` | `feat(gui): complete contacts management and compose integration` |
| `2a9efe5` | `feat(gui): complete contacts integration and search (alpha.v0.1.4)` |
| Local branch | `main` |
| Remote branch | `origin/main`, at `2a9efe5` after push/fetch |
| Remote | `https://github.com/giulsign/GarlicSMTP.git` |
| Push evidence | `df0e29e..2a9efe5  main -> main` |
| Commit content | 16 selected files; 1,178 insertions, 29 deletions; three new test files |
| Version tag | **No `v0.1.4` tag was created in this session** |
| GitHub Release / build | **Not created or validated in this session** |

**Commit page:** https://github.com/giulsign/GarlicSMTP/commit/2a9efe5

The maintainer used explicit `git add -- <paths>`, verified `git diff --cached --check` (clean), inspected the staged 16-file stat, committed, and pushed. The working directory was intentionally **not clean**; unrelated local modifications were preserved.

**Last Windows CMD `git status -sb` after push:**

```text
## main...origin/main
 D docs/GarlicSMTP-development-book-12.md
 D docs/personalized_html/prova.html
 M python
 M tests/test_onion_presence_http_service.py
?? "ModuleNotFoundError\357\200\272"
?? docs/alpha_v0.1.3/
?? tatus
```

A prior WSL status also showed a modified `docs/alpha_v0.1.0/tree aggiornato bozza.txt` (with many whitespace/CRLF warnings); it was absent from the later Windows status. Do not assume why; check the actual current checkout. **Do not delete, restore, stage, reset, clean or commit any of these without the maintainer's instruction.** In particular, the modified `tests/test_onion_presence_http_service.py` was excluded from the Contacts commit; do not silently absorb it into a later change.

## 2. Completed work — Phase 6.15 and Phase 6.16

### 2.1 Phase 6.15 — Contacts → Compose (commit `b59eaf1`)

Contacts CRUD and selection from Compose were completed before the present 6.16 increment. The prior commit `b59eaf1` contains the Contacts management and Compose integration baseline. The exact contents should be read from Git if needed; do not treat this summary as a replacement for the commit diff.

### 2.2 Phase 6.16.1 — Show contact name in Compose

`ComposeSection` accepts the shared optional `contacts_view_model`. A label below **To** displays `Contatto: <saved name>` when the entered `.onion` address exactly matches a saved contact; it clears for unknown recipients and when fields are cleared. Typing updates it via `<KeyRelease>`; selecting a contact also refreshes it. The **To** field retains the original address, never a display-only `Name — address` string. The MainWindow passes the shared Contacts VM.

### 2.3 Phase 6.16.2 — Received

`tk_message_received_list_section.py` uses the Contacts VM to display a known sender as `Name — original.onion`, or the raw sender address if unknown. Message identity, selection and content remain unaffected. The MainWindow supplies the Contacts VM.

### 2.4 Phase 6.16.3 — Sent

`MessageSummary` has optional `recipient: str | None = None`. `MessageExplorerService` populates it from the first envelope recipient, if present, without modifying the envelope. The Sent list has a **To** column displaying a known contact name with its unchanged address or the raw address otherwise. The MainWindow supplies the Contacts VM. This is a **display summary**, not a claim that the mail was delivered remotely.

### 2.5 Phase 6.16.4 — Search in Contacts

`ContactsViewModel.filter_contacts(query)` matches both `name` and `onion_address` using `casefold()`; an empty query returns all contacts, and filtering does not mutate the address book. `ContactsSection` has a Search entry above the Treeview, backed by a `StringVar` with a `trace_add('write', ...)` refresh. CRUD remains intact. `get_contact_name()` and `format_contact_address()` provide the display mapping.

### 2.6 Phase 6.16.5 — Search in Compose contact selector

`ComposeSection._select_contact()` opens **one** `tk.Toplevel` titled `Select Contact`. It contains Search (label + entry), Treeview (`Name`, `Onion Address`), and `Use Contact`. The search variable is `tk.StringVar(master=self)` to remain compatible with a fake Toplevel used by the tests. Treeview rows are refreshed through `_refresh_contact_selector()`. The real VM's `filter_contacts()` is used when present; a compatibility fallback shows `contacts` for older test doubles without this method. This fallback is an intentional test-compatibility behavior, not a reason to duplicate the real filtering algorithm.

`_apply_selected_contact()` inserts only the selected original `.onion` address into **To**, closes the selector and updates the contact-name label. Double-click and Use Contact both work. Searching is case-insensitive by name or address; clearing the query restores the list. The recipient input is not modified merely by filtering.

**Regression defects resolved during TDD:** a `StringVar(master=contact_window)` initialized before the window; fake-window Tkinter attribute errors; missing `filter_contacts()` in legacy test doubles; fake widgets needing Label/Entry/get_children/delete stubs; and a **duplicate `tk.Toplevel()`** that caused two windows and split Search/Treeview between them. The duplicate was removed. Do not reintroduce it.

### 2.7 Phase 6.16.6 — Empirical GUI verification

| GUI area | Maintainer result | Verified behaviors |
|---|---|---|
| Contacts | **OK** | Search by name/address, case folding, clearing filter, no unintended data change |
| Compose | **OK** | Single selector window, search, Use Contact, double-click, original address in To, contact label updates |
| Received | **OK** | Known/unknown sender display, message usability and unchanged `.onion` addresses |
| Sent | **OK** | To column, known/unknown recipient display, message usability and unchanged `.onion` addresses |

These are **maintainer-reported manual checks**, not a separate independent GUI test. No mail delivery or new Tor-network test was required for this phase.

## 3. Files committed in `2a9efe5` (exact staging list)

**Application (8):**

```text
garlicsmtp/application/message_explorer.py
garlicsmtp/application/message_summary.py
garlicsmtp/gui/contacts_view_model.py
garlicsmtp/gui/tk_compose_section.py
garlicsmtp/gui/tk_contacts_section.py
garlicsmtp/gui/tk_main_window.py
garlicsmtp/gui/tk_message_received_list_section.py
garlicsmtp/gui/tk_message_sent_list_section.py
```

**Tests (8):**

```text
tests/test_application_message_summary.py
tests/test_contacts_view_model.py
tests/test_gui_tk_compose_section.py
tests/test_gui_tk_main_window.py
tests/test_gui_tk_message_received_list_section.py
tests/test_gui_tk_message_sent_list_section.py
tests/test_message_explorer.py
tests/test_tk_contacts_section.py
```

New test files in this commit: `test_application_message_summary.py`, `test_gui_tk_message_received_list_section.py`, `test_gui_tk_message_sent_list_section.py`. No unrelated docs, presence HTTP service test, or scratch files were committed.

## 4. Automated test evidence (do not conflate baselines)

| Date / scope | Reported result | Meaning |
|---|---:|---|
| 11 November 2026, earlier Website/CSP development | 2,832 passed | Historical full-suite result in Development Book 13; checkout/test composition not reconciled with November 19 |
| 19 November 2026, Contacts/Compose/VM/repository focused regression | **141 passed** | Focused regression after Compose selector search tests |
| 19 November 2026, complete `python -m pytest -q` | **2,167 passed** | Latest reported complete regression for the Contacts milestone |
| 19 November 2026, empirical GUI | **4/4 OK** | Contacts, Compose, Received, Sent |

The assistant did not execute tests in the maintainer's local WSL checkout. Test counts are not a security certification, clean-install validation, or proof that every network path is safe. The smaller count versus November 11 remains **unexplained** and is a suitable read-only question only if relevant to the next task.

**Useful focused commands:**

```bash
python -m pytest tests/test_gui_tk_compose_section.py -q
python -m pytest \
  tests/test_gui_tk_compose_section.py \
  tests/test_tk_contacts_section.py \
  tests/test_contacts_view_model.py \
  tests/test_contacts_repository.py -q
python -m pytest -q
```

## 5. Technical architecture carried forward

GarlicSMTP is experimental, source-available Python 3.12+ software for Onion-to-Onion SMTP messaging with an IMAP component, Tkinter GUI, persistent queue and mailbox stores. Its documented cryptographic mechanisms include X25519 key discovery/pinning, HKDF, ChaCha20-Poly1305 authenticated encryption and Ed25519 signatures; SQLCipher protects the Received, Sent and Queue stores and GSAT v1 protects local attachment content/metadata in the documented implementation. Authentication, offline recovery and DEK handling remain sensitive. This is an implementation description, **not** a security guarantee.

**Onion Website functionality (prior milestone, still relevant):** the optional Website publishes a selected HTML entrypoint and local assets via the Onion HTTP service, with page precedence **Website > Custom Presence > default page**. The Website CSP was loosened on 11 November for a real 4STL site's inline scripts/styles: `script-src 'self' 'unsafe-inline'` and `style-src 'self' 'unsafe-inline'`; the non-Website branch retains `script-src 'none'` and `style-src 'none'`. This is an explicit security/compatibility tradeoff, not blanket permission for untrusted site content. The maintainer reported a successful Tor Browser check of the site. The HTTP service and GUI preferences details are in the archived Book 13 below.

**Earlier experimental network evidence:** the 5 November integrated audit reports bidirectional Onion-to-Onion SMTP under the tested nftables restrictions (T0–T4, T8), not universal anonymity, leak freedom, or a full penetration test. Refer to `GarlicSMTP_Integrated_Audit_2026-11-05_T8` for exact limits.

**Installer/environment:** `install/manifest.toml` historically declared Ubuntu 24.04, Kali 2026.1 and Debian 13. WSL Ubuntu is the development environment, not a native Windows release target. Development GUI uses `python -m garlicsmtp.gui`; installed launcher and configuration paths are different. Never run `sudo ./install.sh` or global `sudo pip` as a convenience workaround.

**Licensing:** GarlicSMTP original code is source-available under PolyForm Noncommercial 1.0.0, not an OSI-approved open-source license; separate commercial licensing may be arranged. Contributor CLA, third-party licenses, notices, and security reporting remain governed by the repository's `LICENSE`, `CLA.md`, `CONTRIBUTING.md`, `COMMERCIAL-LICENSE.md`, `THIRD_PARTY_LICENSES.md`, `SECURITY.md`. Do not replace authoritative legal text with this summary.

## 6. Outstanding limitations and audit items

- **A-14:** historical static finding about SQLite IMAP UID monotonicity after deletion of the highest UID; do not mark resolved without current code/test evidence.
- **Lifecycle and persistence:** older A-02, A-03/C-07, A-08 and A-11 items require finding-specific verification; some resource cleanup improvements were reported in the 29 October follow-up, not a universal closure.
- **Tor recovery:** automatic recovery/republication after Tor control loss not established as universally reliable.
- **Security scope:** no independent professional security audit, comprehensive anonymity guarantee, complete backup/restore certification, all-file encryption proof, or validated legacy plaintext migration.
- **Release readiness:** do not infer fresh wheel/sdist, clean install, upgrade validation, or tag `v0.1.4` from this development commit. Verify `pyproject.toml`, `garlicsmtp/__init__.py`, installer manifests and release artifacts separately if release work is requested.
- **Website CSP:** `unsafe-inline` permits inline JS/CSS for Website mode. Treat changes as a separate TDD/security decision; preserve the stricter default/Custom Presence mode.
- **Unrelated local changes:** the dirty working tree and `tests/test_onion_presence_http_service.py` must be respected.

The dated audit documents are historical sources, not an automatically updated issue tracker. Check current implementation before deciding whether an old finding remains open.

## 7. Required collaboration protocol for the next chat

1. **Respond in Italian; write requested project documentation in English.** Work collaboratively in small, explicit steps; the maintainer runs commands and pastes outputs.
2. **Read current source and nearby tests first.** Do not assume the archival code is current. Give precise file paths, insertion points and commands.
3. **TDD:** one behavior, one failing focused test (**RED**), smallest production change (**GREEN**), focused regression, full suite when appropriate, then empirical GUI/network check if relevant.
4. **Preserve original `.onion` strings** in message data and recipient fields. Names are display-only; never replace routing addresses with `Name — address`.
5. Do not alter SMTP/IMAP, Tor, cryptography, keys, databases, mailboxes, sending or live service settings as incidental GUI cleanup.
6. No destructive operations, `git reset`, `git clean`, broad staging, force push, version tag, GitHub Release or installer changes without explicit authorization. Stage only scoped paths after reviewing `git diff` and `git diff --cached`.
7. Treat successful tests and user observations as scoped evidence; distinguish author-reported results from independent verification. Do not fabricate test results or repo state.
8. For release work, ask whether `alpha.v0.1.4` is to become an actual package version/tag. It was **not** done in this session.

## 8. Safe read-only restart checklist

```bash
cd /mnt/c/garlicsmtp
source .venv/bin/activate
git status --short
git log -4 --oneline --decorate
git branch -vv
git remote -v
# only if needed for the selected task:
python -m pytest -q
```

If in Windows CMD, use `cd c:\GarlicSMTP`, not `/mnt/c/garlicsmtp`. Avoid displaying sensitive TOML values, Onion service private keys, recovery material or message bodies when requesting diagnostic excerpts. Verify the present source with `sed`, `rg` or `git show` rather than assuming historical snippets are exact.

## 9. Suggested first message to the maintainer in the next chat

> We are resuming GarlicSMTP after the `alpha.v0.1.4` Contacts milestone: `main`/`origin/main` at `2a9efe5`, 2,167 tests reported passing, and manual checks for Contacts/Compose/Received/Sent completed. The prior `v0.1.3` tag remains the last one shown; no `v0.1.4` tag or package release was created. Unrelated local changes remain untouched. Which next functionality or audit item would you like to address? We will inspect the relevant code first and proceed RED → GREEN in small steps.

Use Italian for the actual conversation; this English sample is documentation text only.

## 10. Sources, precedence and evidence boundary

**Latest authority:** the maintainer's 19 November terminal outputs (pytest, Git commit, Git push, `git status`, `git log`) and manual GUI results in the present conversation. **Prior authority:** Development Book 13 v0.1.3, Handbook v0.1.3, historical audit and architecture documents supplied as attachments. **Implementation authority:** current repository source and tests when subsequently inspected. No repository checkout or independent audit was performed to author this document.

The archived book below is preserved verbatim for historical detail and citations to prior code behavior. Its dated next-action instructions and version/test checkpoints are superseded by the current sections above.

---

# ARCHIVE — DEVELOPMENT BOOK 13 (11 NOVEMBER 2026; VERBATIM)

# GARLICSMTP — DEVELOPMENT BOOK 13
## v0.1.3 English continuity edition — rapid restart handoff

**Document date:** 11 November 2026  
**Document edition:** `v0.1.3` (documentation version only)  
**Software version last maintainer-confirmed:** `0.1.2a0`; **Git tag last maintainer-confirmed:** `v0.1.2-alpha`  
**Repository:** https://github.com/giulsign/GarlicSMTP  
**Language:** English documentation; communicate with the maintainer in Italian.  
**Evidence:** Supplied prior development books and handbook, plus the maintainer's test output and live Tor Browser observations in the 11 November conversation. No repository checkout, Git status, packaging, installer, or independent security assessment was performed in preparing this edition.

> **READ THIS CURRENT HANDOFF FIRST.** The complete previous v0.1.2-BIS Development Book is preserved below as a dated archival source, including an even older October handoff. Its instructions to resume documentation-only review or Git consolidation are **superseded**. This document's current sections govern the next chat. Do not infer that a `v0.1.3` source version, tag, release, or publication exists.

## 0. Immediate state and first action in the next chat

**Current milestone:** Optional Website publishing on the application's Tor Onion Service has been developed, exercised through Tkinter, and manually verified with a real existing multi-page website (4STL). The maintainer reports that the complete site now works in Tor Browser after a narrowly scoped Website CSP compatibility change. The latest reported full regression is **`2832 passed`**, from `python -m pytest -q`, on 11 November 2026. This is a maintainer-reported development checkout result, not a run performed for this document and not a tagged release artifact qualification. An earlier full-suite checkpoint in the same work was `2032 passed`; the reason for the count difference was not investigated and must not be guessed.

**Recommended next step:** Establish the maintainer's next priority before editing anything: (a) further Website security hardening and compatibility work, (b) documentation/release consolidation, or (c) a different scoped feature. If the maintainer chooses security hardening, start with a read-only review of the Website CSP and a single failing test for the agreed policy, not a speculative rewrite. If they choose release work, request explicit permission for read-only Git inventory; never assume that the working tree is clean or that a `v0.1.3` tag exists.

**Development command** (existing WSL checkout and prepared virtual environment):

```bash
cd /mnt/c/garlicsmtp
source .venv/bin/activate
python -m garlicsmtp.gui
```

**Regression command:** `python -m pytest -q`. Only request a new run when useful for the agreed next task; the last run is already reported passing.

## 1. Completed Website / Onion Presence development

### 1.1 Functional behavior

- A user-selected Website entrypoint HTML file can be published at the root URL `/` of the application's Tor Onion HTTP service. Relative CSS, JavaScript, images, nested files and directories are served from the selected entrypoint's parent directory. The endpoint `/health` remains available in the documented service implementation.
- Effective page priority is **Website > Custom Presence > default page**. This is a page-selection rule; it does not replace the SMTP/IMAP Onion messaging functionality.
- HTTP file handling is intended to reject traversal outside the Website root and symlink escapes; missing/invalid files return errors. MIME type detection uses `mimetypes` with a binary fallback. These paths have automated tests in the development history; do not describe this as a comprehensive penetration test.
- The Tkinter **Onion Page** preferences section shows separate **Custom Presence** and **Website** checkboxes and HTML file selectors. The maintainer confirmed that both appear and the GUI starts correctly.
- The Website HTML path can be relative to the settings TOML directory. The GUI resolves it for file validation, checks that the selected Website entrypoint is a file, and preserves the original relative representation when saving. The preferences layer rejects directories for both enabled modes and rejects empty enabled paths.

### 1.2 Configuration and persistence

TOML section `[tor]` includes these keys:

```toml
[tor]
onion_custom_page_enabled = false
onion_custom_page_path = ""
onion_website_enabled = false
onion_website_index_path = ""
```

These are illustrative values, **not** an instruction to overwrite the maintainer's current configuration. The Website and Custom Presence settings are saved together via `save_onion_combined_settings`, so a single user Save action is intended to produce one atomic `os.replace`, preserving unrelated TOML settings, inline comments and existing file permissions. The writer uses a temporary file and filesystem synchronization. Avoid splitting the GUI Save into two independent writes.

### 1.3 Relevant implementation and test files

| Area | File / symbol |
|---|---|
| HTTP service, routing, file security and CSP | `garlicsmtp/application/onion_presence_http_service.py` |
| TOML atomic writer | `garlicsmtp/configuration/onion_page_writer.py` — `save_onion_combined_settings` |
| Preferences model/validation | `garlicsmtp/gui/onion_page_preferences.py` — `OnionPagePreferences` |
| Tkinter UI and combined Save | `garlicsmtp/gui/tk_onion_page_section.py` — `OnionPageSection` |
| HTTP service regression | `tests/test_onion_presence_http_service.py` |
| Writer regression | `tests/test_onion_page_configuration_writer.py` |
| Preferences regression | `tests/test_onion_page_preferences.py` |
| GUI regression | `tests/test_tk_onion_page_section.py` |

The relevant HTTP CSP test is:

```bash
python -m pytest -q tests/test_onion_presence_http_service.py::test_onion_presence_http_service_website_uses_local_assets_csp
```

### 1.4 The 4STL live-site failure, diagnosis and fix (11 November)

**Initial symptom:** Tor Browser reached the `.onion` URL but showed a blank root page. Viewing source (`Ctrl+U`) revealed the actual selected 4STL `index.html`, whose body was empty and whose inline JavaScript redirected to `index_it.html` or `index_en.html` based on browser language. Direct navigation to `/index_it.html` showed a full-page cookie disclaimer; unformatted links briefly appeared during load, but no usable dismiss control was available. The supplied Italian HTML used inline `<style>`, `style=` attributes, inline `<script>`, and mouse event handlers such as `onmouseover="closePopup2()"` as well as local `popups.js` and `lang.js`.

**Confirmed server configuration before change:** Website mode sent `script-src 'self'; style-src 'self'`; non-Website mode sent `script-src 'none'; style-src 'none'`. `'self'` permits same-origin external JS/CSS but not inline scripts, inline event handlers, or inline styles. Thus the Website policy was incompatible with this particular site's inline content. The site symptoms and subsequent success support that diagnosis; no browser console capture was supplied.

**TDD microcycle:** The maintainer modified only the Website CSP assertion in `tests/test_onion_presence_http_service.py` to expect inline compatibility. The focused test failed as expected (`1 failed`, assertion at approximately line 1091). They then modified only the Website branch of `garlicsmtp/application/onion_presence_http_service.py` and reran the focused test (`1 passed`). The maintainer subsequently ran the full suite (`2832 passed`) and reported that the complete 4STL website works in Tor Browser.

**Current reported Website CSP** (verify against the current checkout before further changes):

```text
default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self'; connect-src 'none'; font-src 'self'; object-src 'none'; frame-src 'none'; form-action 'none'; base-uri 'none'
```

**Non-Website branch remains restrictive:** `script-src 'none'; style-src 'none'` (along with the other restrictive directives). This separation must be preserved in subsequent work.

**Security tradeoff:** `unsafe-inline` deliberately weakens the Website policy, allowing JavaScript embedded in published HTML and inline event handlers. Publish only trusted, reviewed site files. This change does **not** mean the Website feature is safe for arbitrary untrusted HTML, does not make remote analytics requests automatically permissible (`connect-src 'none'` remains), and is not a security certification. The supplied 4STL HTML referenced an external Open Web Analytics script at `https://www.4stl.it/dir/`; external resources can create privacy implications, and the current `script-src 'self'` does not authorize that external script. The maintainer's report that the site works does not establish that external analytics executes or that no network requests are attempted.

## 2. Current evidence ledger (do not mix checkpoints)

| Date / phase | Evidence | Interpretation |
|---|---|---|
| 27–29 October 2026 | Static audit and post-audit follow-up | Dated scoped findings, not independent certification |
| 4–5 November 2026 | T0–T4 and T8 bilateral Onion SMTP tests | Dated experimental transport results; no universal leak-free/anonymity claim |
| 6 November 2026 documentation review | `1993 passed` historically reported; package `0.1.2a0` and tag `v0.1.2-alpha` maintainer-confirmed | Historical development and version evidence, not a verified distribution |
| Website development before final CSP change | `2032 passed` full-suite checkpoint reported | Earlier result in this work; count discrepancy not explained |
| 11 November 2026 focused CSP RED | `1 failed` | Expected mismatch after updating test assertion |
| 11 November 2026 focused CSP GREEN | `1 passed` | Website CSP matches updated test expectation |
| 11 November 2026 full regression | **`2832 passed`** | Latest maintainer-reported development checkout test run |
| 11 November 2026 manual Tor Browser | 4STL Website works completely after CSP change | User-reported functional runtime validation, not a broad security assessment |

## 3. Architecture and safety invariants retained from earlier books

GarlicSMTP is a Python 3.12+ Tkinter SMTP/IMAP application using Tor Onion Services, persistent message queues, SQLCipher databases for Received/Sent/Queue, encrypted GSAT v1 application attachment storage, X25519/ChaCha20-Poly1305 E2EE, and Ed25519 signatures. Onion, encryption, and signing identities are distinct. Remote E2EE content must be encrypted before enqueueing; TOFU/pinning is relevant for peer keys. **Sent** is local acceptance, not a delivery receipt; **Retry pending** advances queue eligibility, not proof of delivery.

The documented local stores use a 32-byte DEK; password and offline recovery key independently wrap the same DEK. Do not destroy identities or databases during troubleshooting. Exported attachments are plaintext at the destination. GUI authentication and DEK unlock must precede receiving. Reported SMTP limits: 64 KiB per line, 2,097,152 bytes per message, 1,048,576 bytes per attachment. The license is **PolyForm Noncommercial 1.0.0**, source-available but not OSI-approved open source. Declared installer profiles: Ubuntu 24.04, Kali 2026.1 and Debian 13; do not infer that exact release artifacts were clean-install tested on all three.

Older audit questions such as A-14 (SQLite IMAP UID monotonicity after deletion of the highest UID) and D-09 (historical Ubuntu manifest completeness) require finding-specific current evidence. Do not silently mark them fixed or currently broken. Tor readiness is not proof of external reachability or anonymity. Backup/restore, full at-rest coverage, migration, and independent security review remain unestablished by these supplied records.

## 4. Working agreement for the next chat

1. **One microstep at a time.** The maintainer manually edits their checkout, executes commands, and reports outcomes. The assistant must not claim to have run their local tests.
2. For code changes: inspect the relevant current source/test excerpt; define one focused behavior; add a focused failing test (RED); make the smallest implementation change (GREEN); run focused and then full regression; separately perform a live Tor Browser check if relevant.
3. Do not run or request Git staging, commit, tag, push, reset, clean, release publication, destructive installation/uninstallation, or changes to real keys/mailboxes without explicit permission. Avoid blanket `git add .`.
4. Keep the Website/Custom Presence/default precedence and the strict non-Website CSP. Treat future Website CSP hardening as a **separate design decision**, not an automatic reversal of the user-validated 4STL compatibility fix.
5. Preserve unrelated TOML fields, permissions, relative path behavior, existing site files, databases, Onion identities, recovery secrets and private keys.
6. The documentation version `v0.1.3` does **not** assert that package metadata, Git tags, GitHub Release assets, installer or release notes have been updated. Verify these explicitly if the next task is a release.

## 5. Suggested safe next-session investigation (only if requested)

For Website behavior or CSP work, ask the maintainer to show a small relevant excerpt before editing:

```bash
sed -n '280,355p' garlicsmtp/application/onion_presence_http_service.py
sed -n '1050,1110p' tests/test_onion_presence_http_service.py
```

For GUI/config work, inspect the specific functions in `onion_page_writer.py`, `onion_page_preferences.py`, and `tk_onion_page_section.py` first. If the user asks for release consolidation, establish scope and request a read-only Git inventory **only with their permission**; do not assume the v0.1.2-alpha tag points at this latest Website work.

## 6. Copy-and-paste opening declaration for the next chat

```text
START — GARLICSMTP DEVELOPMENT CONTINUITY (DOCUMENTS v0.1.3, 11 NOV 2026)

Continue GarlicSMTP, repository https://github.com/giulsign/GarlicSMTP.
Read the CURRENT sections 0–6 of the attached
GarlicSMTP-development-book-13-v0.1.3-en.md and the accompanying
GarlicSMTP-Handbook-v0.1.3-en.txt first. Older appendices are historical;
do not follow their obsolete Git-consolidation or documentation-only orders.

I work in WSL Ubuntu at /mnt/c/garlicsmtp with an existing .venv.
Development GUI: python -m garlicsmtp.gui.
I edit and run commands myself; communicate with me in Italian.
Documentation and code comments should be in English unless requested.

Current feature: Website publishing over the GarlicSMTP Tor Onion HTTP
service, with GUI Website and Custom Presence selectors, atomic combined
TOML save, safe relative-asset serving, and priority Website > Custom
Presence > default. A real 4STL site now works in Tor Browser.

Latest reported full developer regression on 11 Nov 2026: 2832 passed.
Focused Website CSP test: RED 1 failed, GREEN 1 passed. Website CSP now
allows 'unsafe-inline' for script-src and style-src in Website mode only;
non-Website mode retains script-src/style-src 'none'. This is a security
tradeoff for trusted legacy sites, not a certification.

The documents are edition v0.1.3; do NOT assume project version 0.1.3,
a new Git tag, release artifacts, or that the latest code was committed.
Last maintainer-confirmed project version/tag: 0.1.2a0/v0.1.2-alpha.
Do not assume historical audit issues are closed.

STRICT METHOD: one TDD microstep at a time; ask for actual source excerpts
before patches; RED -> minimal GREEN -> focused/full regression -> live
check when relevant. Never run Git or destructive commands without my
explicit authorization. Protect private keys, mail data and identities.

FIRST RESPONSE: Briefly confirm the current state in Italian and ask me
which next micro-goal to pursue. Do not start Git or modify code.

END — GARLICSMTP DEVELOPMENT CONTINUITY
```

---

# ARCHIVE — Prior v0.1.2-BIS Development Book 13 (preserved for provenance)

**Archival warning:** The following text is retained as historical documentation. Its operational status, test counts, next-action instructions, and embedded opening declarations are superseded by Sections 0–6 above. It includes older archival material and should not be treated as a current command sequence.

# GARLICSMTP — DEVELOPMENT BOOK 13
## Operational documentation handoff — `v0.1.2-alpha`

**Edition:** 13 · operational revision proposed 6 November 2026  
**Project version:** `0.1.2a0` (maintainer-confirmed alignment of `pyproject.toml` and `garlicsmtp/__init__.py`)  
**Git tag:** `v0.1.2-alpha` (maintainer-confirmed as present on GitHub)  
**Repository:** https://github.com/giulsign/GarlicSMTP  
**Status:** Code consolidated on GitHub, as confirmed by the maintainer. Documentation review in progress, one document at a time. This revision awaits approval.  
**Language:** English project documentation; assistant/user coordination in Italian.  
**Evidence:** Maintainer confirmations, supplied documentation and tree snapshots, dated audit reports. No new source inspection, tests, Git operation or GitHub Release inspection was performed for this revision.

> **Current instruction:** Continue the documentation consistency review, one document per approval. Do not restart Git consolidation, alter source code, execute tests, or perform Git operations as part of this task. The October pre-consolidation instructions are preserved verbatim in the historical appendix, but are **not current instructions**.

## 1. Current operational status and evidence limits

GarlicSMTP is a Python/Tkinter SMTP/IMAP application using Tor Onion Services, persistent mail queues, encrypted databases and encrypted attachment storage. Its project license is **PolyForm Noncommercial 1.0.0**, a source-available noncommercial license, not an OSI-approved open-source license; separate commercial permissions require an agreement.

The maintainer confirms that source and package version declarations are aligned to **`0.1.2a0`**, that the **`v0.1.2-alpha` Git tag exists on GitHub**, and that source-code consolidation is complete. These are user-confirmed facts, not independently checked repository observations. The existence of a tag does **not** by itself establish a GitHub Release, downloadable wheel/sdist, artifact hashes, reproducible packaging or clean-install qualification. The supplied local `dist/` listing includes historical `0.1.0a0` files, not validated `0.1.2a0` distributions.

The reported complete development regression was **1,993 tests passing**, recorded before this documentation revision. No test suite was executed in this review and the count must not be presented as a verified result for the exact tagged commit. The supported installation profiles described in the documentation are **Ubuntu 24.04, Kali 2026.1 and Debian 13**; do not infer that a clean installation of the exact tagged source has been retested on all three.

## 2. Architecture and security boundaries

The application uses Tor Onion Services for its documented peer transport, SMTP/IMAP components, a persistent retry queue, X25519/ChaCha20-Poly1305 encryption and Ed25519 signatures. Onion identity, encryption identity and signing identity are distinct. Remote E2EE content is encrypted before enqueueing; peer-key TOFU/pinning remains relevant.

Received, Sent and Queue data use SQLCipher with a 32-byte data-encryption key (DEK) in the documented standard paths. Password and offline recovery key independently protect the same DEK. The application attachment store uses GSAT v1 encrypted blobs; exported attachments are readable at their destination. Do not claim universal encryption of logs, caches, temporary files, backups, private-key material or legacy data without specific evidence.

**Sent** denotes local application acceptance, not confirmed remote delivery. **Retry pending** denotes renewed eligibility for delivery attempts, not delivery success. GUI login/setup and successful DEK unlock precede receiving in the documented workflow. Tor readiness does not itself prove remote `.onion` reachability, absence of traffic leaks or guaranteed anonymity. No independent cryptographic/security certification is established.

Reported SMTP bounds: **64 KiB per line**, **2 MiB / 2,097,152 bytes per message**, and **1 MiB / 1,048,576 bytes per attachment**. Do not generalize these beyond their documented enforcement paths.

## 3. Dated verification history — T0–T4 and T8

The integrated audit dated **4–5 November 2026** records T0–T4 Onion-to-Onion SMTP experiments between a WSL2 Ubuntu environment and an Ubuntu 24.04 VirtualBox VM, including conventional DNS TCP/UDP port 53 blocking in the documented test scenarios. It reports bidirectional Onion SMTP delivery in the tested configuration.

**T8** additionally used temporary `nftables` OUTPUT filtering on both hosts, allowing loopback and Tor-service-user traffic while blocking other direct outbound connections. The audit records blocked direct attempts, successful SOCKS5 handshake/Tor CONNECT checks, and successful Onion SMTP delivery in both directions. The temporary firewall tables were removed and cleanup was checked.

These are **dated experimental observations**. They do not prove universal absence of leaks, comprehensive IPv6/UDP/ICMP coverage, anonymity against all adversaries, permanent default firewall isolation, installer correctness, packaged-artifact validity, or new attachment-test success. Do not turn the experimental rules into end-user installation instructions without a separate reviewed procedure.

## 4. Historical audits and unresolved evidentiary questions

The **27 October 2026** static audit and **29 October** post-audit follow-up remain historical records. A-14 (SQLite IMAP UID monotonicity following deletion of the highest UID) and D-09 (Ubuntu manifest profile completeness in the then-reviewed source) are among the recorded findings. The dated audit material alone does not prove that these findings persist in the subsequently consolidated tagged source, nor does T8 establish their closure. Their **current disposition is unverified by this documentation review**. Do not silently label them either open current defects or fixed current defects.

The historical follow-up also records targeted work on duplicate pytest definitions, assertion quality, installer password validation ordering, socket/thread/resource ownership, logging privacy, queue retry and transaction handling, IMAP authentication/session state, loopback binding and SMTP input bounds. Treat those as reported, scoped outcomes rather than independent security certification.

Backup/restore, migration of legacy plaintext, end-to-end upgrade qualification, automatic Tor recovery after control loss, comprehensive at-rest coverage and independent audit are not established solely by these records.

## 5. Documentation review — approvals and current task

The user directed a **documentation-only** cross-check, requiring **one document at a time**, explicit approval before proceeding, and escalation of substantive contradictions for the user's decision. No source changes, tests or Git operations are authorized by this workflow.

| Sequence | Document | Decision in current review |
|---|---|---|
| 1 | `README.md` | Revised proposal approved |
| 2 | `CHANGELOG.md` | Revised proposal approved |
| 3 | `SECURITY.md` | Revised proposal approved |
| 4 | `CONTRIBUTING.md` | Revised proposal approved |
| 5 | `CLA.md` | Revised proposal approved; legal clauses retained |
| 6 | `THIRD_PARTY_LICENSES.md` | Revised proposal approved; artifact licensing verification still distinct |
| 7 | `COMMERCIAL-LICENSE.md` | Revised proposal approved; contractual terms retained |
| 8 | `NOTICE` | Revised proposal approved; legal notices retained |
| 9 | `LICENSE` | Explicitly confirmed unchanged |
| 10 | `installation-architecture.md` | Revised proposal approved |
| 11 | `quicklaunch.md` | Revised proposal approved |
| 12 | `GarlicSMTP-Handbook.txt` | Revised proposal approved |
| 13 | **This Development Book 13** | **Proposal awaiting approval** |

Approval here means the user accepted the proposed documentation content in conversation; it does **not** prove that files have been copied to canonical repository paths, committed, pushed or included in a GitHub Release.

**Paths and translations:** The supplied local project tree shows `docs/quicklaunch.md`; older references to `quicklaunch-en.md` are stale for that tree. Historical document names such as `installation-architecture-en.md` and `GarlicSMTP-development-book-12.md` must be interpreted in their dated context. A local tree snapshot is not a Git-tracked file inventory; archive copies, backups and build outputs must not be mistaken for release content. Verify any repository path before publishing a hyperlink.

**Next documentation action after approval:** Select the next not-yet-reviewed document from the uploaded corpus, compare it with all approved documents and the dated audit evidence, and either propose **one** revision or state that no changes are required. Stop and request the maintainer's decision if a substantive contradiction cannot be reconciled without assumptions. Do not rewrite historical audit reports to make them agree with current status.

## 6. Safe working protocol and open release-artifact questions

- Preserve the consolidated source; documentation updates are drafted as separate files for review.
- No code patch, test execution, installer/uninstaller operation, Git staging, commit, tag creation, push, reset, clean or publication as part of the present task.
- Protect real databases, mail content, recovery keys, passwords, Onion private identities, signing/encryption keys and backups.
- Do not claim verified `0.1.2a0` wheels, source distributions, hashes, clean-install tests or GitHub Release assets without separate evidence.
- If future work expands to packaging or source verification, obtain a new explicit scope and use actual repository evidence; the historical October consolidation checklist is **not authorization**.
- Preserve the 27 October and 4–5 November audits as dated records. Reconcile their current relevance in commentary or new documentation, not by silently editing original findings.

## 7. Updated opening declaration for a future documentation conversation

The following block supersedes the **historical Git-consolidation opening declaration** retained in the appendix.

```text
START — GARLICSMTP v0.1.2-alpha DOCUMENTATION CONTINUITY

We are continuing GarlicSMTP (https://github.com/giulsign/GarlicSMTP).
The maintainer confirms: project/package version 0.1.2a0, Git tag
v0.1.2-alpha present on GitHub, and source-code consolidation complete.
These confirmations do not prove GitHub Release assets or validated packages.

Read the current operational Sections 1–7 of Development Book 13 first.
Its appendix preserves the 29 October pre-Git document as historical material:
DO NOT follow its obsolete instructions to start Git consolidation or create
the already existing tag.

Scope: documentation only. Compare the uploaded project documents, approved
revisions, project-tree snapshots, and dated audits. Work on ONE document
at a time. Alert the user and await a decision if a substantive contradiction
requires choosing between incompatible claims. Produce a proposed document
only when necessary and wait for explicit approval before continuing.

Previously approved in this review: README, CHANGELOG, SECURITY,
CONTRIBUTING, CLA, THIRD_PARTY_LICENSES, COMMERCIAL-LICENSE, NOTICE,
installation-architecture, quicklaunch and Handbook. LICENSE was explicitly
confirmed unchanged. Development Book 13 approval must be confirmed separately.

Historical 1,993 passing tests are developer-reported, not newly executed.
T0–T4 and T8 are dated experimental Onion SMTP results, not a blanket
anonymity/security certification or fresh installation test. Historical
audit findings A-14/D-09 cannot be declared current or fixed without
finding-specific current evidence.

Do not modify code, run tests, execute Git operations, or assume any
downloadable release artifact exists. Respond in Italian; author project
documentation in English.

FIRST RESPONSE: Confirm the document review scope, identify the next
document for cross-check, and raise any genuine unresolved conflict before
editing. Do not restart Git consolidation.

END — GARLICSMTP DOCUMENTATION CONTINUITY
```

---

# Appendix A — Original Development Book 13 (29 October 2026), preserved verbatim

**ARCHIVAL NOTICE:** Everything below this line reproduces the original 29 October Development Book 13 without alteration. Its pre-Git status, proposed version bump, tag-creation instructions, Git inventory commands, approval list and new-chat opening declaration are **historical**, not instructions for the current documentation review. The operational Sections 1–7 above take precedence for current project status. The original Book 13 itself embeds an older Book 12 excerpt, likewise historical.

# GARLICSMTP — DEVELOPMENT BOOK 13
## Definitive pre-Git-consolidation handoff for `v0.1.2-alpha`

**Edition:** 13 · 29 October 2026
**Scope:** Complete the documentation/review handoff and begin the **Git consolidation and release preparation** in the next chat.
**Working release target:** `v0.1.2-alpha` (proposed Python package version `0.1.2a0`).
**Status:** Documentation review completed; Git consolidation, exact release commit, tag, artifacts and publication **not yet performed or verified**.
**Language:** English-only project documentation.
**Authority:** The actual checkout, source, tests, manifests and Git state supersede this book. Do not treat this handoff as evidence of a clean Git tree or a published release.

> **Primary instruction for the next chat:** Do **not** reopen the already approved documentation review. Start with a read-only Git inventory and prepare a precise, user-approved consolidation plan. The user executes repository commands and approves each consequential Git operation. Do not commit, tag, push, publish, delete, reset or clean without explicit authorization.

## 1. What has been completed in the current work session

The original AI-assisted static audit dated **27 October 2026** was a read-only assessment, not a penetration test or security certification. The subsequent development work and the documentation review are recorded in the approved **29 October post-audit follow-up**. That addendum preserves the original audit's historical findings rather than rewriting them.

The **complete development pytest suite subsequently reported 1,993 passing tests**. This supersedes the previous `1,974 passed` development checkpoint for recency, not as proof that a release wheel, source distribution, clean install or tagged revision has been tested. Earlier checkpoints (`1,797`, `1,830`, `1,844`, `1,974`) remain valid only as dated history.

The following follow-up activities were reported and reviewed:

| ID | Recorded follow-up | Evidence boundary |
|---|---|---|
| B-01 | Duplicate/shadowed pytest test definitions addressed | Later full suite reported passing; do not infer exhaustive coverage |
| B-03 | Weak test assertions strengthened | Focused test-quality improvement |
| D-05 | IMAP installer password validation moved ahead of avoidable side effects | Does not prove a fresh release installation |
| A-08a | Socket/thread/resource ownership cleanup across TCPServer, SOCKS5 client/connection, text connection, SMTP transport and IMAP/SMTP startup/shutdown | Does not close every wider A-02, A-03/C-07 or A-08 concern |
| S-01 | Logging privacy inspected; no defect identified in the examined path | Not a universal logging privacy certification |
| S-02 | Queue unexpected exceptions handled with retry/backoff | Within examined queue path |
| S-03 | SQLCipher queue duplicate-insert transaction recovery checked | Within tested transaction path |
| S-04 | IMAP authentication/session state checked | Within inspected/tested paths |
| S-05 / S-06 | SMTP/IMAP listeners reject non-loopback binds and accept `127.0.0.x` loopback | No claim of network-wide hardening |
| S-07 | SMTP incomplete-DATA EOF inspected; no defect identified | No blanket SMTP parser certification |
| S-08 | SMTP input bounds established | 64 KiB line; 2 MiB / 2,097,152-byte message; 1 MiB / 1,048,576-byte attachment |

**Still open / not demonstrated closed:** A-14 (SQLite IMAP UID monotonicity, `MAX(uid)+1` after highest-UID deletion); the broader lifecycle issues A-02, A-03/C-07, A-08 and trust-store persistence A-11 should not be declared closed without current evidence. Tor automatic recovery/republication after control loss, complete backup/restore, legacy plaintext migration, exhaustive at-rest coverage and independent security review are not established. Treat any other historical audit observation as requiring source-specific re-evaluation before claiming closure.

## 2. Release baseline and environments

- Canonical remote: `https://github.com/giulsign/GarlicSMTP.git`.
- Development checkout historically used by the user: `/mnt/c/garlicsmtp` in WSL Ubuntu; the user executes shell commands manually.
- `pyproject.toml` was last inspected declaring **`0.1.1a0`**, Python `>=3.12`, `LicenseRef-PolyForm-Noncommercial-1.0.0`, and `LICENSE`, `NOTICE`, `THIRD_PARTY_LICENSES.md` as license files. **The desired `0.1.2a0` has not yet been verified in source metadata.** Inspect `garlicsmtp/__init__.py` and all relevant version declarations before editing.
- Declared Python runtime dependencies: `dnspython>=2.8,<3`, `cryptography>=46,<47`, `sqlcipher3==0.6.3`; build backend requires `setuptools>=77`.
- Observed installed development versions: dnspython 2.8.0, cryptography 46.0.7, sqlcipher3 0.6.3; these are environment observations, not a lockfile or verified release artifact.
- Historical installed `GarlicSMTP==0.1.0a0` and existing `dist/` artifacts for `0.1.0a0` are **stale**; do not mistake them for the proposed release. Do not remove them without approval.
- The later `install/manifest.toml` declares **Ubuntu 24.04, Kali 2026.1, Debian 13** profiles with `apt-get`, Tor, `python3-venv`, `python3-tk`, and Tor Control `127.0.0.1:9051` with SAFECOOKIE. Debian 13 installation was separately reported verified. Do not claim a fresh candidate installation on all three platforms.
- GUI is **Tkinter**, not PySide6. Installed PySide6 in a development environment is not evidence of a runtime dependency.
- Production launcher: `~/.local/share/garlicsmtp/venv/bin/garlicsmtp-gui`; development entry: `python -m garlicsmtp.gui`. Installer is invoked as normal user via `./install.sh`, never `sudo ./install.sh`.
- Persistent paths include `config/settings.toml`, `state/account-credentials.json`, `data/mailboxes.db`, `data/sent.db`, `state/queue.db`, `data/attachments/` under `~/.local/share/garlicsmtp/`, subject to `ApplicationPaths.for_user()` as the source of truth.
- The documented uninstaller is `python3 -m install.uninstaller` with explicit `DELETE` confirmation; it is **destructive to application data and Onion identity**. Do not run it during consolidation.

## 3. Architecture and non-negotiable invariants

GarlicSMTP is a Python SMTP/IMAP messaging application with Tor Onion Services, persistent queue and retries, X25519/ChaCha20-Poly1305 E2EE and Ed25519 signatures. Onion, signing and encryption identities are separate. Encrypt remote E2EE content before enqueueing; maintain peer-key TOFU/pinning. **Sent** is local application acceptance, not remote delivery; **Retry pending** advances eligibility, not proof of delivery.

Received, Sent and Queue use SQLCipher with a mandatory **32-byte DEK** in documented standard paths. The password and offline recovery key independently protect the **same DEK**; reset/recovery must preserve stored messages and identities. Attachments in the application store use GSAT v1 encrypted blobs. An exported attachment is readable at its export destination. Do not assert universal protection for private keys, logs, backups, temporary files, caches, exported files or all legacy data. GUI login/setup and successful DEK unlock must precede receiving; failures must remain fail-closed.

The optional custom Onion HTML presence page is configured in GUI preferences, requires a valid existing HTML file when enabled, and requires relevant service restart; it must not expose secrets. Tor-ready does not prove remote `.onion` reachability. No independent cryptographic audit or production-readiness certification has occurred.

## 4. Documentation status — approved and frozen for the Git phase

The user explicitly approved the following reviewed items, in sequence:

| Item | Status / important note |
|---|---|
| `project-tree.txt` | Approved; do not regenerate/review merely to reopen documentation |
| `THIRD_PARTY_LICENSES.md` | Approved |
| `CONTRIBUTING.md` | Approved |
| `SECURITY.md` | Approved |
| `README.md` | Approved |
| `CHANGELOG.md` | Approved |
| `CLA.md` | Approved |
| `installation-architecture-en.md` | Approved English revision |
| `quicklaunch-en.md` | Approved English revision |
| `COMMERCIAL-LICENSE.md` | Approved |
| `NOTICE` | Approved; repository filename is `NOTICE`, not a `.md` variant |
| `LICENSE` | Reviewed without modifying PolyForm 1.0.0 legal terms or project `Required Notice` lines; **no separate explicit approval was recorded before the user moved to the audit update**. Do not claim an approval that did not occur. The license content itself must remain unchanged; ask only if approval is necessary for the Git inclusion decision. Repository filename is `LICENSE`. |
| Static audit report + 29 Oct follow-up | Explicitly approved |
| GarlicSMTP Handbook v0.1.2 | Explicitly approved |
| This Development Book 13 | Prepared as the final handoff; no approval assumed until user confirms |

The deliverables were prepared as **out-of-repository files**, often named with `-v0.1.2-en` suffixes. They have **not** thereby been copied into the repository or committed. During consolidation, map each approved artifact to its intended canonical repository path and filename, review content and diffs, and preserve historical documents when appropriate. Avoid accidentally publishing alternative translations, temporary copies, backup files, secrets or obsolete release artifacts. Do not infer the existence of a path solely from a documentation filename; verify it.

The source-available project license is **PolyForm Noncommercial License 1.0.0**, not an OSI-approved open-source license. Separate commercial permissions require a written agreement. Third-party licenses remain independently applicable.

## 5. Immediate next phase: Git consolidation, then publication

**The very next action in the new chat is a read-only Git inventory, not another documentation revision, new feature or code patch.** Request the following exact commands from the user, executed in their existing checkout:

```bash
cd /mnt/c/garlicsmtp
pwd
git status --short
git branch --show-current
git log -1 --format='%h %H %s'
git remote -v
git tag --list 'v0.1.2*'
git diff --check
git diff --stat
git ls-files 'README*' 'CHANGELOG*' 'LICENSE' 'NOTICE' 'THIRD_PARTY_LICENSES*' 'CONTRIBUTING*' 'SECURITY*' 'CLA*' '*quicklaunch*' '*installation-architecture*' '*Handbook*' '*development-book*' 'docs/**'
rg -n '0\.1\.[012]|__version__|version\s*=' pyproject.toml garlicsmtp/__init__.py install 2>/dev/null
```

**After inspecting the output**, inventory modified, deleted and untracked files and identify which changes belong to the proposed release versus unrelated work. Ask for focused diffs/contents when needed. Do not assume the checkout is clean, that all approved docs exist in the repo, or that the package version has already been bumped.

Proposed **approval-gated** consolidation sequence (not an authorization to execute):

1. Agree on the exact canonical destination for each approved English document and audit/handbook/development-book artifact; keep `LICENSE` and `NOTICE` under their correct names. Compare existing tracked files with approved copies and explicitly handle historical material and unrelated changes.
2. Verify source and package version consistency (`0.1.2a0` target), release naming (`v0.1.2-alpha` target), manifest profile structure, release notes and licensing metadata. Any necessary source/metadata change must be shown and separately approved before the user applies it.
3. Review `git diff --check`, the complete **scoped** diff and staging plan. **Never use `git add .` or blanket staging.** The user explicitly authorizes the file list and commit message before staging/committing.
4. Run focused checks if the actual changes require them, then the full pytest suite at the agreed release gate; the historical **1,993 passed** is not automatically a test result for the final release commit. Inspect packaging outputs rather than relying on stale `dist/` files.
5. Only after user approval, commit the exact selected changes; verify commit SHA, working-tree status, and remote relationship. Discuss and explicitly approve push, tag creation, and GitHub Release publication **as separate steps**. Never claim a tag, artifact or GitHub release exists before verification.
6. After publication, record the actual SHA, tag, artifact filenames/hashes, test results, installation evidence and release URL in a short final addendum to this Book 13. **This is the only expected substantive post-handoff update**, apart from factual corrections discovered during Git consolidation.

The user's previously agreed broader roadmap after publication is **promotion, collaboration invitations and seeking independent security reviewers**, followed by choosing suitable forums/platforms. Do not start those phases before Git/release consolidation is complete and approved.

## 6. Safety, workflow and historical boundaries

- The user runs all repository commands and approves each consequential action. The assistant advises in Italian; **project documentation is English-only**.
- Before any source/test change, inspect actual source and tests; use one reproducible micro-goal and minimal TDD. Do not generate speculative patches.
- Preserve all unrelated working-tree changes, historical documentation, backups, private messages, SQLCipher databases, DEK, recovery material and Onion/Ed25519/X25519 private identities.
- No destructive `git reset --hard`, `git clean`, forced checkout, blanket `git add .`, `sudo ./install.sh`, real uninstallation, database deletion, identity regeneration or release publication without explicit approval.
- Historical `v0.1.0-alpha.1` publication and `v0.1.1-alpha` audit/tag references belong to older milestones; do not conflate them with `v0.1.2-alpha`.
- The static audit's A-14 remains an unresolved finding on available follow-up evidence. Do not silently relabel it fixed or certify release readiness. If it affects the planned release decision, present the risk explicitly and let the user decide whether to pause publication for a targeted remediation.
- Keep historical audit claims intact. The approved audit addendum is subsequent author-reported/project evidence, not an independent security assessment.

## 7. Complete opening declaration for the new chat

Copy the following into the first message of the next chat, **attach this Book 13**, and supply the actual Git outputs when requested:

```text
START — GARLICSMTP v0.1.2-alpha GIT CONSOLIDATION SESSION

We are continuing GarlicSMTP (https://github.com/giulsign/GarlicSMTP.git).
The attached Development Book 13 (29 October 2026) is the definitive pre-Git handoff. Read its Sections 1–7 before proposing any action. The previous chat's documentation review is COMPLETE; do not restart it.

TARGET AND VERIFIED BOUNDARIES
- Proposed release: v0.1.2-alpha; proposed Python package version: 0.1.2a0.
- Last observed pyproject.toml version: 0.1.1a0; Git consolidation/version alignment still pending.
- Latest complete developer suite reported: 1,993 passed; not a final tagged-artifact test.
- The 27 October AI-assisted static audit and 29 October post-audit follow-up were approved; no independent security audit.
- A-14 SQLite IMAP UID monotonicity has no verified resolution in the handoff. Other audit findings must not be assumed closed.
- Later installer manifest declares Ubuntu 24.04, Kali 2026.1 and Debian 13; Debian 13 installation reported verified. No blanket fresh-install certification for all three.
- Reviewed English release documents, updated audit and Handbook are approved. LICENSE was preserved unchanged but its individual approval was not explicitly recorded. This Book 13 is the handoff.
- No v0.1.2-alpha commit, tag, release artifacts or GitHub publication has been established.

STRICT WORKFLOW
1. We are starting GIT CONSOLIDATION NOW, not another document review or feature sprint.
2. I execute all commands in my WSL checkout /mnt/c/garlicsmtp and paste their output. You do not modify my repository.
3. FIRST request a read-only inventory: git status, branch, HEAD, remote, tags, diff/check and tracked documentation/version files.
4. Identify release-related versus unrelated changes. Map approved English artifacts to canonical paths and review the precise proposed diff.
5. No git add ., reset, clean, force operations, commit, tag, push, publication, destructive installer/uninstaller commands, or changes to real data without my explicit authorization.
6. Agree on metadata version bump, exact staged files, commit and full test gate. Obtain separate approval for tag/push/release.
7. After actual Git/release results are verified, add only a factual final consolidation appendix to Book 13. Then proceed to promotion and independent-audit outreach in the agreed order.

FIRST RESPONSE: In Italian, briefly acknowledge the handoff and ask me to run the read-only Git inventory commands from Book 13 Section 5. Do not assume any missing SHA, release artifact, test result or approval.

END — GARLICSMTP v0.1.2-alpha GIT CONSOLIDATION SESSION
```

## 8. Archival continuity: Development Book 12, English current-state sections

The following is the **pre-29-October** English narrative from Book 12, retained to preserve its architecture, development method, earlier handoff and dated assumptions. It is superseded by Sections 1–7 above for current release status. Book 12 itself contains older historical appendices, including Italian archival material; these are not reproduced in this English-only edition. Consult the original Book 12 if that deep history becomes necessary. Do not treat Book 12's old `v0.1.1-alpha` release plan or `1,974 passed` as current instructions.

---

# GARLICSMTP — DEVELOPMENT BOOK 12
## Development history, architecture, working protocol and reproducible handoff

**Edition:** 12 · 25 October 2026
**Working target:** `v0.1.1-alpha` candidate · Python distribution `0.1.1a0`
**Latest reported development checkpoint:** `8faf1c6` on `main`, pushed to `origin/main`
**Last reported complete development suite:** `1,974 passed` (`python -m pytest -q`, approximately 135.21 s)
**Status:** continuity and third-party onboarding document; **not** a release announcement, fresh code audit or security certification.

> **Authority and evidence hierarchy.** The checkout actually selected, its source code, dependency manifest, tests and reproducible runtime observations take priority over this book. Historical test results are dated evidence, not newly executed tests. Before modifying code, inspect the existing implementation and the relevant tests. Any discrepancies must be recorded, not silently reconciled.

## 0. How to use this book

Read Sections 1–4 to understand scope and verified status; Sections 5–9 before changing any code; Sections 10–13 to resume or fork development. **Section 14 is the complete opening declaration to paste into a new chat, together with this document and relevant source files.** Appendix A contains the original complete Book 11 in English, itself retaining earlier historical material. The appendix is archival: newer dated evidence supersedes older status claims without changing their historical meaning.

**Evidence labels:** `IMPLEMENTED` = reported in inspected source or historical documentation; `TESTED` = accompanied by a named test checkpoint; `MANUALLY VERIFIED` = user-reported runtime exercise; `DECIDED` = required behavior not necessarily verified in all paths; `OPEN` = unclosed question; `NOT VERIFIED` = do not infer support. These labels are not interchangeable.

## 1. Mission, boundaries and product identity

GarlicSMTP is a Python-based privacy-oriented messaging application with SMTP and IMAP components, persistent mailbox and delivery queue, Tor Onion transport and its own Onion Service identity. It is not merely a GUI for public mail providers. The current GUI is **Tkinter**, not PySide6. The software is source-available under **PolyForm Noncommercial License 1.0.0**, not an OSI-approved open-source license. Separate commercial licensing is possible; the repository's authoritative `LICENSE` governs. Copyright © 2026 Giuliano Signorelli. Licensing contact: `giulisign@gmail.com`. Third-party licenses remain separately applicable.

The design distinguishes: (a) Tor transport and Onion reachability; (b) end-to-end content encryption and sender signatures; (c) encrypted local application stores; and (d) operating-system, endpoint and human operational security. None alone guarantees anonymity, trust, availability, complete disk encryption or delivery.

## 2. Provenance and chronological checkpoints

| Checkpoint | Evidence and meaning |
|---|---|
| 08 Oct · Book 8 | Narrative architectural and method baseline; its then-open at-rest work is historical. |
| 13 Oct · Book 9 | SQLCipher/DEK/recovery implementation progress; `1,797 passed` reported. |
| 18 Oct · Book 10 history | `1,830 passed`; development recovery exercise reported. |
| 19 Oct · Book 10 | `1,844 passed`; application baseline `9bfc2f7`; real developer ↔ Ubuntu VM message/attachment exchange; encrypted-store observations. |
| 19 Oct · Book 11 closure | Public `v0.1.0-alpha.1` pre-release reported, release commit `212b9dd`, package `0.1.0a1`. Earlier Book 11 paragraphs saying publication was pending are superseded by its closure update. |
| Later `v0.1.1-alpha` work | Reported `main` checkpoint `8faf1c6`, package `0.1.1a0`, optional configurable Onion HTML presence page, and full suite `1,974 passed`. **Candidate only**; no new tag or GitHub release confirmed. |

Do not add checkpoint test totals together: they are distinct runs, and focused test groups may overlap. The Book 11 release and the Book 12 candidate are separate milestones. No independent security audit, certified clean installation, upgrade path or data migration is established for `v0.1.1-alpha`.

## 3. Repository, environments and branch hygiene

**Canonical remote:** `https://github.com/giulsign/GarlicSMTP.git`; historical working directory: `/mnt/c/garlicsmtp` inside Ubuntu on WSL, branch `main`. The user may have a different checkout: never assume paths or HEAD without checking. Ubuntu 24.04 is the documented installer target and historical VM validation environment; Ubuntu 22.04 GUI VM testing is also reported for subsequent work. Neither means native Windows/macOS or every Linux distribution is supported. Python requirement was historically `>=3.12`; inspect the current `pyproject.toml` before relying on it.

Reported `0.1.1a0` dependency constraints: `dnspython>=2.8,<3`, `cryptography>=46,<47`, `sqlcipher3==0.6.3`, build `setuptools>=77`. Inspect exact lock/build resolution in the selected checkout. `sqlcipher3` has its own third-party licensing; it is not automatically relicensed by GarlicSMTP's PolyForm license.

**Read-only starting checks** (run from the correct checkout, not from a live production data directory):

```bash
pwd
git status --short
git branch --show-current
git log -1 --oneline
git remote -v
git diff --check
python --version
python -m pytest -q
```

The full test command is a proposed new verification, not a claim it has just been run. Capture exit status, exact count and duration. Never use `git add .`, `git reset --hard`, `git clean`, destructive checkout or automated cleanup. Historical working trees contained unrelated edits, deleted docs, untracked documents and backups; preserve them. Do not stage or commit without explicit approval. Never manipulate real databases, keys, recovery credentials, Onion identities or VM snapshots merely to test a hypothesis.

**For an independent development branch:** first record the upstream URL, current HEAD, `git status`, package metadata and baseline test result; work from an explicitly chosen immutable commit or tag in a separate clone/worktree **only after ensuring that local changes and private data will not be affected**. Choose a new branch name, record its base SHA and document divergences. Do not copy private state or secrets into the fork. The right to use or distribute a fork is subject to `LICENSE`, third-party notices and any separate authorization; a public GitHub repository does not by itself confer unrestricted commercial rights.

## 4. Architectural map and responsibilities

```text
Tkinter GUI / supported CLI entrypoints
    → authentication / setup / password or recovery unlock
    → 32-byte DEK available for protected stores
    → ApplicationViewModel / ApplicationController
    → ApplicationBuilder (composition root)
       ├─ SMTP server → message pipeline → local Received store / remote delivery
       ├─ IMAP server → mailbox access according to configured auth
       ├─ MailComposerService → signature / routing / E2EE preparation
       ├─ QueueWorker → TransportManager → OnionTransport → Tor SOCKS5
       ├─ SQLCipher Received, Sent and Queue backends
       └─ GSAT v1 encrypted AttachmentStore
```

This is a conceptual map, not a guaranteed exact call graph. Check constructors, call sites and tests in the current checkout. Historical paths to inspect **only when relevant**: `garlicsmtp/application/builder.py`, `garlicsmtp/gui/application.py`, `garlicsmtp/gui/tk_main_window.py`, `garlicsmtp/gui/tk_compose_section.py`, `garlicsmtp/core/pipeline/`, `garlicsmtp/security/auth/account_credentials.py`, `garlicsmtp/security/encrypted_sqlite.py`, `garlicsmtp/storage/sqlite/backend.py`, `garlicsmtp/queue/sqlite.py`, `garlicsmtp/storage/attachment_store.py`, `garlicsmtp/cli/mailbox.py`, Tor/Onion transport modules and corresponding `tests/`. Names and paths are historical pointers, not substitutes for listing the tree.

**Outbound path:** compose → Ed25519 signature → determine local/remote destination → remote capability/key discovery and X25519 TOFU pin verification → HKDF/ChaCha20-Poly1305 encryption **before** persistent enqueue → QueueWorker and Onion transport over Tor → recipient SMTP. **Inbound path:** SMTP acceptance → E2EE decryption where applicable → signature validation → classification/store → GUI/IMAP. Transport retries and errors must preserve message integrity. A message in **Sent** means accepted/saved by the local application, **not** proof of remote delivery. `Retry pending` advances retry eligibility; it is not a delivery receipt or direct send.

**Identities are separate:** Onion Service identity, Ed25519 signing identity, X25519 encryption identity. Cryptographically valid signatures do not automatically establish social trust. Unexpected pinned-peer key changes must not silently replace a trusted key. A first-contact TOFU decision has inherent trust limitations.

## 5. At-rest storage, authentication and recovery invariants

`IMPLEMENTED/TESTED` within documented paths: Received `data/mailboxes.db`, Sent `data/sent.db` and Queue `state/queue.db` use SQLCipher with a mandatory **32-byte DEK**; standard observed paths fail closed rather than falling back to plaintext SQLite. `garlicsmtp/security/encrypted_sqlite.py` historically centralizes SQLCipher connection and keying. `AttachmentStore` uses GSAT v1 (`GSAT` + version byte), a 12-byte nonce and ChaCha20-Poly1305; HKDF-SHA256 derives an attachment subkey from the DEK, and AEAD binds identifying context. File content and metadata are protected in the application blob. Legacy plaintext attachment formats are rejected in the documented reader.

The password is verified via salted Scrypt and a separate password-derived KEK wraps the DEK; an offline recovery secret independently permits recovery of the **same** DEK. A password reset or recovery-key replacement must not regenerate DEK, Onion identity or Ed25519/X25519 identities. Recovery confirmation and fail-closed GUI behavior are important invariants. Account credentials were historically stored at `state/account-credentials.json` with restrictive permissions and atomic-update protections; inspect actual current code and filesystem semantics before relying on that detail.

`NOT VERIFIED` as universally encrypted: private identity files, logs, backups, exported attachments, SQLite journal/WAL/temp remnants, caches, all CLI paths, third-party integrations and arbitrary host files. A non-plaintext database header is supporting evidence only. Exported attachments are readable at the selected destination. No certified backup/restore or legacy plaintext migration procedure is established. **Never delete a database or reinstall to solve forgotten credentials; use the supported recovery flow when available and preserve the original data.**

The Book 11 targeted standard-path DEK propagation audit found no bypass in inspected GUI, builder, Bootstrap and mailbox CLI paths; it did **not** audit arbitrary injected backends. Book 11 also recorded a **possible functional anomaly**: the no-subcommand CLI server route may construct Bootstrap without a DEK. This was not reproduced with a dedicated test, may be legacy/intentional and is **not** evidence of an encryption bypass. Inspect and reproduce before treating it as a defect.

## 6. GUI, runtime lifecycle and Tor

The GUI must remain hidden until account setup/login and DEK unlock succeed. Build failures should destroy the Tk root; receiving must not start before authentication. Closing the GUI should stop the application's receiving services, while system Tor may remain running. The asynchronous compose/send flow uses a worker thread and Tk-safe result polling; it should report errors and clear compose fields only after application acceptance. Changes to thread handling require focused race/lifecycle tests.

Tor is a system prerequisite in the validated profile; historical local Tor Control endpoint: `127.0.0.1:9051` with SAFECOOKIE. The application dynamically manages its persistent Onion Service. Local Tor readiness does **not** guarantee reachability of a remote `.onion` endpoint. Never make Tor cookies world-readable, run the application as root, or regenerate Onion identity to address a transient timeout. The GUI may require logout/login after `debian-tor` group membership changes.

## 7. New `v0.1.1-alpha` capability: optional Onion HTML presence page

The latest reported checkpoint adds a configurable **custom Onion HTML presence page** with GUI preferences. When enabled, the preference must specify a nonempty path; the validated configuration requires a meaningful HTML file path. Changes require a restart of the relevant services; do not imply hot reload. The presence page is not a replacement for SMTP/IMAP or the Onion cryptographic identity. Inspect the implementation and tests for path validation, enabled/disabled behavior, file access, error reporting and lifecycle before changing it. Never publish secret keys, personal identifiers or externally fetched resources unintentionally. No independent review of arbitrary HTML content is documented.

This capability is associated with development commit `8faf1c6` and the reported `1,974 passed` suite. Neither constitutes certification of a clean Ubuntu 24.04 installation, upgrade or release publication. The repository document `docs/personalized_html/personalized_html.html` was explicitly excluded from this documentation production; do not copy it into the deliverable or treat it as reviewed evidence.

## 8. Validation matrix and what is still unknown

| Area | Evidence | Boundary |
|---|---|---|
| SMTP/IMAP, local and Onion delivery | historical unit/integration tests and real developer/VM send/receive | not a guarantee of every peer/network |
| E2EE/signatures and key pinning | implemented and tested paths reported | no independent security audit |
| Received/Sent/Queue SQLCipher | tests plus read-only header observations on developer and VM | not proof of entire disk coverage |
| GSAT v1 attachments | synthetic format tests and real attachment exchange | exports/backups outside encrypted store |
| Offline recovery | automated tests and historical manual developer/VM/physical tests | no certified disaster restore |
| Tkinter GUI | historical login, lifecycle, send and recovery tests | GUI variations and new packaging not all recertified |
| Optional Onion HTML | later implementation and full-suite report | no new clean-install/upgrade certification |
| Full development suite | 1,974 passed at latest reported checkpoint | do not assert rerun during Book 12 writing |
| Native Windows/macOS | not established | unsupported claim prohibited |

**Release gates still OPEN unless new evidence is supplied:** actual `v0.1.1-alpha` tag/release publication, clean Ubuntu 24.04 installation with current manifest, upgrade/migration behavior, recovery/backup restoration end-to-end, third-party dependency packaging on all target hosts, independent security review, and a fresh runtime test of the new HTML setting where needed. Do not relabel historical validation as a current release gate.

## 9. Strict development and review method

1. **Define one observable micro-goal** and whether it is a bug, requested feature, characterization or documentation task; record acceptance criteria and what is out of scope.
2. **Inspect existing source, tests and fixtures first**. Request only the relevant files or command outputs. Do not invent API names or propose patches based solely on this book.
3. **Establish baseline:** branch/HEAD/status, environment, relevant targeted tests. If behavior already exists, write a GREEN characterization test instead of manufacturing a RED.
4. **RED when justified:** introduce one focused test reproducing the missing behavior; confirm the expected failure and exclude unrelated environment failures.
5. **GREEN:** minimal localized fix; preserve security, persistence and delivery invariants. No opportunistic core rewrites or cosmetic refactoring.
6. **Verify:** focused tests → related regressions → full `python -m pytest -q` at a relevant gate → real Ubuntu VM test only if the changed boundary requires it. Stop and investigate unexpected failures.
7. **Review diff and evidence:** `git diff --check`, list changed files, describe before/after behavior, update documentation and risks; propose commit only with user approval.
8. **Handoff:** record SHA, test commands and results, remaining questions, next single action and a new-chat opening declaration.

**Collaboration rule from the historical books:** the user manually applies source/test changes and explicitly approves Git operations. Provide inspectable, small diffs and copyable commands; do not execute scripts that rewrite repository code. Documentation artifacts may be produced separately without touching the repository. A third-party maintainer may adopt a different workflow on their own authorized branch, but must state that deviation explicitly and respect licenses, safety invariants and evidence standards.

## 10. Work items and decision log for the next branch

**Confirmed development status:** package version `0.1.1a0`, reported code checkpoint `8faf1c6`, optional HTML presence page, reported `1,974 passed`. **Not confirmed:** a new published `v0.1.1-alpha` release or complete release certification. Do not automatically re-open completed historical work or declare an old issue still present without current inspection.

**Recommended first work package:** read-only checkout inventory; compare `pyproject.toml`, `garlicsmtp/__init__.py`, installer manifest, GUI HTML preferences, runtime serving path and relevant tests; capture a focused test baseline; decide whether the next task is a release gate, an actual bug or a separate feature. If a new branch is desired, agree on base commit, branch name, license permissions, review owner and test target first.

**Known decision points:** (a) is `v0.1.1-alpha` to be tagged and published, and on which exact SHA? (b) which Ubuntu release(s) are explicitly supported after current installer testing? (c) is the no-subcommand CLI server entrypoint supported or legacy? (d) what backup/restore and migration policy is acceptable? (e) which threat model and security review are required before broader claims? (f) which HTML exposure and validation behaviors are part of the public contract? These are questions, not implied approvals.

## 11. Source map for a third-party contributor

Start with `README`, `CONTRIBUTING`, `SECURITY`, `LICENSE`, `NOTICE`, `THIRD_PARTY_LICENSES`, `CHANGELOG`, installation documentation and the current `pyproject.toml`; read the current files, not just the translated review copies. Then inspect only the subsystem being changed. Typical clusters: GUI (`garlicsmtp/gui/`, `tests/test_gui_*`), account/DEK (`garlicsmtp/security/auth/`, `garlicsmtp/security/encrypted_sqlite.py`), mail stores (`garlicsmtp/storage/`, `garlicsmtp/queue/`), delivery (`garlicsmtp/core/pipeline/`, `garlicsmtp/application/`, transport/Tor code), installer (`install.sh`, manifest tests). Verify names with `git ls-files` rather than assuming every historical path still exists.

Keep fixtures and test data synthetic. Do not upload secrets, actual messages, real `.onion` identities or SQLCipher databases to an issue, pull request or AI chat. Separate external dependencies' copyright notices from project licensing. Document architecture changes and backward compatibility impacts explicitly.

## 12. Continuity packet to attach to a new chat

**Minimum:** this Book 12, the exact Git HEAD and branch, `git status --short`, package version from actual files, latest full and focused test output, a concise description of the next micro-goal, and the relevant existing source/test files. **If needed:** the last diff, installer/environment logs with secrets removed, failing traceback and reproducible steps. Do not attach the entire repository, private data or credentials indiscriminately. State whether the new session may only advise or may modify files.

**First assistant response expected:** acknowledge the evidence hierarchy; summarize the currently known baseline and uncertainties; ask for missing *targeted* source/tests before proposing edits; select one small next action. Do not assume the assistant has access to the previous chat, the local checkout or the runtime.

## 13. Handoff checklist

- [ ] Confirm checkout path, branch, HEAD, remote and dirty/untracked files.
- [ ] Confirm package and installer versions against the chosen commit.
- [ ] Separate published `v0.1.0-alpha.1` from candidate `v0.1.1-alpha`.
- [ ] Record exactly when/where `1,974 passed` was obtained; rerun only if appropriate.
- [ ] Identify the single task, acceptance criteria and tests to inspect.
- [ ] Preserve credentials, DEK, recovery key, Onion and signing/encryption identities.
- [ ] Review applicable source and third-party licensing before a fork/distribution.
- [ ] Obtain explicit permission before edits, commits, tags, release or destructive actions.
- [ ] Update this book after material changes; never erase historical evidence.

## 14. COMPLETE DECLARATION TO OPEN A NEW WORK SESSION

> **Copy the following text into a new chat and attach this Development Book 12. Replace bracketed fields with actual current observations; do not guess.**

```text
START OF NEW GARLICSMTP DEVELOPMENT SESSION — DECLARATION

I am resuming development of GarlicSMTP (https://github.com/giulsign/GarlicSMTP.git).
The attached GarlicSMTP Development Book 12 is the continuity reference, not a substitute for reading current code.

HISTORICAL AND CURRENT CONTEXT
- Published historical milestone reported in Book 11: v0.1.0-alpha.1, release commit 212b9dd, package 0.1.0a1; application baseline 9bfc2f7.
- Later development target: v0.1.1-alpha candidate, package 0.1.1a0; latest reported main/origin/main commit 8faf1c6.
- Latest reported complete development suite: 1,974 passed. This is historical evidence until rerun in this session.
- New work includes an optional configurable Onion HTML presence page in the Tkinter GUI, with enabled-path validation and restart requirement.
- No published v0.1.1-alpha tag/release, independent security audit, certified clean install, upgrade or migration is established by this document.

ARCHITECTURE AND INVARIANTS
- Python SMTP/IMAP application; Tor Onion transport; distinct Onion, Ed25519 and X25519 identities; E2EE prepared before remote enqueue; persistent queue and retries.
- SQLCipher Received/Sent/Queue and GSAT v1 attachments use the application DEK within documented boundaries.
- Password and offline recovery wrap the same DEK. Recovery/reset must preserve keys, identities and data. Fail closed on missing/invalid DEK.
- GUI is Tkinter. Login/setup precedes receiving; Sent is not proof of remote delivery; Retry pending is not a delivery receipt.
- No blanket claims of anonymity, all-files encryption, audited security or supported Windows/macOS builds.

WORKING RULES
- FIRST inspect the existing relevant source code and tests; do not propose speculative changes.
- One observable micro-goal at a time: targeted RED when a defect is demonstrated, minimal GREEN, regressions, full suite at a relevant gate.
- The user applies source changes manually and approves Git actions; no automatic source rewrites, no git add ., reset, clean or destructive operations.
- Preserve all unrelated working-tree changes, real data, recovery secrets and Onion identities. Never ask to disclose secrets.
- Distinguish documented historical checks from tests actually executed in this session.

CURRENT CHECKOUT — FILL FROM REAL COMMANDS
Checkout path: [TO VERIFY]
Branch / HEAD / remote: [TO VERIFY]
Git status including untracked files: [TO VERIFY]
Python and package version: [TO VERIFY]
Last targeted and full test commands/results: [TO VERIFY]
Next single objective and acceptance criteria: [TO DECIDE]
Authorized scope of edits / Git actions: [TO CONFIRM]

YOUR FIRST ACTION
Confirm the context and unresolved evidence. Ask for the smallest set of current source files, tests and read-only command outputs needed to assess the chosen objective. Do not patch, refactor, stage, commit, tag or publish before inspecting the implementation and obtaining explicit authorization.

END OF NEW SESSION DECLARATION
```


---

# FINAL COPY-AND-PASTE DECLARATION — ACTIVE BOOK 15 INSTRUCTIONS

We are resuming GarlicSMTP development at alpha.v0.1.4, specifically the unfinished guided internal cybersecurity audit. Read the current sections of Development Book 15 and the companion Cybersecurity Audit 01; archived instructions are historical only. The last documented full regression is 3038 passed, zero failures; a later successful run has no recoverable exact count. The last inventoried HEAD is 2740571, with substantial uncommitted hardening. Do not assume a clean tree or a published release. Resume immediately at CRYPTO-07D.5.1, final GUI send-handler verification, using the exact read-only command in section 0. Do not ask me to choose a new feature or repeat completed audit phases. Speak Italian; write project documentation in English. Work one microstep at a time, inspect actual source and nearby tests before proposing code, use RED → minimal GREEN → focused regression → full regression as appropriate, and wait for my output. Characterize correct behavior without rewriting it. Preserve all existing functional contracts, P1–P46 and S1–S9, identities, DEK, credentials and recovery material. No destructive commands, broad staging, commits, dependency changes, installation or release actions without explicit approval. State evidence, residual risks and decisions honestly. After GUI verification, close D only if supported, then 07E, CRYPTO-08 and SEC-CROSS-03–09. The audit is not complete.
