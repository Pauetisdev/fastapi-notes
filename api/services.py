from abc import ABC, abstractmethod
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .models import NotesDB
from .schemas import CreateNote
import logging

logger = logging.getLogger(__name__)

class NoteRepository(ABC):
    """Interface for storing and reading notes."""

    @abstractmethod
    async def create(self, title: str, content: str, deadline: datetime) -> NotesDB: ...

    @abstractmethod
    async def get_all(self) -> list[NotesDB]: ...

    @abstractmethod
    async def get_by_id(self, note_id :int) -> NotesDB | None: ...

    @abstractmethod
    async def update_status(self, note_id: int, is_done: bool) -> NotesDB | None: ...

    @abstractmethod
    async def get_expired(self, reference_date: datetime) -> list[NotesDB]: ...

    @abstractmethod
    async def delete(self, note_id: int) -> bool: ...

#region SQLite Repository Implementation
class PostgresNoteRepository(NoteRepository):
    """Postgres implementation of NoteRepository."""

    def __init__(self, db: AsyncSession):
        self._db = db

    async def create(self, title: str, content: str, deadline: datetime) -> NotesDB:
        notes = NotesDB(title=title, content=content, deadline=deadline)
        self._db.add(notes)
        await self._db.commit()
        await self._db.refresh(notes)
        return notes

    async def get_all(self) -> list[NotesDB]:
        query = select(NotesDB)
        result = await self._db.execute(query)
        return list(result.scalars().all())

    async def get_by_id(self, note_id: int)-> NotesDB | None:
        query = select(NotesDB).where(NotesDB.id == note_id)
        result = await self._db.execute(query)
        return result.scalar_one_or_none()

    async def update_status(self, note_id: int, is_done: bool) -> NotesDB | None:
        found = await self.get_by_id(note_id)
        if not found:
            return None
        found.is_done = is_done
        await self._db.commit()
        await self._db.refresh(found)
        return found

    async def get_expired(self, reference_date: datetime) -> list[NotesDB]:
        query = select(NotesDB).where(NotesDB.deadline < reference_date)
        result = await self._db.execute(query)
        return list(result.scalars().all())

    async def delete(self, note_id: int) -> bool:
        found = await self.get_by_id(note_id)
        if not found:
            return False
        await self._db.delete(found)
        await self._db.commit()
        return True

#endregion
#region Logic Service
class NoteManager:
    """Business rules for notes: create, read, update, delete, and content checks."""

    def __init__(self, repository: NoteRepository):
        self._repository = repository
        self._forbidden_words: tuple[str, ...] = ("spam", "phishing", "malware", "fraude", "estafa",)

    async def add_note (self, note_data : CreateNote) -> NotesDB:
        clean_content = self.clean_content(note_data.content)
        logger.info("Content has been cleaned.")
        return await self._repository.create(
            title = note_data.title,
            content = clean_content,
            deadline = note_data.deadline
        )
    
    async def get_all_notes(self) -> list[NotesDB]:
        return await self._repository.get_all()

    async def get_note(self, note_id: int) -> NotesDB | None:
        return await self._repository.get_by_id(note_id)

    async def complete_note (self, note_id: int, is_done: bool) -> NotesDB | None:
        return await self._repository.update_status(note_id, is_done)

    async def expired_notes(self) -> list[NotesDB]:
        return await self._repository.get_expired(datetime.now())

    async def remove_note(self, note_id: int) -> bool:
        return await self._repository.delete(note_id)

    def clean_content(self, content: str) -> str:
        """Replace forbidden words with asterisks of the same length."""
        for word in self._forbidden_words:
            stars = "*" * len(word)
            content = content.replace(word, stars)
        return content

    def days_remaining(self, deadline: datetime) -> int:
        return (deadline - datetime.now()).days
#endregion