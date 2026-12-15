# GarlicSMTP Security Policy

## Purpose and release status

GarlicSMTP is security-sensitive Alpha software designed to transport email through Tor Onion Services. Responsible security and privacy reports are welcome, including reports from independent researchers and auditors.

This edition is prepared for **GarlicSMTP Alpha v0.1.5** (Python package version `0.1.5a0`), as of 10 December 2026. Source and packaging metadata have been reconciled. Publication, final artifact inspection and release validation remain pending. A Git tag or version number alone does not establish artifact qualification or a security-maintenance commitment.

The internal cybersecurity audit concluded on 9 December 2026 with residual findings. GarlicSMTP has not undergone an independent professional security audit. It remains experimental software and should not be relied upon as the sole communication mechanism in high-assurance or safety-critical environments.

## Security properties and their limits

GarlicSMTP combines Onion Service transport, application-level end-to-end encryption and signature verification, persistent key pinning, authenticated local encryption and protocol resource limits. These complementary controls address different threats; none guarantees security independently.

The reviewed implementation uses X25519, Ed25519, ChaCha20-Poly1305 and domain-separated HKDF derivation. Public encryption keys are checked for usable exchange; existing invalid pins are not silently repaired. Signature verification depends on the trust and pinning model. No plaintext fallback was identified in the examined encrypted delivery paths. This is a scoped finding, not a guarantee about every possible execution path or message.

The implementation uses a password- or recovery-unlocked 32-byte data-encryption key (DEK) and SQLCipher for Received, Sent and Queue databases. Local attachment content and metadata use authenticated GSAT v1 files. Persistent signing and encryption private keys are protected by authenticated encryption with separate derivation domains. GUI authentication precedes application construction; mailbox CLI flows unlock the DEK before database access. The reviewed password and DEK-wrapping derivation uses Scrypt N=32768, r=8, p=3, a 16-byte salt and a 32-byte output. Wrapped DEK format version is 0x03.

These controls do not establish universal encryption of all persistent data. Plaintext materialized attachments, exports, process memory, metadata, logs and backups require separate protection. Earlier selected database and attachment inspections are historical evidence, not exhaustive verification. A shared raw DEK across the three SQLCipher databases is a documented accepted limitation.

## Identity continuity and updates

Updates must preserve existing signing, encryption and Tor Onion Service identities. Changes to persistent cryptographic formats require a compatible migration path and identity-continuity verification. Updates must not silently delete, replace or regenerate identities. A specific one-time development compatibility exception was authorized for the Scrypt transition; it is not a general migration mechanism or permission to reset production data. Compatibility with older credential and wrapped-key formats must not be assumed. Preserve protected backups and verify the supported upgrade path before updating. A changed signing or encryption identity may conflict with existing peer pins even when the Onion address is unchanged. Do not silently replace pins to bypass verification failures.

## Reporting a vulnerability

Please report suspected vulnerabilities **privately** to:

**giulisign@gmail.com**

Avoid public disclosure until the maintainer has had a reasonable opportunity to investigate and coordinate a response. This is a request for coordinated disclosure, not a fixed embargo or guaranteed response deadline.

Where possible, provide:

- the affected version or source commit and operating environment;
- the affected component and a clear description of the issue;
- minimal reproducible steps or a safe proof of concept;
- expected and observed behavior, and potential security or privacy impact;
- relevant diagnostics with personal information and secrets removed;
- a proposed mitigation or patch, if available.

**Do not send** Onion Service private keys, Tor authentication cookies, passwords, recovery secrets, private cryptographic keys, mailbox contents, or other credentials. If evidence contains sensitive material, describe it first and request a safe handling procedure. Ordinary email should not be assumed to provide end-to-end confidentiality.

## Issues in scope

Security-relevant reports include, but are not limited to:

- exposure of a user's network address or Onion Service identity;
- bypass of intended Tor routing or unexpected clearnet connections;
- authentication or authorization bypass and unauthorized mailbox access;
- remote code execution, command or protocol injection, and unsafe message parsing;
- exposure of messages, attachments, metadata, or cryptographic material;
- failures in encryption, authentication, signature verification, or key handling;
- unsafe logs, temporary files, backups, or configuration that materially expose sensitive information;
- resource exhaustion or availability failures with a plausible security impact;
- weaknesses that materially undermine intended privacy or anonymity protections.

Ordinary functional defects without a plausible security impact may be reported through the normal issue process. If unsure, report privately.

## Third-party vulnerabilities

