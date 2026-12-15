# GarlicSMTP — Third-Party Software and License Review

**Target release:** Alpha v0.1.5 (`0.1.5a0`)  
**Review date:** 11 December 2026  
**Status:** Preliminary compatibility assessment; release-artifact compliance verification pending  
**Copyright:** © 2026 Giuliano Signorelli — GarlicSMTP Project

## 1. Scope and licensing principle

For the forthcoming release, GarlicSMTP has transitioned from PolyForm Noncommercial License 1.0.0 to a dual-licensing model for Alpha v0.1.5. The adopted public license is the GNU Affero General Public License, version 3 only (`AGPL-3.0-only`). Separate commercial agreements may grant alternative rights over material for which the licensor holds the necessary rights. Commercial use under the AGPL does not itself require a separate agreement or royalty.

Neither licensing route changes the terms applicable to third-party software. Each component retains its applicable copyright, license conditions, notices and disclaimers. The commercial licensing route cannot grant exemptions from third-party obligations.

This review distinguishes direct dependencies, transitive dependencies, native components, operating-system prerequisites and development tools. It is an evidence-based technical inventory, not a complete software bill of materials or legal certification.

## 2. Evidence and version alignment

The maintainer supplied fresh read-only inspection results on 9 December 2026:

- Git HEAD: `27405714782c9252915ff14109ce8ef5b9dbeabd` (`translate custom addresses`). This identifies the checked-out commit, not the complete working-tree contents.
- `pyproject.toml`, `requirements.txt`, `install/manifest.toml` and `garlicsmtp/__init__.py`.
- Installed package inventory and license metadata for the five Python dependencies listed below.
- Complete installed `sqlcipher3` binding license text.

| Item | Observed state | Release target |
|---|---|---|
| Project metadata version | `0.1.2a0` | `0.1.5a0` |
| Package source version | `0.1.2a0` | `0.1.5a0` |
| Installed GarlicSMTP distribution | `0.1.0a0` | Rebuild and verify |
| Project license metadata | `LicenseRef-PolyForm-Noncommercial-1.0.0` | `AGPL-3.0-only` |
| Package `__license__` | `TBD` | Align with public license |

The preceding table is historical. Subsequent maintainer evidence records project and source version `0.1.5a0`, license metadata and `__license__` `AGPL-3.0-only`, and migration of 473 Python headers (453 replaced, 20 inserted), with source bodies preserved. Legacy installed metadata for `0.1.0a0` and `0.1.2a0` remains subject to cleanup. The maintainer reported 3164 passing tests and declared authority to relicense the original code; this is not independent proof of title. Root legal-document integration and graphical asset rights remain pending.

The target release has not been validated or published by this review. Earlier local wheel and source archive filenames refer to `0.1.0a0`; they do not establish the contents of the forthcoming release. Historical releases retain their original licensing records.

The inspected environment is WSL Ubuntu with Python 3.12. Historical native-extension and runtime observations from the cybersecurity audit are retained below as historical evidence, not as newly repeated measurements or native Linux qualification.

## 3. Direct runtime dependencies

The current `pyproject.toml` and `requirements.txt` agree on all three declarations.

| Package | Declared requirement | Observed version | License evidence |
|---|---|---|---|
| dnspython | `>=2.8,<3` | `2.8.0` | ISC (`License` metadata); installed `LICENSE` present |
| cryptography | `>=46,<47` | `46.0.7` | `Apache-2.0 OR BSD-3-Clause` (`License-Expression`); `LICENSE`, `LICENSE.APACHE`, `LICENSE.BSD` present |
| sqlcipher3 | `==0.6.3` | `0.6.3` | Zlib-style binding terms; installed `LICENSE` inspected in full; no `License` or `License-Expression` metadata value |

The first two requirements are version ranges, not exact locks. The installed versions are observations, not guarantees of future dependency resolution. The cryptography expression denotes alternative licenses for the material covered by that expression; it does not establish that all incorporated native components share those alternatives.

### SQLCipher Community Edition and binding

The installed binding license credits Gerhard Häring (2004–2007) and permits use for any purpose, including commercial applications, modification and redistribution. Its conditions prohibit misrepresentation of origin, require altered source versions to be identified and prohibit removal or alteration of the notice from source distributions. Product-documentation acknowledgment is appreciated but not required by that binding license.

Earlier runtime queries identified SQLCipher `4.12.0 community` and SQLite `3.51.1`. The binding license is distinct from SQLCipher Community Edition's BSD-style terms and any applicable incorporated-component notices. Preserve the complete applicable copyright notices, conditions and disclaimers when redistributing those components. Commercial or trial SQLCipher builds must not be presumed to have identical terms.

References: https://pypi.org/project/sqlcipher3/0.6.3/ ; https://www.zetetic.net/sqlcipher/license/ ; https://www.zetetic.net/sqlcipher/community/

## 4. Transitive Python dependencies

