from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime, timedelta, date

#region Input Schemas
class BaseNote(BaseModel):
    title: str = Field(..., min_length = 2, description="Note title")
    content: str = Field(..., min_length = 3, description="Note content")
    deadline: date = Field(
        default_factory=lambda: datetime.now() + timedelta(days=7),
        description="Note deadline")

class CreateNote(BaseNote):
    pass

class UpdateNote(BaseModel):
    is_done: bool = Field(..., description="Completion status")
#endregion

#region Output Schemas (Responses)
class NoteResponse(BaseNote):
    id: int = Field(..., description="Note ID")
    is_done: bool = Field(..., description="Completion status")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation date")
    
    model_config = ConfigDict(from_attributes=True)

class ExpiredNoteResponse(BaseModel):
    id: int = Field(..., description="Note ID")
    title: str = Field(..., description="Note title")

    model_config = ConfigDict(from_attributes=True)
#endregion