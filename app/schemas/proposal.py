from pydantic import BaseModel
from typing import Optional
from enum import Enum

class ProposalStatus(str, Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"

class ProposalBase(BaseModel):
    bid: int
    message: str
    timeline_days: int

class ProposalCreate(ProposalBase):
    pass

class ProposalOut(ProposalBase):
    id: int
    status: ProposalStatus
    job_id: int
    freelancer_id: int

    class Config:
        orm_mode = True
