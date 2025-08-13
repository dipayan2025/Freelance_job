# app/schemas/proposal.py
from pydantic import BaseModel
from enum import Enum
from typing import Optional

class ProposalStatus(str, Enum):
    pending = "pending"
    accepted = "accepted"
    rejected = "rejected"

class ProposalCreate(BaseModel):
    bid: int
    message: str
    timeline: str
# New schema for decision
class ProposalDecision(BaseModel):
    decision: ProposalStatus
class ProposalOut(BaseModel):
    id: int
    bid: int
    message: str
    timeline: str
    status: ProposalStatus
    job_id: int
    freelancer_id: int

    class Config:
        orm_mode = True
