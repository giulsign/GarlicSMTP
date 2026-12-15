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
