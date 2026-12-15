# Contributing to GarlicSMTP

Thank you for your interest in GarlicSMTP. Code review, reproducible testing, documentation, bug reports and independent security assessment are welcome. The project aims to develop privacy-oriented messaging over Tor Onion Services through incremental, reviewable engineering and transparent reporting of security limitations.

## 1. Licensing and contribution rights

GarlicSMTP is maintained by Giuliano Signorelli. Beginning with Alpha v0.1.5, the public licensing model for original project code is the GNU Affero General Public License, version 3 only (`AGPL-3.0-only`), with applicable additional terms under section 7 identified in [NOTICE](NOTICE). Commercial and noncommercial use are permitted under the public license, subject to its conditions. Alternative commercial permissions may be negotiated separately; commercial use alone does not require an alternative license.

Read [LICENSE](LICENSE), [NOTICE](NOTICE), [COMMERCIAL-LICENSE.md](COMMERCIAL-LICENSE.md) and [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md). Earlier releases retain their applicable licensing terms. Third-party material remains subject to its own licenses.

### Contributor License Agreement (CLA)

Contributions intended for inclusion in the official project must comply with [CLA.md](CLA.md), Version 2.0 (2026). Each pull request containing a contribution must explicitly include the following acceptance statement:

> I have read and agree to the GarlicSMTP Contributor License Agreement, Version 2.0 (2026), and I have the right to submit this contribution under those terms.

Contributions without the required confirmation must not be merged. For an entity, identify the entity and its authorized representative. Acceptance must be attributable to the contributor and retained with the applicable CLA version and contribution reference.

Contributors retain their copyright and grant the rights specified in the CLA, including rights necessary for alternative commercial licensing. Submit only material you are legally authorized to contribute. Identify third-party material, its source, copyright, license and restrictions. Compatibility with the AGPL alone does not establish permission for proprietary relicensing.

The CLA does not automatically amend earlier agreements or apply retroactively. It is not a condition for exercising rights independently granted under the public software license or for reporting issues without submitting material for incorporation. Read the actual agreement before accepting it; this guide does not replace it.

### AI-assisted contributions

Where generative AI has materially assisted a contribution, disclose that assistance and any known relevant provenance or licensing restrictions. Review the submitted material, identify known third-party content and provide reproducible evidence of its behavior. AI assistance does not establish originality, copyright ownership or permission to relicense material. Contributors remain responsible for their submissions and may grant only rights they are legally entitled to grant.

## 2. Development baseline and release status

This guide is prepared for GarlicSMTP Alpha v0.1.5 (Python package version `0.1.5a0`, target Git tag `v0.1.5-alpha`). As of 10 December 2026, the maintainer-reported development regression is **3164 passed**, including four additional metadata checks after the internal cybersecurity audit baseline of 3160 passed.

These results describe the development checkout tested, not independent qualification of a tagged release, wheel or source distribution. A Git tag alone does not establish publication or artifact validation. Check the actual revision and distribution provenance before making release claims.

Base changes on the checked-out implementation and corresponding tests, not historical documentation alone. Work in a separate branch or fork and do not rewrite historical release tags.

## 3. Development methodology

Use test-driven development (TDD) and small, independently reviewable changes:

1. Inspect the relevant implementation, configuration, installer manifests and existing tests before proposing code.
2. Define the expected behavior and reproduce a defect or new requirement with a focused failing test (RED).
3. Make the smallest suitable implementation change (GREEN).
4. Run focused regression tests; refactor only where justified and preserve established behavior.
5. Run the complete test suite before proposing a merge. Report commands, revision, environment, results and any failures or unverified assumptions.

For an activated Python virtual environment:

```bash
python -m pytest -q
```

Do not weaken assertions merely to obtain a passing suite. Record intermittent failures and distinguish observed behavior from inferred causes. Do not overwrite unrelated work, combine unrelated cleanup with functional changes, or perform broad automated source rewrites without explicit maintainer approval. Stage only the intended changes.

Changes affecting protocols, cryptography, identity, persistence, metadata propagation, queue semantics or Tor integration require explicit architectural review before implementation. GUI-only aesthetic changes must not alter the underlying application pipeline.

## 4. Platform scope and future development

The installation manifest declares native Linux profiles for Ubuntu 24.04, Kali 2026.1 and Debian 13. Python 3.12 or later is required. WSL Ubuntu is a development environment, not a native Windows distribution target. A declared profile is not proof of complete platform qualification.

Test operating-system, packaging, Tor, database and GUI changes in the relevant environments. Clearly distinguish native Linux, virtual-machine and WSL results. Do not extrapolate performance or security measurements from one environment to all targets.

