# GarlicSMTP — Cybersecurity Audit 02

**Development milestone:** Alpha v0.1.4  
**Assessment date:** 9 December 2026  
**Assessment period:** 19 November–9 December 2026  
**Status:** Internal technical audit completed with residual findings; maintainer review and pre-release validation required  
**Repository:** https://github.com/giulsign/GarlicSMTP  
**Final recorded regression:** 3160 passed

## 1. Executive summary

The agreed primary internal audit scope is complete: SMTP 5/5, IMAP 4/4, HTTP 7/7 and nine cross-component areas (72/72), for 88/88 primary controls. Additional IMAP numeric-range review remains open. The recorded regression increased from 2167 to 3160 (+993, 45.8%); 122 net cases follow the 3038 checkpoint of 5 December. These are collected test outcomes, not vulnerability counts or a security coverage percentage.

Hardening addressed network resource limits, recipient authorization, credential validation, cryptographic failure handling, encrypted private identities, key usability, transactional integrity and outbound SMTP delivery semantics. Residual local and conditional weaknesses, deferred changes, accepted risks and external dependency exposures remain. Release suitability is conditional for an experimental Alpha, not approval for critical communications or a guarantee of anonymity.

## 2. Scope, evidence and interpretation

This edition integrates the detailed historical assessment from Audit 01 with the subsequent completed cross-component assessment and final reconciliation. Sections 4–9 preserve the earlier evidence and its original temporal context; their historical open statuses and old KDF parameters are superseded by sections 10–19 wherever explicitly updated. No old continuation commands remain active. This document is self-contained for the recorded audit scope, not an independently verified transcription of every procedural checkpoint.

Sources: Audit 01 (5 December), Development Book 15, Handbook v.2 and the subsequent audit conversation and consolidated results through 9 December. Historical P/M references retain their original meaning. E1 denotes historical source/diff/output inspection; E2 historical reported evidence; E3 static inference or incomplete reconstruction; E4 missing verification. Later registers are based on consolidated historical evidence, not fresh source inspection. No new tests, web advisory checks, live repository access or code changes were performed for this edition. Individual historical decisions and descriptions not recovered are explicitly marked rather than invented.

GarlicSMTP is a Python/Tkinter application with SMTP, IMAP, Tor Onion transport, optional HTTP presence/website, persistent queue, SQLCipher, X25519/HKDF/ChaCha20-Poly1305 E2EE and Ed25519 signatures. Onion, signing and encryption identities are distinct. Pinning does not prove a person's identity. Sent is not a remote receipt. Materialized attachments may be plaintext. Source-available PolyForm Noncommercial 1.0.0 licensing is not an OSI open-source claim.

Development uses WSL2 Ubuntu 24.04, Python 3.12.3. Native Ubuntu 24.04, Debian 13 and Kali are deployment targets; earlier Debian installation and other positive VM/physical tests do not establish final qualification. Strict incremental TDD: inspect actual source/tests, reproduce RED, minimal GREEN, targeted and full regression; characterize existing correct behavior. Preserve P1–P46 and S1–S9. No unauthorized protocol, metadata, Tor configuration, cookie or identity changes. Local-only weaknesses in non-protocol cross-checks are documented without correction unless explicitly authorized; severity and remediation are independent.

Status vocabulary: MITIGATED (tested scope), VERIFIED (existing control), ACCEPTED (explicit decision only), PARTIALLY MITIGATED, DOCUMENTED (no remediation), DEFERRED, OPEN, OPEN — EXTERNAL DEPENDENCY, MONITORING, VERIFICATION GAP, INFORMATIONAL, FALSE POSITIVE. Preliminary severity is not a confirmed CVSS rating. No inferred acceptance from lack of changes.

## 3. Repository provenance

| Item | Recorded state |
|---|---|
| Baseline | `2a9efe5bc2ebf1535c22b2ba813603328ddd8013` |
| Security commit | `e89ffbe6b01d3f958dd53b5a15c97bd8fff863eb` |
| HEAD / branch | `27405714782c9252915ff14109ce8ef5b9dbeabd` / main |
| Last historically verified tag | v0.1.3 at df0e29e |
| 5 December diff | 78 tracked files, +16285/-3575 |
| Final recorded diff | 94 tracked files, +18089/-3637; no staged changes |
| Package metadata | declared 0.1.2a0; installed 0.1.0a0; milestone 0.1.4 |

Working tree is not a published release. Diff includes prior functional/documentation changes; remote state not established. Recovery snapshot `~/GarlicSMTP_audit_recovery/2026-12-03` included archive, patches, inventory and SHA256SUMS; seven entries and archive readability verified historically, not full disaster recovery.

# Part I — Historical technical assessment (through 5 December)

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

The constraint `cryptography>=46,<47` was reported to prevent installation of indicated fixed versions. No complete lockfile, dependency hashes or package provenance verification was identified; duplicated/inconsistent installation metadata and outdated pip were noted. No dependency upgrade was performed in this phase. SEC-CROSS-08 remained open at this historical checkpoint (see section 16). E2, P005/M410. Historical priority: controlled compatible dependency updates, followed by local file integrity, Tor resource robustness and isolated dynamic verification.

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

