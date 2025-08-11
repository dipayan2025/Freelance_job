from sqlalchemy import Column, Integer, String, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base
import enum

class ProposalStatus(str, enum.Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"

class Proposal(Base):
    __tablename__ = "proposals"

    id = Column(Integer, primary_key=True, index=True)
    bid = Column(Integer, nullable=False)
    message = Column(Text, nullable=False)
    timeline_days = Column(Integer, nullable=False)
    status = Column(Enum(ProposalStatus), default=ProposalStatus.PENDING)

    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    freelancer_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    job = relationship("Job", back_populates="proposals")
    freelancer = relationship("User", back_populates="proposals")
