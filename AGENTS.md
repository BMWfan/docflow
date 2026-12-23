# Docflow (InvoiceFlow)

## Project rules

- Preserve the existing MV3 manifest, plugin interface, download/duplicate detection, privacy commitments, CI and release policy. Read `README.md` and `.github/pull_request_template.md`.
- Follow existing feature/fix → release → main policy; only a release branch may PR to main. Main pushes can create tags/releases. No pushes, version bumps, releases, store submissions or deploys without separate explicit approval.
- Test with synthetic invoices, mock browser/Paperless transports and fake tokens only. Never open logged-in shop tabs, download actual invoices, upload documents, read extension storage, alter permissions or use live Paperless endpoints without separate approval.


## Agentic development (additive, development tooling only)

Read [framework methodology](.github/copilot-instructions.md), the
[shared ADF skill](.agents/skills/adf/SKILL.md) and
[project guide](docs/AGENTIC-DEVELOPMENT.md) before implementation.
Use the pinned native runner when the existing session and approved gates
support it, otherwise record the missing native check. The framework is
optional and never grants permissions. Keep existing product and security
rules intact; no remote writes, publication or deployment without explicit
separate owner approval.