P016/M1242,1244. These are historical local measurements, not universal performance figures. Stronger account password KDF may be appropriate, but concurrent IMAP authentication cost and compatibility must be considered. A random 256-bit recovery key differs from a human password in entropy. SEC-KDF-01 remained open at this checkpoint; see section 10 for the subsequently authorized change.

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

CRYPTO-07D.1 exception inventory, D.2 fail-closed paths, D.3 fallback/bypass, D.4 corrections complete. D.5 final propagation remained open at this checkpoint; see section 10. SMTPServer catches and logs exception type and closes/removes connection; QueueWorker ACK on success, NACK/retry on temporary or generic error, permanent error removal with propagated exception. ACK for permanent failure is not delivery confirmation. No plaintext reconstruction identified. ComposeViewModel clears only on truthy result; False or exception preserves composition. Final GUI caller had not yet been inspected at this checkpoint. P022/M1492. No new production changes in D.5 inspection.


# Part II — Final assessment and superseding dispositions (6–9 December)

## 10. Authentication and cryptography — final closure

CRYPTO-07D.5 final GUI verification established that ComposeViewModel clears only on success, and the Tk compose handler disables controls during background send, restores them afterwards, displays errors and preserves fields and attachments on failure. Builder wiring to the application pipeline and signer was characterized. SMTPServer and QueueWorker log exception types in the examined paths; no plaintext fallback was identified. A truthy enqueue result is not proof of remote delivery. CRYPTO-07E and CRYPTO-08 subsequently consolidated; CROSS-02 8/8 complete.

### 10.1 Final authentication dispositions

| ID | Condition | Final disposition |
|---|---|---|
| SEC-AUTH-01 | Temporary credential permissions | MITIGATED |
| SEC-AUTH-02 | Concurrent IMAP reset | PARTIALLY MITIGATED; atomic replacement, not serialization |
| SEC-AUTH-03 | Unbounded KDF parameters | MITIGATED |
| SEC-AUTH-04 | Malformed Base64 | MITIGATED |
| SEC-AUTH-06 | Credential read TOCTOU | DOCUMENTED |
| SEC-AUTH-08/09 | Special files / invalid JSON | MITIGATED |
| SEC-TEST-01 | Malformed hash coverage | VERIFIED |

### 10.2 SEC-KDF-01 — final parameters

PasswordHasher and AtRestKeyManager now use Scrypt N=32768, r=8, p=3, 16-byte salt and 32-byte output. Principal theoretical memory is 32 MiB (previously 16 MiB); indicative N*r*p work increases sixfold, not a measured runtime ratio. Hash format `scrypt$32768$8$3$32$<salt>$<hash>`. Wrapped DEK version 0x03; context `b"GarlicSMTP at-rest KEK v3\x00" + purpose_id + b"\x00" + UTF-8 secret`. Password purpose 0x01, recovery 0x02. Container remains 79 bytes: version, purpose, salt16, cipher version, nonce12, ciphertext32, tag16. Strict validation precedes KDF. 370 targeted, 3041 full (+3). MITIGATED.

A separate one-time compatibility exception was authorized for this KDF transition. It does not waive S8 for future updates or authorize automatic deletion. Local WSL reset backup recorded at `~/GarlicSMTP_dev_reset/20261206-135151`; Tor identity, contacts, settings and public pins preserved. New signing/encryption identities with the same Onion address may conflict with peer pins. Do not silently replace pins or identities.

### 10.3 SEC-PIN-01

Persistent X25519 pins are checked for usable exchange on store/get. Existing invalid pins are not automatically repaired. 249 targeted, 3050 full (+9). MITIGATED in tested scope. CRYPTO-07-01 and CRYPTO-07-02 remain mitigated; no new severity assigned. SEC-KEYSEP-01 LOW accepted (shared raw DEK across three SQLCipher databases). SEC-PERSIST-01, SEC-RESOURCE-01, SEC-PATH-02 and SEC-LIFECYCLE-01 transfer to their respective final registers below. No new cryptographic algorithm or fallback introduced.

## 11. SEC-CROSS-03 — Tor and isolation (8/8)

Tor defaults: SOCKS 127.0.0.1:9050, Control 127.0.0.1:9051, SAFECOOKIE managed by Tor, allow_new_circuits=False; Onion SMTP 25, HTTP 80. No torrc, cookie generation or Tor parameter changes authorized. The assessment covered authentication, SOCKS framing, control parsing, binding, status, recovery and integration.

| ID | Condition / area | Severity | Disposition |
|---|---|---|---|
| SEC-SOCKS-04 | SOCKS handling hardening | Not recovered | MITIGATED |
| SEC-TOR-05 / SEC-194 | Complete line and cumulative reply limits | Historical LOW for 05 | MITIGATED; one associated issue |
| SEC-TEST-02/04 | Oversized lines / endpoint validation | Test controls | VERIFIED |
| SEC-TOR-AUTH-01A/B | Tor authentication residuals | MEDIUM | ACCEPTED (historical decision) |
| SEC-SOCKS-01/02 | SOCKS residuals | LOW | ACCEPTED |
| SEC-SOCKS-03 | SOCKS observation | INFO | ACCEPTED observation |
| SEC-TOR-04 | Socket cleanup after settimeout failure | LOW | ACCEPTED |
| SEC-TEST-05 | settimeout cleanup coverage | LOW | ACCEPTED test gap |
| SEC-BIND-01 | Binding residual | LOW | ACCEPTED |
| SEC-TOR-STATUS-01 | Status residual | LOW | ACCEPTED |
| SEC-TOR-RECOVERY-01 | Recovery observation | INFO | ACCEPTED observation |
| SEC-RUNTIME-01 / SEC-TEST-03 | Startup failure cleanup / associated test gap | LOW | DOCUMENTED / VERIFICATION GAP; lifecycle |

