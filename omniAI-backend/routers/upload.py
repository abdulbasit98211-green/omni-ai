import logging
import io
import base64
from fastapi import APIRouter, UploadFile, File, HTTPException, Request, Depends
import pypdf
import docx
from core.auth import require_user
from core.rate_limit import limiter

logger = logging.getLogger(__name__)
router = APIRouter()

MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB


@router.post("/upload")
@limiter.limit("10/minute")
async def upload_file(request: Request, file: UploadFile = File(...), user_id: str = Depends(require_user)):
    filename = file.filename or ""
    content_type = file.content_type or "application/octet-stream"

    try:
        content = await file.read()

        # Size guard
        if len(content) > MAX_UPLOAD_BYTES:
            raise HTTPException(
                status_code=413,
                detail=f"File too large ({len(content) / 1024 / 1024:.1f} MB). Maximum allowed size is 10 MB.",
            )

        extracted_text = ""

        if filename.lower().endswith((".pdf", ".docx", ".txt")):
            if filename.lower().endswith(".pdf"):
                pdf_reader = pypdf.PdfReader(io.BytesIO(content))
                for page in pdf_reader.pages:
                    extracted_text += (page.extract_text() or "") + "\n"
            elif filename.lower().endswith(".docx"):
                doc = docx.Document(io.BytesIO(content))
                extracted_text = "\n".join([p.text for p in doc.paragraphs])
            elif filename.lower().endswith(".txt"):
                extracted_text = content.decode("utf-8", errors="ignore")

            if not extracted_text.strip():
                raise HTTPException(
                    status_code=400,
                    detail="The uploaded file is empty or contains no readable text.",
                )

            size_label = (
                f"{len(content) / 1024 / 1024:.2f} MB"
                if len(content) > 1024 * 1024
                else f"{len(content) / 1024:.1f} KB"
            )
            return {"filename": filename, "text": extracted_text, "type": "document", "size": size_label}

        elif filename.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            encoded_string = base64.b64encode(content).decode("utf-8")
            data_uri = f"data:{content_type};base64,{encoded_string}"
            return {
                "filename": filename,
                "type": "image",
                "data_uri": data_uri,
                "size": f"{len(content) / 1024:.1f} KB",
            }

        else:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file type. Please upload PDF, DOCX, TXT, or an image.",
            )

    except HTTPException:
        raise
    except Exception:
        logger.exception("Unexpected error processing upload: %s", filename)
        raise HTTPException(status_code=500, detail="Failed to process file.")
