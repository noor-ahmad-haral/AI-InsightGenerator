import io
import PyPDF2
from fastapi import UploadFile
from docx import Document

def extract_text_from_file(file: UploadFile) -> str:
    """Extracts text from PDF, DOCX, or TXT files."""
    try:
        print(f"Processing file: {file.filename}")
        file_content = file.file.read()

        if file.filename.endswith(".pdf"):
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
            text = "\n".join([page.extract_text() or "" for page in pdf_reader.pages])
            print("PDF file processed successfully.")

        elif file.filename.endswith(".docx"):
            doc = Document(io.BytesIO(file_content))
            text = "\n".join([para.text for para in doc.paragraphs])
            print("DOCX file processed successfully.")

        elif file.filename.endswith(".txt"):
            text = file_content.decode("utf-8", errors="ignore")  # Ignore decoding errors
            print("TXT file processed successfully.")

        else:
            print("Unsupported file format.")
            text = ""

        return text[:500] # Limit text to 500 characters for processing

    except Exception as e:
        print(f"Error extracting text: {e}")
        return ""  # Return empty text if extraction fails