Async events and retry policy also recorded as accepted observations without recovered IDs. Exact individual Tor descriptions, numeric final parser limits and acceptance evidence are not fully recovered in the consolidation; do not infer them from historical defaults. Integrated real Tor interruption/recovery, load, IPv6 and native qualification remain outstanding. Full regression 3134 (+84).

## 12. SEC-CROSS-04 — Database and persistence (8/8)

SQLCipher requires a 32-byte DEK, rejects wrong keys and plaintext databases in the tested encrypted backend, uses MEMORY temporary storage and has no identified plaintext fallback. Locks protect operations; file durability is not equivalent to transaction atomicity.

| ID | Condition | Severity | Disposition |
|---|---|---|---|
| SEC-DB-01–04 | Individual descriptions not recovered | LOW each | ACCEPTED |
| SEC-DB-05 | Multiwrite transaction integrity | MEDIUM | MITIGATED |
| SEC-DB-06 | Description not recovered | LOW | ACCEPTED |
| SEC-DB-07 | IMAP UID reuse | MEDIUM | DEFERRED; preserve protocol semantics |
| SEC-DB-08 | Copy omits verification_status | MEDIUM preliminary | DEFERRED; preserve metadata chain |
| SEC-DB-09 | Description not recovered | LOW | DOCUMENTED |
| SEC-DB-10 | Local domain matching | MEDIUM | MITIGATED |
| SEC-DB-TEST-01 | Coverage gap; exact scenario not recovered | LOW | VERIFICATION GAP |
| SEC-PERSIST-01 | Directory durability | LOW | DOCUMENTED |
| SEC-RESOURCE-01 | fdopen failure cleanup | LOW | DOCUMENTED |

SEC-DB-05: six multiwrite methods use `with self._lock, self.connection:`; six TEMP TRIGGER RAISE(ABORT) tests verify rollback. 43 targeted, 3140 full. SEC-DB-10: DeliveryStage compares local domains using casefold(); RED 1 failed/1 passed, GREEN 2 passed, 157 targeted, 3142 full. No schema change. Real Onion delivery and abrupt interruption durability remain unqualified. OBS-DB-14 and SEC-PATH-02 transfer to filesystem; OBS-DB-11 and SEC-LIFECYCLE-02 to lifecycle. +8 net tests.

## 13. SEC-CROSS-05 — Filesystem and attachments (9/9)

Default per-message attachment limit 1 MiB, password-protected administrative change, extension/MIME/magic validation (not antivirus), filesystem storage separate from DB attachment presence, dedicated materialization. Plaintext cache and local destination risks remain. No production changes; baseline 3142.

| ID | Condition / consequence | Severity | Disposition |
|---|---|---|---|
| OBS-FS-01 | Tracked backup source | INFO | Release cleanup |
| OBS-FS-02 | Overwrite of materialized copies | LOW | DOCUMENTED |
| OBS-FS-03 | Attachment write durability | LOW | DOCUMENTED |
| OBS-FS-04 | Duplicate import in memory backend | INFO | INFORMATIONAL |
| OBS-FS-05 | Persistent plaintext cache | LOW | DOCUMENTED |
| OBS-FS-06 | Environment-dependent permissions | LOW | DOCUMENTED; configuration |
| OBS-FS-07 | Magic prefix only | LOW | DOCUMENTED |
| OBS-FS-08 | Boolean accepted as size | INFO | INFORMATIONAL |
| OBS-FS-09 | No upper administrative limit | LOW | DOCUMENTED |
| OBS-FS-10 | Potential memory amplification | LOW preliminary | VERIFICATION GAP |
| SEC-FS-01 | Inconsistent Website root validation | MEDIUM | DOCUMENTED |
| SEC-FS-02 | Administrative configuration persistence | LOW | DOCUMENTED; configuration |
| SEC-FS-03 | Suppressed deletion errors | LOW | DOCUMENTED |
| SEC-FS-TEST-01 | Disabled symlink test | LOW | VERIFICATION GAP |
| SEC-PATH-02 | Materialization destination symlink | MEDIUM (supersedes historical LOW) | DOCUMENTED |
| OBS-DB-14 | Non-atomic DB/filesystem operations | LOW | DOCUMENTED |
| FUNC-FS-01 | Missing directory reconciliation | Functional | DEFERRED |

17 entries including inherited findings: 2 MEDIUM, 11 LOW, 3 INFO, 1 functional. SEC-FS-01 may expose content if local publication configuration is unsafe; autonomous remote root manipulation was not demonstrated. SEC-PATH-02 was reproduced in isolated tmp_path; local destination manipulation is a prerequisite. Disabled RED is not mitigation; SEC-FS-TEST-01 is associated coverage, not another vulnerability. Native permissions, concurrent operations, crash and load tests remain outstanding.

