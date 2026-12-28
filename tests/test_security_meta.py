import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import audit_security_export
import harden_export


class TestSecurityMeta(unittest.TestCase):
    def test_hash_aware_csp_hashes_inline_scripts_and_adds_referrer(self):
        html = (
            '<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<script src="/open-tool-index/_next/static/app.js"></script></head>'
            '<body><script>self.__next_f.push([1,"data"])</script>'
            '<script type="application/ld+json">{"@context":"https://schema.org"}</script>'
            '</body></html>'
        )
        hardened, count = harden_export.harden(html, pathlib.Path("sample.html"))
        self.assertEqual(count, 2)
        self.assertEqual(hardened.count('http-equiv="Content-Security-Policy"'), 1)
        self.assertIn('<meta name="referrer" content="no-referrer"/>', hardened)
        csp = hardened.split('http-equiv="Content-Security-Policy" content="', 1)[1].split('"', 1)[0]
        self.assertNotIn("unsafe-inline", csp)
        self.assertNotIn("unsafe-eval", csp)
        self.assertIn("object-src 'none'", csp)
        self.assertIn("connect-src 'self' https://api.github.com", csp)
        first_script = hardened.find("<script")
        self.assertLess(hardened.find('http-equiv="Content-Security-Policy"'), first_script)
        # Idempotent re-run.
        again, _ = harden_export.harden(hardened, pathlib.Path("sample.html"))
        self.assertEqual(again, hardened)
        # The exported audit accepts the hardened document.
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "sample.html"
            path.write_text(hardened, encoding="utf-8")
            self.assertEqual(audit_security_export.audit(path), 2)

    def test_weak_markup_is_rejected_instead_of_weakening_csp(self):
        cases = [
            '<html><head></head><body><div style="color:red">x</div></body></html>',
            '<html><head></head><body><button onclick="x()">x</button></body></html>',
        ]
        for case in cases:
            with self.subTest(case=case), self.assertRaises(ValueError):
                harden_export.harden(case, pathlib.Path("sample.html"))

    def test_audit_rejects_missing_or_weakened_meta(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "sample.html"
            path.write_text("<html><head></head><body></body></html>", encoding="utf-8")
            with self.assertRaises(AssertionError):
                audit_security_export.audit(path)


if __name__ == "__main__":
    unittest.main()