| Package | Observed version | License evidence |
|---|---|---|
| cffi | `2.1.1` | `MIT-0` (`License-Expression`); installed `LICENSE` present |
| pycparser | `3.0` | `BSD-3-Clause` (`License-Expression`); installed `LICENSE` present |

These packages are present in the inspected dependency environment and are not direct GarlicSMTP requirements. MIT-0 must not be replaced with a generic MIT designation. Preserve applicable third-party notices and comply with the actual license terms; do not infer additional mandatory attribution conditions where the upstream license imposes none.

Subsequent ORC-04 review examined the installed license texts of dnspython, cryptography, cffi and pycparser. File-specific exceptions in cffi must be respected. These observations do not establish the terms of every future resolved artifact.

## 5. Native extensions and limits of inspection

Earlier inspection identified the following compiled modules:

- `sqlcipher3/_sqlite3.cpython-312-x86_64-linux-gnu.so`
- `cryptography/hazmat/bindings/_rust.abi3.so`
- `_cffi_backend.cpython-312-x86_64-linux-gnu.so`

Historical `ldd` inspection found no direct dynamic linkage to `libsqlcipher.so` or `libcrypto.so` in these modules. This does not establish the absence of statically linked or vendored components. Earlier audit runtime observations included OpenSSL 3.5.6 in cryptography and OpenSSL 3.6.0 in SQLCipher. These observations do not establish the complete native dependency inventory or provenance of a future release.

SQLite core is generally dedicated to the public domain; OpenSSL 3.x uses Apache-2.0. These general upstream classifications are not substitutes for inspecting the exact incorporated material, including any exceptions, auxiliary code, Rust dependencies and accompanying notices.

Inspect exact wheels, source distributions, build provenance and native license notices before redistributing bundled binaries. Subsequent ORC-04 inspection of the installed WSL extensions recorded:

| Extension | ELF NEEDED entries | Selected defined symbols |
|---|---|---|
| cryptography | libgcc_s.so.1, libc.so.6, ld-linux-x86-64.so.2 | SSL_new, EVP_EncryptInit_ex, OpenSSL_version |
| sqlcipher3 | libm.so.6, libc.so.6 | sqlite3_libversion, sqlite3_key, OpenSSL_version |
| cffi | libpthread.so.0, libc.so.6, ld-linux-x86-64.so.2 | ffi_prep_cif, ffi_prep_closure_loc, ffi_closure_alloc |

These symbols support the presence of incorporated OpenSSL, SQLite/SQLCipher and libffi code, but do not establish exhaustive provenance or the embedded libffi version. Separate native notices were not identified for every component in the installed license-file inventory; this is a verification gap, not proof of upstream noncompliance. Exact Rust dependencies and native notices remain subject to artifact inspection. SQLCipher Community BSD-3-Clause, SQLite public-domain dedication, OpenSSL Apache-2.0 and libffi MIT-style terms must be distinguished from binding licenses. Include complete applicable notices when redistribution requires them.

## 6. Operating-system prerequisites and GUI

The current installer manifest declares Linux profiles for Ubuntu 24.04, Kali 2026.1 and Debian 13. Each declares `tor`, `python3-venv` and `python3-tk` as system prerequisites. The application uses Tkinter. Tor, Python, Tcl and Tk retain their respective upstream licensing terms.

System-installed prerequisites are not automatically redistributed within GarlicSMTP's wheel. A future bundled executable, container or system image requires its own inventory and compliance assessment. Profile presence does not establish completed native-platform qualification. WSL is a development environment, not a production qualification target.

Subsequent WSL system-package copyright evidence distinguishes system libraries from embedded copies. Tor may contain GPL-covered material depending on build options; glibc and GCC runtime components have separate LGPL/GPL terms and applicable exceptions. External installation and communication over SOCKS/control interfaces do not themselves establish redistribution or a combined derivative work. Exact native distribution packages must be assessed if bundled. The WSL environment reported python3.12-venv installed but not the python3-venv metapackage; this is not native installer qualification.

References: https://www.torproject.org/ ; https://docs.python.org/3/license.html ; https://www.tcl-lang.org/software/tcltk/license.html

## 7. Development-only and unrelated environment packages

The current environment also contains `build`, `pytest`, `pluggy`, `iniconfig`, `packaging`, `Pygments`, `pyproject_hooks`, `pip`, `PyYAML`, `PySocks`, `PySide6`, `PySide6_Addons`, `PySide6_Essentials` and `shiboken6`. The Qt-related packages report version `6.11.1`. The maintainer previously reported that PySide6 is no longer used; it is absent from the declared application dependencies.

Installed presence alone does not establish runtime use or redistribution. Conversely, absence from direct requirements alone does not prove that a component is unused. The build requirement `setuptools>=77` does not itself establish that setuptools is bundled with the application. Review actual package contents and runtime imports as necessary during release validation. Environment cleanup is separate from licensing review.

