# Maintenance changes through the release branch

The current staging target is `release/0.3.0`. Keep the main branch release gate intact.

1. When cutting the next release branch, update the Dependabot target and this document in the same maintenance change. Keep the previous target available until the new configuration reaches main. Version updates read the configuration from the default branch.
2. Review GitHub Actions updates against the staging branch. Check changed action sources and permissions. Do not copy automated changes directly to main.
3. The ADF marker allows hash-only update proposals. The central updater currently opens drafts against the default branch. Before integration, review the proposal and port only its verified launcher change to a fresh `feature/` branch from the active release branch. Open a PR into that release branch. Cross-link the proposal and staging PR. Never merge the original proposal into main. Do not copy private revisions or framework sources.
4. Run `bash -n scripts/check-framework-pilot.sh`, `python3 scripts/check-adf-offline.py`, the approved native pilot and normal CI. Check the archive and confirm that no development assets are packaged. Obtain independent review and owner approval. If any gate fails, leave the change open.
5. Only an independently authorized release PR with a matching manifest version may enter main. A push to main can publish a release. This maintenance change authorizes no release.

## Default-branch activation and security updates

Activation on main is only part of an independently authorized, real product
release. Never bump the manifest solely to activate maintenance. A green
release-branch CI does not authorize publication. Keep the existing branch,
manifest, tag, independent-review and owner-approval gates. Before promotion,
verify that required checks, independent review and branch protection are
actually enforced; a CI workflow alone does not enforce merge protection.

Dependabot target-branch applies to version updates, not security updates.
For a security PR against main, review its exact dependency delta separately,
then port the fix using the current or a separately approved hotfix release
branch. Do not merge the original bot PR into main. Track its security status
until the fix reaches main; do not dismiss unresolved alerts or disable security
updates to enforce this routing.

ADF draft proposals against main are review inputs only. Verify the approved
candidate and previous revision through the private channel, compare the
staging launcher to both the expected old and proposed pins, and port only
the three verified pin assignments. Stop on staging drift or an inconsistent
pin tuple; do not overwrite a different staged update. Do not execute
unreviewed PR code with privileged credentials. Cross-link proposals and
staging PRs; reconcile duplicates and track each proposed update until main
has the approved pin.

When a new release branch is approved, update target-branch and this document
through that branch; keep the prior target available until main has received
the new configuration. Until then, review outstanding proposals against the
current target and reconcile duplicates before creating further PRs.

To opt out, remove the marker and the new update entry through the same staging route. Revert any accepted launcher update separately, restoring its previously verified pin.
