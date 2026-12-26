import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import pymupdf
from streamlit.testing.v1 import AppTest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cv_to_json import parse_cv_pdf_to_metadata


class EmbeddedPdfLinkTests(unittest.TestCase):
    def test_embedded_link_target_populates_link_and_contact_fields(self) -> None:
        document = pymupdf.open()
        page = document.new_page()
        page.insert_text((72, 72), "LinkedIn")
        page.insert_link(
            {
                "kind": pymupdf.LINK_URI,
                "from": pymupdf.Rect(68, 59, 150, 78),
                "uri": "https://example.com/profile",
            }
        )
        pdf_content = document.tobytes()
        document.close()

        response = Mock(
            text=json.dumps(
                {
                    "candidate": {
                        "links": [
                            {
                                "url": None,
                                "label": "LinkedIn",
                                "link_type": "LinkedIn",
                            }
                        ]
                    }
                }
            )
        )
        client = Mock()
        client.models.generate_content.return_value = response

        with patch("cv_to_json.create_gemini_client", return_value=client):
            result = parse_cv_pdf_to_metadata(pdf_content, "test-key")

        request = client.models.generate_content.call_args.kwargs
        self.assertIn("https://example.com/profile", request["contents"][1])
        self.assertEqual(
            "https://example.com/profile",
            result.candidate.contact_info.linkedin,
        )
        self.assertEqual(
            "https://example.com/profile",
            result.candidate.links[0].url,
        )

    def test_streamlit_renders_contact_link_and_url(self) -> None:
        app_path = Path(__file__).resolve().parents[1] / "app.py"
        url = "https://example.com/profile"
        app_test = AppTest.from_file(str(app_path), default_timeout=20)
        app_test.session_state["candidate_metadata"] = {
            "candidate": {
                "name": "Link display test",
                "contact_info": {
                    "linkedin": url,
                    "github": None,
                    "portfolio": None,
                },
                "links": [
                    {
                        "url": url,
                        "label": "LinkedIn",
                        "link_type": "LinkedIn",
                    }
                ],
            },
            "document_metadata": {},
        }

        app_test.run(timeout=20)

        self.assertFalse(app_test.exception)
        self.assertIn(url, [element.value for element in app_test.code])
        self.assertIn(
            "LinkedIn",
            [button.label for button in app_test.get("link_button")],
        )

    def test_configured_api_key_is_not_rendered_in_browser_input(self) -> None:
        app_path = Path(__file__).resolve().parents[1] / "app.py"
        sentinel = "non-secret-test-value"
        with patch.dict(os.environ, {"GEMINI_API_KEY": sentinel}):
            app_test = AppTest.from_file(str(app_path), default_timeout=20)
            app_test.run(timeout=20)

        self.assertFalse(app_test.exception)
        self.assertFalse(app_test.text_input)
        self.assertNotIn(sentinel, repr(app_test))


if __name__ == "__main__":
    unittest.main()
