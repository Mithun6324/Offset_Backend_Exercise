from pydantic import BaseModel
from typing import Optional, List, Any

class RecordCreate(BaseModel):
    project_name: str
    registry: str
    vintage: str
    quantity: int

class EventOut(BaseModel):
    id: int
    record_id: str
    event_type: str
    payload: Optional[Any]
    created_at: Optional[str]

class RecordOut(BaseModel):
    id: str
    project_name: str
    registry: str
    vintage: str
    quantity: int
    metadata: Optional[Any]
    created_at: Optional[str]

class RecordWithEvents(RecordOut):
    events: List[EventOut] = []
