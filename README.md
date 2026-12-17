# GarlicSMTP

**Privacy-oriented messaging over Tor Onion Services**

**Documentation target:** Alpha v0.1.5 · **Python package:** `0.1.5a0` · **Planned tag:** `v0.1.5-alpha` · **License:** AGPL-3.0-only · **Maturity:** Experimental Alpha

GarlicSMTP is an open-source messaging project designed for direct communication between Tor Onion Service peers. It combines SMTP and IMAP components, a Tkinter desktop interface, encrypted local message storage and a persistent outgoing delivery queue.

The project explores an alternative to conventional centralized email infrastructure: peer addressing through Onion Services, application-level message encryption and authentication, and local control of messages and cryptographic identities. It is not a general-purpose Internet email gateway or a replacement for every conventional email workflow.

This edition is prepared for the forthcoming Alpha v0.1.5 release. Publication of the tag, qualification of distribution artifacts and completion of the final release checks are not yet established.

> **Security notice:** GarlicSMTP has completed an internal cybersecurity audit with residual findings. It has not undergone independent security certification. Tor connectivity, encryption and successful tests do not guarantee anonymity, complete network isolation or protection on a compromised endpoint. Read [SECURITY.md](SECURITY.md) before handling sensitive information. Do not rely on this experimental software as the sole means of safety-critical or high-assurance communication.

## AI-assisted development — transparency statement

Artificial intelligence tools have played a substantial role throughout the development of GarlicSMTP, including source code generation, test creation, technical and cybersecurity audits, and documentation. The project is the result of a human-directed, AI-assisted engineering process rather than autonomous software generation.

The developer has supervised the generation and integration of code step by step throughout each working session, directing architectural decisions, reviewing proposed changes and evaluating test results. His technical competencies include software architecture, interface development, process design and general Python programming. In specialist areas, particularly cryptography and Tor service integration, AI assistance has extended beyond his ability to independently implement or fully understand every technical detail. Human supervision should therefore not be interpreted as independent expert validation of every component. Independent specialist review is encouraged.

As of December 2026, the project has required approximately 300 hours of direct human work and continuous supervision of AI-assisted code generation, with working sessions averaging around two hours per day. This estimate reflects the developer's own working time, not autonomous AI processing time.

Archives of the AI development conversations documenting the project's evolution are available on request, subject to appropriate confidentiality and security safeguards. These records are available in Italian only.

## Project objectives

- Explore decentralized, privacy-oriented messaging without requiring conventional public mail servers for the documented Onion-to-Onion delivery path.
- Reduce reliance on conventional DNS resolution for peer addressing through Tor Onion Services.
- Keep message storage, account credentials and cryptographic identity management under local application control.
- Develop an inspectable implementation supported by incremental testing, documented security decisions and reproducible verification procedures.
- Encourage independent technical review, interoperability research and contributions to privacy-preserving communications.

A further research objective is to evaluate how far an individual developer can use AI tools to produce high-quality, readable and maintainable software while retaining a coherent understanding of the overall system and meaningful control over subsequent changes. The development process seeks to prevent unnecessary or redundant AI-generated code through incremental implementation, explicit architectural boundaries and human-directed review.

In the developer's current assessment, the resulting architecture, source code, tests and documentation should enable an external developer who was not involved in the original design or implementation to understand, maintain and extend the project. This remains a working assessment to be evaluated through independent review and third-party contributions, rather than an independently demonstrated result.

Tor still requires underlying network connectivity and access to its network. These objectives do not establish universal absence of metadata exposure, traffic correlation or DNS leaks.

## Features

- Bidirectional SMTP messaging between GarlicSMTP Onion Service peers, with canonical `garlicsmtp@<onion-hostname>.onion` addressing.
- Application-level end-to-end encryption using X25519 peer-key discovery and pinning, HKDF and ChaCha20-Poly1305, with Ed25519 signing and signature verification in the documented messaging paths.
- Separate Received and Sent mailboxes and a persistent outgoing queue with retry scheduling.
- SQLCipher-backed Received, Sent and Queue databases, unlocked with a 32-byte data-encryption key (DEK).
- Authenticated encrypted attachment storage (GSAT v1); exported or materialized copies may be readable outside the protected store.
- Authenticated encryption of persistent signing and encryption private keys, with separate derivation domains.
- Mandatory GUI authentication and offline recovery-key support. Recovery material protects access to the existing DEK; it is not a backup of application data or the Onion identity.
- Tkinter desktop interface for composing and viewing messages, monitoring services and Tor, and requesting retries of pending deliveries.
- Local contacts with display names and canonical Onion addresses. A display name does not authenticate a peer.
- Optional Onion HTTP presence page, custom HTML or static website mode. Published content is intentionally accessible to visitors; keep its serving directory separate from private data.

**Sent is not a delivery receipt.** It records messages accepted for sending by the application. Remote SMTP acceptance is a separate event and does not prove recipient reading or exactly-once delivery. Retry pending makes queued messages eligible for another attempt; it does not itself prove transmission.

