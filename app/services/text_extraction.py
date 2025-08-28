# import io
# import PyPDF2
# from fastapi import UploadFile
# from docx import Document

# def extract_text_from_file(file: UploadFile) -> str:
#     """Extracts text from PDF, DOCX, or TXT files."""
#     try:
#         print(f"Processing file: {file.filename}")
#         file_content = file.file.read()

#         if file.filename.endswith(".pdf"):
#             pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
#             text = "\n".join([page.extract_text() or "" for page in pdf_reader.pages])
#             print("PDF file processed successfully.")

#         elif file.filename.endswith(".docx"):
#             doc = Document(io.BytesIO(file_content))
#             text = "\n".join([para.text for para in doc.paragraphs])
#             print("DOCX file processed successfully.")

#         elif file.filename.endswith(".txt"):
#             text = file_content.decode("utf-8", errors="ignore")  # Ignore decoding errors
#             print("TXT file processed successfully.")

#         else:
#             print("Unsupported file format.")
#             text = ""

#         return text[:500] # Limit text to 500 characters for processing

#     except Exception as e:
#         print(f"Error extracting text: {e}")
#         return ""  # Return empty text if extraction fails
import os
import base64
import io
from fastapi import UploadFile
from PIL import Image
from langchain_openai import ChatOpenAI
import PyPDF2
from docx import Document
import pandas as pd
import csv
from pptx import Presentation
from app.services.llm import llm


def encode_image(image: UploadFile) -> str:
    """Encodes an image file to base64 format."""
    try:
        image_content = image.file.read()
        return base64.b64encode(image_content).decode("utf-8")
    except Exception as e:
        print(f"Error encoding image: {e}")
        return None

def extract_text_from_image(image: UploadFile) -> str:
    """Extracts text from an image using OpenAI GPT-4o Vision."""
    image_base64 = encode_image(image)
    if not image_base64:
        return ""

    print(f"Processing image: {image.filename}")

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

    try:
        response_text = response.content.strip()
        print("Extracted text:", response_text)
        return response_text[:500]
    except Exception as e:
        print(f"Error extracting text from image: {e}")
        return ""


def extract_text_from_pptx(file: UploadFile) -> str:
    """Extracts text from a PowerPoint (PPTX) file."""
    try:
        file.file.seek(0)  # Reset file pointer
        ppt = Presentation(io.BytesIO(file.file.read()))
        text = "\n".join([shape.text for slide in ppt.slides for shape in slide.shapes if hasattr(shape, "text")])
        print("PPTX file processed successfully.")
        return text[:500]  # Limit text length
    except Exception as e:
        print(f"Error extracting text from PPTX: {e}")
        return ""


def extract_text_from_file(file: UploadFile) -> str:
    """Extracts text from PDF, DOCX, TXT, XLSX, CSV, PPTX and Images (JPG, PNG ,JPEG ) using OpenAI."""
    try:
        print(f"Processing file: {file.filename}")
        file.file.seek(0)  # Reset file pointer before reading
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

        elif file.filename.endswith((".png", ".jpg", ".jpeg")):
            file.file.seek(0)  # Reset file pointer
            return extract_text_from_image(file)  
        
        elif file.filename.endswith(".xlsx"):
            df_dict = pd.read_excel(io.BytesIO(file_content), sheet_name=None)  # Read all sheets
            text = ""  # Initialize text variable

            for sheet_name, df in df_dict.items():
                text += f"\nSheet: {sheet_name}\n"  # Store sheet name
                text += df.fillna("").to_string(index=False) + "\n\n"  #Convert DataFrame to table
            print("XLSX file processed successfully.")
            
        elif file.filename.endswith(".csv"):
            text = "\n".join([",".join(row) for row in csv.reader(io.StringIO(file_content.decode("utf-8", errors="ignore")))])
            print("CSV file processed successfully.")
            print("Extracted CSV ", text)
            
        elif file.filename.endswith(".pptx"):
            return extract_text_from_pptx(file)  # Extract text from PowerPoint slides
    
        else:
            print("Unsupported file format.")
            text = ""

        return text[:500] # Limit text 

    except Exception as e:
        print(f"Error extracting text: {e}")
        return ""
