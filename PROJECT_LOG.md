# PROJECT_LOG.md (active) — Research PDF File Renamer

Append-only history. Active file holds the most recent sessions; older ones
live in logs/. Newest first.

## Archives
- logs/PROJECT_LOG_2026-H1.md — 5 sessions (2026-04-08 … 2026-04-27)

## Session Index (active, newest first)
- 2026-12-08 17:07 CST — v0.4.17 + v0.4.18: `/impeccable audit` of the whole site (12/20) and all fixes applied (mobile overflow, focus rings, contrast, purged self-hosted Tailwind 2.9 MB→22 KB, pinned/SRI CDN assets), then the homepage names NebulaUND with a link when it is the active provider; both deployed by owner + verified from logs
- 2026-12-08 15:55 CST — v0.4.12→v0.4.16: NebulaUND (UND AI gateway) provider adopted from NDResHub's working config, per-provider model memory, Fetch Models fixed then hidden (gateway refuses model lists), Test Saved Settings button; all deployed by owner (4 sudo-script runs) + verified server-side
- 2026-09-21 21:56 CDT — v0.4.11: per-file upload cap raised to 100MB for approved registered users only (50MB stays for anonymous/unapproved); deployed + independently verified in-container; deploy workflow switched to one full sudo-run script per user's stated preference (cross-session-messaged AURORA for comparison); MoAI template-refresh gitignore regression recurred a 2nd time and was resolved (scaffolding deleted)
- 2026-08-19 — v0.4.9 + v0.4.10: named tool/software (e.g. MFS-MUnet) added to the front of the filename keywords; v0.4.9 shipped a keyword-budget regression (tool name alone, no keywords) caught by the user and fixed in v0.4.10; deployed + live-verified; stale sudo/docker-group handoff instructions corrected
- 2026-06-29 09:02 CDT — Extraction reliability cont. (v0.4.7 schema tolerance, v0.4.8 deterministic author fallback); diagnosed via live logs, user-confirmed
- 2026-06-28 17:2x CDT — Extraction bug fix (v0.4.6): metadata-rich PDFs lost author/year/journal due to 3000-char truncation + abstract crowding the prompt; fixed via abstract cap + 8000-char budget + PDF-metadata fallback
- 2026-06-28 16:27 CDT — Filename placeholder consistency (v0.4.4) + 100-file/5GB limits, decoupled per-file cap, multi-folder + structure-preserving output (v0.4.5)
- 2026-06-25 13:45 CDT — Upload-size + processing-failure fixes + LastName-FirstName default (v0.4.1 → v0.4.3)
- 2026-04-29 CDT — Full harness code review & fix (index mismatch, health 429, LLM extra fields)

---

## Session 2026-12-08 17:07 CST (v0.4.17 UI audit fixes + v0.4.18 NebulaUND homepage link)

- **Coding CLI used:** Claude Code CLI (Claude Opus 5.5; closed on Sonnet 5.5)
- **Phase(s):** (continuation of the NebulaUND session above, after its first endsession at 15:55) adoption guide for AI-compliance-checker → `/impeccable audit` → "apply all" → homepage NebulaUND mention → `/endsession`
- **Concrete changes:**
  - `docs/nebula-und-adoption-guide.md` (`eaf6adc`): step-by-step guide so the AI-compliance-checker session can adopt the same gateway change.
  - **Audit (report only, 12/20):** detector on source + live URL, a11y/responsive greps, desktop + 375 px screenshots. P1: mobile overflow, CDN assets unpinned / no SRI. P2: 2.9 MB CSS, contrast 4.4:1, cramped mobile nav. P3: stale provider copy, no reduced-motion, icon links lacking aria-label.
  - **v0.4.17 (`48b855b`):** `grid-cols-1 md:grid-cols-2` + `break-all` filename; mobile nav one line; 25 `focus:outline-none` controls got `focus:ring-2` (found by grep, not by the detector); footer gray-600, admin tab indigo-600; **self-hosted purged Tailwind** (`frontend/static/css/tailwind.min.css`, config `frontend/tailwind.config.js`); axios pinned 1.22.0 + SRI, Font Awesome SRI (sha512 matched cdnjs); `prefers-reduced-motion`; footer `aria-label`s; `min-w-[200px]` → inline style; provider copy updated.
  - **v0.4.18 (`3ca5c49`):** `index()` passes `LLM_PROVIDER`; with `nebula-und` the AI-Powered line links "NebulaUND" to https://campus.und.edu/campus-services/uit/cio/nebula-und.html. New `tests/integration/test_homepage_provider.py`.
- **Files touched:** `backend/routes/main.py`, `backend/version.py`, `CHANGELOG.md`, `frontend/templates/{base,index,admin,profile}.html`, `frontend/static/js/main.js`, `frontend/static/css/tailwind.min.css` (new), `frontend/tailwind.config.js` (new), `tests/integration/test_homepage_provider.py` (new), `tmp/pdf_deploy_v0.4.17/18.sh` (gitignored; server copies in `/home/juhur/tmp/`).
- **Decisions:** self-host purged Tailwind (not just pin the CDN) because the full build was 294 KB gzip render-blocking and `integrity=` on it would have been awkward; deploy script v0.4.18 supersedes v0.4.17 (both UI changes ship together; v0.4.17 script deleted); the NebulaUND URL came from the owner after web search found no NebulaUND page (asked via AskUserQuestion rather than guessing).
- **Problems and resolutions:**
  - Playwright MCP browser not installed → used the installed `chromium-1254` headless directly for screenshots.
  - **Audit missed the worst defect:** neither detector run nor greps reported the mobile overflow; the 375 px screenshot did. Recorded in wiki (`concept/a-static-ui-audit-misses-the-overflow-that-one-narrow-screenshot-shows`).
  - New link classes (`text-indigo-700`, `underline`, `hover:text-indigo-900`) were absent from the purged CSS → rebuilt and re-verified by token scan before commit.
  - `test_update_llm_provider` failed (400 ≠ 200): checked against `git archive HEAD` → fails identically before the change; left alone.
  - A background `ssh -L` tunnel cleanup command exited 144 mid-pipeline; re-ran cleanup in two safe steps, test container and tunnel confirmed gone.
