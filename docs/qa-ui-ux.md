# UI/UX quality gate — Next.js directory

Scope: the Next.js editorial home, category index/detail, full search, tool detail, shared header/footer, CTAs, forms and public-repository README container. This is a repeatable engineering checklist, **not** a WCAG certification or a claim that every viewport has been visually reviewed. Third-party README text can change independently; audit the rendered viewer separately.

## Status key

- **PASS** — specific static/source-level assertion or measured palette pair passed; browser criteria still require browser verification where noted.
- **PARTIAL** — implementation present; final rendered, keyboard, assistive-technology, or dynamic-content verification remains open.
- **BLOCKED** — requires a browser/manual check not executed in this source audit. A later browser run may replace the status with actual evidence.

## Reference rulebook

- [WCAG 2.2](https://www.w3.org/TR/WCAG22/) and [quick reference](https://www.w3.org/WAI/WCAG22/quickref/)
- [1.4.10 Reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow) — vertical reading at 320 CSS pixels without page-level horizontal scrolling, except intrinsically two-dimensional content.
- [1.4.3 Contrast (minimum)](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum) — body text 4.5:1, large text 3:1.
- [1.4.11 Non-text contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast) — essential control boundaries/states 3:1.
- [2.5.8 Target size minimum](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum) — 24×24 CSS-pixel target or the specified spacing/other exceptions; prefer 44px for primary controls.
- [2.4.7 Focus visible](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible), [2.4.11 Focus not obscured](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum), [2.1.1 Keyboard](https://www.w3.org/WAI/WCAG22/Understanding/keyboard)
- [2.3.3 Animation from interactions](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions) (AAA; used as an additional enhancement).

## Rule-by-rule audit

| Rule / objective | Status | Evidence and acceptance condition |
|---|---|---|
| Responsive, fluid width and layout | PASS (tested widths) | Shell is 100% constrained by 1400px max; mobile-first grid/flex wrapping, minmax(0,fr), fluid headings and control widths. At ≤360px category cards become one column and hero CTAs stack full-width. Actual Chromium matrix passed; see executed browser evidence below. |
| 320px reflow / 400% zoom (1.4.10) | PASS (320 CSS px reflow); PARTIAL (native zoom) | Fixed intrinsic-width traps in search input/filter grid/sidebar/category names; long URLs, names and README table/code content can wrap or remain in a local scroll region. No global overflow:hidden workaround. Browser assert `document.documentElement.scrollWidth <= window.innerWidth + 1` on every page/state; check browser at 400% zoom (e.g. 1280→320 CSS px). |
| 200% text scaling / text spacing (1.4.4, 1.4.12) | PASS (sampled reflow); PARTIAL (manual visual zoom) | No fixed text height on copy/cards; verify 200% font scaling, line height 1.5, paragraph spacing 2×, letter spacing .12em and word spacing .16em, without content clipping or overlap. |
| Orientation (1.3.4) | PARTIAL | No orientation lock or portrait-only behavior. Test portrait/landscape at narrow mobile and tablet dimensions. |
| Consistent information architecture | PASS | Header, footer, categories, breadcrumbs, detail links, directory and full search give alternate paths. Current breadcrumb values marked aria-current=page. Generated category/detail routes follow actual catalog data. |
| Clear hierarchy / editorial consistency | PARTIAL | Paper/ink/forest/brass tokens, one display serif system stack, body sans, constrained text, repeated section rhythm, card grid and CTAs. Actual visual balance at all matrix sizes and with long content not yet signed off. |
| Whitespace and touch spacing | PARTIAL | Consistent rem-based gaps, card dividers, responsive padding; minimum primary controls 44–48px, compact view buttons 36px, nav/footer/breadcrumb/tool action links ≥32px height. Browser measure target widths, heights and 24px diameter spacing exception. |
| Primary CTA versus secondary CTA | PASS | Reusable Button variants, semantic link/button chosen according to action; visible text for “Explore the directory” and “Submit a tool”; state styling is shared. |
| Text contrast (1.4.3) | PASS | Core palette measured below. Check any opacity-adjusted README dynamic text and rendered visual states separately; not all possible third-party content is claimed conformant. |
| Essential non-text contrast (1.4.11) | PASS | Form border was darkened to #768475 against #fcfaf5 (3.78:1); focus outline #9a531c against paper 5.09:1 and panel 5.55:1; on dark hero focus uses brass 6.48:1. Browser screenshot review is still needed. |
| Color not sole cue (1.4.1) | PARTIAL | Grid/list selected state uses aria-pressed and visibly different fill/label. Rank and unavailable state are text labels, not color alone. Verify forced-colors/high-contrast mode and selected state remains discernible. |
| Heading and landmark semantics (1.3.1, 2.4.6) | PARTIAL | Shared header/main/footer with descriptive nav, route-level h1, home/category heading hierarchy, semantic article/dl/ul/form. Decorative punctuation on category h1 hidden from accessible name. Third-party README may include its own h1/heading sequence; screen-reader/outline review required. |
| Keyboard operation (2.1.1, 2.1.2, 2.4.3) | PARTIAL | Real form labels, input/select/button controls, Next/native links and no custom keyboard-only gesture. Removed redundant focusable card arrow (now decorative inside title link); remaining card CTAs intentionally separate. Verify Tab/Shift+Tab/Enter/Space throughout and no keyboard trap. |
| Visible and non-obscured focus (2.4.7, 2.4.11) | PARTIAL | 3px contrasting focus ring, skip-to-main link and controlled focus after clearing search/resetting/pagination. No blocking modal/fixed footer; 3px decorative progress bar is pointer-events:none. Verify every focus indicator at widths, zoom and scroll positions, especially the hero. |
| Target size (2.5.8, additional usability) | PARTIAL | Primary buttons 44px, controls 48px, category cards 132px minimum; target heights increased for compact action/nav/footer links. Verify actual computed width/height or spacing exceptions; inline paragraph links and third-party README links need separate evaluation. |
| Descriptive accessible link names (2.4.4, 2.5.3) | PASS | Card action accessible labels include action and tool name; decorative arrows aria-hidden. Footer/primary/category nav labeled. Verify exact computed names in browser accessibility tree. |
| Input labels/instructions (3.3.2, 4.1.2) | PASS | Explicit global input id/label, nested labels for filters, sort and per-page controls, clear placeholders in addition to labels; grid/list uses aria-pressed and native button. |
| Predictable interactions (3.2.1, 3.2.2) | PASS | No navigation on field focus; search/filter updates content and resets page, navigation only via links, grid/list updates layout. All categories remain reachable via dedicated routes. |
| Search, filter, sort and pagination | PARTIAL | Search updates count; sort offers stars/forks/name; page sizes 10/15/20; reset returns to first page. Programmatic focus returns to search or stable count after explicit reset/pagination. Verify actual browser transitions, disabled boundaries and focus retention. |
| Empty, loading and error states (3.3.1, 4.1.3) | PARTIAL | Empty results show next action; stable count live-region; search suspense loading status; README has loading status, retry and official source on error. Validate with no matches, failed/slow README, and live announcements. Dynamic README is not audited beyond container. |
| Device flexibility (touch/mouse/keyboard) | PARTIAL | No hover-only content or touch gesture requirement, focus parity and links/buttons remain native. Verify mouse, touch, keyboard, pointer coarse and 400% zoom. |
| Reduced motion (2.3.3 enhancement) | PASS | System reduced-motion preference disables animations/smooth scrolling and hides decorative progress; progress is aria-hidden. Without IntersectionObserver the content is never hidden. Verify emulated reduced motion styles in browser. |
| Readable source content / long text | PARTIAL | Tool names/tags/URLs wrap, README pre/code/table constrained locally and image omission avoids external tracking. Test unusually long unbroken URLs/code and wide tables at 320–390px. Dynamic README heading semantics remain open. |
| Loading/performance | PARTIAL | Local fonts only, static export, no UI telemetry, deterministic catalog. Measure browser LCP/CLS/INP/network and on-demand data path in final build; no score claimed from source review. |
| Legal/trust and attribution | PARTIAL | Visible verification limits, source citations, data/README provenance, legal/terms/privacy/security/license/editorial/accessibility/contact footer links. Verify all links resolve with GitHub Pages basePath and that content is current. |
| Screen readers / accessibility automation | PARTIAL | Source semantics reviewed; run axe or equivalent plus manual VoiceOver/NVDA and keyboard checks. Automated scores alone do not establish conformance. |
| Cross-browser visual QA | PARTIAL | Render Chromium, Firefox and WebKit/Safari at matrix sizes and inspect screenshots. This source audit did not execute browser visual tests. |

### Measured contrast pairs (sRGB relative luminance)

| Foreground | Background | Contrast | Threshold |
|---|---|---:|---:|
| #202820 ink | #f4f0e6 paper | 13.32:1 | 4.5 |
| #4b584c muted | #f4f0e6 paper | 6.59:1 | 4.5 |
| #214b3d forest | #fcfaf5 panel | 9.41:1 | 4.5 |
| #f7f1e5 hero copy | #183b32 forest deep | 10.91:1 | 4.5 |
| #d3ddd3 hero muted | #183b32 forest deep | 8.80:1 | 4.5 |
| #d4b987 brass | #183b32 forest deep | 6.48:1 | 4.5 |
| #9a531c focus | #f4f0e6 paper | 5.09:1 | 3 |
| #9a531c focus | #fcfaf5 panel | 5.55:1 | 3 |
| #768475 control boundary | #fcfaf5 panel | 3.78:1 | 3 |
| #ffffff primary label | #214b3d forest | 9.82:1 | 4.5 |
| #657265 placeholder | #fcfaf5 panel | 4.85:1 | 4.5 |

Computed using the WCAG relative luminance and contrast-ratio formula; this does not replace rendered state checks.

## Viewport matrix

For each viewport run home, category index, longest category/detail title, full search, tool detail (including README mocked success, failure and long text), and footer policy routes. Use real browser viewport in **CSS pixels**; page-level horizontal overflow must be ≤1 px rounding tolerance. Confirm every CTA, filter and navigation button remains visible and functional, no overlaps, no clipped text, no accidental horizontal document scroll; local README table/code scrolling is acceptable. Capture desktop/mobile screenshots and inspect content, not just assertions.

| Width × height (CSS px) | Intent | Final Chromium width status |
|---|---|---|
| 320 × 640 | Reflow minimum / small phone, stack | PASS (width at 900px height) |
| 360 × 800 | Android compact, stack | PASS (width at 900px height) |
| 375 × 812 | iPhone compact | PASS (width at 900px height) |
| 390 × 844 | iPhone common | PASS (width at 900px height) |
| 414 × 896 | Large mobile | PASS (width at 900px height) |
| 540 × 900 | Tablet/narrow desktop | PASS (width at 900px height) |
| 640 × 900 | First grid breakpoint | PASS (width at 900px height) |
| 768 × 1024 | Tablet portrait | PASS (width at 900px height) |
| 820 × 1180 | Tablet portrait wide | PASS (width at 900px height) |
| 1024 × 768 | Tablet landscape/small laptop | PASS (width at 900px height) |
| 1280 × 800 | Desktop / multi-column breakpoint | PASS (width at 900px height) |
| 1440 × 900 | Standard desktop | PASS (width at 900px height) |
| 1920 × 1080 | Wide desktop, max-width constraint | PASS (width at 900px height) |
| 2560 × 1440 | Ultra-wide, typographic balance | PASS (width at 900px height) |

Additional checks: 400% zoom on a 1280px desktop window; landscape mobile; text-only 200% zoom; CSS text-spacing overrides; reduced motion and forced colors; Tab/Shift+Tab; screen reader landmarks, heading order, labels and status announcements; live/mocked README failure and load; no-JS browsing; direct static links under the repository basePath. Document actual browser version, OS, commits, test date, viewport sizes, screenshots and output. Only close the release gate after actual evidence passes, or record accepted exceptions explicitly.

## Executed during this audit

- Reviewed Next.js source, shared components and generated design tokens.
- Hardened breakpoints, intrinsic min-width, wrapping, tap targets, control-boundary contrast, search/reset/pagination focus, duplicated focus stop, breadcrumb state and stable result live region.
- `npm run typecheck` passed (exit 0) after source changes.
- `git diff --check` passed.
- All eleven palette contrast assertions passed as measured above.
## Integrated browser verification (final)
- Chromium **158.0.8127.0** on Linux, independent local headless package. The official Playwright CDN returned 403, so the browser tests used an available supported executable path (only on the local test site).
- **132** reflow checks (six critical routes × 22 widths, including every listed width and adjacent breakpoints at 639/640/641, 767/768/769, 1023/1024/1025, 1279/1280/1281). Plus **110** reflow checks covering every one of the 55 sitemap pages at 320 and 1440 CSS px. **242 total**, passed, tolerance ≤1px.
- **67 axe scans**: 55 mobile pages plus 12 representative route/desktop/mobile combinations; zero violations for enabled WCAG A/AA tags on the final run. Initially axe detected a shared logo label-content-name mismatch on eight route/viewport combinations; removed the conflicting aria-label and preserved visible wordmark text. Reran the full suite successfully.
- Browser navigation, pagination/filter ordering, direct detail view, mocked safe README rendering and 429 fallback, local-only search load, keyboard skip and focus restoration all passed. All four representative pages passed horizontal reflow after 200% root font scaling and WCAG text-spacing overrides. Home triggered 0 catalog requests before search and 1 afterward. Fixed missing arrow glyphs visible in baseline screenshots; actual new desktop/mobile screenshots inspected.
- **8 browser test cases passed together in the final integrated run (50.7 seconds).** Results are for tested Chromium build and observed widths/states, not every possible device, screen dimension or content combination.
- Remaining PARTIAL: manual assistive technology (NVDA/VoiceOver), browser-native zoom, Firefox/WebKit and real-device touch, deployed Core Web Vitals, and dynamic third-party content variations. No claim of full WCAG certification.

## Live production verification (28 December 2026)

- Live URL https://zer-0ne.github.io/open-tool-index/ deployed from `main` commit `5330c1d7` by GitHub Actions run [52265454520](https://github.com/Zer-0ne/open-tool-index/actions/runs/52265454520) (success). First Actions deployment run [52263444846](https://github.com/Zer-0ne/open-tool-index/actions/runs/52263444846) was verified before retiring `gh-pages`.
- Live Playwright (Chromium) checks passed at 1440×900 and 390×844: home, search pagination (1–10 → 11–20, per-page 20), tool detail, contribute and policy pages. Desktop/mobile horizontal overflow false on home/category/tool; submit CTA visible; global search returned 1 matching tool for Ollama; no console CSP messages, no page errors, no failed requests, no 4xx/5xx responses.
- Dynamic README verified against the live GitHub API: unauthenticated `api.github.com/repos/ollama/ollama/readme` returned 200 (27,510 bytes at audit time); live tool page rendered 9,507 characters with headings H3–H5 and 0 external images, `aria-busy="false"`.
- Submission helper verified live: form prepared a local draft only, did not navigate or submit, and produced a GitHub issue link with validated URL/tracking checks.
- Full local suite on the same commit: **9 Playwright tests passed** (242 reflow assertions, 67 axe scans zero violations, keyboard/search/pagination/README fallback/text-spacing/CSP), 17 Python tests, 16 Node tests, typecheck, Next build, npm audit 0 vulnerabilities, export/SEO/security audits (58 HTML files, 500 script hashes).
- Remaining PARTIAL still applies: manual NVDA/VoiceOver, Firefox/WebKit, real-device touch, native browser zoom and live Core Web Vitals were not executed. No full WCAG certification claimed.
