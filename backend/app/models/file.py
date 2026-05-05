from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func

from app.database import Base


class File(Base):
    __tablename__ = "files"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    original_name = Column(String, nullable=False)
    storage_name = Column(String, nullable=False, unique=True)
    mime_type = Column(String, nullable=False)
    size = Column(Integer, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())