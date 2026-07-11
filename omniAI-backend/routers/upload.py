"""
routers/upload.py — Phase 3 RAG: chunk + embed documents on upload.

Images: unchanged (base64 data_uri returned).
Documents (PDF/DOCX/TXT):
  - Extract text (unchanged).
  - Chunk with embedder.chunk_text().
  - Embed all chunks with embedder.embed_chunks() (uses OPENAI_API_KEY).
  - Insert rows into document_chunks for the (user_id, session_id) pair.
  - Return { document_id, filename, chunks, size } — no longer the full text.

If OPENAI_API_KEY is missing or embedding fails, the endpoint still succeeds
but returns the full text inline (fallback to old behaviour) so the UI stays
functional.
"""

import logging
import io
import base64
import uuid
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Request, Depends
import pypdf
import docx
from core.auth import require_user
from core.rate_limit import limiter
from core.database import get_db

logger = logging.getLogger(__name__)
router = APIRouter()

MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB


@router.post("/upload")
@limiter.limit("10/minute")
async def upload_file(
    request: Request,
    file: UploadFile = File(...),
    session_id: str = Form(default=""),   # Phase 3: associate chunks with a session
    user_id: str = Depends(require_user),
):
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

            # --- Phase 3: chunk + embed + store ---
            try:
                from agents.embedder import chunk_text, embed_chunks

                doc_id = str(uuid.uuid4())
                chunks = chunk_text(extracted_text)
                embeddings = await embed_chunks(chunks)

                with get_db() as conn:
                    with conn.cursor() as cursor:
                        for i, (chunk, emb) in enumerate(zip(chunks, embeddings)):
                            chunk_id = str(uuid.uuid4())
                            emb_str = "[" + ",".join(str(v) for v in emb) + "]"
                            cursor.execute(
                                """
                                INSERT INTO document_chunks
                                    (id, user_id, session_id, filename, chunk_index, chunk_text, embedding)
                                VALUES (%s, %s, %s, %s, %s, %s, %s::vector)
                                """,
                                (
                                    chunk_id,
                                    user_id,
                                    session_id or None,
                                    filename,
                                    i,
                                    chunk,
                                    emb_str,
                                ),
                            )
                    conn.commit()

                logger.info(
                    "Stored %d chunks for file=%r user=%s session=%s",
                    len(chunks), filename, user_id, session_id or "none",
                )
                return {
                    "document_id": doc_id,
                    "filename": filename,
                    "chunks": len(chunks),
                    "size": size_label,
                    "type": "document",
                }

            except Exception as embed_err:
                # Embedding unavailable — fall back to inline text (old behaviour)
                logger.warning(
                    "Embedding failed for %r: %s — returning full text inline.", filename, embed_err
                )
                return {
                    "filename": filename,
                    "text": extracted_text,
                    "type": "document",
                    "size": size_label,
                }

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
