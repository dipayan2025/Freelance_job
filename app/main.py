from fastapi import FastAPI
from app.routes import auth, user,job, proposal
from app.database import Base, engine

# Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

# Include routers
app.include_router(auth.router)
app.include_router(user.router)
app.include_router(job.router)
app.include_router(proposal.router)
