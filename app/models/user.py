from sqlalchemy import Column, Integer, String, Enum
from sqlalchemy.orm import relationship
from app.database import Base
import enum

class UserRole(str, enum.Enum):
    CLIENT = "client"
    FREELANCER = "freelancer"
    ADMIN = "admin"  # optional
    #REPORTER = "reporter"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.CLIENT, nullable=False)
    password_hash = Column(String, nullable=False)

    # Jobs posted by this client
    jobs = relationship("Job", back_populates="client")  
    # Ensure Job model has: client = relationship("User", back_populates="jobs")

    # Relationship for proposals where the user is the client
    proposals_as_client = relationship(
        "Proposal",
        back_populates="client",
        foreign_keys="Proposal.client_id"
    )

    # Relationship for proposals where the user is the freelancer
    proposals_as_freelancer = relationship(
        "Proposal",
        back_populates="freelancer",
        foreign_keys="Proposal.freelancer_id"
    )
