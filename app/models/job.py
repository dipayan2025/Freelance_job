# app/models/job.py
from sqlalchemy import Column, Integer, String, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base
import enum

class JobStatus(str, enum.Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    CLOSED = "closed"

class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String, nullable=False)
    budget = Column(Integer, nullable=False)
    status = Column(Enum(JobStatus), default=JobStatus.OPEN)
    client_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    client = relationship("User", back_populates="jobs")
    proposals = relationship("Proposal", back_populates="job")
    