Python is the current implementation and provides a flexible platform for rapid prototyping, functional validation, security testing and incremental development. Depending on project maturity, adoption, available resources and technical requirements, a future implementation of core components in Rust or another suitable systems programming language may be considered. Python is expected to remain a reference and rapid-prototyping environment. This is not an approved migration schedule or an ongoing rewrite. Any transition requires dedicated assessment, explicit approval and independent validation of functional and security requirements.

## 5. Dependencies and third-party licensing

The declared Python runtime dependencies are:

- `dnspython>=2.8,<3`
- `cryptography>=46,<47`
- `sqlcipher3==0.6.3`

The Linux installation manifest also requires Tor, Python virtual-environment support and Tkinter. Tkinter is the current GUI toolkit; PySide6 is not a declared application dependency. Do not treat an entire development environment's `pip freeze` output as a distribution inventory.

Before adding, upgrading, replacing or bundling a dependency, identify its upstream source, version, license, required notices, security implications and role (runtime, system, build, development or test). Consider transitive dependencies and embedded native libraries. Assess compatibility with the intended licensing models and update [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) where appropriate.

Preserve applicable notices. Verify actual release artifacts before claiming redistribution compliance. Outstanding dependency and native-component checks must not be treated as resolved merely because the application tests pass.

## 6. Security, privacy and identity continuity

GarlicSMTP is experimental Alpha software. The internal cybersecurity audit completed on 9 December 2026 covered 88 agreed primary controls across SMTP, IMAP, HTTP and nine cross-component areas. Residual findings, additional IMAP review and external dependency and validation gaps remain. This is not an independent professional audit, certification or guarantee of security.

Report suspected vulnerabilities privately following [SECURITY.md](SECURITY.md). Do not publish exploit details or sensitive data in public issues. Never commit or attach real mailbox databases, messages, credentials, Tor cookies, Onion Service private keys, signing or encryption private keys, data-encryption keys (DEKs), recovery material or unredacted sensitive logs. Use synthetic fixtures.

Preserve the existing signing identity, encryption identity and Tor Onion Service identity during software updates. Changes to persistent cryptographic formats require a compatible migration path and verification of identity continuity. Updates must not silently delete, replace or regenerate existing identities. Security hardening must preserve intended authentication, password management and account recovery behavior; necessary functional changes require explicit justification and maintainer approval.

Do not change Tor-managed cookie generation, Tor configuration or protocol transmission behavior as an incidental part of unrelated work. Assess remote reachability and actual impact when reporting security findings. Distinguish severity from the decision to remediate; document local-only weaknesses and verification gaps rather than treating every observation as a demonstrated remote vulnerability. Escalate proposed changes to the maintainer for review.

The historical integrated audit records experimental bidirectional Onion-to-Onion SMTP exchanges during T0–T4 and T8. T8 used temporary outbound nftables filtering on two test hosts. These results establish only the tested behavior, not universal isolation, absence of leaks or guaranteed anonymity. See the historical integrated audit and T8 report and [SECURITY.md](SECURITY.md).

Selected documented limits relevant to contributions:

| Constraint | Limit |
| --- | --- |
| SMTP input line | 64 KiB |
| Total SMTP message | 2 MiB (2,097,152 bytes) |
| Default application attachment limit per message | 1 MiB (1,048,576 bytes) |
| Outgoing SMTP reply | 256 lines and 512 KiB of normalized UTF-8 reply content, excluding CRLF |
| Outgoing SMTP session after SOCKS connection | 300 seconds |

These limits are not guarantees of successful delivery or immunity to resource exhaustion. The outgoing session deadline is not a global delivery deadline. Changes to transport, MIME processing, attachments, storage, queue handling and security controls should include focused boundary and failure-path tests. Do not claim exactly-once delivery or complete encryption of every local file.

## 7. Pull requests and review

Submit changes through the repository's pull-request workflow. Include:

- the exact CLA acceptance statement above;
- a concise description, motivation and affected components;
- reproducible test commands, results, revision and environment details;
- compatibility, security, migration and third-party licensing implications where relevant;
- material AI assistance and third-party provenance disclosures where applicable;
- remaining limitations and unverified assumptions.

Documentation must distinguish current behavior from historical reports, planned work and verified outcomes. Do not automatically classify dated audit findings as open or resolved without issue-specific evidence. Independent reviews, negative test results and reproducible reports are welcome. Acceptance remains at the maintainer's discretion; no merge or response deadline is guaranteed.

## 8. Contact

Project maintainer: Giuliano Signorelli

Repository: https://github.com/giulsign/GarlicSMTP

Licensing questions: giulisign@gmail.com

Security reports: follow [SECURITY.md](SECURITY.md).
