import os
import shutil
import uuid
from datetime import datetime
from sqlalchemy.orm import Session
from app.infrastructure.database import FileMetadataDB
from app.domain.models import FileMetadata
from app.infrastructure.websocket_manager import manager

class FileController:
    def __init__(self, db: Session):
        self.db = db
        self.upload_dir = os.getenv("UPLOAD_DIR", "uploads")
        if not os.path.exists(self.upload_dir):
            os.makedirs(self.upload_dir)

    async def save_file(self, file, original_filename: str, content_type: str):
        # Generate unique filename to avoid collisions
        ext = os.path.splitext(original_filename)[1]
        unique_filename = f"{uuid.uuid4()}{ext}"
        file_path = os.path.join(self.upload_dir, unique_filename)

        # Save physical file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file, buffer)

        file_size = os.path.getsize(file_path)

        # Save metadata to DB
        db_file = FileMetadataDB(
            filename=unique_filename,
            original_name=original_filename,
            file_path=file_path,
            file_size=file_size,
            content_type=content_type,
            upload_date=datetime.now()
        )
        self.db.add(db_file)
        self.db.commit()
        self.db.refresh(db_file)

        # Broadcast update via WebSocket
        await manager.broadcast({
            "type": "NEW_FILE",
            "data": {
                "id": db_file.id,
                "original_name": db_file.original_name,
                "upload_date": db_file.upload_date.isoformat(),
                "file_size": db_file.file_size
            }
        })

        return db_file

    def get_all_files(self):
        return self.db.query(FileMetadataDB).order_by(FileMetadataDB.upload_date.desc()).all()
