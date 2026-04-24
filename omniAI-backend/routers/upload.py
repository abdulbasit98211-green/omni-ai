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
        
        if filename.lower().endswith((".pdf", ".docx", ".txt")):
            if filename.endswith(".pdf"):
                pdf_reader = pypdf.PdfReader(io.BytesIO(content))
                for page in pdf_reader.pages:
                    extracted_text += (page.extract_text() or "") + "\n"
            elif filename.endswith(".docx"):
                doc = docx.Document(io.BytesIO(content))
                extracted_text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            elif filename.endswith(".txt"):
                extracted_text = content.decode("utf-8", errors="ignore")
            
            if not extracted_text.strip():
                raise HTTPException(status_code=400, detail="The uploaded file is empty or contains no readable text.")
                
            return {
                "filename": filename,
                "text": extracted_text,
                "type": "document",
                "size": f"{len(content) / 1024 / 1024:.2f} MB" if len(content) > 1024*1024 else f"{len(content) / 1024:.1f} KB"
            }
            
        elif filename.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            import base64
            encoded_string = base64.b64encode(content).decode("utf-8")
            data_uri = f"data:{content_type};base64,{encoded_string}"
            
            return {
                "filename": filename,
                "type": "image",
                "data_uri": data_uri,
                "size": f"{len(content) / 1024:.1f} KB"
            }
            
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type. Please upload PDF, DOCX, TXT or an Image.")

        
    except Exception as e:
        print(f"Error processing file {filename}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to process file: {str(e)}")
