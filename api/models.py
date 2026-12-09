from sqlalchemy import Column, Integer, String, Text, Date, Boolean
from .database import Base
from datetime import date


class NotesDB(Base):
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    content = Column(Text, nullable=True)
    is_done = Column(Boolean, default=False)
    created_at = Column(Date, default=date.today)
    deadline = Column(Date, nullable=True)