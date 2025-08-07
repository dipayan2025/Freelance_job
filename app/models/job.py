class Job(Base):
    __tablename__ = "jobs"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(Text)
    budget = Column(Float)
    deadline = Column(DateTime)
    status = Column(Enum("open", "in_progress", "completed", "closed", name="job_statuses"), default="open")
    client_id = Column(Integer, ForeignKey("users.id"))
