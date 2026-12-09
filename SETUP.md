# Install Terracotta dashboard

1. Extract the archive, then upload the contents of `Terracotta_Profile` to the **root** of your public profile repository `mdshahid286/mdshahid286`, not inside an extra folder. Replace the previous README and same-name files. Keep unrelated repository files.
2. GitHub's web uploader can omit hidden directories. Upload the other files first, then use **Add file → Create new file** to create `.github/workflows/update-profile.yml` with the contents of that file from the ZIP. Replace an existing workflow of that name rather than creating a duplicate. Remove/disable older profile-refresh workflows that would overwrite the same dashboard.
3. In Settings → Actions → General, allow GitHub Actions and workflow write access if your repository policy permits it. The workflow already requests `contents: write` explicitly.
4. In Actions, choose **Refresh profile metrics → Run workflow** on the default branch. Check the log for warnings. The initial dashboard uses the previously observed public profile snapshot dated Dec 5, 2026; unverified values are dashes.
5. The workflow runs on changes to its files, manually, and daily at 01:23 UTC. GitHub schedules are best effort, not instant. A successful run commits `assets/dashboard.png` and `assets/metrics.json` to the default branch. GitHub may cache the image temporarily.

## If metrics are missing

- No workflow visible: confirm `.github/workflows/update-profile.yml` exists on the default branch. If you upload via GitHub UI, create it separately.
- Push denied: check Actions permissions and branch protection. Do not disable protections indiscriminately.
- Contribution data unavailable: the default repository-scoped token may not have sufficient access to GitHub's GraphQL contribution query. An optional secret named `PROFILE_METRICS_TOKEN` containing a user-authorized token with public read access may help. Manage it only in GitHub's own Actions secrets settings; never put it into README, source files, or chat. No private-repository access is required or requested. The script still attempts public REST repository metrics if GraphQL fails.
- All API requests failed: the job fails without changing your existing dashboard.
- A partial request failed: the affected metric displays a dash; inspect the warning in the workflow. No guessed values are used.
- The entire page cannot be recolored by a GitHub README. The single opaque PNG removes internal gaps; the normal GitHub page outside the dashboard and the native links below remain theme-dependent.
- Individual links cannot be embedded in different regions of a single PNG on GitHub. Click the native project links directly below it.

Local commands (Linux, Python 3.12, Pillow, Liberation fonts): `python -m unittest discover -s tests -v`, `python scripts/render.py`. The renderer can work offline; the collector requires network access. The original approved design's illustration crops are stored locally. Tech labels are limited to previously described skills/projects; no fictional GitHub grades or traffic estimates are included.
