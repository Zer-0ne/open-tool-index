#!/usr/bin/env python3
"""Apply a strict, hash-aware CSP and referrer policy meta to exported HTML.

GitHub Pages cannot set response headers, so the static export carries:
- meta Content-Security-Policy with SHA-256 hashes of every inline script
  (Next.js RSC hydration payloads and JSON-LD data blocks) and no
  'unsafe-inline' / 'unsafe-eval'.
- meta referrer no-referrer.

Unsupported inline event handlers or style attributes fail the build instead
of weakening the policy. backticks/X-Frame-Options/nosniff cannot be delivered
via meta and are documented as hosting limitations.
"""
from html import escape, unescape
from pathlib import Path
import base64
import hashlib
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "web" / "out"
SCRIPT_RE = re.compile(r"<script\b([^>]*)>(.*?)</script\s*>", re.I | re.S)
STYLE_RE = re.compile(r"<style\b[^>]*>(.*?)</style\s*>", re.I | re.S)
META_RE = re.compile(r"<meta\b[^>]*>", re.I | re.S)
ATTR_RE = re.compile(r"([A-Za-z_:][-A-Za-z0-9_:.]*)\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s\"'>]+))")
HEAD_RE = re.compile(r"<head\b[^>]*>", re.I)
UNSAFE_TAG_RE = re.compile(r"<(?:script|style)\b[^>]*>", re.I | re.S)


def attrs_of(tag: str) -> dict[str, str]:
    result = {}
    for match in ATTR_RE.finditer(tag):
        name = match.group(1).lower()
        value = next(group for group in match.groups()[1:] if group is not None)
        result[name] = unescape(value)
    return result


def has_attr(attrs_text: str, name: str) -> bool:
    return re.search(rf"(?:^|\s){re.escape(name)}\s*=", attrs_text, re.I) is not None


def shasum(text: str) -> str:
    return "'sha256-" + base64.b64encode(hashlib.sha256(text.encode("utf-8")).digest()).decode("ascii") + "'"


def assert_safe_markup(text: str, path: Path) -> None:
    """Reject inline executable styles/handlers that would require weakening CSP."""
    for match in re.finditer(r"<[A-Za-z][^>]*>", text):
        tag = match.group(0)
        if tag.lower().startswith(("<!", "</")):
            continue
        attrs = attrs_of(tag)
        for name in attrs:
            if name.startswith("on"):
                raise ValueError(f"{path}: inline event handler {name} is not allowed by CSP")
        if "style" in attrs:
            raise ValueError(f"{path}: inline style attribute is not allowed by CSP")


def build_csp(text: str) -> tuple[str, int]:
    script_hashes = []
    for match in SCRIPT_RE.finditer(text):
        if has_attr(match.group(1), "src"):
            continue
        script_hashes.append(shasum(match.group(2)))
    # Preserve deterministic order while removing duplicates (identical payloads).
    seen = set()
    script_hashes = [h for h in script_hashes if not (h in seen or seen.add(h))]
    style_hashes = [shasum(m.group(1)) for m in STYLE_RE.finditer(text)]
    script_src = "'self'" + (" " + " ".join(script_hashes) if script_hashes else "")
    style_src = "'self'" + (" " + " ".join(style_hashes) if style_hashes else "")
    directives = [
        "default-src 'self'",
        f"script-src {script_src}",
        f"style-src {style_src}",
        "img-src 'self' data:",
        "font-src 'self'",
        "media-src 'self'",
        "connect-src 'self' https://api.github.com",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'self' https://github.com",
        "frame-src 'none'",
        "manifest-src 'self'",
    ]
    return "; ".join(directives), len(script_hashes)


def harden(text: str, path: Path) -> tuple[str, int]:
    assert_safe_markup(text, path)
    # Drop any prior CSP/referrer meta so repeated builds are idempotent.
    def keep_meta(match: re.Match[str]) -> str:
        attrs = attrs_of(match.group(0))
        if attrs.get("http-equiv", "").lower() == "content-security-policy":
            return ""
        if attrs.get("name", "").lower() == "referrer":
            return ""
        return match.group(0)

    text = META_RE.sub(keep_meta, text)
    csp, count = build_csp(text)
    head = HEAD_RE.search(text)
    if not head:
        raise ValueError(f"{path}: missing <head>")
    injection = (
        f'<meta http-equiv="Content-Security-Policy" content="{escape(csp, quote=False)}"/>'
        '<meta name="referrer" content="no-referrer"/>'
    )
    return text[: head.end()] + injection + text[head.end():], count


def main() -> None:
    if not OUT.is_dir():
        sys.exit(f"Export directory not found: {OUT}")
    files = sorted(OUT.rglob("*.html"))
    if not files:
        sys.exit("No exported HTML files found")
    total_scripts = 0
    for path in files:
        original = path.read_text(encoding="utf-8")
        hardened, count = harden(original, path)
        total_scripts += count
        if hardened != original:
            path.write_text(hardened, encoding="utf-8")
    print(f"Hardened {len(files)} HTML files with hash-aware CSP and no-referrer ({total_scripts} inline script hashes).")


if __name__ == "__main__":
    main()
