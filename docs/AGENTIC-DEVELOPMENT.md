# Agentic development in Docflow (InvoiceFlow)

Use [AGENTS.md](../AGENTS.md), the [shared ADF skill](../.agents/skills/adf/SKILL.md)
and [offline methodology](../.github/copilot-instructions.md). The
[manifest](../.github/agentic-methodology-manifest.json) identifies the exact
instruction-only snapshot independently of executable package identity.
No framework dependency is added to the product or its CI.
Existing provider rules, tests, security and owner approval boundaries prevail.

## Native session (optional)

Select the active task, exact editable paths, protected acceptance inputs and a
reviewed Python behavior gate as described in the skill. Keep state and
handover under an ignored, fresh `.specify/native/` path (unique per task).
When no persistent terminal or approved private access exists, follow existing
project checks and record native qualification as not-run.
Use the same session and provider, never auto-dispatch a nested agent. Existing
Claude delegation rules, where present, stay binding; only an already
authorized delegated implementation session runs this protocol.

Run the optional launcher without arguments to verify the pinned technical
package, then use `bash scripts/check-framework-pilot.sh --native-session --help`.
It reserves stdout for native protocol JSON; diagnostics go to stderr.
For shared or hard limits, use the launcher with preflight and the actual
host-confirmed remaining allocation, never invented counters. Example only:

```bash
bash scripts/check-framework-pilot.sh --preflight --remaining-seconds 120   --reserve-seconds 30 --remaining-iterations 1 --require runtime --require iterations
```

The central preflight must pass before starting the bounded native task.
Subtract elapsed preparation and preserve the review reserve. Stop on blocked
or unsupported limits; do not retry by dropping a constraint. The upstream
`docs/NATIVE-SESSIONS.md` is in the independently verified private framework
checkout, not the consumer.
Use `bash scripts/check-framework-pilot.sh --guidance` to verify the installed
guidance identity. Compare status, revision and policy digest with the
independently approved values before privately using
`bash scripts/check-framework-pilot.sh --guidance --print-guidance`.
Never paste private guidance or raw protocol data into public evidence.
All three routes verify the pinned package before executing the allowlisted
module; none grants authorization or dispatches an agent.
Choose a label matching the current session (`codex`, `copilot`, `claude`,
`gemini` or `other`); the label is not authentication. Use actual `--authorize`
and `--permissions-reviewed` flags only after permission and side effect review.
The runner is not a sandbox and does not replace independent review.
Ralph, hooks, external memory, automatic approvals and provider dispatch stay off.

## Approved private source (manual, not required for normal development)

Prerequisites: Bash, Git, sha256sum, uv and installed Python 3.12 (the upstream
CI series), an owner-reviewed Git source and approved build dependencies.
No automatic Python download is attempted; if missing, stop and arrange the
approved environment. Work in a disposable developer environment, not production.
Set `FRAMEWORK_GIT_URL` privately to the authorized HTTPS URL with a Git
credential helper, or a `file:///` URL for a trusted local Git clone.
Set `FRAMEWORK_COMMIT` privately to the full independently approved lowercase
Git revision; its SHA-256 digest is checked by the launcher.
Before building, independently verify source origin, exact revision and
object integrity with `git fsck`; the build executes code from that source.
If the package index is unavailable, the approved pinned build wheel may be
supplied using uv's build-constraints file (`UV_BUILD_CONSTRAINT`) only after
verifying it against the framework lockfile; do not disable TLS validation
or relax a package pin to complete installation.
Do not place tokens, URLs with embedded credentials, the private revision
or raw installation logs into public evidence. The optional launcher uses
a disposable environment/cache and checks installed VCS provenance, version,
dependency absence and bundled offline security guidance. A synthetic smoke
test is not product acceptance. Report blocked/not-run steps honestly.
The framework owner must approve private source access and review public
redistribution before publication.

## Existing project verification

Run `python3 scripts/check-adf-offline.py` for MV3, the CI-required files and JS syntax. `.github/workflows/ci.yml` remains authoritative (including branch/version policy and ZIP verification); this local check deliberately does not publish or build a release. If a selector or plugin behavior changes, add relevant synthetic fixture and browser tests and preserve existing plugin interface. The CI/release ZIP contains explicit runtime paths and excludes these development files.

For each implementation select a task-specific, protected behavior gate; the
offline script is only a static/final check and is not sufficient acceptance.
Run in a disposable environment with a trusted Node/Python/Git toolchain and
PATH. Node checks strip inherited NODE_* startup variables and do not execute
the product scripts.
Run the applicable existing checks, positive/negative controls and independent
review separately. Never silently weaken or replace a gate. Record evidence
and remaining blockers in the active issue/PR or existing handoff, without
posting or pushing unless the owner explicitly approves.

## Updating / rollback

Verify exact candidate revision and green upstream CI, review instructions
and security guidance, update the revision digest/version/guidance digest
together, and re-run previous and new pilots separately. Keep product release/
deployment policy unchanged. Roll back only the development-tooling patch in
a reviewed local change; do not reset a user's worktree or touch application data.
