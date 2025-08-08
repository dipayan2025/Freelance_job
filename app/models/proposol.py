from sqlalchemy import Column, Integer, String, Text, Float, DateTime, Enum, ForeignKey
from sqlalchemy.orm import declarative_base
Base = declarative_base()

class Proposal(Base):
    __tablename__ = "proposals"
    id = Column(Integer, primary_key=True, index=True)
    message = Column(Text)
    bid_amount = Column(Float)
    timeline = Column(String)
    status = Column(Enum("pending", "accepted", "rejected", "submitted", name="proposal_statuses"), default="pending")
    freelancer_id = Column(Integer, ForeignKey("users.id"))
    job_id = Column(Integer, ForeignKey("jobs.id"))
