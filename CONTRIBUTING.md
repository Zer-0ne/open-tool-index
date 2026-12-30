# Add your tool
A working public project of any size is welcome: open-source software, indie startups, free or paid SaaS, browser utilities, APIs, CLI apps, desktop/mobile apps and MCP servers. No fee, backlink, star, or review purchase is required. No affiliation is implied.

1. Search [catalog.json](catalog.json) for the tool and canonical URL.
2. Fork this repo and add one new file to `entries/<slug>.json`. Copy an existing file, and see [entry fields](docs/entry-fields.md) for what each field accepts. Use a stable lowercase hyphenated ID, official HTTPS link, factual one-sentence summary, category, useful tags, interfaces, and an official source link. Mark pricing/licensing uncertain when not verified. Record the actual check date; do not pretend a product is reviewed or tested.
3. Run `python3 scripts/build.py` and `python3 scripts/build.py --check`. Commit the entry and generated files. The generator owns docs/category/*.md and docs/category/*.html; it removes category views when no entries remain. Never edit derived outputs directly. Open a pull request with the product name and an official source. Disclose if you own/work for the product.
4. We do not open pull requests on someone's behalf. If you are unsure whether the tool fits, open the "Suggest a tool" issue first — then open the PR yourself (the GitHub web editor works, no local Git needed).

## Review gate
- Direct official product URL or repository; no trackers, affiliate redirects, link farms, impersonation or duplicate products.
- Publicly usable or accessible documentation; a waitlist without usable product is not a listing.
- Check official source, archive status, license and pricing separately; mark unknown instead of guessing. Explicit license evidence is needed to claim OSI open source.
- No fabricated reviews, stars, security or performance claims. No executable install instructions, embedded credentials, prompt injections or spam keywords.
- Maintainer checks the actual diff, tests generator and manually confirms destination. Never run a submitted binary or automatically follow submitted redirects. No automated external fetches from PR data.
- Merge only after review. The repository README is alphabetical within categories; the web view ranks verified GitHub counts by stars, then forks, with unknowns marked unranked. No preferential placement for owners or sponsors. Stars indicate popularity, not quality. Correct or remove abandoned, misleading or malicious links transparently.

The catalog is open data, not a security certification. Submit only material you have rights to contribute under CC0, and code under MIT.