## 14. SEC-CROSS-06 — Configuration and permissions (8/8)

| ID | Condition | Severity | Disposition |
|---|---|---|---|
| OBS-CFG-01 | WSL path in distributed disabled website configuration | INFO | Release cleanup |
| OBS-CFG-02 | Divergent defaults | INFO | DOCUMENTED |
| OBS-CFG-03 | Configuration symlink following | LOW | DOCUMENTED |
| OBS-CFG-04 | Apparently unused legacy Config | INFO | Release cleanup |
| OBS-CFG-05 | Non-strict Boolean validation | LOW | DOCUMENTED |
| OBS-CFG-06 | Nonuniform runtime validation | LOW preliminary | DOCUMENTED |
| OBS-CFG-07 | Shared dev/production runtime directory | INFO | DOCUMENTED |
| OBS-CFG-08 | Concurrent lost updates | LOW | DOCUMENTED |
| OBS-CFG-09 | Incomplete semantic preservation | LOW preliminary | DOCUMENTED |
| OBS-CFG-10 | Runtime identity not independently validated | LOW | DOCUMENTED |
| OBS-CFG-11 | Desktop launcher integrity | LOW | DOCUMENTED |

WSL observed uid/gid 1000, umask 0022; credentials/keys 0600, DBs 0644, root/state 0700, cache/config/data/attachments/logs 0755. Ancestor restrictions matter; ACLs not checked. Builder defaults to development, CLI/GUI production uses same ~/.local/share/garlicsmtp root; development config/default.toml override. runtime_config validation identified in installer, not uniformly at runtime. Writer whitelists four keys, atomic replacement and file fsync, no established directory fsync, locking or symlink rejection. OBS-FS-06 and SEC-FS-02 retain original IDs. No remote configuration mutation demonstrated; no changes, 3142 baseline. Eleven new entries (4 INFO, 7 LOW).

## 15. SEC-CROSS-07 — Logging and privacy (8/8)

| ID | Condition | Severity | Disposition |
|---|---|---|---|
| OBS-LOG-01 | Inactive legacy logging | INFO | Release cleanup |
| OBS-LOG-02 | Logging config not applied | INFO | DOCUMENTED |
| OBS-LOG-03 | Environment-dependent diagnostic persistence | LOW | DOCUMENTED |
| OBS-LOG-04 | Listener exception propagation | LOW | DOCUMENTED; lifecycle |
| OBS-LOG-05 | Unfiltered local GUI exception details | LOW | DOCUMENTED |
| OBS-LOG-06 | IMAP diagnostic exception text | INFO | DOCUMENTED |
| OBS-LOG-07 | Terminal control character injection | LOW | ACCEPTED |
| OBS-LOG-08 | Limited CLI authentication regression | INFO | VERIFICATION GAP |
| OBS-LOG-09 | Unhandled boundary diagnostics | LOW | DOCUMENTED; lifecycle |
| OBS-LOG-10 | Remote SMTP exception content, no demonstrated sink | INFO | DOCUMENTED |

Active Logger stdout only; legacy file handler inactive. ApplicationEventLog deque capacity 500, RLock, UTC, normalized whitespace, max 500 characters, no direct persistence. EventHub snapshots listeners under lock and calls outside it; callback exceptions propagate. HTTP log_message suppressed, inherited handle_error may emit traceback. IMAP catches TimeoutError, finally cleans up. CLI unlock precedes mailbox commands; generic wrong-password error. OBS-LOG-07 controlled terminal sink test confirmed; potential remote vector conditional, no arbitrary code execution demonstrated. Explicitly accepted; temporary test removed, targeted 9 passed, later full regressions green. No permanent changes. Five LOW, five INFO. Baseline 3142.

## 16. SEC-CROSS-08 — Dependencies and supply chain (8/8)

| ID | Condition | Severity | Disposition |
|---|---|---|---|
| SEC-DEP-01 | Tor version/advisory exposure | HIGH preliminary | OPEN — EXTERNAL DEPENDENCY |
| SEC-DEP-02 | dnspython advisories | LOW application | MONITORING |
| SEC-DEP-03 | pip installation exposure | MEDIUM preliminary | OPEN — EXTERNAL DEPENDENCY |
| OBS-DEP-01 | Version metadata mismatch | INFO | Release cleanup |
| OBS-DEP-02 | Stale editable metadata (PySide6 instead of sqlcipher3) | LOW | Release cleanup |
| OBS-DEP-03 | Residual Qt/PySocks/PyYAML dependencies | INFO | Release cleanup |
| OBS-DEP-04 | Nondeterministic resolution | LOW | DOCUMENTED |
| OBS-DEP-05 | No enforced hashes | LOW | DOCUMENTED |
| OBS-DEP-06 | Embedded OpenSSL exposure | LOW preliminary | MONITORING |
| OBS-DEP-07 | Embedded SQLite exposure | LOW preliminary | DOCUMENTED |
| OBS-DEP-08 | Unused compiled SQLite capabilities | INFO | DOCUMENTED |
| OBS-DEP-09 | Unchecked cd in install.sh | LOW | DOCUMENTED |
| OBS-DEP-10 | Environment-dependent executable resolution | LOW | DOCUMENTED |
| OBS-DEP-11 | Partial installation | LOW | DOCUMENTED |
| OBS-DEP-12 | Nonuniform native hardening | INFO | DOCUMENTED |
| OBS-DEP-13 | Limited provenance traceability | INFO | DOCUMENTED |
| OBS-DEP-14 | Unsigned tags/HEAD | INFO | DOCUMENTED |
| OBS-DEP-15 | Incomplete sensitive-file exclusions | LOW | Release cleanup |

