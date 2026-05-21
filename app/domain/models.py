from datetime import datetime
from pydantic import BaseModel
from typing import Optional

class FileMetadata(BaseModel):
    id: Optional[int] = None
    filename: str
    original_name: str
    file_path: str
    file_size: int
    content_type: str
    upload_date: datetime = datetime.now()

    class Config:
        from_attributes = True
