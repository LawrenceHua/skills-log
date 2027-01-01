# Skills Log

Every Sunday, 10 genuinely useful skills from my day-to-day AI-agent
workflow, generalized for anyone to use.

These aren't marketing blurbs — each `SKILL.md` is a working methodology
you can drop straight into an AI coding assistant that supports the
[Claude Code Agent Skills](https://docs.claude.com/en/docs/claude-code)
format (plain Markdown with a small YAML frontmatter header). If your tool
doesn't support skills natively, the files are still plain Markdown, so you
can paste one directly into a chat as context and ask the assistant to
follow it.

## Quick start

1. **Clone this repo:**
   ```bash
   git clone https://github.com/LawrenceHua/skills-log.git
   ```
2. **Copy the skill(s) you want** into your assistant's skills directory:
   - Personal, available in every project: `~/.claude/skills/<skill-name>/`
   - Project-scoped, shared via version control: `<your-project>/.claude/skills/<skill-name>/`
   ```bash
   cp -r skills-log/skills/expert-fanout ~/.claude/skills/
   ```
3. **Restart or refresh your session** so it picks up the new skill.
4. **Invoke it** by asking directly in natural language ("use the
   expert-fanout skill to review this"), or via a named slash command where
   your tool supports it (e.g. `/expert-fanout`).

No skill here needs private infrastructure, an API key, or a specific
company's tooling to work — every methodology is self-contained. A few
(`offload`, `production-gauntlet`) mention plugging in a secondary
backend or reviewer; any capable second tool you have works.

**Skills are plain Markdown**, so they also work as pasted context in other
tools: if your assistant doesn't have a native skills system, just paste
the relevant `SKILL.md` into the conversation and say "follow this
methodology."

## December 30, 2026: streaming encrypted cloud tiering, split-brain-safe failover, deliverable SLO audits and binary SHA parity

| Skill | What it does | Use it for |
| --- | --- | --- |
| [`streaming-encrypted-cloud-tiering`](skills/streaming-encrypted-cloud-tiering/SKILL.md) | Reclaims allowlisted regenerable caches first, streams copy-on-write snapshot-screened cold directories straight to encrypted cloud storage with zero local staging, promotes `.partial` uploads manifest-first and hydrates verified copies on demand | Offloading large cold directories to encrypted cloud storage on a low-disk machine without filling the root volume or losing integrity checks |
| [`split-brain-safe-cloud-failover`](skills/split-brain-safe-cloud-failover/SKILL.md) | Routes local automations across five tiers with a real Compare-and-Swap lease authority, HMAC-signed hold mirrors, zero-HTTP scale-to-zero workers, primary reconnection quiescing and strict non-retry on `UNKNOWN` outward effects | Keeping unattended automations resilient to workstation outages without split-brain double execution, stale halt bypasses or error-to-paid escalation |
| [`deliverable-slo-wiring-audit`](skills/deliverable-slo-wiring-audit/SKILL.md) | Classifies HTTP endpoints, scheduled jobs, multi-CLI MCP configs, local indexes and output pipelines into four strict SLO states at zero LLM cost with passwd-anchored boundary checks and all-age open-gate scanning | Catching dead secondary-CLI MCP configs, log-redirection mismatches, stale downstream artifacts and aged-out open approval gates behind green dashboards |
| [`binary-sha-parity-atomic-app-sync`](skills/binary-sha-parity-atomic-app-sync/SKILL.md) | Embeds a clean-tree-only `BUILD_GIT_SHA` sentinel in compiled desktop binaries, builds pre-commit `git bundle` releases inside an ephemeral remote disk image before advancing `main`, fast-mirrors verified bundles and defers relaunch during active playback | Keeping a native desktop app and local backend at exact commit parity across machines without dirty build stamps, behind-window lag or disruptive restarts |

## December 29, 2026: review convergence, disjoint fan-out, PR supersession, refusal-storm breakers, truth APIs, skill optimization and design-pattern promotion

| Skill | What it does | Use it for |
| --- | --- | --- |
| [`severity-tiered-review-convergence`](skills/severity-tiered-review-convergence/SKILL.md) | Freezes acceptance criteria before round 1, separates hard P0/P1 blockers from P2/P3 residual debt after round 3, caps reviews at 3 full + 2 delta rounds and enforces ten anti-gaming controls | Ending runaway multi-model review loops without letting builders downgrade real bugs or ship on an expired round count |
| [`disjoint-subagent-fanout-contract`](skills/disjoint-subagent-fanout-contract/SKILL.md) | Freezes shared interfaces, test hooks and an acyclic lock order before parallel dispatch, enforces canonical write-set disjointness, keeps shared wiring with one integrator and runs cross-helper lifecycle tests | Splitting multi-module changes across parallel agent worktrees without merge collisions, broken contracts or mid-flight concurrency bugs |
| [`superseded-pr-premerge-check`](skills/superseded-pr-premerge-check/SKILL.md) | Audits the full open PR queue with `git merge-tree --write-tree`, preserves unique hunks and commit ancestry, checks sibling conflicts and near-term expiries, pins `--match-head-commit` and checks live bytes against git | Merging branches in multi-agent repos with overlapping open PRs without losing unique fixes or shipping deployed drift |
| [`refusal-storm-circuit-breaker`](skills/refusal-storm-circuit-breaker/SKILL.md) | Writes two-phase requested-vs-observed receipts, separates quota/config/transient circuit states, coalesces blocked demand, fences half-open probes and flags refusal storms and model-attribution gaps | Stopping quota-exhausted or misconfigured model backends from generating thousands of refused runs and corrupting audit telemetry |
| [`bounded-agent-truth-api`](skills/bounded-agent-truth-api/SKILL.md) | Exposes one read-only, loopback-pinned, scope-fenced `< 12 KB` status and artifact contract over HTTP, CLI and MCP with `as_of` freshness stamps, redaction counts and honest tri-state health | Giving multiple agents fast shared orientation without dumping raw dashboard payloads or leaking restricted scopes |
| [`text-space-skill-optimization`](skills/text-space-skill-optimization/SKILL.md) | Stages skill edits off live paths with step-size clipping, a rejected-edit buffer, a 3-way train/val/sealed-test split, Pareto selection, offline friction consolidation and corpus annealing | Improving agent `SKILL.md` files and routing accuracy without prompt drift, validation overfitting or broken YAML frontmatter |
| [`verified-design-pattern-promotion`](skills/verified-design-pattern-promotion/SKILL.md) | Taps before/after artifact hashes, attaches witness evidence manifests for non-static checks, replays the before baseline, requires cross-family lift and deduplicates promoted rules by four-field hash | Turning proven UI and UX upgrades into a compounding reusable craft library instead of saving unverified design opinions |

## December 28, 2026: privacy-policy code audits, Colab GPU burst guards and founder readiness scorecards

| Skill | What it does | Use it for |
| --- | --- | --- |
| [`privacy-policy-recipient-audit`](skills/privacy-policy-recipient-audit/SKILL.md) | Compares all repos covered by a privacy policy at their live commits plus a headless-browser network pass against visible policy prose, triages mismatches, audits exact fields and fallback chains and pins regression tests with stale-explanation detection | Auditing a privacy policy against live app, server and website code before store submissions or after adding AI providers, maps, analytics or CDN assets |
| [`colab-compute-unit-gpu-burst`](skills/colab-compute-unit-gpu-burst/SKILL.md) | Routes ephemeral GPU workloads onto included Google Colab Compute Units ahead of paid hourly overflow with fail-closed auth preflight, an immutable-snapshot ToS and flag-injection tripwire, detached lease execution and a periodic reaper | Bursting short ML, rendering or evaluation runs onto included Colab Compute Units safely from an agent without leaking secrets or orphaning GPUs |
| [`product-founder-readiness-audit`](skills/product-founder-readiness-audit/SKILL.md) | Runs a read-only, SSRF-safe public audit of a product umbrella across live pages, API health and store/catalog probes on a 100-point trust, founder-attribution and proof rubric backed by negative controls | Checking whether a public product site and linked APIs credibly present both the product and its founder before a launch, fundraising or outreach push |

## December 27, 2026: dual-verifier loops, adversarial runtime invariants, tiered quality audits and proof-first demo reels

| Skill | What it does | Use it for |
| --- | --- | --- |
| [`cross-family-dual-verifier-loop`](skills/cross-family-dual-verifier-loop/SKILL.md) | Pairs a builder with two independent cross-family verifiers using a five-anchor handoff packet, Retina DPR-2 multimodal visual checks, archive-first workspace teardown and retired-model alias refusal | Running multi-model engineering and UI verification loops without self-grading, missed visual defects or lost diffs |
| [`adversarial-parser-and-runtime-invariants`](skills/adversarial-parser-and-runtime-invariants/SKILL.md) | Enforces eleven production invariants across recursive DAG transforms, auth/batch limits, DOM/URL/ZIP/PNG security, streaming 413/JSON depth caps, refund-epoch conservation, monotonic HTTP deadlines, FFmpeg thread caps, reasoning-model token floors and mobile 7-column grids | Hardening parsers, APIs, billing rollbacks, HTTP/media pipelines and reasoning-model clients with failing negative controls |
| [`tiered-quality-audit-and-trace-training`](skills/tiered-quality-audit-and-trace-training/SKILL.md) | Scores six weighted axes including Good-vs-Bad Data with immutable per-pillar floors, runs zero-cost deterministic checks before escalating to models on regressions and gates learned lessons on zero-regression trace lift | Running zero-LLM-cost routine health audits, catching stale or corrupt data and evolving agent prompts without silent regressions |
| [`proof-first-technical-demo-reel`](skills/proof-first-technical-demo-reel/SKILL.md) | Captures a real software or agent run first, structures a seven-beat proof arc, gates a half-resolution animatic before final spend and enforces sixteen hard pass/fail gates bound by file hash | Building short 9:16 technical demo and build-in-public reels that prove real execution instead of showing static slides |

## December 26, 2026: live functional checks, model sunsets, endpoint abuse and motion libraries

| Skill | What it does | Use it for |
| --- | --- | --- |
| [`live-product-functional-check`](skills/live-product-functional-check/SKILL.md) | Asks each live product a code-backed functional question, runs safe empty-form probes, walks pages at phone width, checks hidden outbound links and source leaks, and reads runtime error logs | Catching broken databases, dead forms, closed betas and silent delivery failures when every uptime monitor is green |
| [`model-sunset-check`](skills/model-sunset-check/SKILL.md) | Scans the live deployed commit against provider retirement tables, classifies callers, checks live logs for secret-configured models, handles breaking request-shape changes and proves migrations at the HTTP transport layer | Finding and migrating deprecated or retiring AI models without breaking requests or letting fallbacks swallow 404s |
| [`public-endpoint-abuse-audit`](skills/public-endpoint-abuse-audit/SKILL.md) | Audits the live commit for routes strangers can use to run up bills, send mail or texts, or trigger server-side fetches, confirms safely with empty probes and locks in global caps and route-inventory tests | Securing public AI, media, messaging and URL-fetching endpoints before launch or after an unexpected bill |
| [`declarative-motion-library-gate`](skills/declarative-motion-library-gate/SKILL.md) | Manages reusable motion-graphics primitives through propose, multi-phase vet, hash-bound accept and deterministic raster regression tests across aspect ratios | Keeping programmatic explainer animations free of frozen frames, caption overlaps and font/layout drift |

## December 24, 2026: command gating, pin rotation, concurrency, status, first-load and layout checks

| Skill | What it does | Use it for |
| --- | --- | --- |
| [`model-written-command-gate`](skills/model-written-command-gate/SKILL.md) | Runs one model-written check with no shell, strict allowlists, an empty home and output screening | Verifying an agent's done claim without giving its command your shell or credentials |
| [`signed-tool-pin-rotation`](skills/signed-tool-pin-rotation/SKILL.md) | Sets the signature conditions, audit trail and negative controls for moving a hash pin automatically | Signed macOS tools that update themselves and keep breaking a hash check |
| [`agent-concurrency-ramp`](skills/agent-concurrency-ramp/SKILL.md) | Ramps trivial agent workers under load, memory and disk limits with strict completion checks | Deciding whether a machine can take a higher fan-out cap |
| [`evidence-backed-agent-status`](skills/evidence-backed-agent-status/SKILL.md) | Derives agent status from evidence that resolves, merges aliases and shows the rest as unknown | Agent status boards, rosters and active-now lists |
| [`cold-start-first-paint-proof`](skills/cold-start-first-paint-proof/SKILL.md) | Times one cold launch with no fixtures, keeps a screenshot and log, and proves the check can fail | Signing off first screens after startup, sign-in, caching or loading changes |
| [`screenshot-layout-defect-gate`](skills/screenshot-layout-defect-gate/SKILL.md) | Measures six layout defects with adjustable thresholds and a known-bad page for each | Checking web pages at desktop and phone sizes before calling them done |

## December 23, 2026: production smoke sweeps, session log census

| Skill | What it does | Use it for |
| --- | --- | --- |
| [`readonly-production-smoke-sweep`](skills/readonly-production-smoke-sweep/SKILL.md) | Probes live sites and APIs read-only, compares with the last passing baseline, rules out blips and routes each failure to an owner | Post-deploy and scheduled checks across several products |
| [`session-corpus-census`](skills/session-corpus-census/SKILL.md) | Streams stored agent sessions into small tables and tests the filters before trusting any count | Finding recurring failures across months of agent logs |

## December 22, 2026: partial reruns, release scouting, narration asset maps

| Skill | What it does | Use it for |
| --- | --- | --- |
| [`partial-rerun-status-merge`](skills/partial-rerun-status-merge/SKILL.md) | Merges a targeted re-check into a status report without hiding untouched failures or stale results | Dashboards where one target can be re-run on its own |
| [`fail-closed-release-scout`](skills/fail-closed-release-scout/SKILL.md) | Scans papers and releases, fails loudly on thin data, screens licenses and only stages proposals | Keeping up with tools and research that affect your projects |
| [`narration-visual-asset-map`](skills/narration-visual-asset-map/SKILL.md) | Gives every narration line a visual that shows its claim, then checks the video muted and audio-only | Planning and reviewing explainer videos |

## December 21, 2026: distillation, subtractive upgrades, video scoring, SSRF-safe capture

| Skill | What it does | Use it for |
| --- | --- | --- |
| [`session-to-student-skill-distillation`](skills/session-to-student-skill-distillation/SKILL.md) | Turns one good agent session into a skill a cheaper model can follow, looping write, run three trials, compare to the reference and fix until the user accepts | Getting a smaller or local model to reproduce a task a stronger model just did well |
| [`subtractive-product-upgrade-audit`](skills/subtractive-product-upgrade-audit/SKILL.md) | Deletes friction and filler first, then proves every control works, migrations roll back safely and dependency licenses are usable | Redesigning a page, dashboard or flow and gating a refactor before merge |
| [`short-form-video-kpi-scorecard`](skills/short-form-video-kpi-scorecard/SKILL.md) | Pairs every video-brief keyword with a render-checkable KPI and scores ten categories out of 100 with timestamps | Writing prompts for AI-generated short videos and scoring the finished render |
| [`ssrf-safe-web-capture`](skills/ssrf-safe-web-capture/SKILL.md) | Fetches or screenshots user-supplied URLs through single-resolution IP checks, a pinned-IP proxy, a route guard and re-validated redirects | Hardening link previews, screenshot tools and scrapers against internal-network access |

## December 20, 2026: GUI automation preflight

| Skill | What it does | Use it for |
| --- | --- | --- |
| [`gui-automation-preflight-gate`](skills/gui-automation-preflight-gate/SKILL.md) | Runs a read-only, non-prompting check of accessibility and screen-recording grants, login-session state, remote-shell limits and stale headless browsers, and refuses to start unless every check passes | Stopping unattended screen, keyboard and browser automation from hanging on dialogs, lock screens or missing grants |

## December 18, 2026: named-term design review

| Skill | What it does | Use it for |
| --- | --- | --- |
| [`design-vocabulary-review-loop`](skills/design-vocabulary-review-loop/SKILL.md) | Scores a captured design against eight categories of named design terms, fixes the top gaps one term at a time and re-captures after each change | Replacing "make it look better" with specific, verifiable design feedback |

## December 15, 2026: work-tree census before archiving

| Skill | What it does | Use it for |
| --- | --- | --- |
| [`work-tree-census-before-archive`](skills/work-tree-census-before-archive/SKILL.md) | Counts real folders, links and moved markers separately, attributes each folder to its builder, runs five liveness tests and ranks space by size | Deciding what in a pile of task or agent-run folders is safe to archive |

## December 13, 2026: listing and metric parity checks

| Skill | What it does | Use it for |
| --- | --- | --- |
| [`catalogue-count-parity-probe`](skills/catalogue-count-parity-probe/SKILL.md) | Joins a listing's card count, a labelled headline metric and the unique linked products at desktop and mobile widths, and fails on duplicates, unresolved links or differing sets | Dogfooding a public site before launch with a falsifiable count check |

## December 10, 2026: public footprint audits and grader calibration

| Skill | What it does | Use it for |
|---|---|---|
| [`public-footprint-exposure-audit`](skills/public-footprint-exposure-audit/SKILL.md) | Checks your own sites and public repositories read-only for DNS, TLS, header, placeholder and secret exposure, with findings masked | Seeing what strangers see before a launch |
| [`pairwise-grader-calibration`](skills/pairwise-grader-calibration/SKILL.md) | Measures whether a grader ranks known better outputs higher, lists inversions and refuses loosened thresholds | Trusting an LLM judge before it gates work |

## December 8, 2026: generative media checks, decision stress tests and safe agent screens

| Skill | What it does | Use it for |
|---|---|---|
| [`generative-sampling-variance`](skills/generative-sampling-variance/SKILL.md) | Measures the noise floor and compares several draws per variant before calling a change better | Prompt iteration on models whose output varies |
| [`generated-shot-claim-lint`](skills/generated-shot-claim-lint/SKILL.md) | Refuses legible-text props and unshown caption claims before rendering, then requires visual acceptance | Generated video, storyboards and illustrations |
| [`adversarial-thesis-committee`](skills/adversarial-thesis-committee/SKILL.md) | Runs an isolated counter-case, pre-mortem, objection ledger and risk veto from one evidence packet | Hard-to-reverse bets and strategy decisions |
| [`agent-ui-payload-gate`](skills/agent-ui-payload-gate/SKILL.md) | Validates agent-sent screens against an agreed catalog and keeps permission checks outside the button | Forms and approval cards produced by agents |

## December 7, 2026: agent, browser and tool-loop guardrails, plus proof checks

| Skill | What it does | Use it for |
|---|---|---|
| [`agent-minting-gate`](skills/agent-minting-gate/SKILL.md) | Tries reuse before creating an agent, then bounds its write scope, verifier, negative control, lifetime and path to permanence | Avoiding agent sprawl and self-grading helpers |
| [`browser-agent-action-guardrails`](skills/browser-agent-action-guardrails/SKILL.md) | Enforces fact-ID-only answers, a human-only submit wall, default-deny clicks, live hit-testing and a tool-less planner | Building or auditing form-filling browser agents |
| [`parallel-tool-call-safety`](skills/parallel-tool-call-safety/SKILL.md) | Parallelizes only all-read-only batches with ordered results, and stops timeout cascades | Adding concurrency to agent loops |
| [`backtest-integrity-controls`](skills/backtest-integrity-controls/SKILL.md) | Locks the evaluator, enforces costs and runs lookahead and shuffle controls before any promotion | Reviewing backtests and time-series models |
| [`desktop-app-update-proof`](skills/desktop-app-update-proof/SKILL.md) | Requires updater status, a version change, a valid signature and screenshots | Catching updates that falsely report success |
| [`ci-runner-pack-bloat-reclaim`](skills/ci-runner-pack-bloat-reclaim/SKILL.md) | Compacts accumulated runner packfiles with Git itself, only while idle | Self-hosted runners losing disk |
| [`truthful-product-video-gate`](skills/truthful-product-video-gate/SKILL.md) | Validates product facts before rendering and rejects placeholder or looping visuals | Automated pitch and launch videos |

## December 6, 2026: ratchet optimization and committed-tree push gating

| Skill | What it does | Use it for |
|---|---|---|
| [`locked-grader-ratchet-loop`](skills/locked-grader-ratchet-loop/SKILL.md) | Optimizes one target file against a hash-locked grader with git keep-or-revert, held-out cases, a simplicity rule and a round cap | Unattended tuning loops that cannot game their own score |
| [`detached-worktree-prepush-gate`](skills/detached-worktree-prepush-gate/SKILL.md) | Verifies the exact committed tree of a manifest-pinned site in a clean detached worktree before push, then checks CI and the preview for that SHA | Avoiding red CI and failed previews from unhashed edits |

## December 5, 2026: flake reruns, leak sweeps, idle lanes and signal gating

| Skill | What it does | Use it for |
|---|---|---|
| [`single-rerun-flake-triage`](skills/single-rerun-flake-triage/SKILL.md) | Classifies a red run as infrastructure, stale test or real defect, allows one tracked rerun per run ID and confirms recovery on the exact commit | Capping bot reruns of flaky CI |
| [`cheapest-first-leak-sweep`](skills/cheapest-first-leak-sweep/SKILL.md) | Sweeps read-only for disk, process, memory, secret, silent-job and false-completion leaks in cost order with a named fix owner per row | Weekly hygiene on agent-heavy machines |
| [`idle-lane-keepalive`](skills/idle-lane-keepalive/SKILL.md) | Separates a true stall from done, rate-limited or waiting lanes and resumes only through the sanctioned takeover path | Keeping away-from-keyboard lanes moving |
| [`signal-noise-dispatch-gate`](skills/signal-noise-dispatch-gate/SKILL.md) | Labels work as signal, bounded noise or drain-noise before dispatch and keeps an honest 80/20 ratio | Triaging backlogs and agent briefs |

## December 4, 2026: cache invariants, defensive coding and identity fencing

| Skill | What it does | Use it for |
|---|---|---|
| [`stale-while-revalidate-cache-invariants`](skills/stale-while-revalidate-cache-invariants/SKILL.md) | Enforces five invariants for stale-while-revalidate caches: split churn from writes, refresh expiry stamps, bounded rescue, epoch-guarded manual refresh and immediate tenant revalidation | Reviewing cached read paths that serve a last-known-good copy |
| [`defensive-coding-invariants-checklist`](skills/defensive-coding-invariants-checklist/SKILL.md) | Pairs each trap in dedup hashing, time windows, outbound fetches and file or numeric gates with an invariant and a failing negative control | Reviewing dedup, retention, HTTP and subprocess code |
| [`generation-fenced-identity-cache`](skills/generation-fenced-identity-cache/SKILL.md) | Fences cached identity with a monotonic generation, isolates coalesced waiters, snapshots per attempt and reaps whole process groups | Clients that can be re-paired, cancelled or retried |

## December 3, 2026: verification levels, safe verifier routing, intake and prompt loops

| Skill | What it does | Use it for |
|---|---|---|
| [`mailbox-intake-triage`](skills/mailbox-intake-triage/SKILL.md) | Reads new mail read-only, drops one secret-free queue line per real item and alerts only on time-critical mail | Feeding a task queue from an inbox |
| [`sandbox-aware-verification-split`](skills/sandbox-aware-verification-split/SKILL.md) | Sends socket and network checks to an unsandboxed verifier and lints evidence bundles before a gate | Verification rounds with suspicious refutations |
| [`verified-work-loop`](skills/verified-work-loop/SKILL.md) | Runs multi-step work with a stated boundary, fresh verifiers, commit-bound proof and honest counts | Build, fix and audit tasks that need reproducible claims |
| [`verification-ladder-spec-lock`](skills/verification-ladder-spec-lock/SKILL.md) | Defines five verification levels, locks the spec first and ratchets each caught bug into a test and probe | Separating "tests pass" from "works in production" |
| [`classifier-model-admission-gate`](skills/classifier-model-admission-gate/SKILL.md) | Applies five gates before a small classifier model is admitted over code or a large model | Routing, triage and screening decisions |
| [`json-story-motion-graphics-reel`](skills/json-story-motion-graphics-reel/SKILL.md) | Renders a vertical explainer from one JSON story with sourced cues, measured loudness and a receipt | Zero-cost designed videos from reports and metrics |
| [`transcript-graded-prompt-improvement-loop`](skills/transcript-graded-prompt-improvement-loop/SKILL.md) | Grades real conversations and proposes gated, prompt-only fix pull requests | Fixing regressions in prompt-driven products |

## December 2, 2026: contract checks, reboot readiness and merge gates

| Skill | What it does | Use it for |
|---|---|---|
| [`producer-consumer-contract-check`](skills/producer-consumer-contract-check/SKILL.md) | Proves the real reader consumes what a producer emits, screens every alias key, finds schedule gaps and checks "nothing changed" claims against the diff | Shipping new payloads, guards and release summaries |
| [`reboot-readiness-gates`](skills/reboot-readiness-gates/SKILL.md) | Checks for unpushed temp work and shutdown blockers before a restart, and refuses a healthy report until disk checks end and volumes truly mount | Restarting a workstation with external volumes and agent loops |
| [`default-deny-merge-gate`](skills/default-deny-merge-gate/SKILL.md) | Refuses merges by default and allows them only with written authority, green checks at the exact commit, a head-bound review and a rollback | Letting agents merge or release without relaying approvals |

## December 1, 2026: outages, queues, approvals, research and briefings

| Skill | What it does | Use it for |
|---|---|---|
| [`llm-provider-outage-triage`](skills/llm-provider-outage-triage/SKILL.md) | Checks login and reset time read-only, hands sign-in walls to a person and names the fallback model | Rate limits, quota errors and expired logins |
| [`agent-work-queue`](skills/agent-work-queue/SKILL.md) | Sorts work into now or later and claims deduplicated jobs within health and seat limits | Sharing machines and model subscriptions between agents |
| [`headless-run-receipt-triage`](skills/headless-run-receipt-triage/SKILL.md) | Classifies unattended runs from small receipt files and exit codes | Finding what a large batch of agent runs really did |
| [`production-first-red-ci-triage`](skills/production-first-red-ci-triage/SKILL.md) | Probes production, classifies the red check and limits the action per class | Telling an outage from a stale test or a sick runner |
| [`delegated-approval-ledger`](skills/delegated-approval-ledger/SKILL.md) | Splits approvals into delegated and owner-only tiers and logs each decision | Moving routine work forward with provable approval |
| [`research-source-ladder`](skills/research-source-ladder/SKILL.md) | Climbs from free current sources to paid deep research only as needed | Cited research briefs at a controlled cost |
| [`narrated-data-briefing`](skills/narrated-data-briefing/SKILL.md) | Builds a page, captioned video and one-voice audio from one read-only payload | Daily briefings without invented numbers or voice drift |
| [`floor-gated-design-scoring`](skills/floor-gated-design-scoring/SKILL.md) | Scores eight design dimensions with a minimum for each and checks rendered views | Grading and polishing interfaces |
| [`freelance-opportunity-triage`](skills/freelance-opportunity-triage/SKILL.md) | Screens listings, drafts from a verified facts file and routes human-only steps | Agent-assisted gig and paid-study applications |
| [`verbatim-instruction-intake`](skills/verbatim-instruction-intake/SKILL.md) | Records exact words, source and scope in one append-only queue | Capturing instructions and answers from any channel |

## November 30, 2026: safe tests, agent coordination, handoffs and gates

| Skill | What it does | Use it for |
|---|---|---|
| [`hermetic-test-isolation`](skills/hermetic-test-isolation/SKILL.md) | Puts guards inside writers and senders, then tests that they refuse | Keeping test runs away from live data and real messages |
| [`event-driven-agent-wakeups`](skills/event-driven-agent-wakeups/SKILL.md) | Wakes agents only on state changes and limits loops and storms | Replacing timer-driven agent polling |
| [`parallel-agent-runtime-traps`](skills/parallel-agent-runtime-traps/SKILL.md) | Checks worktree access, process groups, sign-ins, prompts and timeouts | Parallel agent runs that stall or die together |
| [`assisted-login-handoff`](skills/assisted-login-handoff/SKILL.md) | Hands sign-in challenges to the owner and stores only non-secret metadata | Connecting services without bypassing bot checks or MFA |
| [`cold-outreach-send-gate`](skills/cold-outreach-send-gate/SKILL.md) | Passes or fails each draft before approval and sending | Reviewing agent-written outreach batches |
| [`ephemeral-gpu-lease`](skills/ephemeral-gpu-lease/SKILL.md) | Enforces spend checks, expiring leases and confirmed termination | Stopping rented GPUs from being left to bill |
| [`append-only-inbox-relay`](skills/append-only-inbox-relay/SKILL.md) | Reads past a cursor, sorts each message and advances only after recording | File-based coordination that skips or repeats messages |
| [`agent-handoff-envelope`](skills/agent-handoff-envelope/SKILL.md) | Defines message fields, priorities, acknowledgements and verification | Handoffs between several agents |

## November 28, 2026: unattended jobs, paid tools, interface craft and honest readings

| Skill | What it does | Use it for |
|---|---|---|
| [`llm-job-circuit-breaker`](skills/llm-job-circuit-breaker/SKILL.md) | Wraps a scheduled model job in a lock, a timeout, an output check and a persisted breaker | Stopping repeated quota errors, empty runs and hung jobs |
| [`red-job-exit-classification`](skills/red-job-exit-classification/SKILL.md) | Sorts non-zero jobs into five evidence-backed classes without forcing them green | Finding real breakage on a noisy scheduler dashboard |
| [`paid-mcp-server-billing`](skills/paid-mcp-server-billing/SKILL.md) | Designs fail-closed access, atomic quotas and safe payment webhooks with negative tests | Adding paid tiers to an MCP server |
| [`swiftui-interaction-craft`](skills/swiftui-interaction-craft/SKILL.md) | Covers Liquid Glass, springs, haptics, accessibility and measured performance | Building or reviewing iOS 26 SwiftUI screens |
| [`operating-posture-gate`](skills/operating-posture-gate/SKILL.md) | Reads machine and network conditions before heavy work and applies agreed limits | Avoiding needless restarts and retry storms |
| [`capacity-band-alerting`](skills/capacity-band-alerting/SKILL.md) | Alerts on capacity bands with hysteresis and a time-to-floor forecast | Fixing noisy low-disk monitors |
| [`hot-cold-skill-tiers`](skills/hot-cold-skill-tiers/SKILL.md) | Moves rare playbooks into a searchable library that loads on demand | Keeping a large skill catalog small |
| [`monitor-reading-reconciliation`](skills/monitor-reading-reconciliation/SKILL.md) | Checks a reported number against a direct reading and classifies the difference | Surprising alerts and disagreeing dashboards |

## November 27, 2026: execution paths, review limits, repairs and audits

| Skill | What it does | Use it for |
|---|---|---|
| [`right-sized-execution-path`](skills/right-sized-execution-path/SKILL.md) | Picks the shortest of five paths that still answers truthfully, and escalates openly | Keeping status questions fast and additions from becoming rewrites |
| [`bounded-review-rounds`](skills/bounded-review-rounds/SKILL.md) | Binds approvals to one hash, triages objections and stops after three rounds | Ending long cross-model review loops |
| [`sync-cursor-repair`](skills/sync-cursor-repair/SKILL.md) | Finds the stale cursor, catches up without deleting and derives position from success receipts | Syncs that repeat old failures or miss new items |
| [`outbound-email-sender-trace`](skills/outbound-email-sender-trace/SKILL.md) | Traces the submission path from provider-added headers and matches receipts and approvals | Explaining a sent message nobody admits to |
| [`clean-room-product-teardown`](skills/clean-room-product-teardown/SKILL.md) | Builds an evidence dossier, ranks friction and designs an original version within stated boundaries | Learning from another product without copying it |
| [`work-queue-stall-triage`](skills/work-queue-stall-triage/SKILL.md) | Names the stall pattern from live counts and escalates once per new pattern | Growing backlogs and repeated throughput alerts |
| [`nightly-slippage-review`](skills/nightly-slippage-review/SKILL.md) | Records unverified claims, unkept promises and breakage, and carries items forward | End-of-day passes over agents and automations |
| [`shared-state-refresh-loop`](skills/shared-state-refresh-loop/SKILL.md) | Reads claims and notes at start, re-reads at checkpoints and writes back dated facts | Stopping side-by-side agents from acting on stale status |
| [`routine-overlap-audit`](skills/routine-overlap-audit/SKILL.md) | Finds duplicate routines, configuration drift and stale handoffs, then recommends fixes | Weekly sweeps and checks before adding a routine |
| [`skill-discovery-eval`](skills/skill-discovery-eval/SKILL.md) | Scores labelled requests against router results and description coverage | Checking that skills still surface after changes |

## November 26, 2026: probes, security checks, cost checks and agent operations

| Skill | What it does | Use it for |
|---|---|---|
| [`remote-mcp-server-probe`](skills/remote-mcp-server-probe/SKILL.md) | Probes a remote MCP server layer by layer, from health and handshake to a free tool call, the sign-in challenge and one human-run paid call | Checking connectors after a deploy or before claiming they work |
| [`secret-safe-credential-use`](skills/secret-safe-credential-use/SKILL.md) | Checks presence by name, injects a secret into one child process and scans outputs for leaks | Giving an agent or scheduled job a credential without exposing the value |
| [`sha-pinned-security-review`](skills/sha-pinned-security-review/SKILL.md) | Reviews one pinned commit against auth, server-side fetch, data and script checklists | Security reviews and re-reviews after a rebase |
| [`cloud-spend-accrual-check`](skills/cloud-spend-accrual-check/SKILL.md) | Uses two timed readings to separate accruing costs from frozen totals, then proposes one decision with a safe default | Daily cost checks and suspected leftover billing |
| [`tls-cert-rollout-verify`](skills/tls-cert-rollout-verify/SKILL.md) | Samples every resolved address and keeps probe failure separate from certificate failure | Certificate renewal windows and unreliable certificate monitors |
| [`read-only-persona-product-test`](skills/read-only-persona-product-test/SKILL.md) | Walks live products as four personas with writes blocked, then scores and ranks fixes | Pre-launch usability passes on production |
| [`agent-workstream-takeover`](skills/agent-workstream-takeover/SKILL.md) | Reads handoff files in order, claims the work, recreates routines only from verbatim sources and proves a run | Replacing a retired or stalled agent |
| [`routine-to-script-conversion`](skills/routine-to-script-conversion/SKILL.md) | Applies five tests, packages a run kit and compares script with routine before switching | Cutting model usage on routines that usually report nothing |
| [`repo-date-timebomb-scan`](skills/repo-date-timebomb-scan/SKILL.md) | Finds committed expiry dates and traces which ones are compared with the real clock | CI that fails with no code change, and release-branch sweeps |
| [`account-security-alert-triage`](skills/account-security-alert-triage/SKILL.md) | Verifies the sender, matches the event to your own activity and escalates unknowns | Answering whether a sign-in alert was one of your agents |

## November 23, 2026 — green-surface contradictions and guarded health checks

| Skill | What it does | Use it for |
|---|---|---|
| [`assumed-healthy-contradiction-hunt`](skills/assumed-healthy-contradiction-hunt/SKILL.md) | Sweeps read-only for systems that look green but are broken (health endpoints over dead dependencies, shadow tool copies, stranded inboxes, zombie processes, orphaned locks), then tries to refute every hit before anyone edits. | Auditing unattended setups and post-incident blind spots where every dashboard stayed green. |
| [`health-sentinel-guarded-baseline`](skills/health-sentinel-guarded-baseline/SKILL.md) | Designs a health check that fails closed with UNKNOWN, labels baseline comparisons as reports rather than proof, and classifies exits and memory signals instead of counting them. | Writing or reviewing agent-setup diagnostics, and answering what got worse or why things are slow and costly. |

## November 19, 2026 — local inference benchmarking

| Skill | What it does | Use it for |
|---|---|---|
| [`local-inference-benchmarking`](skills/local-inference-benchmarking/SKILL.md) | Tunes a local model server with measured performance ceilings, paired benchmark controls, and full-context stability checks. | Improving local model latency or throughput within a memory budget and reproducing the winning configuration. |

## November 18, 2026 — concise updates and decision briefs

| Skill | What it does | Use it for |
|---|---|---|
| [`concise-professional-format`](skills/concise-professional-format/SKILL.md) | Writes scannable updates and decision briefs with a direct first line, consistent fields, and evidence that stays attached to each claim. | Turning agent reports, handoffs, or competing options into short updates and decision briefs. |

## November 14, 2026: mutation-proof review and worker fallback chains

| Skill | What it does | Use it for |
|---|---|---|
| [`mutation-proof-patch-review`](skills/mutation-proof-patch-review/SKILL.md) | Reverts one behavior hunk at a time in scratch copies and requires a test that fails for each, comparing raw failing test ids | Deciding whether passing tests actually protect an agent-written change |
| [`evidence-judged-worker-fallback-chain`](skills/evidence-judged-worker-fallback-chain/SKILL.md) | Chains workers from the same repo state, judges each by commits and a verdict line, forbids silent substitution and leaves a result bundle | Overnight or multi-round builds where a worker may hit a limit or do nothing |

## November 12, 2026: tool integration and long-horizon handoffs

| Skill | What it does | Use it for |
|---|---|---|
| [`agent-tool-integration-contract`](skills/agent-tool-integration-contract/SKILL.md) | Applies an eight-point tool contract and separates installed, used and working, with five checks for silently useless integrations | Connecting a new tool, skill or backend to an agent setup and proving it works |
| [`long-horizon-handoff-protocol`](skills/long-horizon-handoff-protocol/SKILL.md) | Treats context as a cache, writes a 13-section handoff file at 60-70% usage and puts a receipt on every claim | Multi-session or compaction-prone work that must survive a reset |

## November 10, 2026: device handovers, identity triage, measurement controls, and reference checks

| Skill | What it does | Use it for |
|---|---|---|
| [`device-handover-saga`](skills/device-handover-saga/SKILL.md) | Splits a handover into five owned legs, keeps the mover re-runnable without the device, and proves each leg from outside the tool | Giving away account-bound hardware and checking it really landed |
| [`device-identity-proof-triage`](skills/device-identity-proof-triage/SKILL.md) | Separates device identities, proof modes and model strings, and keeps probe identities from corrupting logs | Debugging devices that get no update or features and telling real devices from probes |
| [`live-hardware-measurement-controls`](skills/live-hardware-measurement-controls/SKILL.md) | Requires a named reference, a passing positive control, null-result handling, one actor and clock labels | Reviewing firmware fixes and latency or wake-rate claims |
| [`verification-reference-rule`](skills/verification-reference-rule/SKILL.md) | Names and tests the reference behind every label, with a checklist of probe-hygiene failures | Writing completion reports and self-tests that can actually fail |

## November 9, 2026: public releases, firmware gates, decision cards, and work ledgers

| Skill | What it does | Use it for |
|---|---|---|
| [`public-repo-exposure-review`](skills/public-repo-exposure-review/SKILL.md) | Decides the public set by allowlist, builds a fresh tree, runs a scanner ladder proven able to fail, and records the visibility flip as a decision | Open-sourcing or publishing a repo without leaking identifiers, history or images |
| [`firmware-ota-release-gates`](skills/firmware-ota-release-gates/SKILL.md) | Scripts the build, writes a release manifest, counts an artifact marker, orders gates as the only rollback and decodes panics | Releasing over-the-air updates to embedded hardware and proving they reached the device |
| [`decision-card-escalation`](skills/decision-card-escalation/SKILL.md) | Applies a four-part decide-or-escalate test and writes single-decision cards with a default and deadline, proven delivered from channel state | Routing approvals to a human without chat questions |
| [`append-only-work-ledger`](skills/append-only-work-ledger/SKILL.md) | Keeps a schema-checked append-only ledger plus a backlog of re-runnable checks that flags VERIFIED items whose check fails | Audit trails across handoffs and catching stale verified claims |

## November 8, 2026: cache reclaim, install budgets, session triage, and data ledgers

| Skill | What it does | Use it for |
|---|---|---|
| [`browser-profile-cache-reclaim`](skills/browser-profile-cache-reclaim/SKILL.md) | Deletes only regenerable browser cache directories and keeps cookies, logins and profile state | Freeing disk from a retired automation's profile without losing a session |
| [`device-install-budget-check`](skills/device-install-budget-check/SKILL.md) | Computes measured rate times wall-clock for an update and runs a slow-client control to split server from device fault | Debugging over-the-air updates that never land |
| [`live-agent-session-triage`](skills/live-agent-session-triage/SKILL.md) | Checks sessions for loops, context bloat, stalls, unsupported claims and quota exhaustion, then restarts only through a load gate | Finding stuck unattended agent sessions without blind-killing them |
| [`data-location-ledger`](skills/data-location-ledger/SKILL.md) | Keeps an append-only map of where data lives and records intent before every move, upload or delete | Answering "where did that go" without scanning disks |

## November 7, 2026: media checks, watchdogs, and safe reclaim

| Skill | What it does | Use it for |
|---|---|---|
| [`generated-media-qa-probes`](skills/generated-media-qa-probes/SKILL.md) | Runs self-tested checks for real motion, image conditioning, true detail, voice similarity, and caption timing | Gating AI-generated clips and narration before human review |
| [`held-out-gated-skill-patching`](skills/held-out-gated-skill-patching/SKILL.md) | Traces a failure to one component and admits a patch only if it wins on held-out instances | Stopping prompt drift and versioning skill changes |
| [`silent-failure-watchdog`](skills/silent-failure-watchdog/SKILL.md) | Builds an independent observer that alerts once on stale or contradictory state, not on normal absence | Adding failure signals to cron jobs, watchers, and unattended loops |
| [`approval-to-artifact-trace`](skills/approval-to-artifact-trace/SKILL.md) | Walks five legs from approval to live artifact and verifies the last from outside | Answering "did it actually ship?" when ledgers disagree |
| [`disk-space-reclaim-gates`](skills/disk-space-reclaim-gates/SKILL.md) | Explains why deletes free nothing, checks ownership and liveness, and gates git clones and worktrees | Reclaiming disk space without losing work |
| [`work-to-skill-conversion`](skills/work-to-skill-conversion/SKILL.md) | Harvests from artifacts, runs every command, writes the negatives, and proves discoverability | Turning a finished project into a reusable skill |

## November 1, 2026: safe edits, claims, and unattended runs

| Skill | What it does | Use it for |
|---|---|---|
| [`guarded-file-edits`](skills/guarded-file-edits/SKILL.md) | Explains each read-before-write refusal and the single recovery it needs | Fixing stale-read and not-found edit failures and proving an edit landed |
| [`recurring-automation-audit`](skills/recurring-automation-audit/SKILL.md) | Audits a scheduled automation from its own ledger and retires it reversibly | Deciding whether a recurring agent pass earns its cadence |
| [`claim-provenance-fields`](skills/claim-provenance-fields/SKILL.md) | Words results by probe, artifact, control, and reference and flags six void-claim shapes | Writing honest status labels and reviewing "it works" reports |
| [`tool-refusal-and-timeout-handling`](skills/tool-refusal-and-timeout-handling/SKILL.md) | Separates deliberate refusals from outages and requires a state read before retrying timed-out mutations | Avoiding duplicate deploys or posts and handling caps and dead targets |
| [`unattended-deletion-runner-hardening`](skills/unattended-deletion-runner-hardening/SKILL.md) | Specifies lock handling, hash-bound approval, a git-state gate, isolated tests, and mutation-proved fixes | Building or reviewing a cleanup runner before it touches real data |
| [`safe-archive-transfer`](skills/safe-archive-transfer/SKILL.md) | Requires one manifest, a secret preflight, and a restore check before any transfer or deletion | Backing up or migrating credential-bearing trees to remote storage |
| [`ship-count-over-verify-count`](skills/ship-count-over-verify-count/SKILL.md) | Separates rehearsal from release and sorts blockers into five buckets | Recovering a project that is all audits and no shipped units |

## October 26, 2026: capability and architecture evidence

| Skill | What it does | Use it for |
|---|---|---|
| [`cross-interface-capability-audit`](skills/cross-interface-capability-audit/SKILL.md) | Builds dated capability matrices with explicit coverage states and independently checked snapshot differences | Comparing agent interfaces and ranking task-relevant capability gaps for review |
| [`architecture-claim-validation`](skills/architecture-claim-validation/SKILL.md) | Separates model integrity, code-anchor resolution, and claim support, then challenges the checks with negative controls | Auditing architecture claims and identifying unsupported evidence or ineffective checks |

## October 25, 2026: story and diagram design

| Skill | What it does | Use it for |
|---|---|---|
| [`story-first-video-production`](skills/story-first-video-production/SKILL.md) | Builds causal story beats, continuous-action coverage, and a timed rough cut before final motion and export review | Planning narrative videos and diagnosing pacing, action, continuity, or caption problems |
| [`semantic-diagram-design`](skills/semantic-diagram-design/SKILL.md) | Chooses behavioral meaning before layout and preserves source relationships through simplification and rendered checks | Explaining queues, lifecycles, and controlled boundaries in readable, accessible diagrams |

## October 24, 2026: evidence, interviews, and harness testing

| Skill | What it does | Use it for |
|---|---|---|
| [`document-evidence-audit`](skills/document-evidence-audit/SKILL.md) | Checks that every number is sourced or flagged, links resolve, arithmetic holds, downside is covered, and unknowns are stated | Vetting a confident report or agent-written memo before acting on its figures |
| [`past-behavior-interviews`](skills/past-behavior-interviews/SKILL.md) | Keeps interview questions and summaries on past behavior and commitments, not compliments, fluff, or ideas | Writing discovery questions and judging interview notes |
| [`product-decision-bias-check`](skills/product-decision-bias-check/SKILL.md) | Asks four bias questions about comparison, free pricing, ownership, and expectation without citing contested effect sizes | Reviewing pricing, defaults, free tiers, and feature removals |
| [`ambiguous-result-triage`](skills/ambiguous-result-triage/SKILL.md) | Separates no data from unreadable from not run, classifies blocked items by next step, and suspects the probe first | Status reports, monitors, and blocked-task lists |
| [`harness-change-evaluation`](skills/harness-change-evaluation/SKILL.md) | Tests a prompt, rule, tool, or hook change on held-out real-failure cases against a baseline with a pre-stated decision rule | Learning whether an agent-harness edit actually helped |

## October 21, 2026: bounded output

| Skill | What it does | Use it for |
|---|---|---|
| [`bounded-output`](skills/bounded-output/SKILL.md) | Caps every command result and file read by bytes, keeps the full text on disk, and never truncates silently | Running builds, tests, listings, or log reads in a long agent session without inflating context cost |

## October 20, 2026: direct approval and diagnosis gates

| Skill | What it does | Use it for |
|---|---|---|
| [`direct-approval-and-diagnosis-gates`](skills/direct-approval-and-diagnosis-gates/SKILL.md) | Requires direct approval for spend and publish-state changes, stops at caps, checks that a pause is unintended, and lists root causes before fixes | Operating automations with budgets or publish switches, handling relayed requests, and reporting blockers with evidence |

## October 19, 2026: lessons and capped expert routing

| Skill | What it does | Use it for |
|---|---|---|
| [`record-lessons`](skills/record-lessons/SKILL.md) | Records append-only cue / lesson / evidence entries and adopts them only on independent evidence | Turning task outcomes into specific future instructions without self-confirmation or loosened guardrails |
| [`capped-expert-routing`](skills/capped-expert-routing/SKILL.md) | Routes a question to one or two read-only domain experts under a capacity cap, then synthesizes | Getting specialist views on multi-domain questions while bounding cost, load, and edit conflicts |

## October 18, 2026: deepen before doing

| Skill | What it does | Use it for |
|---|---|---|
| [`deepen-before-doing`](skills/deepen-before-doing/SKILL.md) | Answers four questions (pro moves, raw material, methods, independent check) and rewrites the prompt to match | Making a brief deeper rather than bigger, with raw sources, decisive methods, and a check neither the doer nor the requester controls |

## October 17, 2026: claim receipts and budgeted fan-out

| Skill | What it does | Use it for |
|---|---|---|
| [`claim-receipt-reconciliation`](skills/claim-receipt-reconciliation/SKILL.md) | Connects completion claims to immutable check receipts and corrects unsupported wording | Preparing evidence-linked reports with claim decisions and missing checks |
| [`budgeted-fanout-admission`](skills/budgeted-fanout-admission/SKILL.md) | Gates independent tasks on access, reserved budget, and resources while retaining every partition | Running bounded batches with explicit deferrals, usage accounting, and separate acceptance checks |

## October 16, 2026: versioned visual feedback

| Skill | What it does | Use it for |
|---|---|---|
| [`versioned-visual-feedback`](skills/versioned-visual-feedback/SKILL.md) | Connects selected visual feedback to verified source revisions and preserved design history | Applying element-specific changes while tracking viewed versions, evidence, and unresolved requests |

## October 13, 2026: feedback to prototype review

| Skill | What it does | Use it for |
|---|---|---|
| [`feedback-to-prototype-review`](skills/feedback-to-prototype-review/SKILL.md) | Groups sanitized feedback into supported themes and reviews capability-constrained prototype briefs | Assessing recurring problems and testable ideas with independent criticism and explicit unresolved issues |

## October 11, 2026: bounded context and exact artifact promotion

| Skill | What it does | Use it for |
|---|---|---|
| [`bounded-context-refresh`](skills/bounded-context-refresh/SKILL.md) | Refreshes approved sources with bounded retrieval and independent cache freshness | Answering current questions while showing stale evidence and missing coverage |
| [`manifest-bound-artifact-sync`](skills/manifest-bound-artifact-sync/SKILL.md) | Binds selected text artifacts to reviewed bytes through copying, staging, and publication checks | Promoting approved artifacts without copying private neighbors or unreviewed changes |

## October 10, 2026: archive evidence and uncertain submissions

| Skill | What it does | Use it for |
|---|---|---|
| [`offline-archive-review`](skills/offline-archive-review/SKILL.md) | Checks preserved evidence and qualifies historical findings without executing archived code | Preparing an offline reuse brief with explicit integrity, coverage, and readiness limits |
| [`unconfirmed-submit-reconciliation`](skills/unconfirmed-submit-reconciliation/SKILL.md) | Matches an uncertain submission to authenticated history while keeping repeat writes stopped | Resolving attempted forms or posts without risking duplicate submissions |

## October 6, 2026: prepublication content scrub

| Skill | What it does | Use it for |
|---|---|---|
| [`prepublication-content-scrub`](skills/prepublication-content-scrub/SKILL.md) | Checks outgoing artifacts for protected terms, sensitive patterns, and private context, then rechecks the rewritten copy | Preparing public documentation, examples, or attachments from private working material |

## October 5, 2026: transcript evidence digests

| Skill | What it does | Use it for |
|---|---|---|
| [`transcript-evidence-digest`](skills/transcript-evidence-digest/SKILL.md) | Extracts sentence-cited evidence with separate literal and semantic relevance scores | Reviewing supplied conversations against explicit criteria while preserving context, uncertainty, and counter-evidence |

## October 4, 2026: design with intent

| Skill | What it does | Use it for |
|---|---|---|
| [`design-with-intent`](skills/design-with-intent/SKILL.md) | Edits a visual experience against an intent brief, with journey evidence, protected details, critique, and a bounded stop rule | Reviewing coherent design choices and a complete user journey before accepting a visual experience |

## October 3, 2026: intent routing and research decisions

| Skill | What it does | Use it for |
|---|---|---|
| [`two-stage-intent-routing`](skills/two-stage-intent-routing/SKILL.md) | Classifies requests with deterministic rules, a bounded model fallback, and an advisory tool shortlist | Handling negation, mixed intent, and unavailable fallback when routing agent tasks |
| [`research-decision-brief`](skills/research-decision-brief/SKILL.md) | Builds a conditional recommendation from source evidence, counter-evidence, and contextual acceptance checks | Choosing between competing approaches while making uncertainty and decision-changing evidence explicit |

## October 2, 2026: before-and-after visual evidence

| Skill | What it does | Use it for |
|---|---|---|
| [`before-after-visual-evidence`](skills/before-after-visual-evidence/SKILL.md) | Captures matched screenshots, compares pixels, and records observed visual changes | Reviewing layout, typography, and responsive changes with reproducible before-and-after evidence |

## September 22: safe indexing over sensitive sources, and CLI launch-profile regression

Two practical methods: building a searchable catalog or cache over sensitive raw data (transcripts, tickets, PII-bearing logs) via an explicit field allowlist plus a disposable-staging-then-atomic-swap build, so a half-built or leaky index never goes live; and actually booting every named CLI/TUI launch profile in a real pseudo-terminal on a schedule instead of only statically linting its config.

| Skill | What it does | Use it for |
|---|---|---|
| [`sensitive-index-atomic-swap`](skills/sensitive-index-atomic-swap/SKILL.md) | Builds a searchable catalog or cache over a sensitive raw source by ingesting only an explicit field allowlist, building into disposable staging, and atomically swapping it live only after a zero-error reconciliation pass | Building any local searchable index/cache over a source with sensitive raw content, where the derived artifact needs to be safe to query or share more broadly than the source, and a crashed or buggy build must never become the live index |
| [`launch-profile-regression-harness`](skills/launch-profile-regression-harness/SKILL.md) | For a CLI/TUI tool with multiple named launch profiles, actually boots each one in a real pseudo-terminal and asserts it starts cleanly, run as a scheduled, stripped-environment background watcher | Maintaining more than one launch profile or config variant for a CLI/TUI tool and wanting confidence a config change didn't silently break one of them |

## September 20: scheduled-job proof, orchestration admission, and long-run supervision

Three practical methods: proving a scheduled automation actually works across four independent layers instead of trusting a green exit code, keeping a multi-level agent orchestration from stalling in its own admission gates, and telling a quiet long-running agent job from a dead one before you kill or relaunch it.

| Skill | What it does | Use it for |
|---|---|---|
| [`scheduled-job-proof-layers`](skills/scheduled-job-proof-layers/SKILL.md) | Proves a scheduled automation (cron, timer, launchd-style agent) works by verifying source, the installed scheduler definition, the runtime code actually loaded, and a fresh semantic receipt — and refuses to re-run side-effecting jobs as a diagnostic | Confirming a merged fix to a cron job, timer, or background agent actually took effect, and diagnosing a job whose scheduler status is green but whose output is stale or wrong |
| [`launch-or-block-orchestration`](skills/launch-or-block-orchestration/SKILL.md) | Runs a hierarchical multi-agent program without stalling in its own admission layer — launch preconditions checked once at launch, review capped at one planner pass plus one verifier pass, receipts required for every fan-out claim | Setting up or debugging a coordinator that launches sub-agents in layers, especially a run that "worked all night" but produced nothing |
| [`long-run-agent-job-supervision`](skills/long-run-agent-job-supervision/SKILL.md) | Supervises a long-running background agent job with one reconnectable launch, no reflexive timeout, a repeated dead-versus-quiet evidence check, and a fixed list of valid stop conditions with narrow cancellation | A background agent run that has gone quiet or whose wrapper timed out, where you need to tell "still working" from "dead" before killing or relaunching |

## September 16: concurrent review and pre-plan interrogation

Two practical methods: running a second independent AI agent as a concurrent, read-only "shadow" reviewer while the primary agent keeps working — advisory only, never proof until reproduced — and a bounded up-front interrogation phase that front-loads every clarifying question before locking a plan for unattended execution, since there's no one left to ask once it starts.

| Skill | What it does | Use it for |
|---|---|---|
| [`shadow-reviewer-mesh`](skills/shadow-reviewer-mesh/SKILL.md) | Runs a second, independent AI agent as a concurrent read-only reviewer while your primary agent keeps working, so a second set of eyes finds gaps in real time — treating its output as an advisory lead, never as proof, until you personally reproduce the finding | Any nontrivial change you're about to ship without another human's eyes on it, or auditing an existing "ask another model" habit that's started treating a second opinion as proof instead of a lead to verify |
| [`preplan-interrogation-gate`](skills/preplan-interrogation-gate/SKILL.md) | Before locking a plan for autonomous or walk-away execution, runs one bounded round of clarifying questions covering objective, constraints, and objectively-testable acceptance criteria — stopping once another answer wouldn't change the plan | Handing off a defined-end-state task to unattended or long-running autonomous execution, where you won't be present to answer a question mid-run |

## September 15: cross-agent style transfer and a GPU-CLI reference

Two practical methods: safely porting good working habits from one AI agent/assistant into another without ever ingesting its raw transcripts or leaking its prompts, and a full command reference for provisioning and tearing down GPU/CPU cloud instances from the terminal.

| Skill | What it does | Use it for |
|---|---|---|
| [`cross-agent-behavior-observation`](skills/cross-agent-behavior-observation/SKILL.md) | Safely learns and adapts another AI agent or assistant's working style into your own tool's workflow, using a privacy-ranked source order, a redaction pass, and verified/inferred/unverified tagging, instead of ingesting its raw transcripts or leaking its prompts | Porting good execution habits from one AI assistant/CLI to another (autonomy boundaries, verification discipline, delegation style) without copying leaked prompts or private session content |
| [`brev-cli`](skills/brev-cli/SKILL.md) | Manages GPU and CPU cloud instances from the command line with the Brev CLI — search, create, SSH/exec, editor integration, file copy, port-forwarding, and safe teardown | Provisioning or tearing down cloud GPU/CPU instances for ML training, fine-tuning, or inference work from the command line |

## September 14: knowledge-ledger and signal-triage pipelines

Two practical methods: keeping an always-loaded rules/lessons file from growing without bound via automated distillation and tiered archiving, and turning an ambient chat/inbox/voice-note stream into scored, classified, ticketed work with hard cost/rate/dedup limits and a real verification probe before anything is called done.

| Skill | What it does | Use it for |
|---|---|---|
| [`self-pruning-knowledge-ledger`](skills/self-pruning-knowledge-ledger/SKILL.md) | Keeps an always-loaded rules/lessons file from growing without bound by having a pipeline append one-line distilled entries, snapshot the full file before every prune, and tier older entries into on-demand deep-reference files instead of re-loading the whole history every session | An assistant's always-loaded system prompt, rules file, or memory index that keeps growing because something keeps appending to it, and you want lessons to accumulate indefinitely without a forced choice between keeping everything inline or deleting old lessons |
| [`signal-to-ticket-pipeline`](skills/signal-to-ticket-pipeline/SKILL.md) | Turns an ambient stream of unstructured signal (a chat channel, an inbox, voice notes) into scored, classified, ticketed work items automatically — with a cost cap, per-run rate limit, hash-based dedup, a sanitize pass on every external write, and a VERIFIED/CODE-SHIPPED-NOT-VERIFIED probe before any item is called done | A channel, inbox, or recording stream that generates real signal irregularly, where you want it triaged into tracked work without a human reading every message, and without the noise or silent-drop failure modes of an unstructured "just watch the channel" agent |

## September 12: safety recovery, ship gates, and delegation hygiene

Seven practical methods: recovering from a silent safety-classifier model downgrade, a six-gate pre-push checklist for stateful services, a race-condition-proof human approval gate, verified destination routing before an external send, cross-CLI delegation hygiene, a three-direction design pipeline with mandatory hostile review, and a three-role coding pipeline where verification means independently redoing the work.

| Skill | What it does | Use it for |
|---|---|---|
| [`safeguard-fallback-reroute`](skills/safeguard-fallback-reroute/SKILL.md) | Recovers full-quality output when a safety classifier silently downgrades your session to a weaker fallback model, instead of accepting the fallback's degraded work as final | Noticing a silent model downgrade mid-session and working up a reframe/decompose/invert/escalate recovery ladder instead of retrying the same prompt |
| [`pre-push-ship-checklist-template`](skills/pre-push-ship-checklist-template/SKILL.md) | A six-gate checklist for shipping a change to any stateful service — ownership map, multi-source rule audit, structural gate, regression replay, safe restart, and one real end-to-end smoke test | Shipping a change to a long-running stateful service where a broken deploy is expensive to notice after the fact |
| [`cas-approval-gate`](skills/cas-approval-gate/SKILL.md) | An atomic compare-and-swap two-phase state machine that makes an autonomous agent's risky action provably impossible to execute without an explicit, allow-listed human's approval | Pipelines where an autonomous agent proposes code-writing, spending, or state-mutating actions, and closing race-condition gaps in an existing approval flow |
| [`verified-destination-routing-gate`](skills/verified-destination-routing-gate/SKILL.md) | Before posting or mutating a single external destination, classifies the payload into exactly one destination class and verifies it against a freshly-read allowlist — never a cached ID — refusing on any ambiguity | Any bot or automation that posts to one of several possible external destinations, where sending to the wrong one would be embarrassing or hard to undo |
| [`cross-cli-delegation-preflight`](skills/cross-cli-delegation-preflight/SKILL.md) | Operational hygiene rules for delegating work across multiple local AI CLIs or backends — a secretless probe first, a free-tier-first default, opaque aliases, and scoped idempotent grants for remote-triggered mutations | Any setup that routes tasks across more than one AI CLI or backend and needs consistent safety hygiene regardless of which one does the work |
| [`product-design-factory`](skills/product-design-factory/SKILL.md) | A design pipeline that grounds a surface in one job statement, generates exactly three comparable directions before picking one, and requires an independent hostile review before calling it done | Designing or redesigning a product surface where you want a genuine comparison between options and a real quality bar before shipping |
| [`cross-vendor-verify-pipeline`](skills/cross-vendor-verify-pipeline/SKILL.md) | A three-role coding pipeline — one model plans, a second different-vendor model executes, and a third independently redoes the build/test run itself rather than reading the executor's diff | Coding tasks important enough to want a genuine second opinion on execution quality, especially work you'll hand off and not watch step-by-step |

## September 11: plan-release gating and swarm eligibility

Two practical methods: locking plan execution to the exact hash a user actually agreed to (so an edited plan can never run under a stale sign-off), and deciding whether a task genuinely warrants a multi-agent fan-out before reaching for one.

| Skill | What it does | Use it for |
|---|---|---|
| [`hash-locked-plan-release`](skills/hash-locked-plan-release/SKILL.md) | Gates execution of any nontrivial plan behind a recorded consultation, an explicit user agreement, and a content-hash lock, so a plan can never run under an agreement given to a different version of it | Plan-then-execute agent workflows where a plan edit must always revoke a stale go-ahead, and pre-authorizing a proven low-risk revision class without loosening hard stops on destructive or scope-expanding changes |
| [`swarm-eligibility-gate`](skills/swarm-eligibility-gate/SKILL.md) | Decides whether a task actually warrants fanning out multiple parallel agents before doing it, routes eligible work across three generic roles with required-return contracts, and downgrades gracefully instead of silently duplicating work when a role is unavailable | Deciding whether a substantial task actually benefits from parallel agents before reaching for a fan-out by reflex, and choosing a safe downgrade when a swarm node times out or is unavailable |

## September 10: delivery, delegation, and interface-quality skills

Eight practical methods spanning post-merge production verification, safely delegating to and sandboxing other AI CLIs, code-graph-aware editing, a reusable delegation-brief structure, backup recoverability proof, UI quality gating, and system-prompt architecture.

| Skill | What it does | Use it for |
|---|---|---|
| [`production-promotion`](skills/production-promotion/SKILL.md) | Merges and verifies an exact-SHA delivery candidate all the way into production — binding the merge commit, the deployed production SHA, and a live probe together | Promoting an already-verified PR into production and proving the live site is actually serving that exact commit |
| [`headless-agent-launch-verification`](skills/headless-agent-launch-verification/SKILL.md) | Launches a headless/background CLI coding-agent run so it can't silently hang or lie about completing, and verifies what it actually did | Delegating substantial work to a background CLI coding agent, and debugging a run that came back suspiciously empty |
| [`sandboxed-cli-worker-controller`](skills/sandboxed-cli-worker-controller/SKILL.md) | Runs other AI coding CLIs as least-privilege, evidence-producing workers under one controller — stripped credentials/config, pinned binaries, content-free immutable receipts, safe cancellation | Getting an independent second CLI agent's review or fan-out work without handing it full local permissions or credentials |
| [`code-graph-blast-radius`](skills/code-graph-blast-radius/SKILL.md) | Queries a code-dependency-graph tool for a shared symbol's actual upstream callers before editing it, instead of relying on grep alone | Refactors, renames, or edits to shared utilities where you need to know what could break before you touch it |
| [`delegation-brief-contract`](skills/delegation-brief-contract/SKILL.md) | A fixed structure for the handoff brief when an orchestrating loop delegates work to an agent — mechanism, exclusive working path, prohibitions, gates, proof standard, stop line, report format | Writing a delegation brief that doesn't turn into rework, and verifying what a delegated agent reports back |
| [`backup-recoverability-canary`](skills/backup-recoverability-canary/SKILL.md) | Proves round-trip recoverability of an encrypted off-site backup with a synthetic canary and independent key escrow, before trusting it as grounds to delete local originals | Deleting local originals after backing them up to an encrypted remote, or periodically re-checking an existing backup's recoverability |
| [`interface-quality-gate`](skills/interface-quality-gate/SKILL.md) | A mechanical-plus-visual quality gate for any UI — AI-tells lint pass, multi-viewport screenshot checks, frontend-standards checklist | Reviewing any generated or edited web page, app screen, dashboard, or mobile layout before calling it done |
| [`agent-prompt-architecture`](skills/agent-prompt-architecture/SKILL.md) | A repeatable method for designing and auditing an agent's system prompt, rules file, tool-use guidance, and memory/compaction instructions | Improving a system prompt or rules file that isn't working, or auditing one for bloat and contradictions before adding to it |

## September 9: design and workflow skills

Three practical methods for making terminal interfaces clearer, transferring tool workflows safely, and keeping product design coherent from user journey through verification.

| Skill | What it does | Use it for |
|---|---|---|
| [`terminal-ui-quality-guardrail`](skills/terminal-ui-quality-guardrail/SKILL.md) | Reviews terminal and text-interface changes for hierarchy, readable contrast, keyboard-visible state, and useful status information | Checking a terminal theme, status line, prompt, pane layout, or text interface after a visual change |
| [`safe-cross-tool-configuration-transfer`](skills/safe-cross-tool-configuration-transfer/SKILL.md) | Transfers a useful workflow pattern between developer tools through safe inspection, native translation, and reversible verification | Adapting a rule, command, hook, skill, or integration without copying private configuration |
| [`coherent-product-design-workflow`](skills/coherent-product-design-workflow/SKILL.md) | Grounds a product change in user jobs and real states, then compiles reusable interface rules and verifies the primary journey | Designing or redesigning a product surface whose states, components, accessibility, and visual rules must remain coherent |

## This week's 10 skills (2026-W37)

| Skill | What it does | Use it for |
|---|---|---|
| [`agent-history-recall`](skills/agent-history-recall/SKILL.md) | Builds a queryable local catalog of every past AI-agent session, decision, and note, then answers "what did we decide about X" via hybrid search over the catalog instead of re-reading raw transcript trees or guessing from model memory | Answering "what did we decide about X" from your own project history instead of guessing or re-reading old transcripts |
| [`ai-eval-rigor-checklist`](skills/ai-eval-rigor-checklist/SKILL.md) | A checklist of ~20 evidence-grounded rules for evaluating AI models, agents, and RAG pipelines rigorously — eval design, retrieval-grounding tests, agent-trajectory grading, and precise language for deletion/unlearning claims | Reviewing an eval harness, benchmark, or RAG/agent grading setup before trusting its numbers |
| [`workspace-lease`](skills/workspace-lease/SKILL.md) | A file-leasing protocol that lets multiple concurrent AI-agent sessions — across separate git worktrees or clones of the same repository — claim exclusive write ownership of exact paths before editing, with atomic scoped commits and cross-worktree overlap detection | Running multiple AI-agent sessions against worktrees or clones of the same repo without them clobbering each other's edits |
| [`graph-engineering`](skills/graph-engineering/SKILL.md) | Designs multi-agent work as a real directed graph instead of a chain — bounded nodes with explicit input/output contracts, edges only for genuine data dependencies, a fan-out/reduce/synthesize pattern, and isolated verifiers that never share context with the work they're checking | Designing or auditing a multi-agent fan-out pipeline for hidden fake edges and shared-context verifiers |
| [`cloud-delivery`](skills/cloud-delivery/SKILL.md) | Treats "delivered" as an exact-commit-SHA state machine — binds a pushed branch to a verified CI pass and a matching preview deployment at that same SHA, and refuses to call anything shipped from a stale, mismatched, or inferred signal | Proving a pushed branch is actually good — CI and preview both verified at the exact same commit SHA — before calling it shipped |
| [`scoping-cutting`](skills/scoping-cutting/SKILL.md) | An MVP-scoping framework combining Shape Up appetite-setting, "cut the list in half twice," an end-to-end "scooter not axle" value test, Wizard-of-Oz testing before automating, and an upfront kill-on-time commitment | Defining MVP scope or fighting scope creep on a feature that keeps growing |
| [`changelog-generator`](skills/changelog-generator/SKILL.md) | Generates consistent, auditable release notes directly from Conventional Commits — auto-detects the correct MAJOR/MINOR/PATCH semver bump, renders a Keep a Changelog-style document, and pairs with a CI commit-format linter and a mandatory human-approval gate | Auto-drafting release notes and the correct semver bump straight from Conventional Commits |
| [`api-design-reviewer`](skills/api-design-reviewer/SKILL.md) | A static REST API design review — lints naming/method/status-code/error-format conventions, diffs two spec versions to classify breaking vs. non-breaking changes, audits the versioning strategy, and produces a weighted design scorecard | Reviewing a REST API's design consistency before it ships, or diffing two spec versions for breaking changes |
| [`architecture-decision-records`](skills/architecture-decision-records/SKILL.md) | Captures architectural decisions as structured ADRs (Michael Nygard format) the moment they're made — auto-detects decision moments, extracts context/alternatives/consequences, and only ever writes a file after explicit user approval | Capturing why a significant architecture choice was made, in a structured, approved, indexed ADR |
| [`runbook-generator`](skills/runbook-generator/SKILL.md) | Generates a standardized operational runbook for a service — start/stop/health-check/maintenance/incident-response/rollback/escalation sections, each critical step paired with an expected-output verification check | Writing an operational runbook for a service whose every critical step is paired with a verification check |

## This week's 7 skills (2026-W36)

| Skill | What it does | Use it for |
|---|---|---|
| [`observable-share`](skills/observable-share/SKILL.md) | Before anything gets shared outward, requires three written answers (what's the one thing this says, what live source backs every number, what watches it and fixes it when it breaks), plus a hard word budget and a "stale must look stale" rule | Any report, dashboard, or status post with numbers in it, especially catching staleness that looks healthy |
| [`overnight-product-factory`](skills/overnight-product-factory/SKILL.md) | An unattended build-and-deploy pipeline that only ships on a hard gate — a unique canary token must round-trip through both the QA probe and the live health probe, and a failed deploy triggers an independently-verified rollback | Handing a defined product idea to an agent overnight and getting back a trustworthy SHIPPED/BUILT/STOPPED_AT_GATE report instead of an unverified "done" claim |
| [`second-machine-offload`](skills/second-machine-offload/SKILL.md) | Turns a second machine you own into a safe batch worker for CPU-bound jobs — a health check, a secrets-excluding file sync, and a single round-trip command with a verifiable receipt | Offloading compiles, transcodes, test sweeps, or bulk data jobs off your primary machine without ever putting its credentials on the second one |
| [`ci-triage`](skills/ci-triage/SKILL.md) | Triages every red CI run across your repos by classifying each failure's root signature — infrastructure "never started" vs. a genuine "step failed" — so a rerun is only attempted on the classes it can actually fix | Stopping a billing outage or runner regression from being misdiagnosed as a wave of unrelated flaky tests |
| [`deletion-safety-gate`](skills/deletion-safety-gate/SKILL.md) | Before deleting a worktree, clone, or cache, runs a fail-closed reference check across scheduled jobs, config files, running processes, and shared git object stores — SAFE only if every screen completes and finds zero references | Any bulk cleanup or "reclaim disk space" pass, so you never delete a directory a scheduled job is still executing out of |
| [`gate-erosion-audit`](skills/gate-erosion-audit/SKILL.md) | Audits an existing safety gate or verifier for five specific ways enforcement silently stops working — fail-open on error, opt-in-by-default, self-supplied evidence, a single unenforced entry point, and asymmetric normalization | Reviewing a gate you're about to trust more, or after a "the gate should have caught this" incident |
| [`skill-suite-router`](skills/skill-suite-router/SKILL.md) | Once a personal AI-agent skill library grows past a few dozen entries, groups related skills behind thin "suite" router skills that only route, so the top-level skill list stays short and trigger phrases stop colliding | A skill/command library that's gotten long enough that two skills compete for the same trigger phrasing |

## Special release — The Stack (2026-08-10)

A one-time distillation of two years of daily AI-tooling use (IDE assistants →
a home-grown multi-agent orchestration platform → CLI agents → a multi-CLI,
multi-model estate) into three things:

- **[`THE-STACK.md`](THE-STACK.md)** — the full write-up: what each era taught,
  the discipline layer, the skills worth installing in order, the twelve
  background agents that should always be running, and how to compose multiple
  CLIs and models.
- **[`agents/`](agents/)** — five drop-in, read-only subagent definitions (the
  "verifier bench"): adversarial-verifier, hostile-reviewer,
  completeness-critic, cheap-grader, researcher.
- **Eight new skills** filling gaps the earlier batches assumed but never
  covered:

| Skill | What it does | Use it for |
|---|---|---|
| [`verification-labels`](skills/verification-labels/SKILL.md) | A four-label vocabulary (VERIFIED / CODE-SHIPPED-NOT-VERIFIED / BLOCKED / INCONCLUSIVE) every agent completion claim must carry, each backed by the exact probe that justifies it | Making "done" impossible to fake in agent status reports, and turning "are you sure?" arguments into evidence lookups |
| [`compaction-contract`](skills/compaction-contract/SKILL.md) | A fixed five-section session-summary template that quotes exact paths/errors/flags instead of paraphrasing them | Long agentic sessions that get compacted or handed off, so the next session resumes without re-deriving state |
| [`adversarial-planning`](skills/adversarial-planning/SKILL.md) | Deep planning for non-trivial changes: parallel research agents, competing designs, then a mandatory attack pass before any implementation | Features, refactors, migrations, and anything you'll hand to an autonomous agent to execute unattended |
| [`model-lane-routing`](skills/model-lane-routing/SKILL.md) | Stable role→model-tier lanes (strongest plans/verifies, cheaper executes, a different vendor judges) that survive model-generation churn, with live-pricing re-verification | Designing multi-model pipelines and monthly cost reviews |
| [`fanout-cost-pinning`](skills/fanout-cost-pinning/SKILL.md) | Pins every spawned subagent to the cheapest adequate model, closing the silent-inheritance leak where parallel readers run on your apex-priced main model | Anything that fans out parallel subagents, and investigating a surprising AI bill |
| [`multi-cli-constitution`](skills/multi-cli-constitution/SKILL.md) | One shared rules file + capability routing table + compiled policy block that keeps several AI CLIs behaviorally identical | The day you add a second AI coding CLI |
| [`background-agent-roster`](skills/background-agent-roster/SKILL.md) | The twelve standing background agents worth running on any machine hosting unattended AI automation, plus the receipt-file discipline that keeps them honest | Growing a scheduled-automation estate without silent three-week outages |
| [`agent-memory-sync`](skills/agent-memory-sync/SKILL.md) | Git-backed persistent agent memory — one fact per file, typed frontmatter, an always-loaded index, and a scheduled commit/rebase/push sync | Making what an agent learned survive sessions, machines, and even switching agent tools |

## This week's 3 skills (2026-W31)

| Skill | What it does | Use it for |
|---|---|---|
| [`chat-platform-agent-bridge`](skills/chat-platform-agent-bridge/SKILL.md) | Wires an external chat platform (Telegram, Discord, SMS, etc.) into an AI agent so you can send it a prompt from your phone and get the reply back in the same chat, with untrusted-input quarantining and sender allow-listing built in | Sending your agent a prompt from your phone while away from your desk, or building a lightweight remote control for an unattended agent without exposing a web endpoint |
| [`production-quality-autopatch-loop`](skills/production-quality-autopatch-loop/SKILL.md) | Continuously scores live production conversation/interaction transcripts against a quality rubric, auto-drafts a minimal prompt-only fix as a pull request, and auto-merges it only once it clears a strict multi-reviewer safety gate | A deployed conversational or text-generating product where you want quality regressions caught from real traffic and small prompt fixes shipped automatically, never auto-merging an unreviewed or oversized change |
| [`agent-burst-resource-prep`](skills/agent-burst-resource-prep/SKILL.md) | A pre-flight routine that frees RAM and drops memory pressure on your machine so it can safely run a larger batch of parallel AI-agent sessions than usual, then restores normal state afterward | Right before spawning a larger-than-normal parallel AI-agent fan-out, or after noticing a big parallel run swapping/thrashing instead of speeding up |

This week's batch was intentionally short — most of what was newly modified in the source skill collection this cycle either duplicated a method already published in an earlier week, or was too tightly coupled to private/internal infrastructure to responsibly generalize. Better a short honest batch than padding with weak entries.

## Week of 2026-07-19

| Skill | What it does | Use it for |
|---|---|---|
| [`architecture-invariant-audit`](skills/architecture-invariant-audit/SKILL.md) | A read-only, dependency-free script that checks a layered codebase against documented architecture rules (layer crossings, legacy reuse, anti-pattern regressions, doc drift) and fails CI when they're violated | Enforcing a layered architecture boundary, tracking a strangler-pattern legacy file's shrink, or catching a previously-fixed anti-pattern before it regresses elsewhere |
| [`policy-prompt-drift-check`](skills/policy-prompt-drift-check/SKILL.md) | Compares a code-level policy module against the natural-language prompt it governs, flags missing anchors and direct ALLOW/FORBID contradictions, and emits a per-policy ALIGNED/WARN/DRIFT verdict | Before merging a PR that touches a policy/constants module shared with a prompt file, or after any prompt rewrite |
| [`git-identity-guard`](skills/git-identity-guard/SKILL.md) | Pre-push check that verifies the active git author email, authenticated gh CLI account, and target remote all match what you declared for this repo, and refuses to push on any mismatch | Working across a personal and a work GitHub account (or several client accounts) on the same machine |
| [`safe-project-retirement`](skills/safe-project-retirement/SKILL.md) | Enumerates every surface tied to a dead project (repos, scheduled jobs, dashboards, notes), gets human confirmation, then archives everything reversibly with an undo manifest instead of deleting it | Cleaning up a finished or abandoned project without hunting down every cron job and dashboard entry by hand |
| [`cross-repo-work-recap`](skills/cross-repo-work-recap/SKILL.md) | Pulls a structured, evidence-backed recap (shipped / in-flight / at-risk) of work across multiple local git repos over a time window, cross-referenced with personal notes | Answering "what did you actually get done this week" across several repos without reconstructing it from memory |
| [`agent-observability-bundle`](skills/agent-observability-bundle/SKILL.md) | Builds a fully-local, zero-cost observability bundle for an AI coding agent — a status line, a hallucination-blocking turn-end hook, and an optional periodic quality grader | Getting visibility into context usage, cost, and unverified "done" claims from your AI coding agent without a paid monitoring service |
| [`text-to-image-bakeoff`](skills/text-to-image-bakeoff/SKILL.md) | Wraps OpenAI gpt-image-1, Fal's Flux Pro, and Google Imagen text-to-image APIs behind one small script with a bake-off comparison mode, backend health tracking, and a reusable prompt template | Generating hero art or concept backdrops when no image-generation MCP/tool is available, or comparing providers before picking a default |
| [`evidence-gated-delegation`](skills/evidence-gated-delegation/SKILL.md) | Before letting a secondary agent, worker fleet, or automation pipeline act on your behalf, requires a proven track record plus deterministic post-hoc verification — never trusts the delegate's own self-report | Wiring up a second agent or automation pipeline that will act without your eyes on every step |
| [`legitimate-work-reroute`](skills/legitimate-work-reroute/SKILL.md) | Recovers full-quality output when a safety classifier misreads legitimate, authorized defensive-security work as an attack because of how the request is worded, without ever evading a genuine restriction | An authorized defensive-security task comes back visibly weaker or refused because it was worded in attack-shaped language |
| [`environment-drift-hunter`](skills/environment-drift-hunter/SKILL.md) | Runs a scheduled and on-demand battery of deterministic, no-LLM checks over a local dev/automation setup and surfaces a ranked, evidence-backed finding list with an autofix-safe flag | Catching doc-vs-code drift, orphan jobs, security-default drift, and committed secrets before they turn into a real incident |

## Week of 2026-07-12

| Skill | What it does | Use it for |
|---|---|---|
| [`negative-prompt-leakage`](skills/negative-prompt-leakage/SKILL.md) | Warns against spelling out literal forbidden phrases in ✗-example prompt blocks — models pattern-match into them and reproduce the exact thing you forbade | Prompts where the model keeps producing an output you explicitly told it never to produce |
| [`fail-closed-guards`](skills/fail-closed-guards/SKILL.md) | Makes sure a guard's missing-data fallback REFUSES the action instead of allowing it, and that every write-site actually populates the field the guard reads | Writing or reviewing any permission check, gate, or precondition with a fallback default |
| [`twilio-a2p-10dlc-compliance`](skills/twilio-a2p-10dlc-compliance/SKILL.md) | Decodes Twilio 10DLC A2P rejection codes, gives the exact website compliance checklist, and covers the non-obvious delete-and-repost resubmission mechanics | A FAILED/rejected Twilio A2P campaign, or building an SMS opt-in flow before submitting one |
| [`skill-estate-guardian`](skills/skill-estate-guardian/SKILL.md) | Lints your own AI-agent tooling (skills, agents, workflows, hooks) for leaked tokens, retired model IDs, unpinned models, and gate docs with no real enforcement | A pre-flight check after writing/editing a skill or agent, or a periodic estate cleanup |
| [`roast-me`](skills/roast-me/SKILL.md) | Multi-round adversarial questioning across failure modes, edge cases, security, and performance that forces you to defend a design before you build it | Stress-testing a plan or architecture decision before you commit to building it |
| [`ai-tells-check`](skills/ai-tells-check/SKILL.md) | A fast linter for the highest-signal "AI-slop" tells in generated frontend/marketing copy — em-dashes, numbered eyebrows, BETA labels, filler phrases | A fast last check after generating any landing page, hero section, or marketing UI |
| [`data-illustration`](skills/data-illustration/SKILL.md) | Turns scores/metrics into an accurate, data-driven SVG illustration instead of a generic chart, with AI-generated imagery layered in only as atmosphere | Visualizing scores/metrics/dimensions when a plain bar/line/pie chart would be boring or off-brand |
| [`agent-engineering-checklist`](skills/agent-engineering-checklist/SKILL.md) | A curated checklist of ~18 evidence-grounded rules for building reliable AI agents — tool-use gating, verification-before-trust, context engineering, trust boundaries | Designing a new agent/workflow, or reviewing an existing one for reliability gaps |
| [`agent-quality-loop`](skills/agent-quality-loop/SKILL.md) | Iteratively grades and improves a conversational agent's prompt quality via synthetic dialogs + hard checks + an LLM judge, with human-approved targeted edits | After any meaningful change to a conversational agent's system prompt, or as a pre-release regression gate |
| [`ai-ugc-video-pipeline`](skills/ai-ugc-video-pipeline/SKILL.md) | A gated pipeline for AI-presenter short-form marketing video, with hard-won fixes for the media-validation, audio-sync, and judge-hallucination traps | Producing or re-cutting a short-form AI-presenter product/marketing video |

## Week of 2026-07-06

| Skill | What it does | Use it for |
|---|---|---|
| [`expert-fanout`](skills/expert-fanout/SKILL.md) | Spawns N domain-expert subagents in parallel to audit a codebase/product/design from different angles, then synthesizes convergent vs. divergent findings | Breaking a surgical-patch loop, getting a second opinion before a risky change |
| [`doc-iterate`](skills/doc-iterate/SKILL.md) | Processes inline `[REVIEWER: ...]` comment markers in shared docs, applies edits in place, flags contradictions | Async doc review between collaborators without a heavyweight commenting tool |
| [`bug-replay`](skills/bug-replay/SKILL.md) | Turns every fixed bug into a permanent regression fixture and replays the whole set before shipping | Catching regressions on bugs you already fixed |
| [`ship-as-artifact`](skills/ship-as-artifact/SKILL.md) | Renders a finished deliverable as a self-contained hosted page instead of a terminal dump | Reports, briefs, audits, and design/mockup previews meant to be shared |
| [`offload`](skills/offload/SKILL.md) | Routes self-contained work onto a secondary AI backend to save your primary quota, then verifies the result yourself | Being low on quota, parallelizing work, getting an independent second opinion |
| [`quality-gate-registry`](skills/quality-gate-registry/SKILL.md) | Maps every "done" claim to the specific proof required before you say it | Preventing confidently reported but unverified "it works" claims |
| [`staff-code-review`](skills/staff-code-review/SKILL.md) | A maximum-depth, multi-agent review panel that auto-locates the diff, fans out cross-functional reviewers, and adversarially verifies findings | Pre-merge high-stakes diffs, production-readiness audits |
| [`production-gauntlet`](skills/production-gauntlet/SKILL.md) | A looped, dual-verification KPI gate you run before calling anything non-trivial "done" | Wanting real walk-away quality on something you built, fixed, or deployed |
| [`autobuild-loop`](skills/autobuild-loop/SKILL.md) | An end-to-end build pipeline (plan → swarm → docs → QA → code quality → canary → summary) gated stage-by-stage on verification artifacts | A defined-end-state build you want to walk away from and trust |
| [`skill-miner`](skills/skill-miner/SKILL.md) | Mines your own session transcripts for repeated workflow patterns and drafts candidate reusable skills for approval | Discovering which of your repeated workflows deserve to become skills |

## Machine-readable feed

[`skills.json`](skills.json) lists every skill from every week in a
structured format (`{ updated, weeks: [{ week, date, skills: [{ name, slug,
description, useFor, path }] }] }`), if you want to build tooling on top of
this feed instead of reading the table by hand.

## License

MIT — see [LICENSE](LICENSE).

### 2026-W53 (2027-01-01)

| Skill | What it does | Use for |
|---|---|---|
| [Deliverable SLO Audit](skills/deliverable-slo-audit/SKILL.md) | Classify every deliverable as live-working, degraded, owner-held, or unwired using read-only live probes and end-to-end wiring checks; never count reports, exit-0 wrappers, or stale artifacts as passing. | deliverable SLO and wiring audits |
| [Live Product Check](skills/live-product-check/SKILL.md) | Verify that a deployed product actually performs its core job through public addresses, not just that its front page returns a success status. | post-deploy live product verification |
| [Multi-CLI Lane Runtime Traps](skills/multi-cli-lane-runtime-traps/SKILL.md) | Avoid recurring process-group, worktree-permission, auth-expiry, approval-hang, and flag traps when launching detached multi-CLI or headless agent lanes. | headless multi-agent lane launch checks |
| [Test Strength Check](skills/test-strength-check/SKILL.md) | Measure whether tests would fail when changed code is deliberately broken, using mutation testing on changed lines in isolated copies. | mutation-based test strength checks |

### 2026-W53 (2026-12-31)

| Skill | What it does | Use for |
|---|---|---|
| [Mutation Testing for Changed Code](skills/mutation-testing-changed-code/SKILL.md) | Determine whether a test suite would fail if changed code were wrong by introducing deliberate breaks in copies and running the tests after each break. | mutation testing changed code |
| [Functional Product Liveness Audit](skills/functional-liveness-audit/SKILL.md) | Verify that a live product performs its core job, not just that its front page or health endpoint responds, by asking each product a question only a working product can answer and walking pages as a visitor. | functional liveness audit |
| [Detached Agent Lane Safety](skills/detached-agent-lane-safety/SKILL.md) | Prevent silent failures when launching detached or headless multi-agent lanes by isolating process groups, checking sign-in expiry, bounding approvals, separating worktrees, and enforcing non-interactive flags. | detached agent lane safety |

