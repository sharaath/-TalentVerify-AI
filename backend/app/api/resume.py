import os
import uuid
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.repositories import ResumeRepository
from app.services import ResumeService
from app.config import settings

router = APIRouter(prefix="/resume", tags=["Resume"])

def get_resume_service(db: Session = Depends(get_db)) -> ResumeService:
    repo = ResumeRepository(db)
    return ResumeService(repo)

@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    service: ResumeService = Depends(get_resume_service)
):
    # Validate file type
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are supported."
        )

    # Create safe unique filename and path
    unique_filename = f"{uuid.uuid4()}_{file.filename}"
    file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)

    try:
        # Save file to uploads folder
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
            
        # Parse resume and store in database
        result = service.parse_resume(file_path, file.filename)
        return result
        
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"File storage error: {str(e)}"
        )
    except Exception as e:
        # Clean up file on failure
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to parse resume: {str(e)}"
        )