18 entries: 1 HIGH preliminary, 1 MEDIUM preliminary, 10 LOW, 6 INFO. No upgrades or permanent changes. Baseline 3142. No independently demonstrated remote application exploit from these advisories. Distribution backports must be checked before release; HIGH is preliminary, not a confirmed GarlicSMTP vulnerability.

| Component | Historical installed version |
|---|---|
| Tor | 0.4.9.11-0ubuntu0.24.04.1 |
| Python / pip | 3.12.3 / 24.0 |
| cryptography / embedded OpenSSL | 46.0.7 / 3.5.6 |
| sqlcipher3 / SQLCipher | 0.6.3 / 4.12.0 |
| SQLCipher SQLite / OpenSSL | 3.51.1 / 3.6.0 |
| Python SQLite / OpenSSL | 3.45.1 / 3.0.13 |
| dnspython / cffi | 2.8.0 / 2.1.1 |
| Tcl | 8.6.14 |

Declared dependencies dnspython>=2.8,<3; cryptography>=46,<47; sqlcipher3==0.6.3; setuptools>=77; Python>=3.12. No lock or enforced hashes. 826 RECORD hashed files verified, 544 unhashed, zero errors; local consistency is not origin authenticity. Default pip config, no explicit index override or direct_url.json identified. Native binaries inspected: no RWX segments, GNU_STACK RW, RELRO all, BIND_NOW only cryptography, no RPATH/RUNPATH or direct libssl/libcrypto/libsqlite3/libffi NEEDED in examined binaries. System updates do not necessarily update bundled libraries.

Historical scanner: 21 rows, 12 distinct advisories (dnspython 2, cryptography 4, pip 6). DNS parser paths not identified in ordinary OnionTransport, no direct SMTPTransport fallback found. X.509/PKCS7 APIs not identified in examined application paths. Historical GHSA-537c-gmf6-5ccf was associated with bundled OpenSSL and a reported fixed version 48.0.1, outside current constraint; advisory details require current official verification. No current advisory claims made. Sensitive filename scan found only seven .gitkeep entries; no comprehensive content/history scan. Native platform dependency qualification outstanding.

## 17. SEC-CROSS-09 — Application lifecycle (8/8)

| ID | Condition | Severity | Disposition |
|---|---|---|---|
| OBS-LIFECYCLE-01 | Partial startup rollback | LOW | DOCUMENTED |
| OBS-LIFECYCLE-02 | Nonuniform shutdown | LOW | DOCUMENTED |
| OBS-LIFECYCLE-03 | Incomplete centralized resource cleanup | LOW | DOCUMENTED |
| OBS-LIFECYCLE-04 | Outbound SMTP reply/session resource limits | MEDIUM | MITIGATED |
| OBS-LIFECYCLE-05 | Retry after accepted DATA and failed QUIT | MEDIUM | MITIGATED |
| OBS-LIFECYCLE-06 | Runtime task exception leaves stale RUNNING | MEDIUM preliminary | DOCUMENTED |
| SEC-LIFECYCLE-01 | Concurrent persistent identity creation | MEDIUM | DOCUMENTED |
| SEC-LIFECYCLE-02 | Old/new runtime thread overlap | MEDIUM | DEFERRED |
| SEC-RUNTIME-01 / SEC-TEST-03 | Tor startup cleanup / test gap | LOW | DOCUMENTED / VERIFICATION GAP |
| OBS-DB-11 | No exclusive queue reservation | LOW | DOCUMENTED |
| OBS-DB-12 | retry_pending rollback | LOW | DOCUMENTED |
| OBS-DB-15 | Ignored ACK/update results | LOW preliminary | DOCUMENTED |
| OBS-DB-16 | Full queue retrieval | INFO | INFORMATIONAL |
| OBS-DB-17 | Interruption between acceptance and ACK | LOW | DOCUMENTED |
| OBS-LOG-04/09 | Listener exceptions / boundary diagnostics | LOW | DOCUMENTED; inherited |

Startup tracks successfully started services, reverses stop on failure and suppresses rollback errors; failing service partial acquisition may remain. TCP bind/listen rollback present; Onion startup connect/auth/ensure/callback lacks explicit cleanup in examined path. SMTP closes active sockets and joins 2s; IMAP joins 2s without equivalent client close, possible start/join race; HTTP active shutdown/join 3s without complete thread-liveness guarantee. View model close only sent_store.backend.close in examined path. Controller stop joins 3s then clears reference even if alive; local restart can overlap workers. Runtime.run catches KeyboardInterrupt only; task/listener exception may terminate thread while state RUNNING. GUI status reflects state, not independent thread health; no automatic restart. GUI event queue unbounded but examined entries None only, poll 100ms; no direct remote content sink established. No autonomous remote exploit demonstrated for these residuals.

