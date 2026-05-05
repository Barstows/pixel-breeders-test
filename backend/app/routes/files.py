from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pathlib import Path
from datetime import datetime, timedelta
import uuid

from app.database import get_db
from app.models.file import File as FileModel
from app.models.shared_link import SharedLink
from app.schemas.file import FileResponse
from app.dependencies import get_current_user
from app.models.user import User

router = APIRouter(
    prefix="/files",
    tags=["files"]
)

# LOCAL STORAGE CONFIGURATION 
# Files are stored locally using generated internal names.
# The original filename is kept only as metadata in the database.
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# UPLOAD VALIDATION RULES 
# These rules are enforced on the backend so security does not depend
# only on frontend validation.
ALLOWED_TYPES = [
    "text/plain",
    "image/png",
    "image/jpeg",
    "application/pdf"
]

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


@router.post("/upload", response_model=FileResponse)
def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # VALIDATE FILE TYPE 
    # The frontend restricts extensions, but the backend validates MIME type.
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="File type not allowed"
        )

    # READ FILE CONTENT 
    # The content is read once so it can be validated and then written to disk.
    contents = file.file.read()

    # VALIDATE FILE SIZE 
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="File too large"
        )

    # GENERATE INTERNAL STORAGE NAME 
    # A UUID avoids filename collisions and prevents exposing the original name.
    extension = Path(file.filename).suffix
    storage_name = f"{uuid.uuid4()}{extension}"
    file_path = UPLOAD_DIR / storage_name

    # SAVE FILE TO LOCAL STORAGE 
    with open(file_path, "wb") as buffer:
        buffer.write(contents)

    # SAVE FILE METADATA 
    db_file = FileModel(
        user_id=current_user.id,
        original_name=file.filename,
        storage_name=storage_name,
        mime_type=file.content_type,
        size=len(contents)
    )

    db.add(db_file)
    db.commit()
    db.refresh(db_file)

    return db_file


@router.post("/{file_id}/share")
def create_share_link(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # OWNERSHIP CHECK 
    # A user can only create share links for files they own.
    db_file = db.query(FileModel).filter(
        FileModel.id == file_id,
        FileModel.user_id == current_user.id
    ).first()

    if not db_file:
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )

    # CREATE TEMPORARY SHARE TOKEN 
    # The token is stored in the database with an expiration date.
    token = str(uuid.uuid4())

    shared_link = SharedLink(
        file_id=db_file.id,
        token=token,
        expires_at=datetime.utcnow() + timedelta(minutes=10)
    )

    db.add(shared_link)
    db.commit()

    return {
        "share_url":
        f"http://127.0.0.1:8000/files/shared/{token}",
        "expires_in_minutes": 10
    }


@router.get("/shared/{token}")
def access_shared_file(
    token: str,
    db: Session = Depends(get_db)
):
    # PUBLIC SHARED DOWNLOAD 
    # This route does not require JWT authentication.
    # Access is controlled by a unique token with an expiration date.
    shared_link = db.query(SharedLink).filter(
        SharedLink.token == token
    ).first()

    if not shared_link:
        raise HTTPException(
            status_code=404,
            detail="Invalid link"
        )

    # VALIDATE LINK EXPIRATION 
    if shared_link.expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=401,
            detail="Link expired"
        )

    db_file = db.query(FileModel).filter(
        FileModel.id == shared_link.file_id
    ).first()

    if not db_file:
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )

    file_path = UPLOAD_DIR / db_file.storage_name

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Physical file not found"
        )

    # STREAM FILE CONTENT 
    # Streaming avoids loading the entire file into memory during download.
    def iterfile():
        with open(file_path, "rb") as file:
            yield from file

    return StreamingResponse(
        iterfile(),
        media_type=db_file.mime_type,
        headers={
            "Content-Disposition":
            f'attachment; filename="{db_file.original_name}"'
        }
    )


@router.get("/", response_model=list[FileResponse])
def list_files(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # LIST ONLY CURRENT USER FILES 
    # This prevents one user from seeing another user's file metadata.
    return db.query(FileModel).filter(
        FileModel.user_id == current_user.id
    ).all()


@router.get("/{file_id}/preview")
def preview_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # OWNERSHIP CHECK 
    # Preview is restricted to the owner of the file.
    db_file = db.query(FileModel).filter(
        FileModel.id == file_id,
        FileModel.user_id == current_user.id
    ).first()

    if not db_file:
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )

    # ALLOW PREVIEW ONLY FOR IMAGES 
    if not db_file.mime_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Preview available only for images"
        )

    file_path = UPLOAD_DIR / db_file.storage_name

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Physical file not found"
        )

    # STREAM IMAGE INLINE 
    # No attachment header is set here, so the frontend can render it as preview.
    def iterfile():
        with open(file_path, "rb") as file:
            yield from file

    return StreamingResponse(
        iterfile(),
        media_type=db_file.mime_type
    )


@router.get("/{file_id}/download")
def download_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # OWNERSHIP CHECK 
    # The file id alone is not enough; it must belong to the authenticated user.
    db_file = db.query(FileModel).filter(
        FileModel.id == file_id,
        FileModel.user_id == current_user.id
    ).first()

    if not db_file:
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )

    file_path = UPLOAD_DIR / db_file.storage_name

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Physical file not found"
        )

    # STREAM FILE CONTENT 
    # The Content-Disposition header makes the browser download the file.
    def iterfile():
        with open(file_path, "rb") as file:
            yield from file

    return StreamingResponse(
        iterfile(),
        media_type=db_file.mime_type,
        headers={
            "Content-Disposition":
            f'attachment; filename="{db_file.original_name}"'
        }
    )


@router.delete("/{file_id}")
def delete_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # OWNERSHIP CHECK 
    # A user can delete only their own files.
    db_file = db.query(FileModel).filter(
        FileModel.id == file_id,
        FileModel.user_id == current_user.id
    ).first()

    if not db_file:
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )

    # PHYSICAL FILE DELETION
    # The implementation removes the file from local storage and then
    # removes its metadata from the database.
    file_path = UPLOAD_DIR / db_file.storage_name

    if file_path.exists():
        file_path.unlink()

    db.delete(db_file)
    db.commit()

    return {"message": "File deleted successfully"}