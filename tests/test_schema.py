import unittest

from src.schema import CandidateMetadataResponse


class CandidateLinksSchemaTests(unittest.TestCase):
    def test_candidate_links_accept_different_explicit_url_types(self) -> None:
        response = CandidateMetadataResponse.model_validate(
            {
                "candidate": {
                    "links": [
                        {
                            "url": "https://github.com/example",
                            "link_type": "GitHub",
                            "source_section": "CONTACT",
                        },
                        {
                            "url": "https://example.com/certificate/123",
                            "label": "Certificate verification",
                            "link_type": "Certificate",
                            "related_to": "Cloud Fundamentals",
                        },
                    ]
                }
            }
        )

        self.assertEqual(
            [
                "https://github.com/example",
                "https://example.com/certificate/123",
            ],
            [link.url for link in response.candidate.links],
        )

    def test_links_default_to_empty_for_existing_metadata(self) -> None:
        response = CandidateMetadataResponse.model_validate({"candidate": {}})

        self.assertEqual([], response.candidate.links)

    def test_unreadable_link_destination_can_be_null(self) -> None:
        response = CandidateMetadataResponse.model_validate(
            {
                "candidate": {
                    "links": [
                        {
                            "url": None,
                            "label": "Certificate verification",
                            "link_type": "Certificate",
                        }
                    ]
                }
            }
        )

        self.assertIsNone(response.candidate.links[0].url)
        self.assertEqual(
            "Certificate verification",
            response.candidate.links[0].label,
        )


if __name__ == "__main__":
    unittest.main()