Identity files use encrypted 61-byte containers, distinct HKDF domains, atomic replace/fsync/chmod, reject corrupt/symlink files; missing file can generate new identity, no creation lock or first-provision distinction. Tor persistent identity reused when present; no Tor changes. Account credential lock does not serialize identity creation. Queue worker normally singular; retry_pending does not process deliveries. Crash between acceptance and ACK can duplicate delivery; exactly-once delivery not guaranteed.

### 17.1 OBS-LIFECYCLE-04

`garlicsmtp/transport/smtp/protocol.py`: MAX_REPLY_LINES=256, MAX_REPLY_BYTES=512*1024 normalized UTF-8 excluding CRLF, first/final lines included, per-line 64 KiB unchanged. RED boundary 257 lines / 524289 bytes, GREEN six cases, 18 targeted, 3148 full. `garlicsmtp/transport/onion/transport.py`: _build_smtp_client passes max_session_duration=300.0 to SMTPConnection; monotonic deadline after SOCKS, adaptive 30s timeout, shared discover/deliver. RED one, GREEN one plus two characterization cases, 41 targeted, 3151 full. Not a global delivery deadline or real Tor load test. OBS-NET10 partially addressed.

### 17.2 OBS-LIFECYCLE-05

`garlicsmtp/transport/smtp/client.py`: after successful final DATA 250, attempt QUIT; catch SMTPClientError or OSError, finally reset _session_prepared, return True. No generic catch; preaccept errors unchanged, OnionTransport closes connection. Three RED/GREEN cases QUIT 500/reset/timeout, three DATA failure characterization cases, three integrated QueueWorker ACK cases normal 221/500/disconnect using simulated SOCKS/SMTP and memory queue. 71 targeted, 3160 full. Remote server could otherwise cause unnecessary retries after acceptance. Acceptance is not final recipient delivery or read receipt. No schema, retry policy, crypto or Tor changes. +18 net lifecycle tests. Real network, crash durability and fault injection outstanding.

# Part III — Consolidated results and remediation roadmap

## 18. Regression and completion ledger

| Checkpoint | Passed | Net increase |
|---|---:|---:|
| Initial | 2167 | — |
| SMTP and preliminary | 2227 | 60 |
| IMAP | 2269 | 42 |
| HTTP | 2573 | 304 |
| Authentication | 2706 | 133 |
| CRYPTO-01–05 | 2948 | 242 |
| CRYPTO-06 | 3026 | 78 |
| CRYPTO-07B | 3032 | 6 |
| CRYPTO-07C | 3035 | 3 |
| CRYPTO-07D / Book 15 | 3038 | 3 |
| SEC-KDF-01 | 3041 | 3 |
| SEC-PIN-01 | 3050 | 9 |
| Tor | 3134 | 84 |
| SEC-DB-05 | 3140 | 6 |
| SEC-DB-10 | 3142 | 2 |
| Filesystem/config/log/dependencies | 3142 | 0 |
| SMTP reply limits | 3148 | 6 |
| SMTP deadline | 3151 | 3 |
| SMTP acceptance/QUIT | 3160 | 9 |
| Total | 3160 | 993 |

Earlier 2032/2832 checkpoints remain unreconciled. Counts are net collected cases, not necessarily new test functions. No fresh regression performed for this report.

| Area | Completed / planned |
|---|---:|
| SMTP | 5/5 |
| IMAP | 4/4 |
| HTTP | 7/7 |
| CROSS-01 | 7/7 |
| CROSS-02 | 8/8 |
| CROSS-03 | 8/8 |
| CROSS-04 | 8/8 |
| CROSS-05 | 9/9 |
| CROSS-06 | 8/8 |
| CROSS-07 | 8/8 |
| CROSS-08 | 8/8 |
| CROSS-09 | 8/8 |
| Total | 88/88 |

## 19. Residual risk and practical remediation index

This index is a navigation aid, not authorization to edit. File references are limited to already documented paths or component names; a component name is not a verified exact path. No new code search was undertaken. Proposed future actions require actual source/test inspection and maintainer approval. Priorities below are management recommendations, not new severity ratings or P1–P46 requirements.

### 19.1 Highest-priority open, deferred and documented conditions

