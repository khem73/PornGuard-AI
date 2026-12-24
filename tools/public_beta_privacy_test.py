"""Regression checks for the model-free public beta store/privacy materials."""

from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PublicBetaPrivacyTests(unittest.TestCase):
    def test_privacy_policy_describes_model_free_scope(self):
        policy = (ROOT / "release/edge-addons/privacy-policy.md").read_text(encoding="utf-8")
        self.assertIn("does **not** include an image or video analysis model", policy)
        self.assertIn("does not send browsing addresses", policy)
        self.assertIn("public issue tracker", policy)
        self.assertNotIn("placeholder", policy.lower())

    def test_html_privacy_page_matches_public_beta(self):
        policy = (ROOT / "store/privacy.html").read_text(encoding="utf-8")
        self.assertIn("does not include an image or video analysis model", policy)
        self.assertIn("does not send browsing addresses", policy)
        self.assertIn("github.com/khem73/PornGuard-AI/issues", policy)
        self.assertNotIn("REPLACE_WITH_SUPPORT_EMAIL", policy)
        self.assertNotIn("AI model runs on your device", policy)

    def test_store_listing_has_working_public_urls(self):
        listing = (ROOT / "release/edge-addons/listing.md").read_text(encoding="utf-8")
        self.assertIn("https://github.com/khem73/PornGuard-AI/issues", listing)
        self.assertIn(
            "https://github.com/khem73/PornGuard-AI/blob/release/v037-edge-production-candidate/release/edge-addons/privacy-policy.md",
            listing,
        )
        self.assertNotIn("(placeholder — owner to provide; see privacy-policy.md)", listing)
        legacy = (ROOT / "store/listing.md").read_text(encoding="utf-8")
        self.assertIn("superseded", legacy.lower())
        self.assertNotIn("NudeNet", legacy)
        deploy = (ROOT / "DEPLOY_FREE.md").read_text(encoding="utf-8")
        self.assertIn("Remote blocklist updates and signed updates are disabled", deploy)
        self.assertNotIn("Turn on the remote block list", deploy)


if __name__ == "__main__":
    unittest.main()
