# Native target campaign

This runbook turns native target verification into a reproducible, privacy-safe pipeline without promoting the active target contract.

## 1. Prepare

Create an external commands JSON with exactly four command arrays: `version`, `discovery`, `load`, and `trigger`. Every command must start with the same absolute runtime binary path; wrappers and PATH-only executable names are rejected. Commands are hashed into the plan but their raw arguments are not copied into repository evidence.

Create a separate assertions JSON with exactly `discovery`, `load`, and `trigger`. Each stage must bind an independent semantic assertion with `stream=stdout|stderr|combined`, a bounded `contains` canary, and explicit `case_sensitive`. The assertion body is hashed into the plan; raw assertion text and runtime output are not written into evidence. A stage only passes when the runtime exits 0 **and** its semantic assertion matches. The assertion canary must not appear in that stage's command argv; prepare and run both reject self-fulfilling commands that embed the expected answer.

```bash
bash scripts/devkit.sh target native-campaign prepare \
  --target claude-code \
  --profile core \
  --runtime-binary /absolute/path/to/claude \
  --runtime-version 2.1.138 \
  --authority-id ci-native-conformance \
  --execution-authority ci-approved \
  --verification-backend ci-provenance-verifier \
  --auth-mode home \
  --commands-json /absolute/private/commands.json \
  --assertions-json /absolute/private/assertions.json \
  --receipt-path reports/runtime/claude-native.json \
  --plan-out /tmp/native-plan.json \
  --candidate-contract-out /tmp/claude-runtime-candidate.json \
  --summary-json
```

Prepare binds the current static target contract, exact ADK source version, skills-only rendered bundle digest, runtime binary digest/version, trust backend, authority, receipt path and four command digests. It also creates a future runtime target-contract candidate whose normalized contract digest is stable before evidence is added.

The candidate is not an active contract. Do not copy it into `manifests/target-contracts/` yet. Campaign CLI outputs that resolve inside the repository are restricted to `reports/runtime/`; plan/candidate/final-contract files should normally stay in an external temporary directory until owner review.

## 2. Run

```bash
bash scripts/devkit.sh target native-campaign run \
  --plan /tmp/native-plan.json \
  --candidate-contract /tmp/claude-runtime-candidate.json \
  --commands-json /absolute/private/commands.json \
  --assertions-json /absolute/private/assertions.json \
  --runtime-binary /absolute/path/to/claude \
  --evidence-out /tmp/native-evidence.json \
  --summary-json
```

The runner first executes the explicit runtime version probe and requires the planned version string. It then creates one isolated project root, places the rendered bundle under the reviewed native project configuration directory (`.claude/` for Claude Code, `.opencode/` for OpenCode), and runs independent discovery/load/trigger commands with the project root as cwd. The relative `skills/...` layout from the target contract is therefore evaluated through the runtime's real project-level discovery surface.

Default `--auth-mode none` omits HOME. `--auth-mode home` exposes only HOME/XDG cache plus certificate paths; provider tokens and the parent process environment are not inherited automatically. HOME is preserved separately from the temporary project config root, so project-local skills can be tested without replacing Claude's user config/credential directory. Each stage also receives `ADK_TARGET_PROJECT_ROOT` and `ADK_TARGET_ROOT`; the latter points to the reviewed project config directory.

Raw stdout/stderr, raw commands, and raw assertion text are never written to evidence. Evidence records byte counts, SHA-256 digests, assertion identity/result digests, semantic PASS/FAIL, start/end time, duration, result digest and a non-secret environment projection. Output is bounded and execution is time-limited.

The runner enforces **one shared output-byte budget for stdout and stderr combined** on every invocation, including the runtime version probe. Splitting output across two streams must not double the permitted capture. Going over the aggregate cap fails closed with `native_campaign_output_budget_exceeded`; retained evidence still excludes raw output. The timeout applies to the **entire process lifecycle**, including concurrent stdout/stderr drain completion. If an exited launcher leaves descendants holding inherited pipes open, the runner terminates the POSIX process group and cancels remaining read tasks when the deadline expires; no late pipe EOF can turn that campaign into PASS.

For `stream=combined`, semantic assertions evaluate `stdout + LF + stderr`, never a literal backslash-`n` separator. Native campaign commands preflight the whole output set before reading campaign inputs or starting any runtime stage, then recheck immediately before publication. Output paths must be distinct regular-file paths, including external outputs: directories, FIFOs, symlink components, `..`, overlapping parent/child paths, hard-link aliases and aliases of campaign input files are rejected. These checks supplement, but do not replace, trusted execution-environment isolation.

For prepare/finalize multi-output publication, all documents are encoded and staged before the first destination changes. If a later replacement fails, earlier outputs are restored to their original bytes and permissions; previously absent outputs are removed. If restoration itself fails, the original backup is retained and its path is reported for recovery. This is compensation for observed failures, not a crash-atomic multi-file transaction. The caller must retain control of parent directories and coordinate same-user concurrent writers; do not blindly retry after a reported recovery failure before checking the named backup and destinations.

Any stage failure blocks subsequent stages. A failed or blocked campaign returns non-zero and cannot be finalized.

## 3. Finalize

Only a complete three-stage campaign can produce a native conformance receipt:

```bash
bash scripts/devkit.sh target native-campaign finalize \
  --plan /tmp/native-plan.json \
  --candidate-contract /tmp/claude-runtime-candidate.json \
  --evidence /tmp/native-evidence.json \
  --receipt-out reports/runtime/claude-native.json \
  --final-contract-out /tmp/claude-runtime-final.json \
  --summary-json
```

Finalize creates an `adk-native-target-conformance-receipt/v2` and fills the future target contract with receipt identity, digest and verified timestamp. It refuses to overwrite the active target contract.

