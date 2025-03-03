import os
import uuid
from datetime import datetime
from markdown_pdf import MarkdownPdf, Section

# Define the directory for storing generated PDFs
PDF_SAVE_DIR = "generated_pdfs"
os.makedirs(PDF_SAVE_DIR, exist_ok=True)

def generate_pdf(content: str, company: str) -> str:
    """
    Generates a well-formatted PDF from the given content and saves it locally.
    Returns the local file path.
    """
    logo_path = "logo-1.png"
    full_content = f'''
<div style="text-align: center; padding-top: 200px;">
    <img src="{logo_path}" style="max-width: 200px; margin-bottom: 30px;">
    <h1 style="font-size: 24px; margin-bottom: 20px;">Audience Blueprint & Strategy for {company}</h1>
    <p>{datetime.now().strftime('%B %d, %Y')}</p>
</div>
<div style="page-break-after: always;"></div>

{content}
    '''

    css = '''
        @page {
            size: A4;
            margin: 1cm;
        }
        
        body {
            font-family: Arial, sans-serif;
            line-height: 1.6;
            padding-top: 30px; 
        }
        
        table {
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 15px;
        }
        
        table, th, td {
            border: 1px solid #ddd;
            padding: 8px;
        }
        
        img {
            max-width: 100%;
            height: auto;
        }
    '''

    pdf = MarkdownPdf(toc_level=2)
    pdf.add_section(Section(full_content), user_css=css)

    pdf_filename = f"{uuid.uuid4()}_audience_blueprint.pdf"
    pdf_path = os.path.join(PDF_SAVE_DIR, pdf_filename)

    pdf.save(pdf_path)
    
    return pdf_path
