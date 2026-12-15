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
