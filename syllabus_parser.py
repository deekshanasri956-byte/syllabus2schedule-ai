
import pdfplumber


def extract_text_from_pdf(file):
    """
    Extract text from an uploaded PDF syllabus.
    """

    try:
        extracted_pages = []

        with pdfplumber.open(file) as pdf:

            for page_number, page in enumerate(pdf.pages, start=1):

                page_text = page.extract_text()

                if page_text:
                    extracted_pages.append(page_text)

        full_text = "\n".join(extracted_pages).strip()

        if not full_text:
            raise ValueError(
                "No readable text found in this PDF. "
                "It may be a scanned document. "
                "Please upload a text-based PDF or paste the syllabus."
            )

        return full_text

    except ValueError:
        raise

    except Exception as error:
        raise ValueError(f"PDF extraction failed: {error}")


def extract_text_from_txt(file):
    """
    Extract text from an uploaded TXT syllabus.
    """

    try:
        text = file.read().decode("utf-8").strip()

        if not text:
            raise ValueError("The uploaded TXT file is empty.")

        return text

    except ValueError:
        raise

    except Exception as error:
        raise ValueError(f"Text extraction failed: {error}")
