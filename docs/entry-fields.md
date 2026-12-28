# Entry fields

Each tool is one file, `entries/<id>.json`. An entry has all 13 fields below and no others: `scripts/build.py` refuses a missing or an extra field. The file can be up to 32 KiB.

## Complete example

This would be `entries/example-notes.json`:

```json
{
  "id": "example-notes",
  "name": "Example Notes",
  "category": "Productivity & Collaboration",
  "url": "https://github.com/example-org/example-notes",
  "source": "https://github.com/example-org/example-notes",
  "summary": "Write and search Markdown notes in the browser.",
  "tags": [
    "notes",
    "markdown"
  ],
  "interfaces": [
    "web",
    "self-hosted"
  ],
  "kind": "public-source",
  "pricing": "check-provider",
  "license": "check-repository",
  "checked": "2026-12-28",
  "verification": "public-nonarchived-repository"
}
```

## Fields

| Field | What it means | Accepted values |
| :--- | :--- | :--- |
| `id` | Stable name of the entry | Lowercase letters and digits, in words joined by single hyphens. Must equal the file name without `.json` |
| `name` | Name of the tool | Plain text, up to 80 characters |
| `category` | Where the tool is listed | One of the [categories](#categories), spelled exactly as shown |
| `url` | Official page or repository that the listing links to | A [public HTTPS link](#links). No two entries can have the same one |
| `source` | Official page that supports the facts in the entry. Often the same as `url` | A [public HTTPS link](#links) |
| `summary` | One factual sentence about what the tool does | Plain text, up to 180 characters |
| `tags` | Words that people would search for | 1 to 8 tags, each plain text of up to 40 characters |
| `interfaces` | How the tool is used | One or more of `web`, `desktop`, `mobile`, `cli`, `api`, `sdk`, `mcp`, `self-hosted` |
| `kind` | What sort of listing it is | See [kind](#kind) |
| `pricing` | What it costs | Plain text, up to 80 characters. Write `check-provider` when you have not verified it |
| `license` | Its license | Plain text, up to 80 characters. Write `check-repository` when the repository has the answer but you have not verified it. Current entries for hosted products use `not-assessed` |
| `checked` | The day you checked the source | A date such as `2026-12-28`, not in the future |
| `verification` | What was checked | See [verification](#verification) |

Plain text cannot be empty, and cannot contain line breaks, control characters or any of `<`, `>`, `[`, `]`, `|` and `` ` ``.

### Categories

`AI & Agents`, `MCP & Agent Tools`, `Developer Tools`, `Self-hosting & DevOps`, `Data & Infrastructure`, `Privacy & Security`, `Productivity & Collaboration`, `Documents & Files`, `Indie Products & SaaS`, `Design & Media`, `Education & Learning`, `Web Utilities`, `Other`

### kind

| Value | Use it for |
| :--- | :--- |
| `public-source` | A tool whose source code is in a public repository. This does not say that its license is open source |
| `hosted-product` | A product or SaaS that people use from its provider, listed by its official site |
| `other` | Anything that fits neither |

### verification

| Value | What it says |
| :--- | :--- |
| `public-nonarchived-repository` | The repository is public and not archived. Current `public-source` entries use it |
| `official-product-site` | The link goes to the official site of the product. Current `hosted-product` entries use it |
| `maintainer-reviewed` | A maintainer reviewed the entry. Do not choose it for your own submission |

None of these is a security or runtime audit.

### Links

`url` and `source` follow the same rules:

- They start with `https://`, use a public host name (not an IP address or a local name such as `.local`), and have at most 500 characters.
- They have no user name, password, `#fragment` or port other than 443.
- They have no tracking parameters, such as `utm_source`, `ref` or `gclid`.

## Generated files

`scripts/build.py` writes `README.md`, `catalog.json`, `llms.txt` and the listing pages under `docs/`, including `docs/category/`, from the entries: do not edit them by hand.
