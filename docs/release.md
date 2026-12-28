# Release, CI/CD and repository controls

Live site: **https://zer-0ne.github.io/open-tool-index/**
Repository: https://github.com/Zer-0ne/open-tool-index (public, `main` protected, `gh-pages` branch retired)

## Current production state (28 December 2026)

- **Active CI:** `.github/workflows/catalog-ci.yml` runs the `catalog-validation` job on pull requests to `main`, pushes to `main`, `merge_group` and manual dispatch. It checks the catalog (`scripts/build.py --check`), Python and Node unit tests, submission JS, typecheck, Next.js static build, export/SEO/security audits, `npm audit --audit-level=low` and the Playwright browser suite. First real PR run: [52262907255](https://github.com/Zer-0ne/open-tool-index/actions/runs/52262907255) — success.
- **Active deployment:** `.github/workflows/pages.yml` runs on every push to `main`, daily at `17 3 * * *` UTC and manual dispatch. It regenerates the catalog and views, refreshes public GitHub stars/forks with a job-local `GITHUB_TOKEN`, builds `web/out`, runs all export/browser gates, uploads the Pages artifact and deploys it with `actions/deploy-pages`. First verified Actions deployment: [52263444846](https://github.com/Zer-0ne/open-tool-index/actions/runs/52263444846) — success. Push-triggered deployment of CSP hardening: [52265454520](https://github.com/Zer-0ne/open-tool-index/actions/runs/52265454520) — success.
- **Pages publishing:** `build_type: workflow`, HTTPS enforced, repository variable `PAGES_ENABLED=true`; the live URL is unchanged. The legacy `gh-pages` branch was deleted only after the first Actions deployment was verified. GitHub's auto-registered `pages-build-deployment` workflow name can remain in the Actions list, but Pages no longer builds from a branch.
- **Main protection (read back from the API):** pull request required; `catalog-validation` required with `strict: true` (branch must be up to date); `enforce_admins: true`; required approving reviews `0` (sole maintainer cannot approve their own PR; review is via PR diff + required CI); dismiss stale reviews; linear history required; conversation resolution required; force pushes disabled; deletions disabled. Repository merge settings allow squash merges only (merge commits and rebases disabled). Native merge queue is unavailable for this personal repository; use squash PR merges plus strict CI (`merge_group` is wired for future migration).
- **Workflows permissions:** build jobs are read-only (`contents: read`, plus `pages: read` for `configure-pages`); only the `github-pages` deploy job has `pages: write` and `id-token: write`. Actions remain pinned to the existing full SHA commits, verified to exist upstream. No `pull_request_target`, third-party secrets or contributor-text interpolation.
- **Daily metadata:** the scheduled Pages run refreshes public GitHub star/fork snapshots (latest production snapshot `2026-12-28T09:23:52Z`, 29 `ok`, 0 `stale`, 0 `unavailable`).

## Security headers and hosting limitations

GitHub Pages response headers were checked on the live origin: HTTP/2 200, `strict-transport-security: max-age=31556952`, and **no** `Content-Security-Policy`, `X-Frame-Options`, `X-Content-Type-Options` or `Referrer-Policy` response headers. GitHub Pages does not support custom response headers on this plan, so only meta-deliverable controls are implemented:

- Every exported HTML file (58 files: Next routes, 404 pages and copied policy pages) includes a strict, hash-aware meta `Content-Security-Policy`: `default-src 'self'`; `script-src 'self'` plus SHA-256 hashes of every inline script; `style-src 'self'`; `img-src 'self' data:`; `font-src 'self'`; `media-src 'self'`; `connect-src 'self' https://api.github.com`; `object-src 'none'`; `base-uri 'self'`; `form-action 'self' https://github.com`; `frame-src 'none'`; `manifest-src 'self'`. No `unsafe-inline` or `unsafe-eval`. Inline style attributes and event handlers fail the build instead of weakening the policy.
- Every exported HTML file also includes `<meta name="referrer" content="no-referrer">`.
- `scripts/harden_export.py` runs automatically as the npm `postbuild` step; `scripts/audit_security_export.py` recomputes every inline-script hash and verifies the meta tags, ordering and policy in CI and locally.
- **Hosting limitations:** `X-Frame-Options`, `X-Content-Type-Options: nosniff`, an HTTP `Referrer-Policy` header, and CSP `frame-ancestors` cannot be delivered through meta tags and remain unavailable without a proxy/CDN or custom domain/paid service. No DNS change, paid service or weak `'unsafe-inline'` workaround was used. Clickjacking protection therefore relies on browser/frame behavior that this host does not let us configure; this is documented, not claimed solved.

## Search / indexing status

- Live sitemap `https://zer-0ne.github.io/open-tool-index/sitemap.xml` has 55 unique canonical routes; all return HTTP 200 and match their canonical URL, unique title/description, one H1, structured data (43 JSON-LD blocks) and the hardened meta tags. Local assets checked (19 unique script/style files plus catalog, metadata, llms.txt, sitemap, .nojekyll) all return 200.
- `robots.txt`: `https://zer-0ne.github.io/robots.txt` returns 404 and `https://zer-0ne.github.io/open-tool-index/robots.txt` returns 404. A project subpath cannot own the origin-root robots.txt; a 404 at the origin means no robots rules are published (crawling is not blocked by robots), but this is a host-level limitation.
- **Search Console: not submitted.** No Google Search Console ownership or credentials exist in this environment, and no verification meta/file is present. The owner must verify `https://zer-0ne.github.io/open-tool-index/` in Search Console and submit the sitemap URL; do not claim submission or indexing before that.
- **Indexing / AI citations: unverified.** A site-scoped web search returned no observed results at audit time. No ranking or citation is claimed.

## Local verification commands

```sh
python3 scripts/build.py --check
python3 -m unittest discover -s tests -v
node --check docs/editorial.js && node --check docs/submission.js && node tests/submission.test.js
cd web && npm ci --ignore-scripts --no-fund --no-audit
npm run typecheck && npm test && npm run build   # postbuild hardens web/out
npm audit --audit-level=low
npm run test:e2e
cd .. && python3 scripts/verify_web_export.py && python3 scripts/audit_web_seo.py && python3 scripts/audit_security_export.py
```

## Rollback and maintenance

- Revert a bad change with a reviewed PR; the next `main` push regenerates and deploys automatically. A failed deploy can be re-run from Actions → "Deploy catalog to GitHub Pages" (or `workflow_dispatch` on `main`).
- Keep the catalog generated: edit `entries/*.json`, run `python3 scripts/build.py`, and let CI validate. `scripts/build.py --check` fails on stale committed views.
- Do not push directly to `main`; keep PR-only squash merges, strict `catalog-validation` and admin enforcement.
- The retired `gh-pages` branch is intentionally gone; the Actions artifact is the only Pages source.

## Sources
- [Protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
- [Merge queue eligibility](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)
- [Pages custom workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
- [Pages HTTPS](https://docs.github.com/en/pages/getting-started-with-github-pages/securing-your-github-pages-site-with-https)
- [CSP via meta](https://www.w3.org/TR/CSP3/#meta-element)