## Security engineering and verification

Alpha v0.1.5 consolidates the internal cybersecurity audit of the preceding development baseline, including protocol resource limits, credential handling, cryptographic key validation, encrypted persistence, Tor integration and application lifecycle behavior.

| Evidence | Result |
| --- | --- |
| Primary audit controls | 88/88 consolidated across 12 areas |
| Full regression at audit closure (9 December 2026) | 3160 passed |
| Latest reported development regression after metadata changes | 3164 passed |
| Independent security certification | Not established |
| Release readiness | Conditional — pre-release validation required |

**Audit status: COMPLETED WITH RESIDUAL FINDINGS.** Completion refers to the agreed audit scope, not the absence of vulnerabilities. Additional IMAP numeric-range review, dependency advisories and distribution backports, native platform qualification, real-network load and recovery tests, crash durability and independent assessment remain outstanding. See the security policy and historical audit reports for individual dispositions and limitations.

### Historical network experiments

The [integrated audit and operational verification report](docs/GarlicSMTP_Integrated_Audit_2026-11-05_T8.md) records experiments on WSL2 Ubuntu and an Ubuntu 24.04 VirtualBox VM:

- **T0–T4:** bidirectional Onion SMTP communication succeeded in the recorded configurations, including conventional TCP/UDP port-53 DNS filtering and isolated Tor bootstrap scenarios.
- **T8:** bidirectional Onion SMTP delivery succeeded while temporary `nftables` OUTPUT rules on both hosts restricted direct outbound traffic from non-Tor processes. SOCKS5 handshakes and Tor-mediated CONNECT operations were observed. The temporary rules were removed afterward.

These experiments support operational feasibility under their recorded conditions. They do not prove universal Tor-only enforcement, zero leaks, anonymity or recovery from every Tor failure. Historical findings and experiments retain their original revision boundaries. Successful tests do not establish that the exact forthcoming tagged artifacts have been built or independently qualified.

## Linux installation

| Distribution | Declared installer profile |
| --- | --- |
| Ubuntu | 24.04 |
| Kali Linux | 2026.1 |
| Debian | 13 |

Ubuntu 24.04 Desktop is the reference for the guided installation. Declared profiles are not equivalent to completed native qualification of Alpha v0.1.5. WSL2 Ubuntu is a development environment, not a native Windows deployment target. Native Windows, macOS and other Linux distributions are not claimed as validated targets.

Read the [Quicklaunch guide](docs/quicklaunch.md) and [Installation Architecture](docs/installation-architecture.md) first. The following commands are intended for a **new installation after publication of the planned tag**:

```bash
git clone --branch v0.1.5-alpha --single-branch https://github.com/giulsign/GarlicSMTP.git
cd GarlicSMTP
./install.sh
```

If the tag is unavailable, stop rather than substituting an unspecified branch. Run the installer as an ordinary user, not with `sudo ./install.sh`. It may request authorization for system prerequisites. Do not use `sudo pip` or install Python dependencies globally. Tor is a system prerequisite.

After installation, use the desktop launcher or:

```bash
~/.local/share/garlicsmtp/venv/bin/garlicsmtp-gui
```

Follow first-run account setup and keep the offline recovery key securely off the device. The IMAP service password is separate from the GUI password. If Tor-cookie group membership changes, a full graphical logout and login may be necessary.
For a more practical graphical guide check [GarlicSMTP-GUI-User-Guide-v0.1.5-en-draft03.pdf](docs/GarlicSMTP-GUI-User-Guide-v0.1.5-en-draft03.pdf)

### Existing installations

Do not treat the fresh-install instructions as an upgrade procedure. Earlier key protection and Scrypt format changes introduced explicitly scoped compatibility exceptions during development. A general legacy migration or backup/restore procedure has not been qualified. Preserve existing signing, encryption and Tor identities, credentials, recovery material and application data. Never delete or regenerate them as a generic troubleshooting step. Uninstallation can irreversibly remove persistent state.

### Development startup

For an existing WSL checkout with its virtual environment already configured:

```bash
cd /mnt/c/garlicsmtp
source .venv/bin/activate
python -m garlicsmtp.gui
```

The development and installed entry points have different configuration contexts but may share persistent runtime paths. Verify resolved paths before testing; do not use real user data for destructive experiments.

## Runtime and data protection

GarlicSMTP requires Python 3.12 or newer and Tkinter. Declared Python runtime dependencies are `dnspython>=2.8,<3`, `cryptography>=46,<47` and `sqlcipher3==0.6.3`. The installer also manages system prerequisites, including Tor, Python virtual environments and Tkinter. PySide6 is not a declared runtime dependency.

The documented persistent installation root is `~/.local/share/garlicsmtp/`. The implementation's `ApplicationPaths.for_user()` is the reference for resolved application paths. The documented Tor control authentication mechanism is SAFECOOKIE, and application runtime is intended to be rootless.

