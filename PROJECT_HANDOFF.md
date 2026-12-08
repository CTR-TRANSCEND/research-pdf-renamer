# PROJECT_HANDOFF.md - Research PDF File Renamer

## 1. Project Overview

AI-powered web application that automatically renames research PDF files using LLM-extracted metadata (author, year, journal, keywords). Deployed via Docker Compose with bundled Ollama LLM (CPU fallback) and configurable OpenAI-compatible GPU backend (LM Studio over private network), behind Nginx reverse proxy on hurlab.med.und.edu.

- **Repository:** https://github.com/CTR-TRANSCEND/research-pdf-renamer
- **Docker Image:** ghcr.io/ctr-transcend/research-pdf-renamer
- **Production URL:** https://hurlab.med.und.edu/pdf-renamer/ (HTTPS working; the recurring cert/HTTPS issue was root-caused + fixed May 2026 — see Risks + wiki)
- **Current version:** 0.4.18 (`3ca5c49`) — **live in production** (Deploy OK 2026-12-08 17:0x CST; v0.4.17 deployed 16:54). Active LLM provider: **NebulaUND** (`gpt-5.6-luna`, UND campus AI gateway); LM Studio/`openai/gpt-oss-20b` settings remain stored per provider.
- **Last updated:** 2026-12-08 17:07 CST (v0.4.12→v0.4.18: NebulaUND provider + admin UX, then an impeccable UI audit with all fixes applied, then a NebulaUND-aware homepage; all deployed + verified server-side)
- **Last coding CLI used:** Claude Code CLI (Claude Opus 5.5 / Sonnet 5.5)
- **Wiki:** `concept/an-azure-apim-llm-gateway-needs-the-reference-apps-whole-interaction-not-just-its-request-shape` (NebulaUND gateway facts + lesson); `concept/a-static-ui-audit-misses-the-overflow-that-one-narrow-screenshot-shows` (render before scoring responsive; purged-CSS rebuild rule, 2026-12-08)
- **Related wiki:** `~/PROJECTS/wiki/concept/hurlab-https-outage` (the recurring HTTPS issue, root-caused + fixed May 2026); `concept/flask-limiter-behind-reverse-proxy` (the rate-limit "Lost connection" gotcha); `concept/browser-folder-upload-recursion-and-limits` (folder upload recursion + per-file vs request size-limit decoupling, from v0.4.5); `concept/llm-structured-extraction-robustness` (coerce-don't-reject schema, deterministic fallbacks for non-deterministic LLMs, prompt-budget, live-log debugging — from v0.4.6→v0.4.8); `concept/a-parity-claim-inherits-its-measurement-boundary`, `concept/an-added-element-must-not-share-the-existing-budget`, `concept/probe-the-privilege-envelope-dont-inherit-it` (v0.4.9/v0.4.10 lessons); **new 2026-09-21** — `concept/operator-run-deploy-scripts-belong-in-the-repo` (why a freshly-handed-over deploy script every session is worse than one committed + reviewed in-repo — learned from AURORA/ignet.org's established pattern, cross-session-messaging'd this session).

## 2. Current State

| Feature / Component | Status | Notes |
|---|---|---|
| **Nginx upload cap raised 50M → 500M** | **Completed 2026-06-25** | Active `location /pdf-renamer/` rejected >50 MB with 413 before Flask. Now `500M`, matches app `MAX_CONTENT_LENGTH`. Server-side only; `docs/deployment.md` example also corrected. |
| **v0.4.1: progress-poll rate-limit exemption** | **Completed 2026-06-25** | Fixed false "Lost connection" on multi-file jobs (poll endpoint hit global 50/hr → 429). Commit `dcbb19e`. |
| **v0.4.1: empty journal → "Unknown"** | **Completed 2026-06-25** | No more validation failure + 3 wasted retries when a paper has no journal. Commit `dcbb19e`. |
| **v0.4.2: admin rate-limit exemption** | **Completed 2026-06-25** | `is_admin` users exempt from default limits (`request_is_admin()`). Commit `0bee2e8`. |
| **v0.4.2: rebuild sparse filenames from fields** | **Completed 2026-06-25** | `Hribar_2023.pdf` → full name via `LLMService.build_filename()`. Commit `0bee2e8`. |
| **v0.4.3: LastName-FirstName author default** | **Completed 2026-06-25** | LLM extracts primary author first name (`author_first`); filenames always built from fields → `Hribar-Jason_2023_Journal_keywords`. All presets + Custom + UI labels updated. Commit `678623a`. Live + verified. |
| **v0.4.4: filename placeholder consistency** | **Completed 2026-06-28 16:27 CDT** | Missing fields keep `Unknown` placeholder (reversed v0.4.2 omit) → `Tu-Tao_2024_Unknown_diagnosticAI-LLM-selfplay`. Commit `134069c`. Live + verified. |
| **v0.4.5: 100-file/5GB limits + multi-folder + structure output** | **Completed 2026-06-28 16:27 CDT** | Per-session 30→100; request ceiling 5000MB + nginx 5000M; per-file 50MB decoupled (`MAX_FILE_SIZE`); multi-folder accumulate + recursive drag-drop; ZIP mirrors input tree. Commit `187922a`. Live + verified. |
| **Extraction reliability v0.4.6→v0.4.8 (author/year/journal/keywords loss)** | **Completed 2026-06-29 09:02 CDT (live, user-confirmed working)** | Three layered root causes for `Unknown_Unknown_Unknown_paper.pdf`, fixed in sequence: **(v0.4.6)** text truncated to 3000 chars + the PDF `subject` (often the full abstract) injected ahead of page text pushed the title-page citation past the cap → cap subject @300, `MAX_TEXT_LENGTH` 3000→8000, new `PDFProcessor.extract_pdf_metadata_fields()` backfill. **(v0.4.7)** strict `PaperMetadata` hard-required a 4-digit year, so a preprint with no year (e.g. DRAGON-AI) had its whole extraction discarded → schema now coerces blank year/journal/title→Unknown and makes keywords/suggested_filename optional; `author` stays the only required field. **(v0.4.8)** gpt-oss-20b non-deterministically returns an all-blank `{"author":"",...}` (confirmed in live logs) → new `PDFProcessor.extract_author_from_text()` parses the first author from the page-1 author line as a deterministic net; "paper" keyword sentinel normalized to Unknown. Langevin → `Langevin-Stephanie_2022_International-Journal-of-Environmental-R_...`; DRAGON-AI → `Toro-Sabrina_Unknown_Unknown_<keywords-or-Unknown>`. Commits `0c17d13`, `339cc63`, `a349e17`, `ce24848`. |
| **v0.4.9: named tool/software in filename** | **Completed 2026-08-19 (live)** | A paper titled `MFS-MUnet: Multi-scale Frequency Spatial Mamba U-Net…` had no reliable way to keep `MFS-MUnet` in its filename — the name was only ever a lucky 3rd-priority keyword. Now extracted explicitly and rendered as the FIRST keyword: `Yang-Wei_2024_Neurocomputing_MFS-MUnet-medical-image-segmentation.pdf`. Two layers (same design as v0.4.8 author recovery): **(1)** optional `tool_name` field in the prompt + `PaperMetadata` (optional by design — a blank must never discard a good extraction, per v0.4.7); **(2)** `PDFProcessor.extract_tool_name_from_title()` as the deterministic net — leading token before a colon, else a parenthesized name, with a stop-list rejecting article types (`Review:`/`Correction:`/`Commentary:`…) and a shape test rejecting ordinary words; returns `""` rather than guessing. `build_filename` de-duplicates when the LLM also lists the tool, and now caps keywords at 5 hyphen-**words** (not 5 comma-keywords) so `_truncate_keywords` can't split `MFS-MUnet` into a bare `MFS`. No new filename slot/preset/setting. Commit `5a9907d`. |
| **v0.4.10: tool name must not consume the keyword budget** | **Completed 2026-08-19 (live)** | v0.4.9 regression, user-reported: real output was `Li-Feng_2026_Pattern-Recognition_MFS-MUnet.pdf` — tool name, zero keywords. Two compounding errors in `build_filename`: the tool **competed** for the 5-word keyword budget (consuming 2), and the loop used `break` not `continue`, so the first keyword phrase that did not fit in the remaining 3 words discarded every keyword behind it. Fixed: keywords keep their own full 5-word allowance filled **greedily** (an over-long phrase contributes its leading words), and the tool is prepended on top. Second landmine found while fixing: `upload.py` re-applied `_truncate_keywords()` to `build_filename` output, charging the tool against the allowance a second time and silently undoing the fix — now applied only to the LLM-fallback path. Commit `087459c`. |
| **v0.4.11: 100MB per-file cap for approved registered users** | **Completed 2026-09-21 (live)** | User request: the 50MB per-file limit was too strict for large research PDFs. Rather than raise the cap globally, scoped it to approved registered users only (mirrors the existing `get_max_files()` 100-vs-5 pattern): new `User.get_max_file_size()` (100MB approved / 50MB else); `FileService.validate_file()` takes an optional `max_size_override`; `upload.py` passes `current_user.get_max_file_size()` when authenticated, `None` (→ 50MB default) when anonymous; `/api/limits` now returns `max_file_size_bytes` so the frontend pre-check matches server enforcement. Anonymous/unapproved unchanged at 50MB. Commit `6e91793`. Deployed + independently verified in-container (4 boundary cases: 80MB rejected for anon/unapproved, accepted for approved; 120MB rejected even for approved). **Noted, not changed:** a full 100-file session at 100MB/file could reach 10,000MB, above the current 5000MB `MAX_CONTENT_LENGTH`/nginx ceiling — flagged in `docs/deployment.md`, not raised (out of scope for this request). |
| **v0.4.12–v0.4.16: NebulaUND (UND AI gateway) provider + admin UX** | **Completed 2026-12-08 (live, v0.4.16)** | New `nebula-und` provider (`api-key` header + Bearer, `max_completion_tokens` 4096, no temperature — the three things the existing openai-compatible path could not do; shape copied from NDResHub `backend/app/llm/research_question.py`). Key is env-only (`NEBULA_UND_API_KEY` in the server `.env`; admin UI shows last 4 chars only). Own `nebula_und_url` setting (unknown providers used to fall back to `ollama_url`). Gateway facts measured from the prod container: URL `https://apim-n1ai-usc-66984f532.azure-api.net/openai/v1`, model `gpt-5.6-luna` (what NDResHub uses; read via its `resolve_setting`); **every model-list endpoint is refused** (`/openai/v1/models` 403, `/openai/models` 403, `/openai/deployments` 404, `/models` 404); wrong key → 401, unknown deployment → 403. v0.4.13: connection test = tiny chat completion; each provider remembers its own model (`llm_model:<provider>`). v0.4.14: model field pre-filled with `gpt-5.6-luna`. v0.4.15: Fetch Models button hidden for NebulaUND. v0.4.16: **Test Saved Settings** button → `POST /api/admin/llm-test` (one sample extraction with the saved provider, same path as uploads; reports provider/model/ms/filename or the error category). Verified: real extraction in the prod container with NebulaUND (title/author/year/journal correct, 2.4 s); throwaway-container tests of probe + model memory + llm-test. |
| **v0.4.17: UI audit fixes (impeccable audit, 12/20 → fixes applied)** | **Completed 2026-12-08 (live)** | Mobile overflow at 375 px fixed (`grid-cols-1 md:grid-cols-2`, filename `break-all`, nav fits one line); 25 controls had `focus:outline-none` with no ring → `focus:ring-2`; contrast ≥4.5:1 (footer gray-600, admin tab indigo-600); **Tailwind 2.2.19 CDN (2.9 MB raw / 294 KB gzip) replaced by a purged self-hosted `frontend/static/css/tailwind.min.css` (22.6 KB / 4.8 KB gzip)** built from `frontend/tailwind.config.js`; axios pinned 1.22.0 + SRI, Font Awesome 6.0.0 SRI (hash cross-checked against cdnjs); `prefers-reduced-motion`; `aria-label` on footer icon links. Commit `48b855b`. Screenshot-verified desktop + mobile on a throwaway server instance. |
| **v0.4.18: homepage names NebulaUND** | **Completed 2026-12-08 (live)** | When provider = `nebula-und` the AI-Powered feature reads "powered by NebulaUND, UND's campus AI platform" and links (new tab) to https://campus.und.edu/campus-services/uit/cio/nebula-und.html (URL supplied by the owner, HTTP 200 checked; web search found no NebulaUND page). `index()` passes `current_app.config["LLM_PROVIDER"]`, so it follows an admin Save without restart. Other providers keep the generic text. Tests: `tests/integration/test_homepage_provider.py` (RED→GREEN). Commit `3ca5c49`. Deploy log confirmed `homepage NebulaUND link: present`. |
| All v0.3.5 critical/high/medium adversarial review items | Completed | 16 fixes — commits cb6ae8d + c755f2e |
| All v0.3.5 follow-on hotfix items (independent review batch) | Completed | 5 fixes — commit b517792 |
| All v0.3.6 hardening items (post-v0.3.5 review) | Completed | 7 parallel implementers — commit d45bc86 |
| v0.3.6 release tagged + GHCR push | Completed | sha256:f1e55a... |
| Playwright smoke test on live deployment (v0.3.6) | Completed | HTTPS, Escape modal, /api/admin/storage 401 |
| HTTPS certificate restoration | Completed | Cert is back; HSTS also confirmed active (see below) |
| **Post-review hotfix (3 bugs)** | **Completed 2026-04-29** | Index mismatch in file_statuses, health 429, LLM extra="forbid". Commits fa8196c + acad211. |
| **CR-1: Periodic file sweeper daemon** | **Completed 2026-04-27 session 3** | `_sweeper_loop` in file_service.py — scans temp/ + uploads/downloads/ every 5 min, deletes files >30 min old. Commit 32f82b3. |
| **CR-2: Executor submit() race fix** | **Completed 2026-04-27 session 3** | `executor.submit()` now inside `with _executor_lock:` in pdf_processor.py. Commit 32f82b3. |
| **CR-3: FileService gets current_app.config** | **Completed 2026-04-27 session 3** | Both admin endpoints now call `FileService(current_app.config)`. Commit 32f82b3. |
| **CR-4: Dead code removed** | **Completed 2026-04-27 session 3** | `FileService.process_files_batch` and `PDFProcessor.text_chunk_size` deleted. Commit 32f82b3. |
| **CR-5: system_status health fields** | **Completed 2026-04-27 session 3** | `cleanup` + `pdf_extraction` fields added to system_status response. Commit 32f82b3. |
| **HSTS header** | Still open | `curl -sI` from the server itself returns the HSTS header (Nginx config is uncommented), but external browser access is HTTP only — HTTPS cert is not accessible to external clients. This is the same recurring cert issue from prior sessions. |

## 3. Execution Plan Status

| Phase | Status | Last Updated | Notes |
|---|---|---|---|
| Initial deployment + GPU LLM + polling progress | Completed | 2026-04-20 | Sessions 2026-04-08 and 2026-04-20 |
| Adversarial review batches 1–2 + hotfix + post-fix hardening | Completed | 2026-04-27 | 21 issues fixed across 4 commits since v0.3.4 |
| v0.3.6 tag + GHCR publish + Playwright smoke test | Completed | 2026-04-27 | Final close-out for the v0.3.x line |
| End-of-session code review (CR-1…CR-5) — findings only | Completed | 2026-04-27 | 5 findings reported; no implementation |
| CR-1…CR-5 implementation + v0.3.7 release | Completed | 2026-04-27 session 3 | All 5 findings fixed; v0.3.7 live on production |
| **v0.4.0 feature release** | **Completed 2026-04-29** | LM Studio fixes, smart download, PDF metadata extraction, duplicate detection, collision resolution |
| **v0.4.1→v0.4.3 fixes + LastName-FirstName** | **Completed 2026-06-25 13:45 CDT** | nginx 50M→500M; progress rate-limit exemption (Lost-connection fix); empty journal→Unknown; admin rate-limit exemption; deterministic filename build; LastName-FirstName author default. All live + verified on container. |
| **v0.4.4 + v0.4.5 limits/folders** | **Completed 2026-06-28 16:27 CDT** | Filename `Unknown` placeholder consistency; per-session 30→100; request ceiling 5000MB + nginx 5000M; per-file 50MB decoupled; multi-folder accumulate + recursive drag-drop; ZIP mirrors input tree. Live + verified. |
| **v0.4.6 → v0.4.8 extraction reliability** | **Completed 2026-06-29 09:02 CDT** | Prompt-budget/abstract-cap + PDF-metadata backfill (0.4.6); schema tolerance for missing year/journal (0.4.7); deterministic author-from-text fallback for blank LLM responses (0.4.8). Diagnosed via live-container logs; user-confirmed working. |
| **v0.4.9 → v0.4.10 named tool in filename** | **Completed 2026-08-19 13:35 CDT** | 2026-08-19 | Tool/software name (e.g. `MFS-MUnet`) extracted via an optional LLM field + a deterministic title regex, and ADDED to the front of the keywords. v0.4.9 shipped a budget regression (tool alone, no keywords) caught by the user within the session and fixed in v0.4.10. Both deployed + live-verified. |
| **v0.4.11 per-file 100MB cap for approved users** | **Completed 2026-09-21 21:56 CDT** | 2026-09-21 | 50MB→100MB per-file cap, scoped to approved registered users only (mirrors `get_max_files()`). Deployed + independently verified in-container (4 boundary cases). Deploy workflow also changed this session — see §7 for the new full-sudo-script pattern. |
| v0.5.0 architecture work | Not started | — | Redis-backed jobs, async LLM I/O, LLMService split |

## 4. Outstanding Work

| Item | Status | Last Updated | Reference |
|---|---|---|---|
| **Extraction retest (v0.4.8)** | **Resolved 2026-06-29 09:02 CDT** | User confirmed "works well now" on v0.4.8. Langevin + DRAGON-AI both produce sensible names; author always recovered. See Session 2026-06-29. |
| **LLM blank-response reliability (keywords)** | Open (low priority) | 2026-06-29 | gpt-oss-20b intermittently returns an all-blank extraction; v0.4.8 deterministically recovers the AUTHOR from page text, but keywords/year/journal are only as good as the LLM run (keywords can't be regex-parsed). A built-but-unrun probe (`/home/juhur/tmp/llm_probe.sh`) was prepared to measure blank-rate and test whether more `max_tokens` / temperature / reading `reasoning_content` makes the model reliably populate keywords. Optional future hardening; not blocking. See Session 2026-06-29. |
| **Real-PDF confirmation of v0.4.10 (named tool)** | **Open — awaiting user** | 2026-08-19 | v0.4.10 is live and verified in-container on synthetic metadata + the user's exact reported case, but the user has NOT yet re-run real PDFs since the fix. If a paper's tool name is missed, the guards in `extract_tool_name_from_title()` are deliberately conservative — widen the pattern rather than loosening the stop-list. See Session 2026-08-19. |
| **Browser UI confirmation of v0.4.11 (100MB cap)** | **Open — awaiting user** | 2026-09-21 | v0.4.11 is live and independently verified in-container (4 boundary cases: 80MB reject/accept by approval status, 120MB reject even for approved). NOT yet confirmed end-to-end from the actual browser UI with a real >50MB PDF as a logged-in approved user. See Session 2026-09-21. |
| **Browser confirmation of NebulaUND (v0.4.12–18)** | **Open — awaiting owner** | 2026-12-08 | NebulaUND is the saved provider and works server-side. Not yet seen in a browser: the admin page after v0.4.16 (Fetch Models hidden for NebulaUND? **Test Saved Settings** result line renders?) and a **real PDF** upload end-to-end. Server-side proof exists only for a synthetic sample text. |
| **Rebuild purged Tailwind when adding classes** | **Standing rule (new 2026-12-08)** | 2026-12-08 | The site now serves a purged stylesheet. A Tailwind class used in a template/JS that is not in `frontend/static/css/tailwind.min.css` silently does nothing. After adding classes: `cd frontend && NODE_ENV=production npx -y -p tailwindcss@2.2.19 -p postcss@8 -p autoprefixer@10 tailwindcss -c tailwind.config.js -o static/css/tailwind.min.css --minify`, then commit the CSS. Arbitrary values like `min-w-[200px]` do NOT work in Tailwind 2 static builds. |
| **Pre-existing failing test: `test_update_llm_provider`** | **Open (found 2026-12-08)** | 2026-12-08 | `tests/integration/test_admin_routes.py::TestAdminLLMSettings::test_update_llm_provider` returns 400 instead of 200; fails identically on the tree before this session's UI changes (checked against `git archive HEAD`). Not investigated. Run tests in the prod image on the server (`docker run -v <tree>:/w -e PYTHONPATH=/w --entrypoint sh <image> -c "python3 -m pytest ..."`) since the dev box has no venv. |
| **Admin page + audit re-check (post v0.4.17)** | **Open — awaiting owner** | 2026-12-08 | Admin/profile pages were audited from code only (login required); never rendered. Hard-refresh and look at tabs, modals, focus rings. Optionally re-run `/impeccable audit` for a new score. |
| **Untracked MoAI template scaffolding** | **Resolved 2026-09-21 (2nd occurrence)** | 2026-09-21 | Recurred a SECOND time: the same template-refresh regression from 2026-08-19 (`.github/`, `.git_hooks/`, `.claudeignore`, `.worktreeinclude` untracked + `.gitignore` rewritten, dropping BOTH `tmp/` and `!logs/PROJECT_LOG_*.md` again) reappeared at this session's start, all 5 files touched at the exact same timestamp. User chose **delete** this time (not keep): the 4 scaffolding items removed, `.gitignore` restored (`tmp/` + the logs archive exception). **Risk carried forward**: this is now a confirmed-recurring pattern (2 occurrences), not a one-off — expect it again on the next template refresh; check `git status`/mtimes at session start. |
| **Multi-folder / batch>30 smoke test (v0.4.5)** | In progress (user-driven) | 2026-06-28 | Still unconfirmed: add 2+ folders / drop several with subfolders → ZIP mirrors tree; a batch >30 files. Independent of the extraction fixes. |
| **Tests for hot paths** | **Open — priority raised 2026-08-19** | 2026-08-19 | Raised from "not started" by the v0.4.9 regression: it would have been caught by ONE golden-file test running the FULL rename pipeline (`build_filename` + `_truncate_keywords`) over a fixture whose keywords contain a multi-word phrase. Every fix v0.4.6→v0.4.10 has instead been verified by ad-hoc standalone scripts, each re-written from scratch. Still uncovered: `LLMService._parse_response` (per-provider shapes incl. reasoning_content fallback), per-file stage updates in `_process_files_background`, and now the filename pipeline end-to-end. Constraint: pytest cannot collect in the dev tree (flask deps live only in the Docker image), so the test job likely has to run in-container. **Note 2026-09-21**: the pre-commit pytest quality gate hits this same gap on EVERY commit now (not just test runs) — the documented bypass is `SKIP_MOAI_PRECOMMIT=1 git commit ...` (NOT `--no-verify`, which the hook itself refuses). Actually installing Flask+deps locally (or a venv) would eliminate the recurring bypass; deferred as a separate, larger task. See Session 2026-08-19 + 2026-09-21. |
| **Anonymous-user code path decision** | Open | 2026-04-27 | The codebase supports anonymous uploads (5-file limit, IP-based rate limit on `Usage`). Either keep or commit to auth-required + delete. Not blocking. |
| **v0.4.0 architecture refactors** | Not started | 2026-04-27 | (a) Job state → Redis (multi-worker). (b) Async LLM I/O via httpx.AsyncClient + semaphore. (c) Split LLMService 939-line file per-provider. (d) Multi-stage pyproject migration if desired. |

## 5. Risks, Open Questions, and Assumptions

| Item | Status | Date Opened | Notes |
|---|---|---|---|
| Filename length with a tool name | Open (cosmetic) | 2026-08-19 | The tool name is ADDITIVE to the 5-word keyword allowance (that is the v0.4.10 fix), so a paper with one yields a longer filename than before — up to 5 keyword words plus the name. Deliberate; flagged only so a future length complaint is not mis-diagnosed as a regression. |
| Conservative tool-name guards may miss real names | Open (by design) | 2026-08-19 | `extract_tool_name_from_title()` requires an internal capital / all-caps run / digit, rejects a stop-list of article types, and returns `""` rather than guessing — a wrong tool name in a filename is worse than an absent one. Consequence: a genuinely lowercase or prose-styled tool name is missed. Correct response to a miss is to widen the shape test, NOT to loosen the stop-list. |
| Single gunicorn worker constraint | Open | 2026-04-20 | In-memory `_job_progress` dict requires `--workers 1`. Restart loses in-flight jobs; no rolling deploys. Solution: move to Redis (deferred to v0.5.0). |
| Large batches (100 files / up to 5GB) on single worker | **Open** | 2026-06-28 | v0.4.5 raised limits to 100 files / 5000MB. On the single worker a very large job can run long AND the 30-min temp sweeper could clip in-progress files if a job exceeds 30 min. Realistic batches are fine. Mitigations if it bites: widen `_SWEEP_MAX_AGE_SECONDS` / make cleanup job-aware; proper fix is v0.5.0. |
| Upload size cap (nginx ↔ app) | **Resolved 2026-06-28** | 2026-06-25 | nginx `/pdf-renamer/` `client_max_body_size` now 5000M, matching app `MAX_CONTENT_LENGTH` 5000MB (was 50M, then 500M). Per-file cap is separate (`MAX_FILE_SIZE`, now 50MB base / 100MB for approved users as of v0.4.11). `docs/deployment.md` updated. |
| Per-file cap (100MB approved) can exceed the whole-request ceiling at full batch | Open (cosmetic, by design) | 2026-09-21 | 100 files × 100MB (approved-user cap) = 10,000MB, above the current 5000MB `MAX_CONTENT_LENGTH`/nginx ceiling. The per-request ceiling still applies on top and was not raised — realistic batches are unaffected, but a user pushing 100 max-size files will hit the request ceiling before the per-file one. Not changed because raising it wasn't part of the request; raise `MAX_CONTENT_LENGTH` + nginx together if it bites. |
| MoAI template refresh silently re-drops `.gitignore` rules | **Open — confirmed recurring (2nd occurrence)** | 2026-09-21 | Same regression as 2026-08-19: a template refresh untracks `.github/`/`.git_hooks/`/`.claudeignore`/`.worktreeinclude` and strips `tmp/` + `!logs/PROJECT_LOG_*.md` from `.gitignore`, all at the same mtime. Happened twice now (2026-08-19 05:24 and again at this session's 2026-09-21 start). Check `git status --short` + file mtimes at session start; if it recurs, restore `.gitignore` (both rules) before doing anything else — a dropped `tmp/` rule re-exposes local research PDFs to `git add`. |
| False "Lost connection" on multi-file jobs | **Resolved 2026-06-25** | 2026-06-25 | Progress-poll endpoint hit the global 50/hr default → 429×6. Exempted from defaults in v0.4.1 (keeps 600/min). |
| GHCR push from server | **Open** | 2026-06-25 | Server `docker login` to GHCR expired → `docker push` 401. Non-fatal (prod runs from locally-built `:latest`). Re-login to archive versioned images. |
| Hung pymupdf threads occupy executor slots | Mitigated | 2026-04-27 | Module-level executor with hourly recycle. CR-2 race closed in v0.3.7. |
| Tailscale IP not in repo | Mitigated | 2026-04-20 | Verified by grep on each commit; only present in gitignored `.env`. |
| HTTPS/HSTS not accessible externally | **Resolved (May 2026)** | 2026-04-27 session 3 | Root cause was a stray iptables `:443→:8080` REDIRECT persisted in BOTH `/etc/ufw/before.rules` and `/etc/iptables/rules.v4`. Durably fixed May 2026; HTTPS verified healthy this session. See wiki `concept/hurlab-https-outage`. |
| JWT_SECRET_KEY equals SECRET_KEY in production | Open | 2026-04-27 | Backward-compatible default. Startup logs a warning. To silence, set `JWT_SECRET_KEY=<new random hex>` in `.env`. Not blocking. |
| Disk leak under load (CR-1) | **Resolved** | 2026-04-27 session 3 | Periodic sweeper daemon added in v0.3.7 — runs every 5 min, deletes files >30 min old from temp/ and uploads/downloads/. |

## 6. Verification Status

| Item | Method | Result | Date/Time |
|---|---|---|---|
| App health check (v0.3.7) | `curl https://hurlab.med.und.edu/pdf-renamer/api/health` | `{"status":"healthy","version":"0.3.7"}` | 2026-04-27 session 3 |
| GHCR push (v0.3.7) | docker push :latest + :0.3.7 | sha256:6d566c78... | 2026-04-27 session 3 |
| HSTS header (internal curl only) | `curl -sI https://...` from server | Header present in Nginx response internally, but HTTPS not accessible to external browsers — corrected after user confirmation | 2026-04-27 session 3 |
| Python AST parse — all 3 modified files | `python3.12 -m py_compile` | OK | 2026-04-27 session 3 |
| No bare FileService() in admin.py | grep | 0 results | 2026-04-27 session 3 |
| Sweeper symbols in file_service.py | grep | `_start_sweeper`, `_sweep_old_files`, `_sweeper_loop` present | 2026-04-27 session 3 |
| Lock scope in pdf_processor.py | grep | `executor.submit()` at line 159 inside `with _executor_lock:` | 2026-04-27 session 3 |
| system_status health fields | grep | `cleanup_health`, `pdf_extraction_health` in response dict | 2026-04-27 session 3 |
| Production HTTPS | curl | 200 OK, valid cert, HSTS active | 2026-04-27 session 3 |
| App health (v0.4.5) | `curl …/api/health` | `{"status":"healthy","version":"0.4.5"}` | 2026-06-28 16:27 CDT |
| Size config (v0.4.5) | container `Config` | `MAX_CONTENT_LENGTH=5000MB MAX_FILE_SIZE=50MB` | 2026-06-28 |
| Approved-user file limit (v0.4.5) | container `User().get_max_files()` | `100` | 2026-06-28 |
| nginx body size (v0.4.5) | script grep after edit | pdf-renamer `client_max_body_size 5000M` + `proxy_read_timeout 600`; admin :8443 50M, /coai 300M unchanged; `nginx -t` pass + reload | 2026-06-28 |
| Filename placeholder (v0.4.4) | container `build_filename` | no-journal → `Tu-Tao_2024_Unknown_diagnosticAI-LLM-selfplay.pdf` | 2026-06-28 |
| Deploy v0.4.8 live | `git -C deploy log` (deploy dir HEAD) + container version (prior deploys) | deploy dir at `ce24848`; container reported `0.4.7`/`0.4.6` on prior deploys + `MAX_TEXT_LENGTH=8000` | 2026-06-29 09:02 CDT |
| v0.4.6 prompt-budget fix | local repro (real PDF, standalone pdf_processor) | Langevin: header 2900→700 chars; citation `Int. J. Environ. Res. Public Health 2022` now within 8000-char budget | 2026-06-28 |
| v0.4.7 schema tolerance | local: real `PaperMetadata` (deps stubbed) on exact logged responses | `{author:Toro, year:"", journal:""}` now validates → `Toro-Sabrina_Unknown_Unknown_...`; author-less still rejects | 2026-06-29 |
| v0.4.8 author-from-text | local heuristic on real DRAGON text | `{author:Toro, author_first:Sabrina}`; safe `{}` on Langevin citation; worst-case all-blank LLM → `Toro-Sabrina_Unknown_Unknown_Unknown.pdf` | 2026-06-29 |
| LLM non-determinism (DRAGON) | live-container logs of the user's upload + a fresh in-container replay | model returned `{"author":"","year":"",...}` 3× for the upload, but the correct `{author:Toro,...,keywords:ontology-generation-LLM-retrieval}` on replay seconds later — pure non-determinism at temp 0 | 2026-06-29 |
| End-to-end extraction (v0.4.8) | user re-upload of both PDFs | "works well now" — both produce sensible filenames; author always present | 2026-06-29 09:02 CDT |
| App health (v0.4.3) | `curl …/api/health` | `{"status":"healthy","version":"0.4.3"}` | 2026-06-25 13:xx CDT |
| nginx `/pdf-renamer/` body size | script: grep active conf after edit | `client_max_body_size 500M` (admin :8443 50M + /coai 300M unchanged); `nginx -t` pass + reload | 2026-06-25 |
| Progress rate-limit exemption live | container: `request_is_admin`/`upload.get_progress` in `create_app` source | True | 2026-06-25 |
| Empty journal coercion | container: `PaperMetadata(journal="")` | `journal == "Unknown"` | 2026-06-25 |
| `build_filename` LastName-FirstName | container: `LLMService.build_filename` | `Hribar-Jason_2023_Ophthalmology_ophthalmology-data-standards-OMOP-CDM.pdf`; fallback `Hribar_2023_…` | 2026-06-25 |
| Disconnect cause (logs) | `docker logs` during failed 20-file run | 6× HTTP 429 on progress poll; RestartCount=0, OOMKilled=false (not a crash) | 2026-06-25 |
| **End-to-end real PDF upload (v0.4.3)** | Awaiting human verification | 20-file batch + LastName-FirstName filenames not yet user-confirmed on v0.4.3 | — |
| Deploy v0.4.9 live | user ran `sudo -u hurlab git pull`; agent ran build + recreate unprivileged | deploy dir `5a9907d`; ownership still `hurlab:hurlab`; image `sha256:98f75e28…`; container healthy | 2026-08-19 |
| v0.4.9 tool name (live, in-container) | `extract_tool_name_from_title` + `build_filename` on the container | `MFS-MUnet` → `Yang-Wei_2024_Neurocomputing_MFS-MUnet-medical-image-segmentation.pdf`; `Review:` → `""`; plain title → `""` | 2026-08-19 |
| v0.4.9 no-tool regression (local, vs `git show HEAD:`) | old vs new `build_filename`, 6 metadata sets × 6 formats | **36/36 byte-identical** to v0.4.8 | 2026-08-19 |
| v0.4.9 title extraction (local) | 14 cases incl. 4 false-positive guards | 14/14 | 2026-08-19 |
| App health (v0.4.9) | `curl …/api/health` | `{"status":"healthy","version":"0.4.9"}` | 2026-08-19 |
| Deploy v0.4.10 live | user `sudo -u hurlab git pull`; agent build + recreate unprivileged | deploy dir `087459c`; ownership still `hurlab:hurlab`; image `sha256:9c4fec38…` | 2026-08-19 |
| v0.4.10 keyword-budget fix (live, in-container) | `build_filename` on the container, user's exact case | `MFS-MUnet-multi-scale-frequency-fusion-mamba` (was: tool name alone); no-tool control unchanged | 2026-08-19 |
| v0.4.10 no-tool parity **end-to-end** (local) | v0.4.8 `build_filename`+`_truncate_keywords` vs v0.4.10 `build_filename`, 5 shapes × 6 formats | **30/30 byte-identical** | 2026-08-19 |
| App health (v0.4.10) | `curl …/api/health` | `{"status":"healthy","version":"0.4.10"}` | 2026-08-19 |
| **v0.4.9 parity claim — CORRECTED** | re-measured end-to-end (both pipeline stages) | The session's earlier "36/36 byte-identical" was measured on `build_filename` ALONE while the pipeline also ran `_truncate_keywords` — true of the function, false of the product. Honest v0.4.9 figure: 28/30. v0.4.10 re-verified end-to-end at 30/30. | 2026-08-19 |
| **Real-PDF end-to-end on v0.4.10** | **NOT YET VERIFIED** — awaiting user upload | In-container checks used synthetic metadata plus the user's exact reported filename; no real PDF has gone through the live app since the fix. | — |
| Deploy v0.4.11 live | full sudo script (`sudo bash /home/juhur/tmp/pdf_deploy_v0.4.11.sh` on the server), agent read the resulting log over SSH | deploy dir HEAD `6e91793`; image rebuilt `--no-cache` (`sha256:387673b0…`); container force-recreated; health `{"status":"healthy","version":"0.4.11"}` | 2026-09-21 |
| v0.4.11 `get_max_file_size()` (in-container) | `User(is_approved=True/False).get_max_file_size()` | approved=104857600 (100MB), unapproved=52428800 (50MB) | 2026-09-21 |
| v0.4.11 `FileService` boundary behavior (in-container) | `validate_file()` on synthetic 80MB/120MB files with each override | 80MB: reject anon/unapproved (50MB msg), accept approved; 120MB: reject even approved (100MB msg) — 4/4 correct | 2026-09-21 |
| v0.4.11 `/api/limits` live (unauthenticated) | `curl https://hurlab.med.und.edu/pdf-renamer/api/limits` | `max_file_size_bytes: 52428800` (50MB, correct for anonymous) | 2026-09-21 |
| **Real-PDF/browser end-to-end on v0.4.11** | **NOT YET VERIFIED** — awaiting user upload as approved user | All checks above are in-container/API-level; no real >50MB PDF has gone through the live browser UI as a logged-in approved user since the fix. | — |

| Deploy v0.4.17 / v0.4.18 live | owner ran `sudo bash /home/juhur/tmp/pdf_deploy_v0.4.1{7,8}.sh`; agent read both logs over SSH (masked) | `Deploy OK: HEAD 48b855b … 0.4.17` then `HEAD 3ca5c49 … 0.4.18`; `tailwind.min.css 200 22704B`; `active LLM provider: nebula-und`; `homepage NebulaUND link: present` | 2026-12-08 |
| Live health + homepage (v0.4.18) | `curl` public `/api/health` and `/` | healthy, version 0.4.18; `nebula-und.html` link present once; CSS 200 | 2026-12-08 17:07 CST |
| Purged Tailwind coverage | token scan of every template/JS token against the CDN class list | 314 used classes, 5 "missing" were plain words (`1s`, `3`, `6`, `7`, `lowercase` in prose) — 0 real misses; new classes present after rebuild | 2026-12-08 |
| UI render (v0.4.17) | headless Chromium screenshots of a throwaway server instance, desktop 1366 + mobile 375 | mobile overflow gone, nav one line, desktop unchanged | 2026-12-08 |
| CDN SRI | sha384 computed from downloaded files; Font Awesome sha512 compared to cdnjs's published value | match | 2026-12-08 |
| New tests (v0.4.18) | pytest in the prod image on the server | `test_homepage_provider.py` 2/2 fail→pass; `test_admin_routes.py` 15 pass, 1 pre-existing fail (see §4) | 2026-12-08 |
| **Admin page / real PDF through NebulaUND in a browser** | **NOT YET VERIFIED** — awaiting owner | Server-side proof only. | — |

## 7. Restart Instructions

- **Starting point (2026-12-08 end of session):** `main` = `3ca5c49` (v0.4.18) plus this endsession docs commit, pushed, deployed, container healthy. Live provider NebulaUND/`gpt-5.6-luna`. Next: owner browser check of the admin page (Fetch Models hidden, Test Saved Settings, focus rings, tabs) + one real PDF through NebulaUND (see §4). Commits `b669602`/`db364fe`/`b8c6e3b` are the 3rd MoAI v3.1.3 template-sync cleanup (already resolved).
- **Deploy dir (server):** `/home/hurlab/PROJECTS/research-pdf-renamer` (owned by `hurlab`; has the gitignored `docker-compose.override.yml`). The `~/PROJECTS/research-pdf-renamer` in the build steps below means THIS path. `/data/juhurSync/.../10_apps/...` is only the rsync mirror — not the deployment.
- **Privileged ops (CORRECTED 2026-08-19 — the previous instruction was stale and cost a round trip every session):** `juhur` **IS** in the `docker` group; `docker build` / `compose` / `exec` / `ps` all work **without sudo**, so the agent can run the entire image build and container recreate itself over SSH. Verified: `id -nG` includes `docker`; `docker ps` succeeds unprivileged. `sudo -n` is still denied (interactive password), so anything genuinely needing root still goes through the user.
  - **The only step that needs the user:** `sudo -u hurlab git -C /home/hurlab/PROJECTS/research-pdf-renamer pull origin main`. The deploy dir is `hurlab:hurlab` and group-writable, and `juhur` is in the `hurlab` group — so juhur *can* write there, but the directory has **no setgid bit**, so files git recreates as juhur would land `juhur:juhur` and silently strip hurlab's group-write, breaking future hurlab-run pulls. Pulling as `hurlab` is what keeps ownership clean. (Verified 2026-08-19: after the user's pull, `backend/*` remained `-rw-rw-r-- hurlab hurlab`.)
  - `juhur` can reach the GitHub remote read-only on its own (`git ls-remote` succeeds; credential helper `store` + `gh` logged in as `windysky`), so the agent can always *verify* what the remote holds without the user.
  - Never use `! sudo` (does not work in Claude Code CLI).
- **SSH gotcha:** the `Hurlab` ssh alias resolves to bare hostname `hurlab`, which **does not resolve from the WSL2 dev box** (`ssh: Could not resolve hostname hurlab`). Use `ssh juhur@hurlab.med.und.edu` (FQDN resolves to 134.129.167.14). Also note `git -C <deploy dir>` from `juhur` needs `-c safe.directory=<dir>` (dubious-ownership guard) for read-only inspection.
- **Live deployment:** v0.4.8 at https://hurlab.med.und.edu/pdf-renamer/ via `docker-compose.override.yml`. HTTPS works (the recurring outage was root-caused to a stray iptables `:443→:8080` REDIRECT in `/etc/ufw/before.rules` + `rules.v4` and durably fixed May 2026 — see wiki `concept/hurlab-https-outage`).
- **Deploy scripts on server** (`/home/juhur/tmp/` on hurlab.med.und.edu, written there over `ssh juhur@hurlab.med.und.edu`): `pdf_deploy_v0.4.11.sh` is the **current preferred pattern** (see the CORRECTED 2026-09-21 deploy how-to below) — one full script covering pull+build+recreate+verify, run once by the user with `sudo`. Older `pdf_deploy.sh` (from the pre-2026-09-21 two-actor split) still exists but wraps docker calls in unneeded `sudo`; superseded. Other one-off diagnostics: `pdf_live3.sh` (in-container pipeline replay with `PYTHONPATH=/app`), `llm_probe.sh` (unrun — measures LLM blank-rate vs token budget/temperature).
- **LLM backend:** Provider=`nebula-und`, model=`gpt-5.6-luna` (since 2026-12-08), gateway URL saved in the DB; key from `NEBULA_UND_API_KEY` in `/home/hurlab/PROJECTS/research-pdf-renamer/.env` (never read or print it — check presence only; **env changes need `docker compose up -d --force-recreate pdf-renamer`**, and a key added after the deploy script ran is not loaded until then). Fallbacks stored per provider: LM Studio `openai/gpt-oss-20b` (spark-562c), Ollama `llama3.2:3b`.

---

### ⚠️ CRITICAL: How to Build and Deploy on This Server

`docker-compose.override.yml` (gitignored, server-local) pins the image to:
```
ghcr.io/ctr-transcend/research-pdf-renamer:latest
```
This means Docker Compose **always** uses that tag, not a generic local build tag.
**If you build with any other tag, the container will NOT use your changes.**

#### Step 1 — Build (always target the GHCR tag directly):
```bash
newgrp docker <<'EOF'
docker build --no-cache --network=host \
  -t ghcr.io/ctr-transcend/research-pdf-renamer:latest \
  .
EOF
```
> Use `--no-cache` whenever source files changed. Without it, Docker may serve stale layers.

#### Step 2 — Restart the container:
```bash
newgrp docker <<'EOF'
docker compose up -d --force-recreate pdf-renamer
EOF
```
> `--force-recreate` is required. Plain `docker compose up -d` will reuse the running container and ignore the new image.

#### Step 3 — Verify the new code is live:
```bash
newgrp docker <<'EOF'
docker exec research-pdf-renamer-pdf-renamer-1 python3 -c "
from backend.version import __version__; print('version:', __version__)
"
EOF
```

#### To also push to GHCR (optional, for versioned releases):
```bash
newgrp docker <<'EOF'
docker tag ghcr.io/ctr-transcend/research-pdf-renamer:latest \
           ghcr.io/ctr-transcend/research-pdf-renamer:0.4.0
docker push ghcr.io/ctr-transcend/research-pdf-renamer:latest
docker push ghcr.io/ctr-transcend/research-pdf-renamer:0.4.0
EOF
```

---

- **Admin credentials (live DB):** `junguk.hur@med.und.edu` / `FIctmidYcpPwlVJy` (reset 2026-04-27; admin should change). `admin@local` password unknown — was changed via UI on 2026-04-08.
- **Key config files:** `.env` (gitignored — APPLICATION_ROOT=/pdf-renamer, LLM settings, OPENAI_COMPATIBLE_API_URL, OPENAI_COMPATIBLE_API_KEY=lm-studio, MAX_CONTENT_LENGTH is commented out → app uses the 500MB code default. Optionally add JWT_SECRET_KEY=<new random hex> to silence the startup warning.), `docker-compose.override.yml` (gitignored — pins image to `ghcr.io/ctr-transcend/research-pdf-renamer:latest`), Nginx at `/etc/nginx/sites-enabled/hurlab.med.und.edu.conf` (HSTS active, client_max_body_size 500M, proxy_read_timeout 600, proxy_buffering off).
- **Test users in DB:** `admin@local` (admin), `junguk.hur@med.und.edu` (admin).
- **Resuming:** the next session can simply say **"resume"** — the saved prompt in `NEXT_SESSION.md` (project root, machine-local/untracked; surfaced by the ⭐ pointer in Claude Code auto-memory) drives it. The agent reads it, summarizes in one line, **confirms before executing**, and verifies each precondition mechanically. No paste block needed.
- **Recommended next actions (in priority order):**
  0. **Confirm v0.4.10 on real PDFs (user)** — upload the MFS-MUnet paper and one no-tool paper. Expect `Li-Feng_2026_Pattern-Recognition_MFS-MUnet-<keywords>.pdf` and an unchanged no-tool name. If a tool name is missed, send the filename you got — widen the shape test in `extract_tool_name_from_title()`, do NOT loosen the `_NOT_A_TOOL` stop-list.
  0b. **Confirm v0.4.11 from the browser UI (user)** — log in as an approved user, upload a PDF between 50MB and 100MB. Expect it to be accepted now (it would have been rejected before this session). Also confirm an anonymous/unapproved 60MB upload is still rejected.
  1. **(Optional) LLM keyword reliability** — if blank-extraction keyword loss becomes annoying, run `/home/juhur/tmp/llm_probe.sh` to measure the blank-rate and test whether higher `max_tokens` (line ~551 `max(2000, context_window//3)` in `llm_service.py`), a small first-attempt temperature, or recovering `reasoning_content` when `content` is a blank-fields object makes gpt-oss-20b reliably populate keywords. The deterministic author fallback already guarantees the author.
  2. **Multi-folder / batch>30 smoke test (user)** — still unconfirmed from v0.4.5.
  3. **GHCR re-login** on the server (`docker login ghcr.io`) so versioned images archive again (push currently 401s; non-fatal — prod runs from locally-built `:latest`).
  4. **Large-batch hardening** (only if pushing big batches): widen the temp sweeper window / make cleanup job-aware so a >30-min job isn't clipped (see Risks).
  5. **Tests (priority raised)** — the single highest-value test is a golden-file case running the FULL rename pipeline (`build_filename` + `_truncate_keywords`) over metadata whose keywords contain a multi-word phrase; that one fixture would have caught the v0.4.9 regression. Then `PaperMetadata` tolerance, `extract_tool_name_from_title` (incl. the 4 stop-list guards), `extract_pdf_metadata_fields`, `extract_author_from_text`, `_process_files_background`. Constraint: pytest cannot collect in the dev tree — run in-container, OR install Flask+deps locally (see Outstanding Work — this would also eliminate the recurring `SKIP_MOAI_PRECOMMIT=1` bypass need on every commit).
  6. **v0.5.0 architecture** — Redis-backed jobs, async LLM I/O, LLMService split per-provider.
  7. **Watch for the MoAI template refresh regression a 3rd time** — check `git status --short` and `.gitignore` for the dropped `tmp/`/`!logs/PROJECT_LOG_*.md` rules at session start (2 occurrences so far: 2026-08-19, 2026-09-21).
- **Deploy how-to (CORRECTED 2026-09-21 — supersedes the two-actor split; user's stated preference this session):** edit locally → commit/push → **one full script, one privileged actor**:
  1. **Agent** writes a self-contained deploy script to `/home/juhur/tmp/` on the server (over `ssh juhur@hurlab.med.und.edu`) covering: `sudo -u hurlab git pull` → `docker build --no-cache --network=host -t ghcr.io/ctr-transcend/research-pdf-renamer:latest .` (as hurlab) → `docker compose up -d --force-recreate pdf-renamer` (as hurlab) → version/health check, all logged to a `.log` file next to the script. Running every step as `hurlab` (not just the pull) also avoids the ownership-drift the 2026-08-19 session hit (a plain `git fetch` as `juhur` left stray `juhur`-owned files under `.git`).
  2. **User** runs it once: `sudo bash /home/juhur/tmp/<script>.sh`.
  3. **Agent** reads the log over SSH (`ssh juhur@hurlab.med.und.edu "cat /home/juhur/tmp/<script>.log"`) and independently verifies — version/health from the log, PLUS an in-container behavior check exercising the actual change (not just a version-string check). Never trust a pasted terminal tail as the verification; read the log and re-derive the check yourself.
  - **Why this replaced the 2026-08-19 two-actor split**: the user explicitly asked for this pattern this session (one full sudo-run script > a `git pull`-only step + agent doing the rest unprivileged). Cross-session-messaged **AURORA** (the session deploying `ignet.org`) for comparison: their established pattern is close in shape (write → operator-run → verify) but goes one step further — the deploy script itself is **committed and reviewed in the target repo** (`deploy/ignet/*.sh`), not freshly authored to a scratch dir each session; the operator's one action is `git pull --ff-only && bash deploy/ignet/<script>.sh`. Not adopted here (not asked for; this repo's convention is a scratch script in `/home/juhur/tmp/`) — see wiki `concept/operator-run-deploy-scripts-belong-in-the-repo` if this repo's convention ever changes.
  - The pytest pre-commit quality gate blocks on **every** commit in this dev tree (Flask isn't installed locally — only in the Docker image, a pre-existing gap). `git commit --no-verify` is itself refused by a MoAI-specific check; the documented bypass is `SKIP_MOAI_PRECOMMIT=1 git commit -m "..."`. Confirm with the user before using it (this session: yes, recommended, since py_compile/node --check already covers the actually-changed code).
  - Note: the build emits a harmless `failed to read current commit information` warning (git dubious-ownership from the build context) — cosmetic, not a failure.
  - `--no-cache` and `--force-recreate` remain mandatory (see the CRITICAL build section above); the override pins the image to the GHCR `:latest` tag.
- **Last updated (older entry, kept for history):** 2026-09-21 21:56 CDT (v0.4.11: 100MB per-file cap for approved registered users, deployed + independently verified; deploy workflow changed to one full sudo-run script per user's stated preference; MoAI template-refresh gitignore regression recurred + resolved a 2nd time)
