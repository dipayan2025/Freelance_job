from sqlalchemy import Column, Integer, String, Enum
from app.database import Base
from sqlalchemy.orm import relationship
import enum

class UserRole(str, enum.Enum):
    reporter = "reporter"
    developer = "developer"
    manager = "manager"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.reporter)
    password_hash = Column(String, nullable=False)
    jobs = relationship("Job", back_populates="client")