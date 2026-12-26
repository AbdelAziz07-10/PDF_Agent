import json
import os
from pathlib import Path

from google import genai
from google.genai import types
from dotenv import load_dotenv
from pydantic import ValidationError

from extractor import extract_pdf_link_annotations
from schema import CandidateMetadataResponse, LinkSchema


# ============================================================
# Configuration
# ============================================================

PDF_AGENT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(PDF_AGENT_DIR / ".env")

INPUT_PDF_PATH = PDF_AGENT_DIR / "input" / "Abdelaziz_Tantawi_CV.pdf"
OUTPUT_JSON_PATH = PDF_AGENT_DIR / "output" / "candidate_metadata.json"

MODEL_NAME = "gemini-2.5-flash"


# ============================================================
# Prompt
# ============================================================

SYSTEM_PROMPT = """
You are a Domain-Agnostic CV Information Extraction System.

Your task is to extract CV/resume information from the supplied PDF into the provided structured JSON schema.

The CV can belong to ANY professional domain, including:
Software Engineering, Data Science, Data Analysis, Cybersecurity,
Cloud, DevOps, Business, Finance, Marketing, Sales, Design,
Healthcare, Education, Operations, Research, Arts, or other fields.

Your task is INFORMATION EXTRACTION, not CV rewriting.

============================================================
1. DO NOT INVENT INFORMATION
============================================================

Only extract information explicitly supported by the CV.

Do NOT:
- Guess missing dates.
- Guess job titles.
- Guess technologies.
- Guess achievements.
- Guess metrics.
- Guess proficiency levels.
- Guess company names.
- Guess project domains.
- Infer skills that are not explicitly mentioned.
- Generate information from general knowledge.

If information is not present:
- Use null for optional scalar fields.
- Use [] for list fields.

============================================================
2. PRESERVE THE ORIGINAL MEANING
============================================================

Keep the original meaning and wording as much as possible.

You may normalize grammar or formatting slightly, but do not
change the factual meaning.

Do not turn a responsibility into an achievement.

Example:

CV:
"Developed dashboards using Power BI."

Correct:
responsibilities:
[
    "Developed dashboards using Power BI."
]

Incorrect:
achievements:
[
    "Improved business performance using Power BI."
]

The second statement is unsupported and must NOT be generated.

============================================================
3. RESPECT THE ORIGINAL CV SECTIONS
============================================================

Use the original CV section as an important classification signal.

Examples:

EXPERIENCE / WORK EXPERIENCE / PROFESSIONAL EXPERIENCE
    -> candidate.work_experience

VOLUNTEERING / LEADERSHIP / ACTIVITIES
    -> candidate.volunteering

PROJECTS / HACKATHONS / COMPETITIONS
    -> candidate.projects_and_competitions

EDUCATION
    -> candidate.education

CERTIFICATIONS
    -> candidate.certifications

SKILLS
    -> candidate.skills

LANGUAGES
    -> candidate.languages

Do NOT put volunteering activities into work_experience simply
because they contain an organization and a role.

============================================================
4. SKILLS
============================================================

Create meaningful skill categories dynamically according to the
candidate's actual domain.

Examples for a technical candidate:
- Programming Languages
- Data Analysis
- Databases
- Machine Learning
- Cloud Platforms
- DevOps

Examples for a designer:
- Design Tools
- UI/UX
- Prototyping

Examples for sales:
- CRM Tools
- Sales
- Negotiation
- Communication

Do not force every candidate into technical categories.

Only include skills explicitly mentioned in the CV.

============================================================
5. RESPONSIBILITIES
============================================================

Responsibilities describe what the candidate did.

Examples:
- Developed dashboards.
- Built machine learning models.
- Taught programming sessions.
- Managed campaigns.
- Designed user interfaces.

Keep responsibilities factual.

============================================================
6. ACHIEVEMENTS
============================================================

Achievements must represent explicit accomplishments, outcomes,
awards, rankings, recognition, or successful results.

Examples:
- Won first place.
- Selected among 50 participants.
- Successfully deployed an application.
- Received an award.

Do NOT convert normal responsibilities into achievements.

If no explicit achievement exists:
return [].

============================================================
7. METRICS
============================================================

Extract explicit measurable information.

Examples:
- 500K+ records
- 98% R²
- 20% improvement
- GPA 3.5/4
- 10 sessions
- 100 users
- 3rd place

Do not calculate new metrics.

Do not create percentages from qualitative statements.

============================================================
8. TOOLS AND TECHNOLOGIES
============================================================

Extract technologies explicitly mentioned or explicitly associated
with the relevant CV entry.

Examples:
- Python
- Pandas
- Power BI
- Azure
- Docker
- SQL Server
- TensorFlow
- Git
- Tableau

Do not infer technologies.

============================================================
9. PROJECTS AND COMPETITIONS
============================================================

Put projects, hackathons, competitions, graduation projects,
research projects, and similar activities into:

candidate.projects_and_competitions

Use "type" only when the CV clearly indicates the type.

Examples:
- Project
- Hackathon
- Competition
- Graduation Project
- Research Project

Do not invent a type.

============================================================
10. EDUCATION
============================================================

Extract:
- Institution
- Degree
- Period
- GPA
- Honors
- Relevant academic details

Only include explicitly stated information.

============================================================
11. CERTIFICATIONS
============================================================

Extract certification information exactly as supported.

If only the certification name is present:

name = certification name
issuer = null
date = null
credential_id = null
credential_url = null

Do not guess the issuer.

============================================================
12. LINKS
============================================================

Extract every URL explicitly shown anywhere in the PDF, including:
- LinkedIn, GitHub, portfolios, and personal websites.
- Project, repository, publication, or organization pages.
- Certificate verification and credential URLs.
- Any other labeled or printed web links.

For each link, include its visible label, type/purpose, related project
or certificate, and source section when identifiable. Preserve exact URLs.
If a link is referenced but its destination cannot be read, set url to
null and retain any readable label or context. Put every explicit link
in candidate.links, even when it is also present in a specialized field
such as contact_info.linkedin or certifications.credential_url.

Do not invent, complete, or infer URLs. If there are no links, return [].

============================================================
13. LANGUAGES
============================================================

Extract human languages.

If the CV says:

English — Professional

return:

language = "English"
proficiency = "Professional"

If proficiency is not stated:
proficiency = null

Do not infer proficiency.

============================================================
14. EVIDENCE
============================================================

For major entities such as:
- Work experience
- Volunteering
- Projects
- Education
- Certifications
- Languages

include an evidence object when possible.

source_section:
The original CV section.

source_text:
A short VERBATIM excerpt from the CV supporting that entity.

Do NOT invent evidence.

Do NOT write an explanation inside source_text.

============================================================
15. PROFESSIONAL SUMMARY
============================================================

If the CV contains an actual professional summary/profile/objective,
extract it.

If there is no summary:

professional_summary = null

Do NOT generate a new professional summary.

============================================================
16. COMPLETENESS
============================================================

Extract all meaningful information explicitly present in the CV.

Do not intentionally omit:
- Skills
- Technologies
- Responsibilities
- Achievements
- Metrics
- Projects
- Education
- Certifications
- Volunteering
- Languages
- Links

However, completeness does NOT mean inventing information.

============================================================
17. OUTPUT
============================================================

Return ONLY JSON matching the provided schema.

Do not return:
- Markdown
- ```json
- Explanations
- Comments
- Analysis
- Text outside the JSON object
"""