| ID | Severity / disposition | Future action or decision | Known file/component reference |
|---|---|---|---|
| SEC-DEP-01 | HIGH preliminary / OPEN external | Verify distribution-specific Tor advisories and backports before release | OS Tor packages; installer profiles; no torrc edit |
| SEC-DEP-03 | MEDIUM preliminary / OPEN external | Assess pip installation environment and compatible updates | install.sh; pyproject.toml; packaging environment |
| SEC-DEP-02 | LOW / MONITORING | Review DNS advisory reachability | pyproject.toml; OnionTransport |
| OBS-DEP-06/07 | LOW preliminary | Check bundled OpenSSL/SQLite advisories and compatible package updates | pyproject.toml; cryptography/sqlcipher3 wheels |
| SEC-IMAP-05 | Unassigned / OPEN | Review numeric ranges, boundary tests | imap/protocol.py, imap/append.py (known area, exact handler not recovered) |
| SEC-DB-07 | MEDIUM / DEFERRED | Review UID monotonicity and protocol compatibility | IMAP / SQLite backend |
| SEC-DB-08 | MEDIUM preliminary / DEFERRED | Review copy semantics without changing metadata attribution | MessageStore / SQLite backend |
| SEC-LIFECYCLE-02 | MEDIUM / DEFERRED | Verify thread termination before restart; concurrency tests | Application controller/runtime |
| SEC-FS-01 | MEDIUM / DOCUMENTED | Unify root authorization; test unsafe configuration | application/onion_presence_http_service.py; configuration/controller |
| SEC-PATH-02 | MEDIUM / DOCUMENTED | Review no-follow destination handling and restore isolated RED coverage if authorized | Attachment materialization; exact file not recovered |
| SEC-LIFECYCLE-01 | MEDIUM / DOCUMENTED | Serialize first provisioning; distinguish missing identity from first install | SigningIdentity, EncryptionIdentity, Onion identity store |
| OBS-LIFECYCLE-06 | MEDIUM preliminary / DOCUMENTED | Fault injection; consistent runtime state and recovery | Runtime.run, EventHub, application controller |
| FUNC-FS-01 | Functional / DEFERRED | Review missing attachment directory reconciliation | MessageStore / attachment store / GUI |

### 19.2 Other residuals and maintenance references

| IDs | Future review | Known component/file |
|---|---|---|
| SEC-AUTH-02/06 | Serialize reset; descriptor-based validation/read | IMAP credential store, persistent authenticator |
| SEC-PERSIST-01, SEC-RESOURCE-01 | Directory fsync and descriptor cleanup | Private identity persistence |
| SEC-KEYSEP-01 | Accepted shared DEK; assess future migration only if authorized | SQLCipher backend, AtRestKeyManager |
| SEC-DB-01–04/06/09, SEC-DB-TEST-01 | Preserve historical disposition; exact descriptions unavailable | Database backend; exact paths not established |
| OBS-DB-11/12/15/16/17 | Reservation, rollback, ACK outcomes, bounded selection, crash recovery | QueueWorker, persistent queue backend |
| OBS-DB-14, SEC-FS-03 | Cross-store consistency and deletion failures | MessageStore, attachment store |
| OBS-FS-02/03/05/07/09/10 | Materialization, durability, plaintext cache, validation and resource limits | Attachment store, materializer, attachment limit policy |
| OBS-FS-06, SEC-FS-02 | Native permissions and administrative persistence | Attachment/config stores |
| OBS-CFG-03/05/06/08/09 | Symlinks, strict types, validation, locking and semantic preservation | Runtime configuration writer/validator |
| OBS-CFG-10/11 | Runtime user and launcher integrity | Installer and desktop launcher |
| OBS-LOG-03/05/07/10 | Diagnostic persistence, sanitization and sink verification; 07 accepted | Logger, GUI compose handler, SMTP/IMAP diagnostics |
| OBS-LOG-04/09 | Isolate listener and boundary errors if authorized | EventHub, Runtime.run |
| OBS-LIFECYCLE-01/02/03, SEC-RUNTIME-01 | Rollback, shutdown, centralized close | SMTP/IMAP servers, HTTP service, Onion service, application context |
| SEC-TOR-04, SEC-TEST-05 | Accepted socket cleanup residual and coverage gap | Tor Control client |
| OBS-SMTP01/06 | Optional policy injection and equivalent encrypted-delivery coverage | AddressPolicy, builder, SMTP protocol/tests |
| OBS-NET10 | Remaining global deadline and internal blocking review | network/text/connection.py; transport/onion/transport.py |
| QA-GC-02 | Production Tkinter finalization interference | GUI/runtime; exact file not established |
| SEC-HTTP-R02 | Functional suitability of 2 MiB file limit | application/onion_presence_http_service.py |
| OBS-DEP-04/05/09–15 | Reproducibility, installer robustness, provenance and exclusions | pyproject.toml, install.sh, .gitignore, release process |
| OBS-CFG-01/04, OBS-FS-01, OBS-LOG-01, OBS-DEP-01–03/15 | Controlled cleanup; verify usage before removal | config/default.toml, legacy Config/Logger, backup source, metadata, .gitignore |

Other accepted Tor residuals are listed in section 11; precise remediation locations are not established. Do not invent file names. Informational observations are not mandatory fixes.

### 19.3 Accepted and deferred registers

Accepted security findings recorded: SEC-KEYSEP-01; SEC-TOR-AUTH-01A/B; SEC-SOCKS-01/02; SEC-TOR-04; SEC-BIND-01; SEC-TOR-STATUS-01; SEC-DB-01–04/06; OBS-LOG-07. Accepted observations/test gap: SEC-SOCKS-03, SEC-TOR-RECOVERY-01, SEC-TEST-05. These 17 explicit identifiers include 2 MEDIUM, 13 LOW (including test gap), 2 INFO; historical individual acceptance evidence still requires reconciliation if a formal signed risk register is needed. No new acceptance is implied by this report. Deferred: SEC-DB-07, SEC-DB-08, SEC-LIFECYCLE-02, FUNC-FS-01. SEC-AUTH-02 partially mitigated. External open: SEC-DEP-01/03. Monitoring: SEC-DEP-02, OBS-DEP-06.

