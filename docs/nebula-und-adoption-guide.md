# Adopting the NebulaUND (UND AI gateway) LLM endpoint — guide for another project

Written 2026-12-08 from the research-pdf-renamer session that added NebulaUND (v0.4.12 → v0.4.16, live in production).
Audience: a Claude/Codex session in **`~/PROJECTS/80_UND/AI-compliance-checker/`** that should apply the same change there.
Read the whole file before touching code. Section 8 is specific to AI-compliance-checker; everything else is what was done and measured in research-pdf-renamer.

---

## 0. Non-negotiable rules (from the owner)

1. **Never disclose the key.** Do not print, cat, grep-with-output, echo, log, commit, or paste `NEBULA_UND_API_KEY` or any `.env` value. Check **presence only** (e.g. `print(bool(os.environ.get("NEBULA_UND_API_KEY","").strip()))`). When you run commands whose output could contain it, pipe through a masker such as `sed -E 's/[A-Za-z0-9]{32,}/<masked>/g'`.
2. Showing **only the last 4 characters** is allowed (the owner wants to tell keys apart when rotating). Format used: `"*" * 10 + key[-4:]`, and only when `len(key) > 8`.
3. **The owner puts the key into the server `.env` themselves.** The agent never writes it. Do not accept the key from the browser either (see §4).
4. **Copy NDResHub's working behavior, whole.** NDResHub already works against this gateway. The owner had to say twice "NDResHub already works, just do what it does" — see §6 for what went wrong when only part of it was copied.
5. The owner runs `sudo` steps in a plain SSH terminal; the agent verifies afterwards over `ssh juhur@hurlab.med.und.edu` (full DNS — the bare `hurlab` alias does not resolve from the WSL dev box).

---

## 1. Gateway facts (measured 2026-12-08 from the renamer's production container)

| Item | Value |
|---|---|
| Base URL | `https://apim-n1ai-usc-66984f532.azure-api.net/openai/v1` |
| Model / deployment | `gpt-5.6-luna` (response reports `gpt-5.6-luna-2026-07-09`) |
| Chat endpoint | `POST {base}/chat/completions` |
| Auth | key in the **`api-key`** header. NDResHub sends both `api-key` and `Authorization: Bearer <key>`; do the same. Bearer alone is rejected. |
| Output limit | **`max_completion_tokens`** (4096 works; 32768 → HTTP 400). Do not send `max_tokens`. |
| Temperature | **Do not send `temperature`** — the model only accepts the default. |
| Model listing | **Refused on every route**: `GET /openai/v1/models` 403, `/openai/models?api-version=…` 403, `/openai/deployments?api-version=…` 404, `/models` 404. There is no way to fetch a model list. |
| Error codes | wrong key → **401**; valid key + unknown deployment name → **403** (not 404); success → 200 |
| Latency | ~2.4 s for a short metadata-extraction prompt |

Where the URL and model came from: NDResHub's own settings store (not its repo), read **without the key**:

```bash
ssh juhur@hurlab.med.und.edu 'docker exec ndreshub-backend-1 python -c "
from app.core.config import get_settings
from app.core.db import get_session_factory
from app.admin.settings_store import resolve_setting
s=get_settings(); f=get_session_factory()
with f() as db:
    for k in (\"llm_api_url\",\"llm_model\"):
        print(k, \"=\", resolve_setting(db, k, s))
"'
```

Never add `llm_api_key` to that loop. NDResHub's request code is `~/PROJECTS/80_UND/NDResHub/backend/app/llm/research_question.py`.

Re-measure the error codes from your own host before relying on them; a gateway policy can change.

---

## 2. Request shape (the core of the change)

What research-pdf-renamer sends (`backend/services/llm_service.py`):

```python
NEBULA_UND_MAX_COMPLETION_TOKENS = 4096

headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
if provider == "nebula-und":
    headers["api-key"] = api_key            # Azure APIM reads this one

payload = {"model": model, "messages": [...]}
if provider == "nebula-und":
    payload["max_completion_tokens"] = NEBULA_UND_MAX_COMPLETION_TOKENS
    # no temperature, no max_tokens
else:
    payload["temperature"] = temperature
    payload["max_tokens"] = max_tokens

POST f"{base_url}/chat/completions"         # base_url ends in /openai/v1
```

Verified by capturing the real request with a fake HTTP client: URL ended `/openai/v1/chat/completions`; headers carried `Authorization`, `Content-Type`, `api-key`; body keys were exactly `max_completion_tokens`, `messages`, `model`. The other providers' bodies and headers were byte-for-byte unchanged.

---

## 3. Design decisions that worked