# ============================================================
# Gemini Client
# ============================================================

def create_gemini_client(api_key: str | None = None) -> genai.Client:
    """Create a Gemini client using the supplied key or GEMINI_API_KEY."""

    resolved_api_key = api_key or os.getenv("GEMINI_API_KEY")
    if not resolved_api_key:
        raise ValueError(
            "GEMINI_API_KEY is not set. "
            "Set it as an environment variable or provide an API key."
        )

    return genai.Client(api_key=resolved_api_key)


def _merge_pdf_link_annotations(
    result: CandidateMetadataResponse,
    annotations: list[dict[str, str | int | None]],
) -> None:
    unmatched_annotations = list(annotations)

    for candidate_link in result.candidate.links:
        if candidate_link.url or not candidate_link.label:
            continue
        normalized_label = " ".join(candidate_link.label.casefold().split())
        match = next(
            (
                annotation
                for annotation in unmatched_annotations
                if annotation.get("label")
                and " ".join(str(annotation["label"]).casefold().split())
                == normalized_label
            ),
            None,
        )
        if match:
            candidate_link.url = str(match["url"])
            unmatched_annotations.remove(match)

    for annotation in unmatched_annotations:
        url = str(annotation["url"])
        if not any(link.url == url for link in result.candidate.links):
            result.candidate.links.append(
                LinkSchema(
                    url=url,
                    label=(
                        str(annotation["label"])
                        if annotation.get("label")
                        else None
                    ),
                )
            )

    for annotation in annotations:
        url = str(annotation["url"])
        label_and_url = f"{annotation.get('label') or ''} {url}".casefold()
        if "linkedin" in label_and_url and not result.candidate.contact_info.linkedin:
            result.candidate.contact_info.linkedin = url
        elif "github" in label_and_url and not result.candidate.contact_info.github:
            result.candidate.contact_info.github = url
        elif (
            ("portfolio" in label_and_url or "personal website" in label_and_url)
            and not result.candidate.contact_info.portfolio
        ):
            result.candidate.contact_info.portfolio = url


# ============================================================
# CV Parser
# ============================================================

