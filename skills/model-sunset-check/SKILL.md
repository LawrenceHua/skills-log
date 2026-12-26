---
name: model-sunset-check
description: Audit the live deployed commit of a codebase against official AI provider model-retirement tables, classify every reference, check live logs for secret-configured models, handle breaking request-shape changes, and prove each migrated caller at the HTTP transport layer.
---

# Model sunset check

AI providers retire model IDs on published dates. When a model is switched off, the code keeps calling it, the provider returns `404` or `model_not_found`, and fallback logic often swallows the error while uptime monitors stay green. This method reads current provider deprecation tables, finds every real caller on the deployed commit, surfaces breaking parameter and format changes that break naive search-and-replace, and proves the migration before deployment.

## 1. Check current provider deprecation tables first

Never rely on memory or stale notes for retirement dates — providers regularly extend or move shutdown dates and change recommended replacements. Check each provider's official deprecations page (OpenAI, Anthropic, Google, and any audio/video/specialized model vendors you use) for models already retired or retiring within your planning window (for example, the next 120 days).

## 2. Scan the live deployed commit, not your working copy

Identify the exact commit currently running in production (from the service's version/health endpoint or deployment metadata) and scan committed files at that commit — not an unpushed working tree and not `.env` files.

- If your clone is partial, fetch the target commit's objects before scanning. Scan submodules as separate repositories, and note any skipped files, binary assets, or Git LFS pointers explicitly as `NOT READ` — never treat an incomplete scan as clean.
- Exclude directories outside your scope explicitly rather than silently skipping them.
- In scan reports, print file path, line number, and model identifier rather than raw source lines that might contain adjacent secrets.

## 3. Classify every hit and find invisible callers

Do not treat every string match as an active call. Classify each occurrence:

| Classification | Meaning | Action |
| --- | --- | --- |
| `asks` | Passed to a client call, config default, or constant used for requests | Must trace and migrate |
| `listed` | Inside a list or array | Check whether it is a fallback chain (active) or a list of allowed/retired IDs (inert) |
| `named` | A comparison, pricing-table key, type definition, or short ambiguous token | Quick check; do not blindly replace |
| `only mentioned` | Comments, prose, or documentation | Quick glance for stale instructions |
| `not judged` | Tests, fixtures, data files, prompt templates, or batch configs | Inspect templates and batch files — some actively dispatch requests |
| `[own client]` | Constructs its own SDK/HTTP client instead of using a shared wrapper | **Start here** — a translation map in a shared client will not protect it |
| `name-branched` | Code branching on model name (such as `model.startswith(...)`) | Update branches or the new model will take the wrong path |
| `config-overridden` | Model set in deployment config (`fly.toml`, `vercel.json`, k8s manifests) | Deployed config beats code defaults; hosted secrets beat both |

If a shared client wrapper already translates deprecated model names centrally, its callers are covered only for the names that wrapper maps — every `[own client]` file and unmapped name still requires direct migration.

### Check what static code scans cannot see

Static scans miss four common sources of breakage:

1. **Hosted secrets and provider dashboards:** Environment variables set only in the hosting dashboard override code defaults silently. Check live service logs to see which model IDs are actually answering today.
2. **Dynamically assembled model names** or IDs stored in a database.
3. **Fine-tuned models:** A fine-tuned model retires when its base model retires, and no drop-in successor inherits its custom name.
4. **Retired endpoints or features** (such as legacy audio translation endpoints or retired fine-tuning jobs) that fail even when no deprecated model name appears in code.

## 4. Sort findings by real user impact

For every `asks` or active `listed` hit, trace backwards from the file to the route, the UI action, or the scheduled job:

1. Can a user reach this path today?
2. What do they see when the provider returns `404` — a visible error, or a silent degraded fallback?
3. Does a failed call still decrement a user's free or daily quota?

Prioritize in order: **visible user errors -> silent degraded fallbacks -> background jobs/emails -> unreachable or closed products**. Leave genuinely unreachable or retired features untouched and document that you verified no route or job calls them.

## 5. Check breaking request-shape changes before editing

Swapping the model string alone frequently breaks requests. Read the successor model's current API documentation on the day you migrate and audit every caller for:

- **Token and sampling parameter changes:** Token-limit parameters (`max_tokens` vs `max_completion_tokens`), temperature/top-p restrictions on reasoning models, and reasoning-effort values that newer models reject with `400`.
- **Structured output changes:** Legacy JSON modes (`json_object`) replaced by explicit `json_schema` contracts.
- **Modality and response-format changes:** Speech endpoints changing output formats (`json` vs `text`/`srt`/`verbose_json`), language parameters, or dropping word-level timestamps; image endpoints returning base64 instead of URLs or changing pricing sharply at the same quality label.
- **Shared-client timeout and retry mismatches:** Moving an `[own client]` caller onto a shared wrapper can silently tighten its timeout or change retry behavior. Verify timeout budgets against expected output length.
- **Name-dependent logic:** Prefix checks (`startswith`), pricing tables, token estimators, and rate-limit weights that key on the old model name.
- **Production environment overrides:** Update or translate deployed environment variables so `FAST_MODEL=<old-model>` in production does not override the new code default.
- **Rollback traps:** Confirm that your documented rollback model is not retiring on the same date.
- **SDK automatic retries:** Many SDKs retry failed calls automatically (often twice), turning one quota-counted user call into three paid provider attempts. Either set `maxRetries: 0` / `max_retries=0` or count each attempt.

If the successor model's quality has not yet been measured on your task, use a **date-gated cutover** (keep the current model until the final day, switch automatically on the retirement date) and state clearly in the pull request that successor quality is unmeasured.

## 6. Prove the migration at the HTTP transport layer

Do not stop at testing a name-mapping helper; verify the exact bytes leaving every migrated caller:

1. **Intercept the HTTP transport (`fetch` or client transport)** and run each affected handler end to end. Assert the full outgoing request payload: model name, token-limit field, sampling/reasoning fields, response format, size/quality, and headers.
2. **Test date-gated switches with a fake clock** (replacing the clock rather than mocking your own helper) on both the day before and the day of cutover, across **every mode** of the caller.
3. **Test slow responses** with a fake clock to verify that moving to a shared client did not introduce premature timeouts.
4. **Run a mutation check:** Revert each migrated change once on purpose and confirm the test suite turns red, while an untouched control stays green.
5. **Re-scan the new commit** and confirm every targeted `[own client]` and active `asks` hit is gone.
6. Mark the change `CODE-SHIPPED-NOT-VERIFIED` until one real request succeeds against the live deployed endpoint.

## Never

- Never treat "no errors in the logs" as proof a model still works — fallback paths routinely swallow `404`s.
- Never blindly search-and-replace model strings across a repo; pricing tables, comparisons, and pinned historical fixtures mean different things.
- Never make paid live test calls, mutate production environment variables, or deploy without explicit approval.
- Never report a partial scan with unreadable files or missing clone objects as an all-clear.
- Never trust memorized deprecation dates; check the provider's current table on the day of the audit.

## When to use

- When a provider announces a model deprecation or retirement date.
- When an AI feature suddenly returns `model_not_found` or silently starts showing fallback output.
- Before a release that relies on third-party AI APIs, or as a periodic check across active repositories.

## How to use

1. Copy the `model-sunset-check` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the model-sunset-check skill on this repo at the currently deployed commit and list every active caller of models retiring in the next 120 days."
   - "Use model-sunset-check to migrate these deprecated model calls, check for breaking request-shape changes, and add transport-level tests."
