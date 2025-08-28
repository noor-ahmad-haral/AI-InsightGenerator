import os
import base64
import io
import asyncio
import csv
import pandas as pd
import PyPDF2
from fastapi import FastAPI, UploadFile, File
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from docx import Document
from pptx import Presentation
from langchain_openai import ChatOpenAI

# Initialize FastAPI app
app = FastAPI()

# Initialize GPT-4o-mini with Vision
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.7,
    max_tokens=None,
    timeout=None,
    max_retries=2,
    api_key=os.getenv("OPENAI_API_KEY"),
)

# Create executor pools
process_executor = ProcessPoolExecutor()  # For CPU-heavy tasks
thread_executor = ThreadPoolExecutor()    # For I/O-bound tasks

# --------------- Image Processing (OCR) ---------------
def encode_image(image_bytes: bytes) -> str:
    """Encodes an image file to base64 format."""
    return base64.b64encode(image_bytes).decode("utf-8")

def extract_text_from_image(image_bytes: bytes) -> str:
    """Extracts text from an image using OpenAI GPT-4o Vision."""
    try:
        image_base64 = encode_image(image_bytes)
        response = llm.invoke([
            {"role": "system", "content": "You are an OCR expert extracting text from images."},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Extract all readable text from this image."},
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_base64}"}}
                ]
            }
        ])
        return response.content.strip()[:500]  # Limit text
    except Exception as e:
        return f"Error extracting text from image: {e}"

# --------------- Document Processing Functions ---------------
def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extracts text from a PDF file."""
    try:
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
        return "\n".join([page.extract_text() or "" for page in pdf_reader.pages])[:500]
    except Exception as e:
        return f"Error extracting PDF text: {e}"

def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extracts text from a DOCX file."""
    try:
        doc = Document(io.BytesIO(file_bytes))
        return "\n".join([para.text for para in doc.paragraphs])[:500]
    except Exception as e:
        return f"Error extracting DOCX text: {e}"

def extract_text_from_pptx(file_bytes: bytes) -> str:
    """Extracts text from a PPTX file."""
    try:
        ppt = Presentation(io.BytesIO(file_bytes))
        return "\n".join([shape.text for slide in ppt.slides for shape in slide.shapes if hasattr(shape, "text")])[:500]
    except Exception as e:
        return f"Error extracting PPTX text: {e}"

def extract_text_from_xlsx(file_bytes: bytes) -> str:
    """Extracts text from an Excel file (XLSX)."""
    try:
        df_dict = pd.read_excel(io.BytesIO(file_bytes), sheet_name=None)
        text = "\n".join([f"Sheet: {name}\n{df.fillna('').to_string(index=False)}" for name, df in df_dict.items()])
        return text[:500]
    except Exception as e:
        return f"Error extracting XLSX text: {e}"

def extract_text_from_csv(file_bytes: bytes) -> str:
    """Extracts text from a CSV file."""
    try:
        return "\n".join([",".join(row) for row in csv.reader(io.StringIO(file_bytes.decode("utf-8", errors="ignore")))])[:500]
    except Exception as e:
        return f"Error extracting CSV text: {e}"

def extract_text_from_txt(file_bytes: bytes) -> str:
    """Extracts text from a TXT file."""
    return file_bytes.decode("utf-8", errors="ignore")[:500]

# --------------- Main File Processing ---------------
async def process_file(file: UploadFile) -> dict:
    """Detects file type and processes it using multiprocessing or threading."""
    loop = asyncio.get_running_loop()
    file_bytes = await file.read()

    if file.filename.endswith(".pdf"):
        text = await loop.run_in_executor(process_executor, extract_text_from_pdf, file_bytes)

    elif file.filename.endswith(".docx"):
        text = await loop.run_in_executor(thread_executor, extract_text_from_docx, file_bytes)

    elif file.filename.endswith(".pptx"):
        text = await loop.run_in_executor(thread_executor, extract_text_from_pptx, file_bytes)

    elif file.filename.endswith(".xlsx"):
        text = await loop.run_in_executor(thread_executor, extract_text_from_xlsx, file_bytes)

    elif file.filename.endswith(".csv"):
        text = await loop.run_in_executor(thread_executor, extract_text_from_csv, file_bytes)

    elif file.filename.endswith(".txt"):
        text = await loop.run_in_executor(thread_executor, extract_text_from_txt, file_bytes)

    elif file.filename.endswith((".png", ".jpg", ".jpeg")):
        text = await loop.run_in_executor(process_executor, extract_text_from_image, file_bytes)

    else:
        text = "Unsupported file format."

    return {file.filename: text}

# --------------- API Endpoint ---------------
@app.post("/upload/")
async def upload_files(files: list[UploadFile] = File(...)):
    """Processes multiple files in parallel."""
    tasks = [process_file(file) for file in files]
    results = await asyncio.gather(*tasks)  # Run tasks concurrently
    return {"extracted_texts": {k: v for d in results for k, v in d.items()}}