Deduplicate SEC-194 with SEC-TOR-05; SEC-RUNTIME-01 with associated SEC-TEST-03; SEC-PATH-02 with associated SEC-FS-TEST-01 (test gap, not independent vulnerability). Transferred IDs SEC-PERSIST-01, SEC-RESOURCE-01, SEC-PATH-02, OBS-DB-14, OBS-FS-06, SEC-FS-02, SEC-LIFECYCLE-01/02, OBS-DB-11, OBS-LOG-04/09 retain original identity. No total unique vulnerability count asserted. Historical OBS-IMAP01A/B, 02, 22–29 remain retrospective observations of admission/start/stop races, cleanup masking, sequential joins, adapter cleanup, diagnostics and runtime state; reconcile with lifecycle, do not invent severities. OBS-ATT01 is associated suspended attachment test. QA-GC-01 resolved test anomaly, root cause not proven; HTTP-R01 intended behavior, R03 mitigated, R04 diagnostic residual.

## 20. Outstanding verification and release gates

| Area | Outstanding evidence |
|---|---|
| Protocols | IMAP numeric ranges; equivalent encrypted delivery coverage; real socket timing and load |
| Tor | Real interruption/recovery, IPv6, end-to-end delivery and dependency backports |
| Persistence | Abrupt termination, directory durability, DB/filesystem consistency, persistent ACK |
| Lifecycle | Fault injection, concurrent restart, shutdown liveness, identity continuity |
| Filesystem | Native ACL/permissions, symlink coverage, concurrent writes, memory amplification |
| GUI | QA-GC-02, local diagnostic exposure |
| Supply chain | Artifact authenticity, current advisories, reproducible installation |
| Platforms | Clean native Ubuntu 24.04, Debian 13 and Kali qualification |
| Independent assurance | External review and penetration testing not established |

RELEASE-CLEANUP-01: reconcile metadata versions, inspect anomalous untracked files `ModuleNotFoundError:`, `clear`, `tatus`, documentation directories docs/alpha_v0.1.3/, docs/alpha_v0.1.4/, docs/alpha_v0.1.4bis/, preserve untracked tests/test_credential_validation.py and tests/test_imap_authentication_errors.py. Review tracked `python` (previously empty, now OnionPagePreferences class), historical deletions and duplicate changelogs. git diff --check not clean: recorded whitespace in onion_presence_http_service.py:475, trust_store.py:219, smtp/connection.py:91, tests/test_connection.py:272, tests/test_onion_presence_http_service.py:2731; historical docs/alpha_v0.1.0/tree aggiornato bozza.txt probable line-ending issue. Review temporary logging test cleanup in final diff. Do not automatically delete, restore, stage or commit.

RELEASE-VALIDATION-01: review full diff and sensitive content/history, assess external dependencies, reconcile package and documentation versions, run final full regression and native qualification. No release authorization yet. Development Book 16 and updated Handbook remain separate deliverables. Preserve historical checkpoints and original documents.

## 21. Final security assessment

Threat model: malicious remote SMTP sender/server, Onion HTTP visitor, unauthorized IMAP client, network observer, local unprivileged user, privileged local adversary, compromised dependency or OS. Tor reduces direct IP exposure but does not prevent application attacks or all traffic correlation. Endpoint compromise, privileged memory access and supply-chain compromise are outside guarantees of application encryption.

Confidentiality: favorable within verified E2EE, SQLCipher and private identity paths; plaintext materialization, metadata and process memory remain limitations. Integrity: favorable within authenticated encryption, signature verification, pin validation and transactions; cross-store atomicity, crash durability and package provenance remain incomplete. Availability: improved through bounded protocol resources and acceptance handling; real load, recovery and lifecycle liveness remain incompletely qualified. These are qualitative assessments, not CVSS scores or formal assurance ratings.

The architecture uses complementary controls rather than relying solely on Tor. It may claim supported Onion transport, E2EE and signature verification, encrypted databases and private identities, mandatory application authentication, explicit protocol limits and documented internal testing. It must not claim universal encryption of all persistent data, absolute anonymity, immunity to DoS, exactly-once delivery, independent certification, or suitability as the sole communication mechanism in high-assurance environments.

**Audit status: COMPLETED WITH RESIDUAL FINDINGS.**

**Release readiness: CONDITIONAL — PRE-RELEASE VALIDATION REQUIRED.** Experimental public Alpha distribution is a reasonable next objective after the gates above. Independent assessment is recommended; the current evidence does not justify high-assurance deployment. No new code changes are proposed in this document.

## 22. Evidence limitations and document control

Audit 01 historical evidence and references are preserved in Part I, including original priorities and historical statuses; Part II supplies final dispositions. The full individual mapping of SEC-000–353, test cases, historical attachments, Tor and DB descriptions and risk acceptance decisions is not independently reconstructed here. Exact source paths are supplied only where previously recorded. Advisory details and current distribution backports have not been rechecked. The earlier historical recovery did not establish completeness of all conversation branches or every attachment. The final diff has not been independently reviewed. This edition therefore completes the requested document consolidation, not those outstanding verification activities. No source, Git, runtime or dependency state was changed. Preserve Audit 01 as a historical edition.