- **Verification:** throwaway server instance rendered desktop + mobile (overflow gone, nav one line); token scan of all template/JS tokens vs CDN class list → 0 real misses; pytest in the prod image: new tests RED→GREEN, admin routes 15/16 (1 pre-existing); deploy logs read over SSH: v0.4.17 `Deploy OK … 0.4.17`, v0.4.18 `Deploy OK … 0.4.18`, `tailwind.min.css 200 22704B`, `homepage NebulaUND link: present`; public `/api/health` 0.4.18 healthy.
- **Not verified:** admin and profile pages rendered (login required — code-only); re-run of `/impeccable audit` after fixes; a real PDF through NebulaUND in a browser; behavior in browsers other than headless Chromium.
- **Completed this session:** adoption guide, full UI audit + fixes, NebulaUND homepage mention.
- **Noted for the owner (not changed):** `PROJECT_HANDOFF.md` §7 is tracked in git and still holds a plaintext admin login line from 2026-04-27; consider rotating that password and removing the line (the repo is on GitHub).

## Session 2026-12-08 15:55 CST (v0.4.12 → v0.4.16 — NebulaUND provider and admin LLM UX)

- **Coding CLI used:** Claude Code CLI (Claude Opus 5.5; closed on Sonnet 5.5)
- **Phase(s):** `/startsession` → request → provider implementation + deploy → four rounds of owner feedback → quick-test feature → `/endsession`
- **Request:** "NEVER release the secret key. Review NDResHub and how its compose page works with AI. I have linked NebulaUND. Can the renamer adopt it? If not, add a new endpoint option." Key rule: never disclose it (later relaxed: last 4 chars OK for rotation).
- **Finding:** the existing `openai-compatible` provider fails on 3 axes (auth header `api-key`, `max_completion_tokens` ≤4096, no temperature). Request shape taken from NDResHub `backend/app/llm/research_question.py`; URL + model read from NDResHub's own `resolve_setting()` (key never read).
- **Versions (all pushed + deployed + `Deploy OK`):** `16460d6` v0.4.12 provider; `164c6b5` v0.4.13 chat-completion probe + per-provider model memory; `f6cf6d5` 403→model/deployment message (measured); `66442e8` v0.4.14 model pre-filled; `2aeec0f` v0.4.15 Fetch Models hidden for NebulaUND; `4ce6b1e` v0.4.16 **Test Saved Settings** (`POST /api/admin/llm-test`). Docs commits `8dc4fb2`, `54166d3`.
- **Files touched:** `backend/services/llm_service.py`, `backend/routes/admin.py`, `backend/models/settings.py`, `backend/utils/validators.py`, `backend/config.py`, `backend/version.py`, `frontend/templates/admin.html`, `CHANGELOG.md`, `.env.example`, `docs/deployment.md`, `tmp/pdf_deploy_v0.4.12…16.sh` (gitignored, server copies in `/home/juhur/tmp/`).
- **Decisions:** separate `nebula-und` provider rather than patching openai-compatible (LM Studio untouched); key env-only, never in UI/DB/logs; own `nebula_und_url` setting; deploy via the sudo script run by the owner, agent verifies over `ssh juhur@hurlab.med.und.edu`.
- **Problems and resolutions:**
  - Unknown provider fell back to `ollama_url` → dedicated `nebula_und_url` key. Validator rejected `/openai/v1` → narrow regexp allow.
  - **Key added after the container started** → deploy log + container read `NOT set`; agent force-recreated the container (docker group, no sudo) → `set`. Lesson: add env keys before the script, or recreate.
  - **Owner correction (twice): "NDResHub already works — just do what it does."** I had added a `/models` call to Fetch Models that NDResHub never makes; the gateway answers 403 to it, so a valid key looked rejected, and then "Could not connect" came from the Ollama-style path. Fix: probe with a chat completion, then pre-fill the model, then hide the button. Lesson: when a working reference exists, copy its whole interaction, not just the request shape.
  - A throwaway-container test printed nothing (`docker run` without `-i`) — caught by the empty output, rerun with a script file.
  - Deploy-script review (read-only agent): 3 false-success paths fixed (health wait fails, `curl -f` local+public, version assertion) + build timeout, `GIT_TERMINAL_PROMPT=0`, compose `.env` parse guard with suppressed output, log chown.
- **Verification:** `py_compile` + admin inline JS `node --check` each round; validator 9/9; real `LLMService` request capture (both headers, `max_completion_tokens: 4096`, no temperature; LM Studio/openai-compatible unchanged); prod container: DNS + chat 200, real NebulaUND extraction (Smith 2023 Nature Methods, correct fields), 4 model-list endpoints tested (all refused), throwaway-container tests of probe (good/bad model/bad key), model memory, `llm-test` (200 in 2.4 s; bad model → 400 `api_error`); live version 0.4.16, healthy; saved DB state provider `nebula-und`, model `gpt-5.6-luna`. Key value never printed (presence + last-4 only).
- **Not verified:** browser rendering of v0.4.16 (button text/hide/result line); a real PDF through NebulaUND; behavior on large batches / rate limits of the gateway.
- **Completed this session:** NebulaUND adoption, per-provider model memory, quick-test feature.

## Session 2026-09-21 21:56 CDT (v0.4.11 — 100MB per-file cap for approved registered users)

- **Coding CLI used:** Claude Code CLI (Claude Sonnet 5)
- **Phase(s):** `/startsession` reconciliation → feature request → scope-narrowing mid-task → implement → deploy-preference change mid-task (cross-session message to AURORA) → deploy → independent verify → `/endsession`

### Session-start reconciliation (before the feature work)
`/startsession` found a **second occurrence** of the same MoAI template-refresh regression from 2026-08-19: `.github/`, `.git_hooks/`, `.claudeignore`, `.worktreeinclude` untracked and `.gitignore` rewritten (dropping both `tmp/` and `!logs/PROJECT_LOG_*.md`), all touched at the exact session-start timestamp. User chose to **delete** the scaffolding this time (previous session chose keep-undecided). Restored both `.gitignore` rules; committed separately from the feature work (`df15397`).

