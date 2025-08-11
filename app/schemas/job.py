from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum

class JobStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    CLOSED = "closed"

class JobBase(BaseModel):
    title: str = Field(..., max_length=255)
    description: str
    budget: int

class JobCreate(JobBase):
    pass

class JobUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    budget: Optional[int] = None
    status: Optional[JobStatus] = None

class JobOut(JobBase):
    id: int
    status: JobStatus
    client_id: int

    class Config:
        orm_mode = True
