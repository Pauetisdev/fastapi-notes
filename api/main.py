from fastapi import FastAPI, HTTPException, Depends, status, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager

from .database import init_db, get_db
from .services import PostgresNoteRepository, NoteManager
from .schemas import CreateNote, NoteResponse, UpdateNote, ExpiredNoteResponse
import logging

@asynccontextmanager
async def lifespan(app:FastAPI):
    """Create the database tables when the app starts."""
    await init_db()
    yield

app = FastAPI(title="Notes API", lifespan=lifespan)

logging.basicConfig(
    level=logging.INFO,
    format=f"%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

@app.exception_handler(RequestValidationError)
async def _(request: Request, exc: RequestValidationError):
    logger.warning(f"422 {request.url.path}: {exc.errors()}")
    return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, content={"detail": exc.errors()})

async def get_note_manager(db: AsyncSession = Depends(get_db)) -> NoteManager:
    """Build a NoteManager bound to the current database session."""
    repository = PostgresNoteRepository(db)
    return NoteManager(repository)

#region EndPoints
@app.post("/notes", response_model=NoteResponse, status_code=status.HTTP_201_CREATED, tags=["Notes"])
async def create_note(note_data: CreateNote, manager: NoteManager = Depends(get_note_manager)):
    """Create a note and return it."""
    created_note = await manager.add_note(note_data)
    logger.info(f"Note created with id={created_note.id}")
    return created_note

@app.get("/notes", response_model=list[NoteResponse], tags=["Notes"])
async def get_all_notes(manager: NoteManager = Depends(get_note_manager)):
    """Return all existing notes."""
    notes = await manager.get_all_notes()
    logger.info(f"Fetched {len(notes)} notes")
    return notes

@app.get("/notes/expired", response_model=list[ExpiredNoteResponse], tags=["Notes"])
async def get_expired_notes(manager: NoteManager = Depends(get_note_manager)):
    """Return notes whose deadline has already passed."""
    logger.info("Fetching expired notes")
    return await manager.expired_notes()

@app.get("/notes/{note_id}", response_model=NoteResponse, tags=["Notes"])
async def get_note_by_id(note_id: int, manager: NoteManager = Depends(get_note_manager)):
    """Return one note by id, or 404 if it does not exist."""
    note = await manager.get_note(note_id)
    if not note:
        logger.warning(f"Note {note_id} not found")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    logger.info(f"Note {note_id} recovered successfully")
    return note

@app.patch("/notes/{note_id}", response_model=NoteResponse, tags=["Notes"])
async def update_complete_notes(note_id: int, note_update: UpdateNote, manager: NoteManager = Depends(get_note_manager)):
    """Mark a note as done or not done. Returns 404 if missing."""
    updated_note = await manager.complete_note(note_id, note_update.is_done)
    if not updated_note:
        logger.warning(f"Note {note_id} not found")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return updated_note

@app.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Notes"])
async def delete_note(note_id: int, manager: NoteManager = Depends(get_note_manager)):
    """Delete a note. Returns 404 if it does not exist."""
    deleted = await manager.remove_note(note_id)
    if not deleted:
        logger.warning(f"Note {note_id} not found")
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, detail="Note not found")
    logger.info(f"Note: {note_id} remove successfully")
    return
#endregion