GarlicSMTP relies on Python dependencies, SQLCipher-related components, the external Tor daemon, and operating-system prerequisites such as Tkinter/Tcl/Tk. Vulnerabilities originating upstream should generally also be reported through the relevant upstream security channel. GarlicSMTP reports are welcome when its integration introduces or amplifies the impact.

The declared Python runtime dependencies are `dnspython>=2.8,<3`, `cryptography>=46,<47`, and `sqlcipher3==0.6.3`. The installation manifest declares profiles for Ubuntu 24.04, Kali 2026.1, and Debian 13. A package present in a developer's virtual environment is not necessarily shipped with GarlicSMTP; determine distributed contents from the final artifacts, not `pip freeze` alone.

## Tor and anonymity boundaries

Tor Onion Services can reduce exposure of communicating endpoints' network locations, but **do not provide absolute anonymity**. Relevant threats include compromised endpoints or operating systems, malicious dependencies, traffic analysis or correlation, application-level metadata, persistent Onion Service identities, unsafe logging, configuration errors, cryptographic weaknesses, and disclosure of stored messages or keys.

Tor cannot protect information compromised at an endpoint before entering or after leaving the Tor-protected path. Neither Tor connectivity nor a passing test suite establishes that a deployment is anonymous or secure.

## Experimental Tor connectivity evidence (5 November 2026)

The [integrated audit and T8 report](docs/GarlicSMTP_Integrated_Audit_2026-11-05_T8.md) records operator-executed tests using WSL2 Ubuntu and an Ubuntu 24.04 VirtualBox VM:

- **T0–T4:** bidirectional Onion-to-Onion SMTP delivery succeeded in the tested scenarios, including outbound TCP/UDP destination-port-53 DNS filtering and an isolated Tor bootstrap from an empty data directory in the recorded earlier tests.
- **T8:** bidirectional Onion-to-Onion SMTP delivery succeeded with temporary `nftables` OUTPUT filtering active on both hosts, permitting loopback and traffic from the Tor service account while dropping other outbound traffic. Direct-connection failures, local SOCKS5 handshakes and Tor-mediated SOCKS CONNECT successes were observed. The experiment's firewall table was removed on both hosts afterward.

**Evidence boundaries:** T8 did not itself repeat an empty-data-directory Tor bootstrap. The experiment did not systematically validate every UDP, ICMP, IPv6, kernel, privileged-process, forwarding, proxy or alternate DNS path, and it was not an anonymity, traffic-correlation or endpoint-compromise assessment. It demonstrates successful operation under the specified temporary filtering rules, **not** universal Tor-only enforcement or proof of zero leaks. The audit's dated source-level findings remain historical records; successful network tests do not independently establish their remediation in the tagged code.

## Sensitive information and operational precautions

An installation may contain Onion Service identity keys, Tor authentication material, recovery material, mailbox databases, queued messages, attachments, sender and recipient identifiers, metadata, and configuration. Never commit these materials to source control, attach them to public issues, or disclose them in unredacted diagnostics.

Restrict filesystem permissions, protect the host and backups, inspect logging and exported files, and conduct security testing in controlled environments. These are operational precautions, not evidence of a completed security assessment.

## Supported versions and security maintenance

Alpha v0.1.5 is the intended next experimental distribution. No guaranteed security-support period, maintenance branch or fixed patch schedule has been established. Historical releases and development snapshots should not be assumed to receive fixes. Users should consult the official repository for available releases, security information and documented upgrade compatibility. Native Linux is the deployment target; WSL is a development environment. Declared installer profiles do not establish complete native-platform qualification.

## Coordinated disclosure and security research

The maintainer intends to make reasonable efforts to acknowledge credible reports, investigate their impact, coordinate appropriate fixes, protect reporter information where feasible, and communicate material security findings when useful to users. **No particular acknowledgment, remediation, or disclosure deadline is guaranteed.**

Good-faith research is welcome when lawful and conducted without intentionally harming people, systems, or networks. Prefer testing against systems and Onion Services you control; avoid accessing third-party data or disrupting services.

## Internal cybersecurity audit and regression evidence

The agreed primary audit scope comprises 88 controls across 12 areas: SMTP (5), IMAP (4), HTTP (7), authentication (7), cryptography (8), Tor and isolation (8), database and persistence (8), filesystem and attachments (9), configuration and permissions (8), logging and privacy (8), dependencies and supply chain (8), and lifecycle (8). All primary controls were consolidated within the agreed scope. Additional IMAP numeric-range review remains open (SEC-IMAP-05).

