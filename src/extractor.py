from pathlib import Path

import pymupdf

PDF_AGENT_DIR = Path(__file__).resolve().parents[1]
PDF_PATH = PDF_AGENT_DIR / "input" / "Abdelaziz_Tantawi_CV.pdf"
OUTPUT_PATH = PDF_AGENT_DIR / "output" / "extracted_text.txt"


def extract_text_from_pdf(pdf_path: str | Path) -> str:
    full_text = ""

    with pymupdf.open(pdf_path) as document:
        for page_number, page in enumerate(document, start=1):
            text = page.get_text()
            full_text += f"\n\n===== PAGE {page_number} =====\n\n"
            full_text += text

    return full_text


def extract_pdf_link_annotations(
    pdf_content: bytes,
) -> list[dict[str, str | int | None]]:
    """Read external hyperlink targets and visible labels from PDF annotations."""
    links: list[dict[str, str | int | None]] = []

    with pymupdf.open(stream=pdf_content, filetype="pdf") as document:
        for page_number, page in enumerate(document, start=1):
            for annotation in page.get_links():
                url = annotation.get("uri")
                if not isinstance(url, str) or not url:
                    continue

                rectangle = annotation.get("from")
                label = page.get_textbox(rectangle).strip() if rectangle else ""
                links.append(
                    {
                        "url": url,
                        "label": label or None,
                        "page": page_number,
                    }
                )

    return links


if __name__ == "__main__":
    text = extract_text_from_pdf(PDF_PATH)

    print(text)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", encoding="utf-8") as file:
        file.write(text)

    print(f"\n\nExtracted text saved to: {OUTPUT_PATH}")