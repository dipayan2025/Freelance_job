

# app/schemas/job.py
from pydantic import BaseModel
from typing import Optional
from enum import Enum

class JobStatus(str, Enum):
    open = "open"
    in_progress = "in_progress"
    closed = "closed"

class JobBase(BaseModel):
    title: str
    description: str
    category: str
    budget: int

class JobCreate(JobBase):
    pass

class JobUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    budget: Optional[int] = None
    status: Optional[JobStatus] = None

class JobOut(JobBase):
    id: int
    status: JobStatus
    client_id: int

    class Config:
        orm_mode = True