Subsequent metadata observations: build 1.5.0 (MIT), pytest 9.1.1 (MIT), pluggy 1.6.0 (MIT), iniconfig 2.3.0 (MIT), packaging 26.2 (Apache-2.0 OR BSD-2-Clause), Pygments 2.20.0 (BSD-2-Clause), pyproject_hooks 1.2.0 (MIT classifier), pip 24.0 (MIT), PySocks 1.7.1 (BSD), PyYAML 6.0.3 (MIT). Qt packages reported LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only. GPL-2.0-only is incompatible with AGPLv3 for a combined covered work; GPLv3 and LGPLv3 alternatives require assessment of their conditions. No Qt redistribution is established.

## 8. Preliminary compatibility assessment

| Component or license family | Public AGPL route | Separate commercial route |
|---|---|---|
| dnspython — ISC | Compatible in principle | Compatible in principle |
| cryptography — Apache-2.0 OR BSD-3-Clause | Compatible in principle | Compatible in principle |
| sqlcipher3 binding — Zlib-style | Compatible in principle | Compatible in principle |
| SQLCipher Community — BSD-style | Compatible in principle | Compatible in principle |
| SQLite core — Public Domain | Compatible in principle | Compatible in principle |
| cffi — MIT-0 | Compatible in principle | Compatible in principle |
| pycparser — BSD-3-Clause | Compatible in principle | Compatible in principle |
| OpenSSL 3.x — Apache-2.0 | Compatible in principle | Compatible in principle |
| libffi — MIT-style | Compatible in principle | Compatible in principle |

The assessment applies to the identified license families and assumes compliance with their actual terms. No inherent conflict requiring replacement of a declared dependency has been identified. This is not a determination that every native component or release artifact is cleared for redistribution.

For the public route, applicable AGPL obligations, including Corresponding Source and the requirements for modified versions interacting with users remotely over a network, must be assessed according to the actual distribution and deployment model. Permissive third-party notices remain applicable. For the commercial route, alternative rights can be granted only over material for which the licensor has the necessary authority; third-party terms remain independently binding.

The maintainer approved the attribution terms, preliminarily assessed under AGPL section 7 in ORC-07. Final NOTICE integration remains pending. This inventory does not independently establish ownership of all project contributions.

Authoritative references for the licensing framework:

- https://www.gnu.org/licenses/agpl-3.0.html
- https://www.gnu.org/licenses/license-list.html
- https://opensource.org/license/agpl-3-0

## 9. Release compliance checklist — Alpha v0.1.5

### Completed evidence checks

- [x] Compare declared runtime dependencies in `pyproject.toml` and `requirements.txt`.
- [x] Record installed versions and confirm license metadata and file presence for the five inspected Python dependencies.
- [x] Review the complete installed `sqlcipher3` binding license.
- [x] Confirm installer profile declarations and system prerequisites.
- [x] Record source, metadata and installed-version discrepancies.
- [x] Complete preliminary compatibility assessment for the identified license families under both proposed licensing routes.

- [x] Review installed license texts of the four remaining Python dependencies.
- [x] Inspect ELF dependencies and selected defined symbols of three installed extensions.
- [x] Record development metadata and system copyright evidence.
- [x] Record maintainer relicensing declaration and approval of the licensing model.
- [x] Align Python headers and source/project version and license metadata.
- [x] Complete preliminary ORC-07 assessment.

### Outstanding release checks

- [ ] Confirm graphical asset rights and retain contribution-rights evidence; obtain specialist review where necessary.
- [ ] Complete root legal-document integration, non-Python notices and final consistency checks (LIC-10).
- [ ] Build and inspect the exact `0.1.5a0` wheel and source distribution, including file inventories, dependency metadata, provenance and hashes.
- [ ] Review complete authoritative license texts for exact redistributed components and determine all applicable native and vendored-component obligations.
- [ ] Establish whether any operating-system prerequisites, development tools or other undeclared components are actually redistributed.
- [ ] Include complete applicable third-party license texts, copyright notices, conditions and disclaimers where required; this inventory and its links alone are insufficient.
- [ ] Verify AGPL Corresponding Source availability and applicable distribution requirements for the release artifacts.
- [ ] Verify that the release packaging contains the approved project `LICENSE`, `NOTICE`, `THIRD_PARTY_LICENSES.md` and any other required notices, and that published copies are consistent.
- [ ] Review any bundled executable or image separately before distribution.

Artifact-dependent ORC-03, residual ORC-04, ORC-05, ORC-06 and ORC-08 checks are consolidated in LIC-09.E/F. ORC-07 is preliminarily complete; actual source availability and artifact compliance remain release gates. ORC-09 applicability depends on the final distribution model. No dependency upgrade, package build, native installation or publication is established here. Security advisory and backport assessment remains separate.

## 10. Disclaimer

This document records a technical inventory and preliminary licensing compatibility assessment. It is not a complete software bill of materials, a security certification, a legal opinion or a substitute for authoritative license texts. License compatibility does not establish dependency security, artifact authenticity, native-platform qualification or ownership of all project code. Those matters require separate evidence and review. Qualified legal review is recommended before asserting complete redistribution compliance or entering commercial licensing agreements.