Password hashing and DEK wrapping use Scrypt with N=32768, r=8, p=3, a 16-byte salt and a 32-byte derived output. The wrapped DEK format version is `0x03`. These parameters are implementation details, not a guarantee of resistance to every attack.

| Documented limit | Value |
| --- | --- |
| SMTP input line | 64 KiB |
| Total SMTP message | 2 MiB |
| Default application attachment policy | 1 MiB per message |
| Outgoing SMTP reply | 256 lines / 512 KiB normalized reply content |
| Outgoing SMTP session deadline | 300 seconds after SOCKS connection |
| Custom Onion HTML page | 256 KiB |
| Static website response file | 2 MiB |

Message and attachment limits are separate. Remote peers may apply additional restrictions. Encryption at rest does not imply comprehensive protection of exports, backups, logs, metadata, process memory, historical plaintext material or a compromised operating system. See [SECURITY.md](SECURITY.md) for the scope of controls and residual risks.

## Documentation

- [Quicklaunch](docs/quicklaunch.md) — installation and first start.
- [Installation Architecture](docs/installation-architecture.md) — installation design, persistence and operational boundaries.
- [Security policy](SECURITY.md) — security model, limitations and responsible disclosure.
- [Changelog](CHANGELOG.md) — release history and development checkpoints.
- [Integrated audit and T8 report](docs/GarlicSMTP_Integrated_Audit_2026-11-05_T8.md) — historical experimental evidence.
- [Contributing](CONTRIBUTING.md) and [Contributor License Agreement](CLA.md) — development and contribution requirements.

The release documentation set is intended to include `GarlicSMTP-Handbook.-v0.1.5-en.txt` and `GarlicSMTP-development-book-16-v0.1.5-en.md`. Their final repository locations and links will be reconciled before publication. Earlier Handbooks, Development Books and Cybersecurity Audit 01 and 02 remain historical records under their original version boundaries; consult the current documentation for superseding guidance.

## Development and research outlook

The project welcomes independent review, reproducible test reports, native Linux qualification, security research and contributions. Development follows incremental test-driven changes, explicit security invariants and documented evidence. As described in the AI-assisted development transparency statement above, AI is an integral part of the development methodology. Contributions remain subject to human review, provenance and rights requirements described in CONTRIBUTING.md and CLA.md.

GarlicSMTP is currently implemented in Python, which provides a flexible platform for rapid prototyping, functional validation, security testing and incremental development. Depending on the project's future maturity, adoption, available resources and technical requirements, a subsequent implementation of the core components in Rust, or another suitable systems programming language, may be considered. Python is expected to remain a reference and rapid-prototyping environment for evaluating future architectural and functional developments. This prospective evolution does not constitute an approved implementation schedule, a committed migration plan or an ongoing rewrite. Any future transition will require a dedicated technical assessment, explicit approval and independent validation of functional and security requirements.

## Security reports and contributions

Report suspected vulnerabilities privately using the process in [SECURITY.md](SECURITY.md). Do not publish passwords, DEKs, recovery secrets, Onion private keys, Tor cookies, mailbox contents or live databases. For ordinary reproducible issues, include the OS version, selected Git revision, expected and observed behavior, and redacted diagnostics.

Read [CONTRIBUTING.md](CONTRIBUTING.md) and [CLA.md](CLA.md) before submitting code contributions. Independent testing and constructive technical feedback are welcome.

## Licensing

Beginning with the intended Alpha v0.1.5 distribution, original GarlicSMTP project code is licensed under the GNU Affero General Public License, version 3 only (**AGPL-3.0-only**), with applicable additional terms documented in NOTICE. Commercial and noncommercial use are permitted under the public license, subject to its terms. No royalty is due merely because use is commercial.

Alternative commercial licensing may be available by separate written agreement for rights controlled by the licensor. Third-party components retain their respective licenses. Earlier releases remain subject to the licenses under which they were distributed.

### Modified versions and remote network interaction

Under Section 13 of the AGPL, operators of modified versions that support remote network interaction must prominently offer all users interacting remotely with those versions an opportunity to obtain their Corresponding Source, at no charge, through a network server using standard or customary means.

The mechanism used to fulfil this obligation should account for the interfaces through which users interact with the modified software, while preserving user privacy and avoiding disclosure of private messages, credentials, cryptographic keys or other confidential runtime data.

See [LICENSE](LICENSE), [NOTICE](NOTICE), [COMMERCIAL-LICENSE.md](COMMERCIAL-LICENSE.md) and [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).

Copyright © 2026 Giuliano Signorelli — GarlicSMTP Project.


### Post-release documentation update

Following publication, the public repository documentation and duplicate licensing documents were synchronized with Alpha v0.1.5 on the `main` branch.

These documentation-only updates do not change the released software. The original `v0.1.5-alpha` tag remains unchanged to preserve release integrity and reproducibility.
