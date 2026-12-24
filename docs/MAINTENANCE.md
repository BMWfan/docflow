# Maintenance changes through the release branch

The current staging target is `release/0.3.0`. Keep the main branch release gate intact.

1. When cutting the next release branch, update the Dependabot target and this document in the same maintenance change. Keep the previous target available until the new configuration reaches main. Version updates read the configuration from the default branch.
2. Review GitHub Actions updates against the staging branch. Check changed action sources and permissions. Do not copy automated changes directly to main.
3. The ADF marker allows hash-only update proposals. The central updater currently opens drafts against the default branch. Before integration, review the proposal and port only its verified launcher change to a fresh `feature/` branch from the active release branch. Open a PR into that release branch. Cross-link the proposal and staging PR. Never merge the original proposal into main. Do not copy private revisions or framework sources.
4. Run `bash -n scripts/check-framework-pilot.sh`, `python3 scripts/check-adf-offline.py`, the approved native pilot and normal CI. Check the archive and confirm that no development assets are packaged. Obtain independent review and owner approval. If any gate fails, leave the change open.
5. Only an independently authorized release PR with a matching manifest version may enter main. A push to main can publish a release. This maintenance change authorizes no release.

To opt out, remove the marker and the new update entry through the same staging route. Revert any accepted launcher update separately, restoring its previously verified pin.