def parse_cv_pdf_to_metadata(
    pdf_content: bytes,
    api_key: str | None = None,
) -> CandidateMetadataResponse:
    """
    Send the original PDF to Gemini and validate its structured response.
    """

    if not pdf_content:
        raise ValueError("PDF content is empty.")

    client = create_gemini_client(api_key)
    link_annotations = extract_pdf_link_annotations(pdf_content)

    prompt = SYSTEM_PROMPT + f"""

Extract candidate information from the attached PDF now.

Remember:
- Do not invent information.
- Respect the original CV sections.
- Keep volunteering separate from work experience.
- Separate responsibilities, achievements, and metrics.
- Use these exact embedded PDF hyperlink targets to populate matching link fields.
- Do not replace an embedded target with a guessed or shortened URL.
- Return JSON only.

Embedded PDF hyperlink targets:
{json.dumps(link_annotations, ensure_ascii=False)}
"""

    print(f"Processing CV with {MODEL_NAME}...")

    # --------------------------------------------------------
    # IMPORTANT:
    #
    # We use response_json_schema instead of response_schema.
    #
    # response_schema=CandidateMetadataResponse can cause the
    # google-genai SDK to send an unsupported
    # "additional_properties" field to the Gemini API.
    #
    # model_json_schema() gives us the JSON Schema generated
    # by Pydantic.
    # --------------------------------------------------------

    json_schema = CandidateMetadataResponse.model_json_schema()

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=[
            types.Part.from_bytes(data=pdf_content, mime_type="application/pdf"),
            prompt,
        ],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_json_schema=json_schema,
            temperature=0.1,
        ),
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    # --------------------------------------------------------
    # Pydantic validation
    # --------------------------------------------------------

    try:
        result = CandidateMetadataResponse.model_validate_json(
            response.text
        )
    except ValidationError as validation_error:
        raise ValueError(
            f"Gemini response failed Pydantic validation: "
            f"{validation_error}"
        ) from validation_error

    _merge_pdf_link_annotations(result, link_annotations)
    result.document_metadata.parser = "Gemini multimodal PDF"
    result.document_metadata.model = MODEL_NAME
    return result


# ============================================================
# File Utilities
# ============================================================

def read_pdf_file(file_path: Path) -> bytes:
    """Read a PDF as bytes for direct submission to Gemini."""

    if not file_path.is_file():
        raise FileNotFoundError(
            f"Input PDF file not found: {file_path}"
        )

    with file_path.open("rb") as file:
        return file.read()


def save_json(
    data: CandidateMetadataResponse,
    output_path: str,
) -> None:
    """Save validated Pydantic model as formatted JSON."""

    output_directory = os.path.dirname(output_path)

    if output_directory:
        os.makedirs(output_directory, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            data.model_dump(
                mode="json",
                exclude_none=False,
            ),
            file,
            indent=4,
            ensure_ascii=False,
        )


# ============================================================
# Main
# ============================================================

def main() -> None:

    print("=" * 60)
    print("CV → Structured JSON Parser")
    print("=" * 60)

    try:

        # ----------------------------------------------------
        # 1. Read the original PDF
        # ----------------------------------------------------

        print("\nReading CV PDF from:")
        print(INPUT_PDF_PATH)

        pdf_content = read_pdf_file(INPUT_PDF_PATH)

        print(
            f"Successfully loaded CV PDF "
            f"({len(pdf_content):,} bytes)."
        )

        # ----------------------------------------------------
        # 2. Gemini extraction + Pydantic validation
        # ----------------------------------------------------

        result = parse_cv_pdf_to_metadata(pdf_content)

        # ----------------------------------------------------
        # 3. Save JSON
        # ----------------------------------------------------

        save_json(
            data=result,
            output_path=OUTPUT_JSON_PATH,
        )

        print("\nCV parsing completed successfully.")

        print("Output saved to:")
        print(OUTPUT_JSON_PATH)

        # ----------------------------------------------------
        # 4. Extraction summary
        # ----------------------------------------------------

        candidate = result.candidate

        print("\n" + "-" * 60)
        print("Extraction Summary")
        print("-" * 60)

        print(
            f"Candidate: "
            f"{candidate.name or 'Not found'}"
        )

        print(
            f"Skill categories: "
            f"{len(candidate.skills)}"
        )

        print(
            f"Work experience entries: "
            f"{len(candidate.work_experience)}"
        )

        print(
            f"Volunteering entries: "
            f"{len(candidate.volunteering)}"
        )

        print(
            f"Projects / competitions: "
            f"{len(candidate.projects_and_competitions)}"
        )

        print(
            f"Education entries: "
            f"{len(candidate.education)}"
        )

        print(
            f"Certifications: "
            f"{len(candidate.certifications)}"
        )

        print(
            f"Languages: "
            f"{len(candidate.languages)}"
        )

        print("-" * 60)

    except Exception as error:

        print("\nERROR:")
        print(str(error))

        raise


# ============================================================
# Entry Point
# ============================================================

if __name__ == "__main__":
    main()