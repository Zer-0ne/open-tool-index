#!/usr/bin/env python3
"""Audit the exported HTML for strict meta CSP/referrer and hash integrity.

Mirrors harden_export.py and verifies every exported page, including the 404
page and copied policy pages. Fails if the policy is weak or hashes drift.
"""
from html import unescape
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
LINK_TAG_RE = re.compile(r"<(?:script|link)\b[^>]*>", re.I | re.S)


def attrs_of(tag: str) -> dict[str, str]:
    result = {}
    for match in ATTR_RE.finditer(tag):
        name = match.group(1).lower()
        value = next(group for group in match.groups()[1:] if group is not None)
        result[name] = unescape(value)
    return result


def shasum(text: str) -> str:
    return "'sha256-" + base64.b64encode(hashlib.sha256(text.encode("utf-8")).digest()).decode("ascii") + "'"


def audit(path: Path) -> int:
    text = path.read_text(encoding="utf-8")
    failures = []
    metas = [m.group(0) for m in META_RE.finditer(text)]
    csp_metas = [m for m in metas if attrs_of(m).get("http-equiv", "").lower() == "content-security-policy"]
    referrers = [m for m in metas if attrs_of(m).get("name", "").lower() == "referrer"]
    if len(csp_metas) != 1:
        failures.append(f"expected 1 CSP meta, found {len(csp_metas)}")
    if len(referrers) != 1:
        failures.append(f"expected 1 referrer meta, found {len(referrers)}")
    elif attrs_of(referrers[0]).get("content") != "no-referrer":
        failures.append("referrer meta is not no-referrer")
    if csp_metas:
        csp = attrs_of(csp_metas[0]).get("content", "")
        directives = {}
        for part in csp.split(";"):
            tokens = part.strip().split()
            if tokens:
                directives[tokens[0]] = tokens[1:]
        required = {
            "default-src": ["'self'"],
            "style-src": ["'self'"],
            "img-src": ["'self'", "data:"],
            "font-src": ["'self'"],
            "connect-src": ["'self'", "https://api.github.com"],
            "object-src": ["'none'"],
            "base-uri": ["'self'"],
            "form-action": ["'self'", "https://github.com"],
            "frame-src": ["'none'"],
        }
        for name, tokens in required.items():
            if directives.get(name) != tokens:
                failures.append(f"unexpected {name}: {directives.get(name)}")
        if "unsafe-inline" in csp or "unsafe-eval" in csp or " *" in csp:
            failures.append("weak CSP token present")
        script_src = directives.get("script-src", [])
        if not script_src or script_src[0] != "'self'":
            failures.append(f"unexpected script-src: {script_src}")
        expected_hashes = []
        for match in SCRIPT_RE.finditer(text):
            if re.search(r"(?:^|\s)src\s*=", match.group(1), re.I):
                continue
            expected_hashes.append(shasum(match.group(2)))
        got_hashes = [token for token in script_src[1:]]
        if len(got_hashes) != len(expected_hashes) or set(got_hashes) != set(expected_hashes):
            failures.append(f"script hash mismatch: expected {len(expected_hashes)} got {len(got_hashes)}")
        expected_style = ["'self'"] + [shasum(m.group(1)) for m in STYLE_RE.finditer(text)]
        if directives.get("style-src") != expected_style:
            failures.append("style hash mismatch")
        # CSP meta must appear before the first script element.
        first_script = re.search(r"<script\b", text, re.I)
        if first_script and text.find(csp_metas[0]) > first_script.start():
            failures.append("CSP meta appears after a script element")
        if "frame-ancestors" in csp:
            failures.append("frame-ancestors is ignored in meta CSP")
    else:
        csp = ""
    for match in LINK_TAG_RE.finditer(text):
        tag = match.group(0)
        attrs = attrs_of(tag)
        if tag.lower().startswith("<script"):
            target = attrs.get("src", "")
        elif attrs.get("rel", "").lower() in {"stylesheet", "preload", "modulepreload", "icon", "manifest"}:
            target = attrs.get("href", "")
        else:
            continue
        if target.startswith(("http://", "https://", "//")):
            failures.append(f"unexpected external script/style resource {target}")
    for match in re.finditer(r"<[A-Za-z][^>]*>", text):
        tag = match.group(0)
        if tag.lower().startswith(("<!", "</")):
            continue
        for name in attrs_of(tag):
            if name.startswith("on") or name == "style":
                failures.append(f"unsafe inline attribute {name}")
    if failures:
        try:
            label = path.relative_to(OUT)
        except ValueError:
            label = path
        raise AssertionError(f"{label}: " + "; ".join(failures))
    return len(re.findall(r"<script\b[^>]*>", text, re.I)) - len(re.findall(r"<script\b[^>]*\bsrc=", text, re.I))


def main() -> None:
    files = sorted(OUT.rglob("*.html"))
    if not files:
        sys.exit("No exported HTML files found")
    total_hashes = 0
    for path in files:
        total_hashes += audit(path)
    print(f"Security export audit passed: {len(files)} HTML files with strict hash-aware CSP, no-referrer, no unsafe-inline/eval and verified inline script hashes ({total_hashes} script hashes).")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as exc:
        sys.exit(f"Security export audit failed: {exc}")
