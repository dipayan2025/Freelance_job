# app/models/proposal.py
from pydantic import BaseModel
from sqlalchemy import Column, Integer, ForeignKey, Enum, String, Text
from sqlalchemy.orm import relationship
from app.database import Base
import enum

class ProposalStatus(str, enum.Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
class ProposalUpdate(BaseModel):
    status: ProposalStatus

class Proposal(Base):
    __tablename__ = "proposals"

    id = Column(Integer, primary_key=True, index=True)
    bid = Column(Integer, nullable=False)
    message = Column(Text, nullable=False)
    timeline = Column(String, nullable=False)
    status = Column(Enum(ProposalStatus), default=ProposalStatus.PENDING, nullable=False)
    
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    freelancer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    client_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Relationships
    client = relationship(
        "User",
        back_populates="proposals_as_client",
        foreign_keys=[client_id]
    )
    freelancer = relationship(
        "User",
        back_populates="proposals_as_freelancer",
        foreign_keys=[freelancer_id]
    )
    job = relationship(
        "Job",
        back_populates="proposals"
    )