1. **A separate provider (`nebula-und`), not a patch to the generic OpenAI-compatible provider.** The existing local LLM (LM Studio) path stayed untouched and the owner could switch back at any time.
2. **Key from env only**: `NEBULA_UND_API_KEY`. If it is missing, log a warning (not the value) and let requests fail with an auth error rather than crashing startup.
3. **Its own URL setting** (`nebula_und_url` in the renamer's DB; env fallback `NEBULA_UND_API_URL`). Bug found on the way: an unknown provider fell back to the Ollama URL key, so saving NebulaUND's URL would have **overwritten the local LLM URL**. Check your settings code for the same fallback.
4. **URL validator**: the SSRF allowlist rejected paths ending in `/openai/v1`. Added a narrow rule: `re.fullmatch(r"(/[A-Za-z0-9._-]+)*/openai(/v1)?", path)`.
5. **Each provider remembers its own model.** Saving also stores `llm_model:<provider>`; switching providers pre-selects that provider's last model. Before this, one shared `llm_model` value meant switching to NebulaUND erased the LM Studio model.
6. **Admin UI for NebulaUND** — the final form, after the mistakes in §6:
   - URL input with help text "Base URL ending in /openai/v1. The gateway does not list models: enter the model name below and click Save."
   - Model is a **text input pre-filled with `gpt-5.6-luna`** (no dropdown — there is no list).
   - **No "Fetch Models" button** for NebulaUND (hidden), because every list route is refused.
   - No key input. The key status line shows `**********abcd` (last 4) and says "set NEBULA_UND_API_KEY in the server .env".
7. **A "Test Saved Settings" button** next to Save (owner request): `POST /api/admin/llm-test`, admin-only. It runs **one real extraction** on a built-in sample text with the **saved** provider/model/URL, through the **same service path the real feature uses**, and reports `provider / model / elapsed / result` (here, the suggested filename) or, on failure, only the error category — never request details or the key. Measured: `gpt-5.6-luna` → 200 in 2.4 s; unknown deployment → 400 `api_error`.
8. **Connection-test status mapping** (if you keep a pre-save probe): send a one-line chat completion (`max_completion_tokens: 16`, no temperature) and map 200 → OK, **401 → key problem**, **403 → model/deployment name refused (key accepted)**, 400/404 → model or URL path problem.

---

## 4. Key handling details

- The key reaches the app **only** through the process environment. In the renamer that is Docker `env_file: .env`; the owner added `NEBULA_UND_API_KEY=…` to `/home/hurlab/PROJECTS/research-pdf-renamer/.env`.
- **An env change is only seen by a newly started process.** In the renamer, the owner added the key one minute after the deploy script had started the container, so the container said `NOT set`; `docker compose up -d --force-recreate pdf-renamer` fixed it. Rule: add the key **before** the deploy/restart, or restart again afterwards.
- The renamer's connection test **ignores any key sent from the browser** and reads the env key on the server.
- Presence checks used: in the deploy script, a regex grep on `.env` that prints only `set` / `NOT set`; in the container, `bool(os.environ.get(...).strip())`.

---

## 5. Deploy practice that worked

- One deploy script per version, written to `/home/juhur/tmp/` on the server, checked with `bash -n`, non-sudo lines rehearsed on the host, sha256 compared on both sides, reviewed by a read-only agent. The reviewer found three **false-success** paths that were then fixed: the health wait must fail when unhealthy, `curl -f` must be used on both the local and the public health URL, and the live version must be asserted.
- The script never prints secrets: `.env` parse checks run with output suppressed, the key check prints only `set`/`NOT set`.
- The owner runs `sudo bash /home/juhur/tmp/<script>.sh` in a plain SSH terminal (not via `!` or a Claude session — sudo needs a password). The agent then reads the log and verifies independently: version, health, key presence, saved provider/model.

---

## 6. Mistakes made — avoid them

1. **Copying only the request shape, not the whole interaction.** The renamer's admin "Fetch Models" button called `GET /models`, which NDResHub never calls. The gateway answers 403, so a **valid key looked rejected**. Then a "type the model first" check made the button fail when the model field was empty (the usual flow is fetch first, then pick). Then the button's generic branch produced "Could not connect to the server". Three rounds of owner feedback for something NDResHub never had. **Fix that stuck: no list button for NebulaUND, model field pre-filled, a test that uses the real call.**
2. **Assuming 403 means a bad key.** Measured: an unknown deployment name also gets 403. Only 401 means the key.
3. **Testing in a throwaway container with `docker run` but no `-i`** while piping the script on stdin — the test printed nothing. Mount a script file instead, and treat empty output as a failure, not a pass.

---

## 7. Verification checklist (what to run, in order)

1. Compile / lint the changed backend files; syntax-check the admin page's inline JS (`node --check` on the extracted `<script>` blocks).
2. Unit-level: capture the outgoing request with a fake client → `api-key` + `Authorization` headers, `max_completion_tokens`, no `temperature`/`max_tokens`; other providers unchanged.
3. Leak check: run with a dummy key and grep all output for it → 0 lines.
4. From the **target's own host/container**, with the real key (presence-only): DNS resolves the gateway host; a one-line chat completion returns 200.
5. Probe outcomes: good model → 200; wrong model → 403 message; wrong key (override env in a throwaway process) → 401 message.
6. After deploy: version/health, key presence, saved provider/model, then **one real request through the real feature path** (in the renamer: a sample paper → correct title/author/year/journal).
7. Owner checks the admin page in a browser and runs one real document.

---

## 8. Notes for AI-compliance-checker (read from its code on 2026-12-08 — verify before relying on them)

These are observations from reading files, not tested facts.

- **LLM layer**: `backend/app/services/llm_client.py` defines `LLMClient` adapters (`LocalOllamaClient`, `AnthropicClient`, `OpenAIClient`, `OpenAICompatibleClient`); `backend/app/services/llm_factory.py:get_llm_client()` picks one from `settings.LLM_PROVIDER` (`local` / `anthropic` / `openai` / `openai-compatible`). Natural fit: add a `NebulaUNDClient` + a `"nebula-und"` branch, leaving `openai-compatible` alone.
- **`OpenAICompatibleClient` uses langchain `ChatOpenAI`**, which sends Bearer only. For NebulaUND you need the `api-key` header (e.g. `default_headers={"api-key": key}`), `max_completion_tokens` instead of `max_tokens`, and **no temperature**. Whether the installed `langchain-openai` version sends a default `temperature`, and which parameter name it uses for the token limit, must be **checked by capturing the actual request** (§7 step 2) — do not assume. A plain `httpx` POST in the new client (as the renamer does) avoids that uncertainty entirely.
- **Config is `.env`-based** (`backend/app/core/config.py` Settings; `.env.example` has `LLM_PROVIDER`, `OPENAI_COMPATIBLE_*`, etc.). The service runs under systemd (`ai-compliance-checker.service`, `EnvironmentFile=/home/hurlab/PROJECTS/AI-compliance-checker/.env`, uvicorn). So an env change needs a **service restart**; check whether the admin save path's "reload Settings" also re-reads keys the process got from `EnvironmentFile`.
- **Admin LLM page already exists**: `backend/app/api/admin/llm.py` has `POST /test` (builds transient settings from the form, sends "Reply with the single word OK…", returns latency/model) and `POST /config` (writes allowed keys to `.env`, then reloads). Its per-provider env keys are already preserved when switching, so §3.5 may already be covered — confirm.
  - **Owner decision needed:** `/config` writes API keys coming from the browser into `.env` (`_ALLOWED_ENV_KEYS`). The renamer's rule for NebulaUND is "key only by the owner in the server `.env`, never from the browser". Do not add `NEBULA_UND_API_KEY` to `_ALLOWED_ENV_KEYS` without asking the owner.
  - `/test` returns `f"{type(exc).__name__}: {exc}"` to the browser. Make sure no exception text for the NebulaUND client can contain the key or full request headers.
  - Frontend: `frontend/static/admin/llm.js` (70 lines). If it has a model-list fetch, hide it for NebulaUND and pre-fill `gpt-5.6-luna` (§3.6).
- Same server as the renamer and NDResHub (hurlab.med.und.edu), so gateway reachability from that host is already proven (renamer container: DNS ok, chat 200). A systemd service on the host may use a different network path than Docker — re-check from the service's own environment.

---

## 9. Reference — the research-pdf-renamer commits

| Commit | Version | What |
|---|---|---|
| `16460d6` | 0.4.12 | `nebula-und` provider: headers, payload, env key, own URL setting, validator, admin UI |
| `164c6b5` | 0.4.13 | connection test = tiny chat completion; per-provider model memory |
| `f6cf6d5` | 0.4.13 | 403 → model/deployment message (measured) |
| `66442e8` | 0.4.14 | model field pre-filled with `gpt-5.6-luna` |
| `2aeec0f` | 0.4.15 | Fetch Models hidden for NebulaUND |
| `4ce6b1e` | 0.4.16 | **Test Saved Settings** button → `POST /api/admin/llm-test` |

Files: `backend/services/llm_service.py`, `backend/routes/admin.py`, `backend/models/settings.py`, `backend/utils/validators.py`, `backend/config.py`, `frontend/templates/admin.html`, `.env.example`, `docs/deployment.md`. Repo: `~/PROJECTS/10_apps/research-pdf-renamer` (`git show <commit>` for exact diffs).

Wiki page with the same lesson: `~/PROJECTS/wiki/concept/an-azure-apim-llm-gateway-needs-the-reference-apps-whole-interaction-not-just-its-request-shape.md`.

---

## 10. Suggested order for the AI-compliance-checker session

1. Read this file, then that repo's `PROJECT_HANDOFF.md`; reconcile with git.
2. Read NDResHub `research_question.py` (request) and the renamer commits above (`git -C ~/PROJECTS/10_apps/research-pdf-renamer show 16460d6 4ce6b1e`).
3. Propose the plan to the owner (new `nebula-und` client + factory branch, admin UI changes, key policy for `/config`, test button) and get approval.
4. Implement, then run §7 steps 1–5.
5. Write a deploy/restart script per §5; the owner adds the key to `.env` **before** running it.
6. Verify (§7 step 6), then ask the owner for the browser + real-document check.