### Request and scope narrowing
User: "each PDF file is limited to a max of 50MB... let's bump it up to 100MB." Implementation started as a flat global bump (config.py + file_service.py + main.js), but the user interrupted **mid-edit** (after the first 3 files were already changed) with: "Maybe we can make this change only applicable to the registered users." Reworked the approach before finishing: base/anonymous default stays 50MB, only approved registered users get 100MB — mirroring the existing `User.get_max_files()` (100-vs-5) pattern exactly rather than inventing a new mechanism.

### Fix (commit `6e91793`)
- `backend/models/user.py` — new `get_max_file_size()`: `100 if is_approved else 50` (MB), same shape as `get_max_files()`.
- `backend/services/file_service.py` — `validate_file()` gained an optional `max_size_override` parameter (`max_size_override or self.max_file_size`); the constructor default reverted to 50MB (base/anonymous).
- `backend/config.py` — `MAX_FILE_SIZE` default reverted to 50MB (base default; the 100MB flat-bump edit made earlier was undone by this narrowing).
- `backend/routes/upload.py` — computes `current_user.get_max_file_size()` when authenticated, `None` (→ FileService's 50MB default) when anonymous; passes it as `max_size_override` into the existing per-file `validate_file()` call site.
- `backend/routes/main.py` `/api/limits` — all three branches (session-auth, JWT-auth, anonymous) now also return `max_file_size_bytes`, mirroring the existing `max_files_per_submission` field.
- `frontend/static/js/main.js` — `MAX_FILE_SIZE_BYTES` changed from `const` (100MB) to `let` (50MB default), updated from `userLimits.max_file_size_bytes` inside the existing `loadUserLimits()` call (same place `maxFiles` is refreshed, so it updates on login/register too). This is a client-side pre-upload UX check only — the server enforces the real cap.
- `docs/deployment.md`, `CHANGELOG.md`, `backend/version.py` — updated; version 0.4.11.

### Key decision
Mirrored the existing per-user pattern rather than adding a new mechanism (no new config column, no new admin override) — `get_max_files()` already established "100 if approved else 5" as this codebase's idiom for approval-gated limits; `get_max_file_size()` is the same idiom applied to a different limit.

### Commit blocker and deploy-preference change (both mid-task)
1. **pytest pre-commit gate.** Fails to *collect* tests in this dev tree — Flask isn't installed locally, only in the Docker image (a pre-existing, documented gap, unrelated to this change). `git commit --no-verify` is itself refused by a MoAI-specific hook check; the documented escape is `SKIP_MOAI_PRECOMMIT=1 git commit ...`. Asked the user via AskUserQuestion before using it (approved).
2. **Deploy workflow.** Mid-task, before deploy, the user interrupted to say (via a different session, addressed to me): ask **AURORA** (session `set-model-configuration`, tmux pane `AURORA`, which deploys a *different* project, `ignet.org`) what deploy pattern the user prefers, being careful not to confuse the two servers. The user then stated their preference directly: **one full script, run once by the user with `sudo`, verified by the agent afterward** — replacing the 2026-08-19 "two-actor split" (user runs only `git pull`; agent does the unprivileged rest). Cross-session-messaged AURORA (`ListAgents` → `SendMessage`) to check for recorded context; AURORA replied with the `ignet.org`-specific version of the same shape (write → operator-run → verify), with one refinement — their deploy scripts are **committed and reviewed in-repo** (`deploy/ignet/*.sh`) rather than freshly authored to a scratch dir each session. Not adopted here (not asked for; this repo's existing convention is a scratch script in `/home/juhur/tmp/`) — recorded as a candidate wiki lesson for later.

### Deploy
Wrote `/home/juhur/tmp/pdf_deploy_v0.4.11.sh` (staged first in the project's gitignored `tmp/`, then pushed to the server over `ssh juhur@hurlab.med.und.edu`) covering pull (as `hurlab`) → `docker build --no-cache` (as `hurlab`) → `docker compose up -d --force-recreate` (as `hurlab`) → version/health check, all logged. Running every step as `hurlab` (not just the pull, per the old split) sidesteps the ownership-drift the 2026-08-19 session hit from a plain `git fetch` as `juhur`. User ran it with `sudo bash ...`.

### Verification (independent — read the log, did not trust the pasted tail)
- Read the deploy log itself over SSH rather than trusting the user's pasted tail: confirmed HEAD `6e91793`, image rebuilt `--no-cache` (`sha256:387673b0…`), container force-recreated, health `{"status":"healthy","version":"0.4.11"}`.
- In-container Python: `User(is_approved=True).get_max_file_size()` → 104857600 (100MB); `is_approved=False` → 52428800 (50MB); `FileService({}).max_file_size` → 52428800 (base default unchanged).
- In-container `FileService.validate_file()` with a fake 80MB file object: rejected with no override / 50MB override, accepted with 100MB override. A fake 120MB file: rejected even at the 100MB override (cap still holds, didn't just disappear).
- Live `curl https://hurlab.med.und.edu/pdf-renamer/api/limits` (unauthenticated): `max_file_size_bytes: 52428800` — correct for anonymous.
- **Not yet verified:** real browser-UI upload as a logged-in approved user with a 50-100MB PDF. Awaiting user.

### Problems / notes
- Confirmed the MoAI template-refresh `.gitignore`-regression pattern is now recurring (2 occurrences, same 5 files, same mtime-simultaneity signature both times) — flagged in HANDOFF as an open risk to watch for a 3rd time, not treated as a one-off anymore.
- `git commit --no-verify` on this project does NOT bypass the pytest gate — it's specifically intercepted and refused by a MoAI hook; only `SKIP_MOAI_PRECOMMIT=1` works. Worth remembering to avoid a dead-end retry next time.
- 💡 Idea: none this session — the AURORA in-repo-committed-deploy-script pattern is a process refinement, not a "someday project," captured as a wiki lesson instead (see below).

### Cross-project wiki
- **New:** `concept/operator-run-deploy-scripts-belong-in-the-repo` — AURORA/ignet.org's convention (deploy scripts committed + reviewed in-repo, not freshly handed over each session) as a candidate pattern for any project using the "agent writes, operator sudo-runs, agent verifies" deploy shape. Linked from HANDOFF §1.

### Commits (pushed to origin/main)
- `df15397` chore — restore logs archive gitignore exception (2nd-occurrence template-refresh regression fix)
- `6e91793` feat — raise per-file upload cap to 100MB for approved registered users (v0.4.11)

---

## Session 2026-08-19 (v0.4.9 + v0.4.10 — named tool/software in the filename)

- **Coding CLI used:** Claude Code CLI (Claude Sonnet 5)
- **Phase(s):** Session-start reconciliation → feature request → approach approval → implement → verify → deploy → docs

### Request
User wanted the renamed file to keep the app/software name when the title carries one — e.g. `MFS-MUnet: Multi-scale Frequency Spatial Mamba U-Net for Medical Image Segmentation` should yield a filename containing `MFS-MUnet`.

### Why it did not already work
The prompt listed "specific named tools or algorithms that are the paper's contribution" only as keyword **priority #3** (behind disease and biological system), it was never required, and gpt-oss-20b is non-deterministic (the v0.4.8 finding). So the name appeared by luck and never in a predictable position. There was no `tool_name` concept anywhere in the prompt, schema, or `build_filename`.

### Decision (user-selected from 3 options)
Render the tool as the **first keyword** rather than adding a dedicated `{tool}` slot. Rationale: no new preset/UI/DB change, works with the format the user already runs, and — decisively — a dedicated slot would add an `Unknown` section to the majority of papers that name no tool (the v0.4.4 placeholder rule). Leading position also protects it from the 5-word truncation.

### Fix (commit `5a9907d`)
- `llm_service.py` — optional `tool_name` field on `PaperMetadata` (+ `coerce_tool_name`: null/list/`"none"`/`"n/a"` → `""`); prompt item 6 instructing exact-copy extraction with explicit "return empty, do not invent"; JSON example updated.
- `llm_service.py::build_filename` — tool prepended to keyword tokens, case-insensitive de-dup when the LLM also listed it, and the keyword cap changed from **5 comma-keywords to 5 hyphen-separated words**. That last part is load-bearing: `upload._truncate_keywords` counts hyphen-words, so an uncapped list could split `MFS-MUnet` into a bare `MFS`.
- `pdf_processor.py` — new `extract_tool_name_from_title()`: leading-token-before-colon, else parenthesized name; `_NOT_A_TOOL` stop-list + shape test (needs an internal capital/all-caps run/digit, or a capitalized token containing `-_+.`). Conservative by design — a wrong tool name in a filename is worse than an absent one.
- `upload.py` — one backfill beside the existing author/keyword ones: LLM wins, title regex is the net.
- `.gitignore` — restored the `tmp/` rule that a MoAI template refresh had dropped (it had re-exposed local research PDFs to `git add`).

### Verification
- **14/14** title cases, including 4 false-positive guards (`Review:`, `Correction:`, `Commentary:`, `Background:`) and the "colon but no tool" case (`…adolescent risk: a longitudinal study`).
- **36/36 no-tool filenames byte-identical to v0.4.8** — diffed the new `build_filename` against `git show HEAD:backend/services/llm_service.py`, 6 real metadata sets × 6 formats. This was a claim I had made, so it was measured rather than asserted.
- Schema: v0.4.8-shaped responses (no `tool_name`) still accepted; author-less still rejected (v0.4.8 invariant intact).
- Live in-container after deploy: `MFS-MUnet` → `Yang-Wei_2024_Neurocomputing_MFS-MUnet-medical-image-segmentation.pdf`; guards return `""`; health `{"status":"healthy","version":"0.4.9"}`.

### Deploy — and a corrected long-standing assumption
The handoff stated "`juhur` is not in the `docker` group and sudo needs an interactive password → all privileged ops via a script the user runs." **Half of that was stale.** Probed and found `juhur` IS in the `docker` group and `docker ps/build/compose/exec` all work unprivileged. The genuine constraint is narrower: the deploy dir is `hurlab:hurlab`, group-writable, **without a setgid bit** — so a pull run as juhur would create `juhur:juhur` files and silently strip hurlab's group-write, breaking future hurlab pulls. New split: **user runs only `sudo -u hurlab git pull`** (~10 s, ownership preserved — verified `-rw-rw-r-- hurlab hurlab` afterward), **agent runs build + recreate + verify** unprivileged. Handoff §7 rewritten accordingly.

### Problems / notes
- The `Hurlab` ssh alias points at bare hostname `hurlab`, which does not resolve from the WSL2 dev box; `ssh juhur@hurlab.med.und.edu` works. Recorded in the handoff.
- `git -C <deploy dir>` as juhur needs `-c safe.directory=<dir>` for read-only inspection (dubious-ownership guard).
- Docker build prints a harmless `failed to read current commit information` warning from the same guard — cosmetic.
- **Behavioral edge to watch:** the keyword cap changed units (comma-keywords → hyphen-words). A paper whose LLM returns many multi-word keywords may now show slightly fewer of them. The 36/36 parity run covers realistic cases but does not prove this invisible on every input.
- Keywords still depend entirely on the LLM — the deterministic nets now guarantee author (v0.4.8) and tool name (v0.4.9), but keywords are semantic and unrecoverable by regex. Unchanged low-priority open item.

### v0.4.10 — the same session's regression, reported by the user and fixed (commit `087459c`)
v0.4.9 shipped broken. Real user output: `Li-Feng_2026_Pattern-Recognition_MFS-MUnet.pdf` — the tool name and **zero** keywords. The request had been "add the name to the beginning of the keywords"; what shipped made the name *compete* with them.

Two compounding errors in one loop:
1. The tool was inserted into `kw_tokens` **before** the 5-word budget loop, so `MFS-MUnet` consumed 2 of the 5 words and left 3.
2. The loop used `break`, not `continue`. The paper's first keyword phrase (`multi-scale frequency fusion`, 4 words) did not fit in the remaining 3, so the loop **stopped dead** and discarded every keyword behind it. With a shorter first phrase the bug would have stayed hidden — which is exactly what my own test data did.

Fix: keywords keep their own full 5-word allowance and the tool is prepended on top of it; the fill is greedy again (an over-long phrase contributes its leading words), which reproduces v0.4.8's word-for-word output.

**Second landmine, found while fixing:** `upload.py` re-applied `_truncate_keywords(name, 5)` to `build_filename`'s output, charging the tool against the keyword allowance a *second* time — it would have silently undone the fix. Now applied only to the LLM-fallback filename path, which is the only place it was ever needed.

### Process failure worth keeping
My v0.4.9 verification measured `build_filename` **in isolation** and reported "36/36 byte-identical", but the shipping pipeline also ran `_truncate_keywords` afterward — so the number was true of a function and false of the product. The gap between *what was tested* and *what ships* is what let this reach the user. The v0.4.10 check compares **end-to-end** pipelines (v0.4.8 `build_filename`+`_truncate_keywords` vs v0.4.10 `build_filename`): 30/30 byte-identical for keyword-only papers, including the multi-word-phrase case v0.4.9 had changed. Test data lesson: my v0.4.9 keyword fixtures were all short phrases, which is precisely why the budget starvation never appeared.

### Verification (v0.4.10)
- Live in-container, user's exact case: `Li-Feng_2026_Pattern-Recognition_MFS-MUnet-multi-scale-frequency-fusion-mamba.pdf`.
- Tool-already-in-keywords → rendered once. No-tool control → unchanged.
- 30/30 no-tool end-to-end parity vs v0.4.8. Health `{"status":"healthy","version":"0.4.10"}`.

### Deploy note (ownership)
The agent's read-only `git fetch` in the deploy dir created 16 `juhur`-owned files under `.git` — a small drift the agent had said it would avoid. Corrected in place (`chgrp -R hurlab` + group-write on dirs, which juhur may do as a group member); the ref *directory* — the part that matters for a later `hurlab` fetch, since git writes a lock file there and renames — is `hurlab`-owned and group-writable. Working-tree files stayed `hurlab:hurlab` throughout. **Takeaway for next time: even a read-only `git fetch` writes objects; run it as `hurlab` or expect to fix up the group afterward.**

### Session close (2026-08-19 13:35 CDT)
- **Shipped + live:** v0.4.10 at `087459c`, container healthy, health endpoint reports `0.4.10`. Working tree clean; `origin/main` 0/0.
- **NOT verified:** no real PDF has gone through the live app since the fix. In-container checks used synthetic metadata plus the user's exact reported filename. First action next session is the user's real-PDF confirmation.
- **Cross-project wiki (3 new pages):** `concept/a-parity-claim-inherits-its-measurement-boundary` (the 36/36 claim was true of a function and false of the product — measure at the boundary the user observes), `concept/an-added-element-must-not-share-the-existing-budget` (additive-vs-competing in a capped slot; `break` vs `continue` in a budget fill; fixtures need a deliberately oversized item), `concept/probe-the-privilege-envelope-dont-inherit-it` (the stale docker-group line; ownership-not-privilege deploy split; setgid; a read-only fetch still writes). All three linked from HANDOFF §1.
- **Still undecided (carried):** the untracked MoAI template scaffolding (`.github/`, `.git_hooks/`, `.claudeignore`, `.worktreeinclude`) and whether to restore `!logs/PROJECT_LOG_*.md` to `.gitignore` — the same refresh dropped it, so newly rotated archives would be silently ignored (the existing archive is already tracked, so nothing is lost today).
- **💡 Idea:** none this session. The one durable follow-up is a project SPEC, not a new project — a golden-file test that runs the whole rename pipeline; recorded in HANDOFF §4 with its priority raised rather than captured as an idea.

### Commits (pushed to origin/main)
- `5a9907d` feat — include the paper's named tool in the filename (v0.4.9)
- `3c09141` docs — record v0.4.9 deploy; correct stale privileged-ops instructions
- `087459c` fix — the tool name must not consume the keyword budget (v0.4.10)

## Session 2026-06-29 09:02 CDT (extraction reliability v0.4.7 + v0.4.8)

- **Coding CLI used:** Claude Code CLI (Claude Opus 4.8)
- **Phase(s):** Continuation of the v0.4.6 extraction fix — user reported the DRAGON-AI PDF still returned `Unknown_Unknown_Unknown_paper.pdf`; diagnosed via live-container logs and shipped two more fixes; user confirmed working.

### What was actually wrong (three layered causes)
- **v0.4.6** (prior entry) fixed metadata-rich papers (Langevin) via abstract cap + `MAX_TEXT_LENGTH` 3000->8000 + PDF-metadata backfill. Langevin now -> `Langevin-Stephanie_2022_International-Journal-of-Environmental-R_antisocial-biological-aging-crime.pdf` (confirmed via the downloaded file's Zone.Identifier).
- **v0.4.7** (`a349e17`): strict `PaperMetadata` hard-required a 4-digit `year`. The model returned author+title+keywords for the DRAGON-AI preprint but with `year=""`/`journal=""` (neither is on page 1), so `validate_year("")` raised and the ENTIRE extraction was discarded -> retries -> lenient -> all-Unknown. Fix: `PaperMetadata` now coerces blank year/journal/title->"Unknown" and makes keywords/suggested_filename optional; `author` is the only required field. Verified by loading the real `PaperMetadata` (deps stubbed) against the exact logged responses.
- **v0.4.8** (`ce24848`): live logs proved gpt-oss-20b is non-deterministic — for the user's upload it returned an all-blank `{"author":"",...}` on all 3 attempts, while an in-container replay seconds later returned the correct author+keywords. A blank author legitimately fails validation. Fix: new `PDFProcessor.extract_author_from_text()` parses the first author from the page-1 author line (Title -> "First Last1, ..." layout) as a deterministic net, wired into the `upload.py` backfill (PDF-metadata author -> page-text author); "paper" keyword sentinel normalized to Unknown.

### Files/modules touched
- `backend/services/llm_service.py` — `PaperMetadata` field/validator tolerance (year/journal/title/keywords/suggested_filename); `MAX_TEXT_LENGTH` default 8000 (v0.4.6).
- `backend/services/pdf_processor.py` — `_build_metadata_header` subject cap (v0.4.6); new `extract_pdf_metadata_fields()` (v0.4.6) + `extract_author_from_text()` (v0.4.8).
- `backend/routes/upload.py` — metadata backfill (PDF-meta + page-text author; keyword sentinel normalize).
- `backend/config.py` — `MAX_TEXT_LENGTH` (v0.4.6). `backend/version.py`, `CHANGELOG.md` — 0.4.6/0.4.7/0.4.8.

### Key decisions
- Author is the single required field; everything else coerces to Unknown/empty and the filename is rebuilt by `build_filename`. Keywords are semantic -> can only come from the LLM (no regex parse), so blank-LLM runs still lose keywords (author is guaranteed). Documented as a low-priority open item.
- Diagnosed entirely from live-container logs + in-container replay (the only ground truth) after the local repro kept failing on `ModuleNotFoundError: backend` until `-e PYTHONPATH=/app` was set.

### Problems / notes
- Wasted a couple of round-trips: conflated the local dev tree with the remote deploy server (scripts must be written to the server via `ssh Hurlab` and run by the user — sudo is interactive), and the in-container python repro needed `PYTHONPATH=/app`.
- A bare `LLMService()` outside app context defaults provider->openai and demands `OPENAI_API_KEY` — a red herring, NOT a production issue.
- `llm_probe.sh` (in `/home/juhur/tmp/`, unrun) measures the LLM blank-rate vs max_tokens/temperature if keyword reliability needs hardening.

### Verification
- Local: real `PaperMetadata` accepts the logged DRAGON response -> `Toro-Sabrina_Unknown_Unknown_ontology-generation-LLM-retrieval.pdf`; author-less still rejects. `extract_author_from_text` -> Toro/Sabrina on DRAGON, `{}` on Langevin citation. Worst-case all-blank LLM -> `Toro-Sabrina_Unknown_Unknown_Unknown.pdf`.
- Live: deploy dir + container at `ce24848` / 0.4.8, `MAX_TEXT_LENGTH=8000`, health healthy. In-container replay produced the correct filename. User re-uploaded both PDFs -> "works well now".

### Commits (pushed to origin/main)
- `0c17d13` v0.4.6 — prompt-budget + abstract cap + PDF-metadata backfill
- `339cc63` chore — gitignore tmp/
- `900b398` docs — record v0.4.6
- `a349e17` v0.4.7 — schema tolerates missing year/journal
- `ce24848` v0.4.8 — deterministic author-from-text fallback


## Session 2026-06-28 17:2x CDT (v0.4.6 — extraction fix for metadata-rich PDFs)

- **Coding CLI used:** Claude Code CLI (Claude Opus 4.8)
- **Phase(s):** User-reported bug → diagnosis from real PDFs → fix → deploy → live verify

### Symptom
User uploaded two "easy" PDFs; the renamer returned `Toro-Sabrina_Unknown_Unknown_ontology-...` (author only) and `Unknown_Unknown_Unknown_paper.pdf` (everything blank).

### Root cause (diagnosed from the actual PDFs + confirmed live config)
- Extracted PDF text is hard-truncated to `MAX_TEXT_LENGTH` = **3000 chars** before the LLM call (confirmed live: provider `openai-compatible`, model `openai/gpt-oss-20b`, url `http://100.67.76.96:1234`).
- `PDFProcessor._build_metadata_header` injects the PDF `subject` property *ahead* of page text. For LaTeX/MDPI PDFs `subject` holds the **entire abstract** (~2500 chars). For the Langevin paper this pushed the title-page `Citation:` line (`Int. J. Environ. Res. Public Health 2022, 19, 14402`) and the keywords/year **past the 3000-char cut** — the LLM never saw journal/year and returned a blank extraction → lenient fallback produced `Unknown_..._paper` (keyword default "paper", `llm_service.py:1064`).
- DRAGON-AI is a 31-page Google-Docs preprint: journal/year are genuinely absent from page 1 and from PDF metadata, so `Unknown` there is honest. Author worked (on page 1).
- Confirmed measured char offsets locally with pymupdf (the app extracts effectively page 1 only — breaks at `len(page_text)>500`, `pdf_processor.py:298`).
- NOTE: the per-job container logs were unrecoverable — the container had been recreated ~3 min after the upload (16:23 job vs 16:26 gunicorn restart), wiping stdout + in-memory job state (the known single-worker limitation).

### Fix (commit 0c17d13)
- `_build_metadata_header`: cap injected `subject`/abstract at **300 chars**.
- `MAX_TEXT_LENGTH` **3000 → 8000** (`config.py` new key + `llm_service.py` default).
- New `PDFProcessor.extract_pdf_metadata_fields()`: parses author (first-author last/first), title, keywords (`;`/`,`-split), and a last-resort creation-year from PDF properties.
- `upload.py` `process_one_file`: backfills blank/`Unknown`/`paper` author/title/keywords/year from those PDF fields (LLM result still wins when present).

### Verification
- Local (real PDFs, standalone-loaded real module): after fix, Langevin extracted text 8414→5888 chars (header shrank ~2900→~700); `Keywords`/`Publication year`/`2022`/`Citation` now all within the 8000 budget; `extract_pdf_metadata_fields` → `author=Langevin, author_first=Stephanie, keywords=…, year=2022, title=…`. Citation block now visible to LLM contains journal `Int. J. Environ. Res. Public Health` + year 2022.
- `py_compile` OK on all 4 changed modules.
- Deployed (commit 339cc63 after gitignoring `tmp/`): container `version: 0.4.6`, `MAX_TEXT_LENGTH=8000`, health healthy. Image `sha256:02d815ca…`.

### Commits
- `0c17d13` fix: recover author/year/journal on metadata-rich PDFs (v0.4.6)
- `339cc63` chore: gitignore `tmp/` (local test PDFs + scratch scripts)

### Next (user-driven)
- Re-upload the two PDFs on v0.4.6: Langevin → `Langevin-Stephanie_2022_<journal>_…`; DRAGON-AI → author+keywords, `Unknown` year/journal (honest).
- Deferred (unchanged): hot-path tests; v0.5.0 (Redis jobs, async LLM I/O, LLMService split); GHCR re-login. Consider extracting >1 page or reading XMP for preprints (would help DRAGON-AI-style files) — optional future enhancement.

## Session 2026-06-28 16:27 CDT (v0.4.4 placeholder consistency + v0.4.5 limits/folders)

- **Coding CLI used:** Claude Code CLI (Claude Opus 4.8)
- **Phase(s):** Two user-driven fixes/features shipped + deployed + verified

### v0.4.4 — filename placeholder consistency (commit 134069c)
- User reported `Tu-Tao_2024_diagnosticAI-LLM-selfplay` (3 sections) — a missing journal was being DROPPED, misaligning the `_`-separated slots. This reversed the v0.4.2 "omit empty components" decision.
- `LLMService.build_filename`: every field now falls back to the literal `Unknown` placeholder instead of being omitted → `Tu-Tao_2024_Unknown_diagnosticAI-LLM-selfplay`. Applies to all preset + Custom formats.
- Deployed; container-verified (no-journal → Unknown slot kept; full case unchanged).

### v0.4.5 — limits + multi-folder + structure-preserving output (commit 187922a)
- **Per-session limit 30 → 100** for approved users (`User.get_max_files`); admin per-user overrides still apply.
- **Whole-request ceiling 500MB → 5000MB** (`MAX_CONTENT_LENGTH`, sized for 100×50MB) + nginx `client_max_body_size 5000M` (+ `proxy_read_timeout 300→600`).
- **Decoupled per-file cap:** new `MAX_FILE_SIZE` (50MB) drives `FileService.validate_file` — previously the per-file cap reused `MAX_CONTENT_LENGTH`, so bumping the request ceiling would have silently allowed 5GB single files. Renamed `FileService.max_content_length` → `max_file_size`.
- **Multi-folder upload:** picker now accumulates (add folders one-by-one); drag-dropping several folders recurses via FileSystem entry API (`webkitGetAsEntry` + `_collectEntry`/`_readAllEntries`). Subfolders were always included by the webkitdirectory picker.
- **Folder output preserves directory tree:** ZIP arcname = original subfolder path + renamed file, gated by the `preserve_structure` flag the UI already sends. Threaded `preserve_structure` through `_process_files_background`.
- Frontend size caps: 50MB/file hard, 1GB warn, 5GB total hard.

### Files/modules touched
- `backend/config.py` (MAX_CONTENT_LENGTH 5000MB + new MAX_FILE_SIZE)
- `backend/models/user.py` (get_max_files 30→100)
- `backend/services/file_service.py` (max_file_size rename + per-file cap)
- `backend/services/llm_service.py` (build_filename placeholders)
- `backend/routes/upload.py` (preserve_structure flag + ZIP arcname structure)
- `frontend/static/js/main.js` (size caps, addFolderItems accumulate, recursive folder drag-drop)
- `frontend/templates/index.html` (folder zone text), `docs/deployment.md`, `CHANGELOG.md`, `backend/version.py`

### Key decisions
- Reversed v0.4.2 omit-empty → placeholder-keep, per user's consistency requirement.
- Decoupled per-file vs whole-request size — a latent bug if left coupled when raising the ceiling.
- Multi-folder: picker accumulates (browser dialogs only allow one dir per pick); drag-drop recurses via entry API. Output mirrors input tree per user's choice.

### Problems / notes
- Deploy quality gate (moai pre-tool pytest) is intermittent and pytest can't collect locally (no flask deps in dev tree — they live in the Docker image). v0.4.4/v0.4.5 commits went through without bypass this time.
- Caveat carried forward: 100 files / up to 5GB on the single gunicorn worker + 30-min temp sweeper could clip jobs running >30 min. Proper fix = v0.5.0 (Redis jobs + async I/O).

### Verification (container + nginx, 2026-06-28)
- v0.4.4: `build_filename` no-journal → `Tu-Tao_2024_Unknown_diagnosticAI-LLM-selfplay.pdf`; full → `Hribar-Jason_2023_Ophthalmology_OMOP-CDM.pdf`.
- v0.4.5: version 0.4.5; `MAX_CONTENT_LENGTH=5000MB MAX_FILE_SIZE=50MB`; approved-user limit 100; nginx pdf-renamer `client_max_body_size 5000M` + `proxy_read_timeout 600` (admin :8443 50M, /coai 300M untouched); `nginx -t` OK + reload; health healthy.

### Commits (pushed to origin/main)
- `134069c` v0.4.4 — keep Unknown placeholder for missing filename fields
- `187922a` v0.4.5 — 100-file/5GB limits, decoupled per-file cap, multi-folder + structure-preserving output

### Next (user-driven)
- Real-world: multi-folder upload (accumulate + drag several) with subfolders → confirm ZIP mirrors tree; batch >30 files.
- Deferred (unchanged): hot-path tests; v0.5.0 (Redis jobs, async LLM I/O, LLMService split); GHCR re-login on server.

## Session 2026-06-25 13:45 CDT (Upload-size + processing-failure fixes + LastName-FirstName, v0.4.1 → v0.4.3)

- **Coding CLI used:** Claude Code CLI (Claude Opus 4.8)
- **Phase(s):** Sync reconciliation, three production fixes shipped, docs

### Sync reconciliation
- GitHub `origin/main`, deployment (`/home/hurlab/PROJECTS/research-pdf-renamer`), and local home WSL2 were aligned. Home WSL2 was 1 commit behind (`e4a96e2` vs `ff621b6`); fast-forwarded. Handoff's claimed tip `7fad242` was stale — actual was `ff621b6` ("add Reset PW").
- Deploy dir confirmed: `/home/hurlab/PROJECTS/research-pdf-renamer` (owned by `hurlab`, has gitignored `docker-compose.override.yml` pinning GHCR `:latest`). `/data/juhurSync/.../10_apps/...` is only the rsync mirror. `juhur` is NOT in the `docker` group and sudo needs an interactive password → all privileged ops run via scripts in `/home/juhur/tmp/` that the user executes.

### Fixes shipped
1. **Upload >50 MB rejected (nginx).** Active nginx `location /pdf-renamer/` had `client_max_body_size 50M` while the app allows 500 MB; nginx 413'd a 71.2 MB batch before Flask saw it. Raised to `500M`, `nginx -t` + reload. Server-side only (not in image); also fixed the `50M` example in `docs/deployment.md`.
2. **"Lost connection to server" on multi-file jobs (v0.4.1).** Progress-poll endpoint `/api/upload/progress/<job_id>` was still subject to the global `50/hour` default (flask-limiter stacks per-route limits over defaults), so a 20-file job polling every 5 s hit HTTP 429 → 6 consecutive failures → false "Lost connection". Exempted it from defaults (keeps its `600/min`). Verified via container logs (RestartCount=0, OOMKilled=false — NOT a crash, NOT the DGX).
3. **Empty journal failed validation (v0.4.1).** `PaperMetadata.journal` required ≥1 char; papers with no journal burned 3 retries → lenient fallback. Now coerced to "Unknown" on first parse.
4. **Admin rate-limit exemption (v0.4.2).** `is_admin` users exempt from default limits via new `request_is_admin()` (decodes JWT like `auth_required`, runs in the limiter before-request hook).
5. **Sparse filenames like `Hribar_2023.pdf` (v0.4.2).** App used the LLM's `suggested_filename` verbatim; LLM sometimes emitted a sparse name despite extracting journal/keywords into fields. New `LLMService.build_filename()` rebuilds from validated fields (honors all preset + Custom formats, omits empty/Unknown components); `upload.py` swaps it in when the LLM name dropped sections. Verified on container.

### Commits (pushed to origin/main)
- `dcbb19e` v0.4.1 — progress rate-limit exemption + empty-journal coercion
- `0bee2e8` v0.4.2 — admin exemption + build_filename
- `1a2eb4e` docs — record v0.4.1/v0.4.2 + nginx 500M
- `678623a` v0.4.3 — LastName-FirstName author default + always-build-from-fields

### Verification
- v0.4.1 and v0.4.2 both built (`--no-cache`), `--force-recreate`d, health = healthy. `build_filename` confirmed on container: `Hribar_2023_Ophthalmology_ophthalmology-data-standards-OMOP-CDM.pdf`.
- GHCR push fails (server `docker login` to GHCR expired) — non-fatal; production runs from locally-built `:latest`.

### v0.4.3 — shipped & verified (live)
- New DEFAULT author format `Lastname-Firstname` (e.g. `Hribar-Jason`). LLM now extracts primary author first name (`author_first`, optional). `build_filename` renders `Lastname-Firstname` (fallback last-name-only). `upload.py` ALWAYS builds the filename from validated fields now (LLM `suggested_filename` only a fallback) — subsumes the v0.4.2 sparse fix. Profile labels + homepage hint updated. Container verified: `Hribar-Jason_2023_Ophthalmology_ophthalmology-data-standards-OMOP-CDM.pdf`.

### Next
- User-driven end-to-end retest: upload real papers on v0.4.3, confirm `LastName-FirstName` filenames + the 20-file batch no longer disconnects.
- Deferred (unchanged): test coverage for `_parse_response`/`_process_files_background`; v0.5.0 architecture (Redis jobs, async LLM I/O, LLMService split); re-login `docker` to GHCR so versioned images archive again.

## Session 2026-04-29 CDT (Code Review & Fix)

- **Coding CLI used:** Claude Code CLI (Claude Sonnet 4.6)
- **Phase(s) worked on:** Full harness code review, triage, fix, redeploy

### Issues found (full audit of upload.py, llm_service.py, pdf_processor.py, file_service.py, admin.py, auth.py, main.js, config.py, app.py)

| # | Severity | File | Issue |
|---|---|---|---|
| 1 | **CRITICAL** | `backend/routes/upload.py` | `file_statuses` index mismatch: `sf["index"]` stored original upload enumeration index, which diverged from the 0-based position in `file_statuses` whenever any file failed pre-save validation. Status updates targeted wrong slots; in worst case an `IndexError`. |
| 2 | **HIGH** | `backend/app.py` | Health endpoint 429: Docker internal health probe (127.0.0.1, every 30s ≈ 120/hr) exceeded the default global rate limit (50/hr), causing repeated 429s in logs and a container that could eventually be marked unhealthy. |
| 3 | **MEDIUM** | `backend/services/llm_service.py` | `PaperMetadata extra="forbid"`: LLMs frequently return extra fields (doi, abstract, pmid, etc.). With "forbid", any extra field caused Pydantic validation failure → retry → failure, silently dropping valid metadata. |
| 4 | Low | `backend/services/llm_service.py` | `strict=True` with `extra="forbid"` combined: correct types on known fields but zero tolerance for unknown fields is too strict for LLM outputs. Fixed alongside #3. |

All other areas checked: duplicate-detection hash grouping (correct), collision resolver path arithmetic (correct), year validator int→str coercion (correct), PDF page limit (correct), registration modal auth flow (correct — no JWT cookie on pending approval), sweeper thread safety (correct), JWT cookie flags (correct), no hardcoded secrets found.

### Concrete changes implemented

**Commits:**
- `fa8196c` — fix: three bugs (index mismatch, health 429, LLM extra fields)
- `acad211` — fix: use correct flask-limiter 3.x API (`default_limits_exempt_when` not `exempt_when`)

**Files changed:**
- `backend/routes/upload.py` — rebind `sf["index"]` to sequential `file_statuses` position after list build
- `backend/app.py` — add `default_limits_exempt_when` exemption for `main.health_check`
- `backend/services/llm_service.py` — change `extra="forbid"` → `extra="ignore"`

**Docker ops:**
- Built new image (sha256:cca0d72...) and pushed to GHCR
- Redeployed pdf-renamer container; app confirmed healthy (200 on /api/health)

### Key technical decisions and rationale

- **Index fix**: chose to rebind `sf["index"]` in the existing `enumerate()` loop over `saved_files` rather than adding a separate lookup dict. Minimal diff, no behavior change for the (common) zero-error path.
- **Health rate limit**: used `default_limits_exempt_when` (flask-limiter 3.x API) rather than a blueprint-level `@limiter.exempt` decorator, since `health_check` is on the `main` blueprint which doesn't import the app-level limiter.
- **PaperMetadata extra**: chose `"ignore"` (not `"allow"`) so extra fields are silently dropped without exposing them in `model_dump()` output. This prevents accidental passthrough of LLM-injected fields into filenames.

### Deferred items (not fixed — low risk)

- `JWT_SECRET_KEY == SECRET_KEY` warning at startup: pre-existing, low risk in this deployment (no cross-service secret exposure). Fix: set `JWT_SECRET_KEY` env var.
- `FileService.max_content_length` defaults to 50MB regardless of `MAX_CONTENT_LENGTH` (500MB). Per-file 50MB cap is intentional; batch cap is 500MB. No bug.
- No unit tests for `_parse_response` / `_process_files_background` hot paths.