The historical audit records are `GarlicSMTP_Cybersecurity_Audit_01_v0.1.4-en.md` and `GarlicSMTP_Cybersecurity_Audit_02_v0.1.4-en.md`. The latter consolidates final dispositions and supersedes earlier findings where explicitly indicated. Historical records retain their original baseline identifiers.

| Checkpoint | Passing tests |
|---|---:|
| Audit starting baseline | 2167 |
| Audit closure, 9 December 2026 | 3160 |
| License header migration verification | 3160 |
| Release metadata reconciliation, 10 December 2026 | 3164 |

The four additional tests concern packaging and application metadata, not new security mitigations. The first post-header-migration regression recorded one GUI visibility failure; isolated, module and subsequent full regressions passed without corrective code changes. Its cause was not established. Test counts are not vulnerability counts, coverage percentages or independent assurance ratings.

### Protocol resource controls

| Resource | Reviewed limit |
|---|---|
| SMTP server concurrent connections | 32 |
| SMTP server inactivity / session deadline | 30 s / 300 s |
| SMTP line / message | 64 KiB / 2 MiB |
| IMAP concurrent connections | 32 |
| IMAP inactivity / session deadline | 30 s / 1800 s |
| IMAP command line | 64 KiB including terminating LF |
| IMAP APPEND literal budget | 2 MiB individual and cumulative per command |
| HTTP concurrent connections | 32 |
| HTTP inactivity / absolute limit | 30 s / 120 s |
| HTTP request line / individual header / cumulative headers | 8 KiB / 8 KiB / 32 KiB |
| Custom presence HTML / individual website file | 256 KiB / 2 MiB |
| Outgoing SMTP reply | 256 lines / 512 KiB normalized UTF-8 excluding CRLF |
| Outgoing Onion SMTP session deadline | 300 s after SOCKS connection establishment |
| Default attachment policy | 1 MiB per message |

The normal SMTP receiver path restricts recipients to the local address policy and accepts one recipient per transaction. HTTP publication is static and intentionally exposes authorized website content to visitors. Do not place confidential material in publication directories. Outgoing SMTP acceptance handling distinguishes successful final DATA acceptance from subsequent QUIT failure; it does not guarantee exactly-once delivery or recipient reading. Limits reduce specific resource-exhaustion risks but do not establish immunity to denial of service. The outgoing session deadline is not a global delivery deadline.

## Residual risks and release verification

**Audit status: COMPLETED WITH RESIDUAL FINDINGS. Release readiness: CONDITIONAL — PRE-RELEASE VALIDATION REQUIRED.**

The audit distinguishes mitigated findings, accepted risks, documented conditions without remediation, deferred work, external dependency exposure and verification gaps. Completion does not imply that every finding was corrected or accepted.

Priority outstanding conditions include distribution-specific Tor advisory and backport verification (SEC-DEP-01, preliminary HIGH), installation-tool supply-chain exposure (SEC-DEP-03, preliminary MEDIUM), dependency monitoring, IMAP numeric-range review, partially mitigated concurrent IMAP credential reset, deferred persistence and restart issues, and documented filesystem and identity lifecycle conditions. These priorities are historical internal classifications, not independently validated CVSS ratings. External dependency findings do not establish a demonstrated remotely exploitable GarlicSMTP vulnerability.

Before release, reconcile the exact source, legal notices, package metadata and distributed contents; review the full diff and sensitive content/history; assess current dependency advisories and distribution backports; verify native components and artifact provenance; and repeat the final regression. Outstanding checks also include CLI start/DEK bootstrap behavior, recovery and upgrade compatibility, real Tor interruption and recovery, IPv6 and load testing, crash durability and persistent queue acknowledgments, filesystem permissions and ACLs, concurrent restart and shutdown, and native Ubuntu, Debian and Kali qualification. See the audit records and `THIRD_PARTY_LICENSES.md`. Independent review and penetration testing are recommended and have not been established by the internal audit.

## No security warranty

For the intended Alpha v0.1.5 distribution, original GarlicSMTP code is provided under GNU Affero General Public License version 3 only (`AGPL-3.0-only`), with applicable additional terms documented in `NOTICE`. See `LICENSE`, `COMMERCIAL-LICENSE.md` and `THIRD_PARTY_LICENSES.md`. Separate commercial agreements may provide alternative terms; historical releases retain their applicable licenses. Warranty and liability are governed by the applicable license or agreement and law.

Nothing in this policy guarantees that GarlicSMTP is secure, anonymous, or suitable for any particular threat model.
