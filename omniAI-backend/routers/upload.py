from fastapi import APIRouter, UploadFile, File, HTTPException
import pypdf

import docx
import io

router = APIRouter()

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    filename = file.filename
    content_type = file.content_type
    
    try:
        content = await file.read()
        extracted_text = ""
        
        if filename.endswith(".pdf"):
            # Process PDF with pypdf
            pdf_reader = pypdf.PdfReader(io.BytesIO(content))
            for page in pdf_reader.pages:
                extracted_text += (page.extract_text() or "") + "\n"

            
        elif filename.endswith(".docx"):
            # Process Word
            doc = docx.Document(io.BytesIO(content))
            extracted_text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            
        elif filename.endswith(".txt"):
            # Process Text
            extracted_text = content.decode("utf-8", errors="ignore")
            
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type. Please upload a PDF, DOCX, or TXT file.")
            
        if not extracted_text.strip():
            raise HTTPException(status_code=400, detail="The uploaded file is empty or contains no readable text.")
            
        # Return summary/metadata
        return {
            "filename": filename,
            "text": extracted_text,
            "size": f"{len(content) / 1024 / 1024:.1f} MB"
        }
        
    except Exception as e:
        print(f"Error processing file {filename}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to process file: {str(e)}")