The result is only `ready-for-signature-and-registry`. It is not certified and has no release authority.

## 4. Signature, registry, promotion

After finalize:

1. Sign/attest the exact receipt with the reviewed external/CI provenance authority.
2. Add the receipt canonical digest, Sigstore bundle digest/path, target scope, certificate identity/issuer and digest-pinned cosign binary to the managed trust registry.
3. Verify the future contract using the production loader.
4. Review and separately promote the target contract from static to runtime.

Skipping any step is forbidden. Source-layout probes, campaign fixtures or unsigned receipts cannot replace native certification.

## Hosted Claude Code campaign lane (7.9.0)

`.github/workflows/native-claude-conformance.yml` is the reviewed hosted execution lane for the G21 Claude Code campaign. It is deliberately **manual-only** and fail-closed:

- dispatch only from `main` with `confirmation=RUN_REAL_NATIVE`;
- require an exact `@anthropic-ai/claude-code` package version and an explicit model identifier;
- require the repository secret `ANTHROPIC_API_KEY`; the secret is written only to a mode-0600 runner-temp file and exposed to Claude Code through a user-level `~/.claude/settings.json` `apiKeyHelper`;
- install the exact runtime, bind its absolute binary digest/version, and run the canonical semantic-v2 prepare/run/finalize path with `auth_mode=home`;
- use project-local `.claude/skills` from the reviewed target layout and a uniquely identifiable core Skill canary to reduce global-source collision risk;
- keylessly sign the **canonical** receipt bytes with GitHub OIDC, verify the Sigstore bundle immediately, build a managed trust-registry candidate, and validate the future target contract through an isolated production-loader copy;
- upload only the bounded candidate evidence package. Private commands/assertions, provider secret, user settings and key-helper material are not uploaded.

The hosted lane never writes the active trust registry or target contract, never pushes a branch, never opens/merges a PR, and never grants release authority. A successful run therefore means **candidate-owner-review-required**, not `certified`. Owner review and repository promotion remain separate changes, followed by an exact ADK Release and Root promotion before G21 can close.

The workflow uses explicit project Skill invocation for discovery/load checks and a natural-task trigger check. The semantic canaries are independent from the command argv, so exit-zero or prompt echo alone cannot satisfy the campaign.

### Retained failure diagnostics

After exact-source verification, Python setup and runtime installation succeed, a later workflow failure can upload `g21-claude-native-failed-diagnostics-SHA-RUN-ATTEMPT`. The original failing step and job remain failed. The collector and uploader each have a two-minute limit; neither retries a provider call or continues finalization, signing or promotion. Earlier bootstrap failures remain in the ordinary job logs because the trusted diagnostic runtime is not ready.

The failure artifact contains only `diagnostics.json`, with schema `adk-native-hosted-campaign-diagnostics/v1` and status `failed-campaign-diagnostics`. It records the exact source and workflow run identity, last successful phase, failed phases, explicit not-run phases, and available validated Native observations. A phase that attempted execution without an accepted observation file is `evidence-unavailable`. A later signing failure may retain three passing observations while the overall artifact and workflow remain failed.

The collector inspects only six fixed JSON filenames: `plan.json`, `evidence.json`, `prepare-summary.json`, `run-summary.json`, `finalize-summary.json` and `production-loader.json`. Each is limited to 1 MiB and must be a regular file under a path without symlink components. Ambiguous or malformed JSON, excessive nesting, unknown schema fields and unsafe files produce fixed rejection codes. Accepted files contribute only bounded numeric fields, SHA-256 digests and known status/reason enums. Free-form error messages, runtime identifiers, environment text and paths are withheld, including when the input schema permits those strings. The artifact is limited to 64 KiB and is written into a new private directory.

No raw input file, command, assertion, stdout/stderr, credential, auth helper, user setting, receipt, signature or registry candidate is copied into failure diagnostics. The collector does not enumerate runner-temporary files. It creates no Native qualification evidence and always reports `lifecycle_authority=none-diagnostics-only`, `release_authorized=false` and no target or registry promotion. A successful collection means that diagnostic metadata was retained; it cannot close G21 or replace a real successful campaign, signed receipt, production-loader verification and Owner review.


## Project layout authority

`manifests/native_campaign_target_layouts.json` is the reviewed source for native campaign project configuration roots. It is freshness-bounded and must cover every direct target. The current mappings are:

- `claude-code -> .claude`, backed by the Claude Code Skills documentation.
- `opencode -> .opencode`, backed by the OpenCode Skills and configuration documentation.

This manifest is execution-layout metadata, not a target-contract wire format. Changing it requires source-version review and regression. Native campaign plan/evidence/receipt are independently versioned; the active certification path is the v2 hard-cut described below.


### Authentication and global-skill caveat

`auth_mode=home` intentionally preserves the user's normal HOME so an authenticated runtime can start. That can also make user-global runtime configuration/skills visible. Project-local placement therefore proves that the campaign bundle is on the native project discovery surface, but does not by itself prove that no global source can shadow or influence a skill. A real certification campaign must use a uniquely identifiable canary/skill identity or equivalent native evidence and must record any global-source collision risk; a project-layout PASS alone is insufficient for native certification.


## Semantic assertion hard-cut (7.6.0)

Native campaign v2 removes exit-code-only certification. A discovery/load/trigger process returning zero without the reviewed canary is a failed stage. The production loader accepts only v2 receipts with three independent assertion identities and three independent assertion-result digests, all marked `semantic_assertion_status=pass`.

There is intentionally no v1 fallback because no real native certification had been accepted before this hard-cut. Historical v1 design notes remain historical evidence only.
